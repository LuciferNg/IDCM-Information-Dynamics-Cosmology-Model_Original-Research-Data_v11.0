#!/usr/bin/python3
"""M17 / 04 — GRF null（Planck 2018 best-fit CAMB 譜 → synfast → 同一遮罩／同一管線）

設計要點（P4/docs/73 + falsifiable-check-design）:
  - null = 宇宙學 GRF，**非** permutation（禁固定節點值／隨機標籤）
  - obs 與 null 逐位走同一函數（lib_m17）
  - 分片模式（shard）: 獨立進程 × N，避免 multiprocessing+fork 與 healpy 內部快取鎖之死鎖
      python3 04_null_grf.py shard <i> <nshards> <per_shard>
    合併模式（無參數）: 讀齊 shard → 統計 → 10^7 解析族 → 判據
產物: data/04_shard_*.npz, data/04_null.npz, data/04_null.json, data/run_04_null.log
"""
import json
import os
import sys
from pathlib import Path

import numpy as np
import healpy as hp

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib_m17 as L  # noqa: E402

HERE = Path(__file__).resolve().parent
REC = HERE.parent
DATA = REC / "data"

N_MC = int(os.environ.get("M17_N_MC", "20000"))
NSHARDS = int(os.environ.get("M17_NSHARDS", "10"))
LMAX_GEN = 200
NCHI = 10_000_000
SEED_BASE = 20261130

_G = {}


def _setup():
    d = np.load(DATA / "01_maps_256.npz")
    _G["mask"] = d["mask"]
    _G["beam"] = d["beam"]
    _G["lmax"] = int(d["lmax"])
    _G["nside"] = int(d["nside"])
    _G["cl_th"] = np.load(DATA / "02_theory_cl.npz")["cl"]
    _G["idx"] = L.packed_index(_G["lmax"])
    _G["tabs"] = L.build_kappa_tables(_G["idx"], L.KAPPA3_ELLS)
    _G["shalf"] = L.build_shalf_matrix(_G["lmax"])
    _G["gen"] = L.deconv_factor(_G["beam"], _G["nside"], LMAX_GEN)
    _G["est"] = L.deconv_factor(_G["beam"], _G["nside"], _G["lmax"])


def _one(seed):
    np.random.seed(seed)  # healpy synalm 用 numpy legacy RNG ⟹ 逐實現可重現
    lmax, nside = _G["lmax"], _G["nside"]
    alm_t = hp.synalm(_G["cl_th"][:LMAX_GEN + 1], lmax=LMAX_GEN, new=True)
    m = hp.alm2map(hp.almxfl(alm_t, _G["gen"]), nside=nside, lmax=LMAX_GEN, verbose=False)
    alm = hp.map2alm(m * _G["mask"], lmax=lmax, use_pixel_weights=True)
    alm = hp.almxfl(alm, 1.0 / _G["est"])
    cl = hp.alm2cl(alm)
    f = L.stat_f(cl)[0]
    zb = [L.stat_zero_band(cl, l, lmax) for l in L.ZERO_BAND]
    k3 = [L.kappa3_fast(alm, _G["idx"], l, _G["tabs"][l])[0] for l in L.KAPPA3_ELLS]
    sh = L.stat_s_half_fast(cl, _G["shalf"], lmax=lmax)
    r27 = L.stat_r27(cl)
    cpi = float(L.ctheta_curve(cl[:lmax + 1], [180.0])[0])
    mm = m * _G["mask"]
    t16 = hp.ud_grade(mm, 16, order_in="RING", order_out="RING")
    m16 = hp.ud_grade(_G["mask"], 16, order_in="RING", order_out="RING", power=-2)
    w = np.clip(m16, 0.0, 1.0)
    sel = w > 0.5
    var16 = float(np.average((t16[sel] - np.average(t16[sel], weights=w[sel])) ** 2,
                             weights=w[sel]))
    return (f, sh, r27, cpi, var16, *zb, *k3)


