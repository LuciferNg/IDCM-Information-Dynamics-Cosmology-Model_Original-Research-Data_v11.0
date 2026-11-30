#!/usr/bin/python3
"""M17 / 06 — MASTER 遮罩耦合校正（ℓ≤30）＋ 模型 f≡0 之無偏檢定

為何需要（docs/02 §5 實測）：
  遮罩 pseudo-C_ℓ 在低 ℓ 被嚴重抑制（ℓ=2 保留 0.493、ℓ=3 保留 0.354），
  故「f_obs vs 耦合後 null」只能答「觀測 vs ΛCDM」，**不能**答「模型 f≡0 有冇被否證」
  —— 模型預言係真天球量（C_ℓ=0, ℓ≤5），必須用無偏估計量比較。

方法（MASTER / Hivon et al. 2002）：
  ⟨C_ℓ^cut⟩ = Σ_{ℓ'} M_{ℓℓ'} C_{ℓ'}^true
  M_{ℓℓ'} = (2ℓ'+1)/(4π) · Σ_{ℓ''} (2ℓ''+1) W_{ℓ''} (ℓ ℓ' ℓ'';0 0 0)²
  W_ℓ'' = 遮罩功率譜 |w_{ℓ''m}|²/(2ℓ''+1)
  (ℓ ℓ' ℓ'';000) 用閉式（J=j1+j2+j3 偶）以 lgamma 精算，避免 3j 逐點求和。

產物: data/06_master.json, data/06_master.npz, data/run_06_master.log
"""
import json
import math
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

LC = 30          # 校正至 ℓ=30（覆蓋 f 分母 2..27、零位帶 ≤29、R²⁷ ≤27）
LP = 80          # 求和 ℓ' 上限
LPP = 160        # 遮罩譜 ℓ'' 上限
N_NULL = int(os.environ.get("M17_N_MASTER", "2000"))
LMAX_GEN = 200

checks = []


def chk(tag, ok, detail):
    checks.append({"tag": tag, "ok": bool(ok), "detail": str(detail)})
    print(("[PASS] " if ok else "[FAIL] ") + tag + " :: " + str(detail))


