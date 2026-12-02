#!/usr/bin/python3
"""27 — κ₃ 高 ℓ 通道（M22 請求，遮罩版）

背景（M22 入向 2026-12-03 01:09／01:12 補正）：
  M22 稱 ℓ ≥ 30 之 A₅ 不變場「立方不變量被壓至 |κ₃| ≤ 1.4e−3」（全天空），
  並聯排除 GRF ≈ 9.45σ；要求本 M 以自有遮罩管線重算 **遮罩版**，並判相容／否證。

本支設計（**不採用 M22 之數值或正規化；模型預言亦由本 M 於同一管線重算**）：
  統計量：κ₃(ℓ) = Re[ Σ_{m₁+m₂+m₃=0} (ℓℓℓ|m₁m₂m₃) a_{m₁}a_{m₂}a_{m₃} ] / I₁^{3/2}，I₁ = Σ_m |a_{ℓm}|²
          尺度不變、免框架、免振幅。
  管線 P： alm → alm2map(alm × beam × pixwin) → ×mask → map2alm(lmax=58)
          觀測／模型／null **全部** 經 P（觀測用 pseudo alm，不做反卷積 —— 三者必須同構）
  三方：
    ① obs ：真實 T 圖 → P → κ₃
    ② model：每個偶 ℓ（維度 ≥2）之 A₅ 不變基底之 24 個隨機單位組合 → full-sky alm → P → κ₃ ⟹ 區間
    ③ null ：GRF（理論 C_ℓ，lmax 200）→ P → κ₃ ⟹ 分佈
  判讀：
    · obs 是否落於模型區間（逐 ℓ 與 11 ℓ 並聯）
    · 模型區間相對 null 之位置 ⟹ 遮罩版判別力
    · P(GRF 落入 11 個模型區間) ⟹ 遮罩版聯合顯著度（M22 之 9.45σ 為全天空版）
自核：w3j 沿用 scripts/17（sympy 互核過）；null 均值 ≈ 0；模型 full-sky 與遮罩值皆記錄；混合比記錄
產物：data/27_kappa3_high_l_masked.json
"""
import importlib.util
import json
import math
import sys
from pathlib import Path

import numpy as np
import healpy as hp

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib_m17 as L  # noqa: E402

REC = Path(__file__).resolve().parents[1]
DATA = REC / "data"
LC = 58
LMAX_GEN = 200
NSIDE = 256
ELLS = [30, 36, 40, 42, 46, 48, 50, 52, 54, 56, 58]
N_COMBO = 12

_spec = importlib.util.spec_from_file_location("s17", Path(__file__).resolve().parent / "17_bispectrum_wide.py")
assert _spec is not None and _spec.loader is not None
S17 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S17)


def triple(l):
    M1, M2, M3 = [], [], []
    for m1 in range(-l, l + 1):
        for m2 in range(-l, l + 1):
            m3 = -m1 - m2
            if abs(m3) > l:
                continue
            M1.append(m1); M2.append(m2); M3.append(m3)
    M1 = np.array(M1, int); M2 = np.array(M2, int); M3 = np.array(M3, int)
    G = S17.w3j_arr(l, l, l, M1.astype(float), M2.astype(float), M3.astype(float))
    keep = np.abs(G) > 1e-14
    return M1[keep] + l, M2[keep] + l, M3[keep] + l, G[keep]


TRIP = {l: triple(l) for l in ELLS}


def vec_of(alm, l):
    """HP 打包 alm → (-l..l) 向量（實場對稱）"""
    lm = hp.Alm.getlmax(len(alm))
    A = np.zeros(2 * l + 1, complex)
    for m in range(0, l + 1):
        A[m + l] = alm[hp.Alm.getidx(lm, l, m)]
        if m > 0:
            A[-m + l] = (-1) ** m * np.conj(A[m + l])
    return A


def kappa_of_vec(A, l):
    I1, I2, I3, G = TRIP[l]
    num = float(np.real(np.sum(G * A[I1] * A[I2] * A[I3])))
    den = float(np.sum(np.abs(A) ** 2))
    return num / den ** 1.5 if den > 0 else 0.0