def shard(i, nshards, per):
    _setup()
    rows = []
    for j in range(per):
        seed = SEED_BASE + i * per + j
        rows.append(_one(seed))
    R = np.array(rows, dtype=np.float64)
    np.savez(DATA / f"04_shard_{i:02d}.npz", R=R, shard=i, nshards=nshards, per=per)
    print(f"[shard {i}] {per} 實現完成，shape={R.shape}")
    return 0


def analytic_f(nchi, cl_th, seed=20261130):
    """解析族：C_ℓ | 模型 ~ (C_ℓ^th/(2ℓ+1))·χ²_{2ℓ+1}（全天空近似）⟹ f 之 null"""
    rng = np.random.default_rng(seed)
    out = np.empty(nchi, dtype=np.float64)
    chunk = 500_000
    ls = np.arange(2, 28)
    w = 2 * ls + 1
    num_l = ls <= 5
    for i0 in range(0, nchi, chunk):
        n = min(chunk, nchi - i0)
        clsim = np.empty((n, ls.size))
        for j, l in enumerate(ls):
            clsim[:, j] = cl_th[l] / w[j] * rng.chisquare(w[j], size=n)
        num = np.sum(clsim[:, num_l] * w[num_l], axis=1)
        den = np.sum(clsim * w, axis=1)
        out[i0:i0 + n] = num / den
    return out