def w3j000(j1, j2, j3):
    """(j1 j2 j3; 0 0 0) 閉式；J=j1+j2+j3 偶且三角不等式成立"""
    J = j1 + j2 + j3
    if J % 2 != 0:
        return 0.0
    if j3 > j1 + j2 or j3 < abs(j1 - j2):
        return 0.0
    lgn = (math.lgamma(J - 2 * j1 + 1) + math.lgamma(J - 2 * j2 + 1)
           + math.lgamma(J - 2 * j3 + 1) - math.lgamma(J + 2))
    lgden = (math.lgamma(J // 2 - j1 + 1) + math.lgamma(J // 2 - j2 + 1)
             + math.lgamma(J // 2 - j3 + 1))
    val = 0.5 * lgn + math.lgamma(J // 2 + 1) - lgden
    return ((-1) ** (J // 2)) * math.exp(val)


def coupling_matrix(mask, lc, lp, lpp):
    """M[ℓ, ℓ'] for ℓ≤lc, ℓ'≤lp；遮罩譜至 lpp"""
    alm_w = hp.map2alm(mask.astype(np.float64), lmax=lpp, use_pixel_weights=True)
    W = hp.alm2cl(alm_w)  # |w_lm|²/(2l+1)
    M = np.zeros((lc + 1, lp + 1))
    for l in range(2, lc + 1):
        for lp_ in range(2, lp + 1):
            s = 0.0
            for li in range(abs(l - lp_), min(l + lp_, lpp) + 1):
                c = w3j000(l, lp_, li)
                if c != 0.0:
                    s += (2 * li + 1) * W[li] * c * c
            M[l, lp_] = (2 * lp_ + 1) / (4 * np.pi) * s
    return M, W


def corrected(M, cl_cut, lp):
    """解 M x = c 之 ℓ=2..lc 段（最小二乘；含 ℓ'≤lp 未知）"""
    lc = M.shape[0] - 1
    A = M[2:lc + 1, 2:lp + 1]
    b = np.asarray(cl_cut[2:lc + 1], dtype=np.float64)
    x, *_ = np.linalg.lstsq(A, b, rcond=None)
    out = np.zeros(lc + 1)
    out[2:lc + 1] = x[:lc - 1]   # 只取 ℓ'=2..lc 段（高 ℓ' 係 nuisance）
    return out


_GM = {}


def _init_master(T_mask, cl_th, gen_fac, est_fac, lmax, nside):
    _GM.update({"mask": T_mask, "cl_th": cl_th, "gen": gen_fac, "est": est_fac,
                "lmax": lmax, "nside": nside})


def _one_master(seed):
    np.random.seed(seed)
    a = hp.synalm(_GM["cl_th"][:LMAX_GEN + 1], lmax=LMAX_GEN, new=True)
    mm = hp.alm2map(hp.almxfl(a, _GM["gen"]), nside=_GM["nside"], lmax=LMAX_GEN,
                    verbose=False)
    al = hp.almxfl(hp.map2alm(mm * _GM["mask"], lmax=_GM["lmax"],
                              use_pixel_weights=True), 1.0 / _GM["est"])
    return hp.alm2cl(al)[:LP + 1]


def main():
    T, mask, fsky, beam, lmax, nside = L.load_maps(DATA)
    cl_th = np.load(DATA / "02_theory_cl.npz")["cl"]
    pw = hp.pixwin(nside, lmax=LMAX_GEN)
    gen_fac = beam[:LMAX_GEN + 1] * pw[:LMAX_GEN + 1]
    gen_fac[0] = gen_fac[1] = 1.0
    est_fac = L.deconv_factor(beam, nside, lmax)

    M, W = coupling_matrix(mask, LC, LP, LPP)
    chk("M_shape", M.shape == (LC + 1, LP + 1), f"shape={M.shape}")
    # 對角項 ~ f_sky 量級
    chk("M_diag_reasonable", 0.5 < M[2, 2] < 0.95, f"M_22={M[2,2]:.6f} f_sky={fsky:.6f}")

    # ---- 驗證：合成 GRF → 遮罩 → 校正 → 回收輸入 C_ℓ ----
    np.random.seed(4242)
    alm_t = hp.synalm(cl_th[:LMAX_GEN + 1], lmax=LMAX_GEN, new=True)
    m = hp.alm2map(hp.almxfl(alm_t, gen_fac), nside=nside, lmax=LMAX_GEN, verbose=False)
    alm_m = hp.almxfl(hp.map2alm(m * mask, lmax=lmax, use_pixel_weights=True), 1.0 / est_fac)
    cl_cut = hp.alm2cl(alm_m)
    cl_corr = corrected(M, cl_cut, LP)
    band = range(6, 21)
    ratios = [cl_corr[l] / cl_th[l] for l in band]
    chk("validation_recovery", float(np.median(ratios)) > 0.6 and float(np.median(ratios)) < 1.6,
        f"校正後/輸入 C_ℓ 中位比 = {np.median(ratios):.4f}（ℓ=6..20；ℓ≤5 因 C_ℓ 甚小，比值不穩）")

    # ---- 觀測：校正 C_ℓ → f、零位帶 ----
    alm, k256 = L.masked_alm(T, mask, beam, lmax=lmax, nside=nside)
    cl_obs_cut = hp.alm2cl(alm)
    cl_obs_corr = corrected(M, cl_obs_cut, LP)
    f_corr, fnum, fden = L.stat_f(cl_obs_corr[:lmax + 1])
    f_cut = L.stat_f(cl_obs_cut)[0]
    chk("f_corrected_gt_cut", f_corr > f_cut,
        f"f(cut)={f_cut:.6f} → f(corr)={f_corr:.6f}（遮罩抑制已回補）")

    # ---- null：同管線 + 同校正（★ 單進程順序執行：fork + healpy 快取鎖會死鎖，2026-11-30 實測）----
    cache = DATA / "06_null_cls.npz"
    if cache.exists() and int(np.load(cache)["CL"].shape[0]) == N_NULL:
        CL = np.load(cache)["CL"]
        chk("null_cache_reused", CL.shape == (N_NULL, LP + 1),
            f"N={CL.shape[0]}（沿用 {cache.name}；shape={'一致' if CL.shape == (N_NULL, LP + 1) else '不符'}）")
    else:
        _init_master(mask, cl_th, gen_fac, est_fac, lmax, nside)
        cls_null = [_one_master(777000 + i) for i in range(N_NULL)]
        CL = np.array(cls_null)
        np.savez(cache, CL=CL)
    chk("null_cls_shape", CL.shape == (N_NULL, LP + 1), f"shape={CL.shape}")

    f_null = np.array([L.stat_f(corrected(M, c, LP))[0] for c in CL])
    CL_corr = np.array([corrected(M, c, LP) for c in CL])   # (N, LC+1) 供零位帶判死
    mul = np.mean(CL_corr[:, 2:LC + 1], axis=0)
    sd_ = np.std(CL_corr[:, 2:LC + 1], axis=0, ddof=1)
    mu, sd = float(np.mean(f_null)), float(np.std(f_null, ddof=1))
    z_obs = (f_corr - mu) / sd
    z_model0 = (0.0 - mu) / sd
    p_model = float(np.mean(f_null <= 0.0))
    chk("null_finite", bool(np.all(np.isfinite(f_null))), f"mean={mu:.6f} sd={sd:.6f}")
    chk("model_kill_sigma", abs(z_model0) > 3.0,
        f"模型 f≡0 在無偏 null 之下 z={z_model0:.3f}σ（f=0 之 p = {p_model:.2e}）")

    # 零位帶：分母需 ℓ=2..150 之全域和 ⟹ 低 ℓ 用校正值、高 ℓ 用實測 pseudo（混合陣列，明標）
    cl_hyb = np.array(cl_obs_cut[:lmax + 1], dtype=np.float64, copy=True)
    cl_hyb[2:LC + 1] = cl_obs_corr[2:LC + 1]
    zb_cut = {str(l): L.stat_zero_band(cl_obs_cut, l, lmax) for l in L.ZERO_BAND if l <= LC}
    zb_corr = {str(l): L.stat_zero_band(cl_hyb, l, lmax) for l in L.ZERO_BAND if l <= LC}

    npass = sum(1 for c in checks if c["ok"])
    out = {"lc": LC, "lp": LP, "lpp": LPP, "n_null": N_NULL,
           "M22": float(M[2, 2]), "f_sky_256": fsky,
           "validation_median_ratio": float(np.median(ratios)),
           "f_cut": f_cut, "f_corrected": f_corr,
           "f_null_corrected": {"mean": mu, "sd": sd},
           "z_obs_vs_corrected_null": z_obs,
           "z_model0_vs_corrected_null": z_model0,
           "p_model_f0": p_model,
           "cl_cut": {str(l): float(cl_obs_cut[l]) for l in range(2, LC + 1)},
           "cl_corrected": {str(l): float(cl_obs_corr[l]) for l in range(2, LC + 1)},
           "cl_theory": {str(l): float(cl_th[l]) for l in range(2, LC + 1)},
           "zero_band_cut": zb_cut, "zero_band_corrected": zb_corr,
           "cl_null_corrected_mean": {str(l): float(mul[l - 2]) for l in range(2, LC + 1)},
           "cl_null_corrected_sd": {str(l): float(sd_[l - 2]) for l in range(2, LC + 1)},
           "own_checks": {"script": "06_master", "n_pass": npass,
                          "n_total": len(checks), "n_fail": len(checks) - npass},
           "checks": checks}
    (DATA / "06_master.json").write_text(json.dumps(out, indent=2, ensure_ascii=False))
    np.savez(DATA / "06_master.npz", M=M, W=W, f_null=f_null, cl_null_corr=CL_corr)
    log = [("[PASS] " if c["ok"] else "[FAIL] ") + c["tag"] + " :: " + c["detail"] for c in checks]
    log.append(f"檢查項 = {len(checks)}，PASS = {npass}，FAIL = {len(checks)-npass}")
    (DATA / "run_06_master.log").write_text("\n".join(log) + "\n")
    print(log[-1])
    return 0 if npass == len(checks) else 1


if __name__ == "__main__":
    sys.exit(main())