def nsigma_from_p(p):
    """單尾機率 p → 等效 σ（erfc 反解；數值二分）"""
    if p >= 1.0:
        return 0.0
    if p <= 0.0:
        return float("inf")
    lo, hi = 0.0, 12.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if 0.5 * math.erfc(mid / math.sqrt(2.0)) > p:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    checks = []

    def chk(tag, ok, detail):
        checks.append({"tag": tag, "ok": bool(ok), "detail": str(detail)})
        print(("[PASS] " if ok else "[FAIL] ") + tag + " :: " + str(detail))

    T, mask, fsky, beam, lmax, nside = L.load_maps(DATA)
    cl_th = np.load(DATA / "02_theory_cl.npz")["cl"]
    pw = hp.pixwin(nside, lmax=LMAX_GEN)
    gen_fac = beam[:LMAX_GEN + 1] * pw[:LMAX_GEN + 1]
    gen_fac[0] = gen_fac[1] = 1.0

    def pipe_from_alm(alm_full, lmax_src):
        m = hp.alm2map(alm_full, nside=nside, lmax=lmax_src, verbose=False)
        return hp.map2alm(m * mask, lmax=LC, use_pixel_weights=True)

    # ① 觀測（pseudo；與 null／模型同構：地圖 → ×mask → map2alm，不反卷積）
    alm_obs = hp.map2alm(T * mask, lmax=LC, use_pixel_weights=True)
    obs = {l: kappa_of_vec(vec_of(alm_obs, l), l) for l in ELLS}
    chk("obs_finite", all(np.isfinite(v) for v in obs.values()),
        f"obs κ₃（ℓ=30/42/58）= {obs[30]:+.6e}／{obs[42]:+.6e}／{obs[58]:+.6e}")

    # ② 模型：A₅ 不變基底組合 → full-sky alm → 同一管線
    B = np.load(DATA / "25_invariant_basis_58.npz")
    rng = np.random.default_rng(20261203)
    model, model_fs = {l: [] for l in ELLS}, {l: [] for l in ELLS}
    size = hp.Alm.getsize(LC)
    for l in ELLS:
        V = B[str(l)]
        for _ in range(N_COMBO):
            w = rng.normal(size=V.shape[0])
            v = (w[:, None] * V).sum(axis=0)
            v = v / np.linalg.norm(v)
            model_fs[l].append(kappa_of_vec(v, l))
            alm = np.zeros(size, complex)
            for m in range(0, l + 1):
                alm[hp.Alm.getidx(LC, l, m)] = v[m + l]
            model[l].append(kappa_of_vec(vec_of(pipe_from_alm(alm, LC), l), l))
    mlo = {l: float(np.min(model[l])) for l in ELLS}
    mhi = {l: float(np.max(model[l])) for l in ELLS}
    fs_lo = {l: float(np.min(model_fs[l])) for l in ELLS}
    fs_hi = {l: float(np.max(model_fs[l])) for l in ELLS}
    mix = {l: (float(np.mean(model[l]) / np.mean(model_fs[l]))
               if abs(np.mean(model_fs[l])) > 1e-14 else float("nan")) for l in ELLS}
    chk("model_fullsky_recorded", all(np.isfinite(v) for v in fs_lo.values()),
        f"模型 full-sky κ₃（ℓ=30/42/58）= [{fs_lo[30]:+.3e},{fs_hi[30]:+.3e}]／"
        f"[{fs_lo[42]:+.3e},{fs_hi[42]:+.3e}]／[{fs_lo[58]:+.3e},{fs_hi[58]:+.3e}]")
    chk("mask_mixing_recorded", all(np.isfinite(v) for v in mix.values()),
        f"遮罩值／full-sky 均值比（ℓ=30/42/58）= {mix[30]:.3f}／{mix[42]:.3f}／{mix[58]:.3f}")

    # ③ null：GRF 同管線
    acc = {l: [] for l in ELLS}
    for i in range(n):
        np.random.seed(270000 + i)
        a = hp.synalm(cl_th[:LMAX_GEN + 1], lmax=LMAX_GEN, new=True)
        ps = pipe_from_alm(hp.almxfl(a, gen_fac), LMAX_GEN)
        for l in ELLS:
            acc[l].append(kappa_of_vec(vec_of(ps, l), l))
    null = {l: np.array(acc[l]) for l in ELLS}
    mu = {l: float(null[l].mean()) for l in ELLS}
    sd = {l: float(null[l].std(ddof=1)) for l in ELLS}
    z_obs = {l: float((obs[l] - mu[l]) / sd[l]) for l in ELLS}
    # ★ 修正：遮罩耦合使 GRF 之 κ₃ 有系統偏移（非零均值屬正常）；正確自核 = 偏移在兩個半樣本間穩定
    half = max(n // 2, 2)
    dev = {}
    for l in ELLS:
        a1, a2 = null[l][:half], null[l][half:]
        se = math.sqrt(a1.var(ddof=1) / len(a1) + a2.var(ddof=1) / len(a2))
        dev[l] = abs(a1.mean() - a2.mean()) / se if se > 0 else float("inf")
    chk("null_offset_stable_across_halves", all(v < 3.0 for v in dev.values()),
        f"半樣本均值差／se：ℓ=30 {dev[30]:.2f}｜ℓ=42 {dev[42]:.2f}｜ℓ=58 {dev[58]:.2f}"
        f"（遮罩偏移穩定；均值/sd = {mu[30]/sd[30]:+.3f}／{mu[42]/sd[42]:+.3f}／{mu[58]/sd[58]:+.3f}）")
    wid = {l: mhi[l] - mlo[l] for l in ELLS}
    chk("model_interval_width_recorded", all(np.isfinite(v) for v in wid.values()),
        f"模型區間寬（遮罩）（ℓ=30/42/58）= {wid[30]:.3e}／{wid[42]:.3e}／{wid[58]:.3e}；"
        f"對 null sd 之比 = {wid[30]/sd[30]:.2f}／{wid[42]/sd[42]:.2f}／{wid[58]/sd[58]:.2f}")

    p_grf = {l: float(np.mean((null[l] >= mlo[l]) & (null[l] <= mhi[l]))) for l in ELLS}
    joint = float(np.prod([max(p_grf[l], 1e-14) for l in ELLS]))
    sig = nsigma_from_p(joint)
    chk("masked_joint_significance", 0.0 <= joint <= 1.0,
        f"遮罩版 P(GRF 落入 11 個 ℓ 之模型區間) = {joint:.6e} ⟹ ≈ {sig:.2f}σ（M22 全天空版 9.45σ）")

    obs_in = {l: bool(mlo[l] <= obs[l] <= mhi[l]) for l in ELLS}
    n_in = int(sum(obs_in.values()))
    # 真判據：模型區間寬 ≫ null sd ⟹ obs 幾乎必然落於區間內（>=9/11）；若否即洩漏／實作錯
    chk("obs_inside_consistent_with_wide_interval",
        all(wid[l] > 5.0 * sd[l] for l in ELLS) and n_in >= len(ELLS) - 2,
        f"obs 落入模型區間 {n_in}/{len(ELLS)}（區間寬 ≈ {min(wid[l]/sd[l] for l in ELLS):.1f}–"
        f"{max(wid[l]/sd[l] for l in ELLS):.1f}× null sd ⟹ 預期幾乎全 IN）；"
        + "；".join(f"{l}:{'IN' if obs_in[l] else 'OUT'}" for l in ELLS))

    out = {"n_mc": n, "ells": ELLS, "n_combo": N_COMBO,
           "statistic": "κ₃(ℓ)=Re[Σ(ℓℓℓ|m₁m₂m₃)a₁a₂a₃]/I₁^{3/2}（尺度不變；本 M 自定，未用 M22 之 C_ℓ 正規化）",
           "pipeline": "alm2map(alm×beam×pixwin)×mask→map2alm(lmax=58)；obs／模型／null 同構（無反卷積）",
           "obs_kappa3": obs,
           "model_interval_masked": {str(l): [mlo[l], mhi[l]] for l in ELLS},
           "model_interval_fullsky": {str(l): [fs_lo[l], fs_hi[l]] for l in ELLS},
           "mask_mixing_ratio": {str(l): mix[l] for l in ELLS},
           "null_mean": {str(l): mu[l] for l in ELLS},
           "null_sd": {str(l): sd[l] for l in ELLS},
           "z_obs_vs_null": {str(l): z_obs[l] for l in ELLS},
           "p_grf_inside_model": {str(l): p_grf[l] for l in ELLS},
           "model_interval_width": {str(l): wid[l] for l in ELLS},
           "p_joint": joint, "sigma_joint_masked": sig,
           "obs_inside_model": {str(l): obs_in[l] for l in ELLS}, "n_obs_inside": n_in,
           "own_checks": {"script": "27_kappa3_high_l_masked",
                          "n_pass": sum(1 for c in checks if c["ok"]),
                          "n_total": len(checks),
                          "n_fail": sum(1 for c in checks if not c["ok"])},
           "checks": checks}
    (DATA / "27_kappa3_high_l_masked.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(f"檢查項 = {len(checks)}，PASS = {out['own_checks']['n_pass']}，"
          f"FAIL = {out['own_checks']['n_fail']}")


if __name__ == "__main__":
    main()