def main():
    checks = []

    def chk(tag, ok, detail):
        checks.append({"tag": tag, "ok": bool(ok), "detail": str(detail)})
        print(("[PASS] " if ok else "[FAIL] ") + tag + " :: " + str(detail))

    obs = json.loads((DATA / "03_baseline.json").read_text())
    T, mask, fsky, beam, lmax, nside = L.load_maps(DATA)
    alm, k256 = L.masked_alm(T, mask, beam, lmax=lmax, nside=nside)
    idx = L.packed_index(lmax)
    cl_obs = L.cls_from_alm(alm)

    # --- 向量化 vs scalar（obs 對照）---
    tabs = L.build_kappa_tables(idx, L.KAPPA3_ELLS)
    sh_mat = L.build_shalf_matrix(lmax)
    kmax = max(abs(L.kappa3_fast(alm, idx, l, tabs[l])[0] - L.kappa3(alm, idx, l)[0])
               for l in L.KAPPA3_ELLS)
    chk("kappa3_fast_eq_scalar", kmax < 1e-12, f"max|Δκ₃|={kmax:.3e}（9 個 ℓ）")
    sh_fast = L.stat_s_half_fast(cl_obs[:lmax + 1], sh_mat, lmax=lmax)
    sh_scalar = L.stat_s_half(cl_obs[:lmax + 1], lmax=lmax)
    chk("shalf_fast_eq_scalar", abs(sh_fast - sh_scalar) < 1e-12,
        f"fast={sh_fast:.12f} scalar={sh_scalar:.12f}")
    f_obs = L.stat_f(cl_obs)[0]
    chk("f_obs_match_03", abs(f_obs - obs["channel_f"]["f"]) < 1e-12,
        f"f={f_obs:.9f} vs 03={obs['channel_f']['f']:.9f}")

    # --- 讀齊 shard ---
    shards = sorted(DATA.glob("04_shard_*.npz"))
    chk("shard_count", len(shards) == NSHARDS, f"找到 {len(shards)} 個 shard（期望 {NSHARDS}）")
    R = np.vstack([np.load(p)["R"] for p in shards])
    nzb, nk = len(L.ZERO_BAND), len(L.KAPPA3_ELLS)
    cols = {"f": 0, "s_half": 1, "r27": 2, "c_pi": 3, "sigma2_16": 4}
    for i, l in enumerate(L.ZERO_BAND):
        cols[f"zb_{l}"] = 5 + i
    for i, l in enumerate(L.KAPPA3_ELLS):
        cols[f"k3_{l}"] = 5 + nzb + i
    chk("null_shape", R.shape == (N_MC, 5 + nzb + nk), f"shape={R.shape} N_MC={N_MC}")
    chk("null_finite", bool(np.all(np.isfinite(R))), "所有欄有限")

    def zof(name, x):
        v = R[:, cols[name]]
        mu, sd = float(np.mean(v)), float(np.std(v, ddof=1))
        return {"obs": x, "mean": mu, "sd": sd, "z": (x - mu) / sd,
                "p_low": float(np.mean(v <= x)), "p_high": float(np.mean(v >= x)),
                "q05": float(np.quantile(v, 0.05)), "q95": float(np.quantile(v, 0.95)),
                "q999": float(np.quantile(v, 0.999)),
                "q_bonf_low": float(np.quantile(v, 0.05 / nk)),
                "q_bonf_high": float(np.quantile(v, 1 - 0.05 / nk))}

    stats = {"f": zof("f", f_obs),
             "s_half": zof("s_half", obs["baseline"]["S_half"]),
             "r27": zof("r27", obs["baseline"]["R27"]),
             "c_pi": zof("c_pi", obs["baseline"]["C_pi"]),
             "sigma2_16": zof("sigma2_16", obs["baseline"]["sigma2_16"])}
    zb = {str(l): zof(f"zb_{l}", obs["channel_zero_band"][str(l)]) for l in L.ZERO_BAND}
    k3 = {str(l): zof(f"k3_{l}", obs["channel_kappa3"][str(l)]["kappa3"]) for l in L.KAPPA3_ELLS}

    # --- 10^7 解析 null（f）---
    cl_th = np.load(DATA / "02_theory_cl.npz")["cl"]
    fa = analytic_f(NCHI, cl_th)
    f_analytic = {"n": NCHI, "mean": float(np.mean(fa)), "sd": float(np.std(fa)),
                  "q_upper_bonf": float(np.quantile(fa, 1 - 0.05 / 22)),
                  "q_lower_bonf": float(np.quantile(fa, 0.05 / 22)),
                  "q_lower_5sigma": float(np.quantile(fa, 2.87e-7)),
                  "p_obs_low": float(np.mean(fa <= f_obs)),
                  "p_obs_high": float(np.mean(fa >= f_obs))}
    chk("analytic_f_nonneg", f_analytic["mean"] > 0, f"mean={f_analytic['mean']:.6f}")
    chk("mc_vs_analytic_f", abs(stats["f"]["mean"] - f_analytic["mean"]) < 0.15,
        f"MC mean={stats['f']['mean']:.6f} 解析 mean={f_analytic['mean']:.6f}")
    chk("f_threshold_m22", abs(f_analytic["q_lower_bonf"] - 0.21659) < 0.06,
        f"本記錄 f_crit(Bonf α=.05/22, 下尾)={f_analytic['q_lower_bonf']:.6f}"
        f"（M22 SW 權重報 0.21659）")

    npass = sum(1 for c in checks if c["ok"])
    out = {"n_mc": int(R.shape[0]), "n_shards": len(shards), "lmax_gen": LMAX_GEN,
           "lmax_est": lmax, "f_sky": fsky,
           "theory_cl": "camb 02 (Planck 2018 best fit, lensed TT)",
           "stats": stats, "zero_band": zb, "kappa3": k3,
           "analytic_f": f_analytic,
           "own_checks": {"script": "04_null", "n_pass": npass,
                          "n_total": len(checks), "n_fail": len(checks) - npass},
           "checks": checks}
    (DATA / "04_null.json").write_text(json.dumps(out, indent=2, ensure_ascii=False))
    np.savez(DATA / "04_null.npz", R=R, cols=np.array(list(cols.keys())))
    log = [("[PASS] " if c["ok"] else "[FAIL] ") + c["tag"] + " :: " + c["detail"] for c in checks]
    log.append(f"檢查項 = {len(checks)}，PASS = {npass}，FAIL = {len(checks)-npass}")
    (DATA / "run_04_null.log").write_text("\n".join(log) + "\n")
    print(log[-1])
    return 0 if npass == len(checks) else 1


if __name__ == "__main__":
    if len(sys.argv) >= 2 and sys.argv[1] == "shard":
        i, nsh, per = int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
        sys.exit(shard(i, nsh, per))
    sys.exit(main())
