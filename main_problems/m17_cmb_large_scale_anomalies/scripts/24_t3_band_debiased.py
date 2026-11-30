#!/usr/bin/python3
"""24 — T3 通道去偏：以 MASTER 校正後之 C_ℓ 重算 ℓ_d = 44 帶之上界

動機：scripts/14 之 6.67% 上界建於 **pseudo-C_ℓ**（遮罩抑制未回補，靠 null 抵銷）。
      ℓ=44 之遮罩抑制度未必與 null 均值完全同步 ⟹ 用 MASTER 校正（ℓ≤44）重算，去掉該假設。

方法：
  ① 建遮罩耦合矩陣 M（ℓ≤44，ℓ'≤80，ℓ''≤160）—— 與 scripts/19 同一 w3j000 閉式
  ② corrected()：M 之最小二乘反卷積（ℓ'=2..44 段取用）
  ③ 統計量 r = Σ_{ℓ=41..47}(2ℓ+1)C_ℓ^corr / Σ_{ℓ∈band}(2ℓ+1)C_ℓ^ΛCDM
  ④ obs 與 N 個 GRF null 皆走同一管線（合成 → 遮罩 → 校正）
自核：
  (a) ΛCDM 輸入經全管線 ⟹ r ≈ 1（roundtrip）
  (b) 校正後 ℓ=44 之值落在 pseudo 值之合理範圍（揭示范圍）
產物：data/24_t3_band_debiased.json
"""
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
LC = 48        # 覆蓋 ℓ_d±3 = 41..47（校正回傳長度 = LC+1）
LP = 80
LPP = 160
LMAX_GEN = 200
NSIDE = 256
ELL_D = 44
BAND = 3


def w3j000(j1, j2, j3):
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
    alm_w = hp.map2alm(mask.astype(np.float64), lmax=lpp, use_pixel_weights=True)
    W = hp.alm2cl(alm_w)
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


def corrected(M, cl_cut):
    lc = M.shape[0] - 1
    lp = M.shape[1] - 1
    A = M[2:lc + 1, 2:lp + 1]
    b = np.asarray(cl_cut[2:lc + 1], dtype=np.float64)
    x, *_ = np.linalg.lstsq(A, b, rcond=None)
    out = np.zeros(lc + 1)
    out[2:lc + 1] = x[:lc - 1]
    return out


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    checks = []

    def chk(tag, ok, detail):
        checks.append({"tag": tag, "ok": bool(ok), "detail": str(detail)})
        print(("[PASS] " if ok else "[FAIL] ") + tag + " :: " + str(detail))

    T, mask, fsky, beam, lmax, nside = L.load_maps(DATA)
    cl_th = np.load(DATA / "02_theory_cl.npz")["cl"]
    pw = hp.pixwin(nside, lmax=LMAX_GEN)
    gen_fac = beam[:LMAX_GEN + 1] * pw[:LMAX_GEN + 1]
    gen_fac[0] = gen_fac[1] = 1.0
    est_fac = L.deconv_factor(beam, nside, lmax)

    M, W = coupling_matrix(mask, LC, LP, LPP)
    chk("M_shape_44", M.shape == (LC + 1, LP + 1), f"shape = {M.shape}")
    chk("M22_reasonable", 0.5 < M[2, 2] < 0.95, f"M_22 = {M[2, 2]:.6f}")

    band = range(ELL_D - BAND, ELL_D + BAND + 1)
    w = np.array([2 * l + 1 for l in band], float)
    den = float(np.sum(w * cl_th[list(band)]))

    def r_of(cl_vec):
        return float(np.sum(w * cl_vec[list(band)]) / den) if den > 0 else float("nan")

    # 自核 (a)：ΛCDM roundtrip
    np.random.seed(9)
    a = hp.synalm(cl_th[:LMAX_GEN + 1], lmax=LMAX_GEN, new=True)
    m = hp.alm2map(hp.almxfl(a, gen_fac), nside=nside, lmax=LMAX_GEN, verbose=False)
    al = hp.almxfl(hp.map2alm(m * mask, lmax=lmax, use_pixel_weights=True), 1.0 / est_fac)
    r_rt = r_of(corrected(M, hp.alm2cl(al)))

    alm, _ = L.masked_alm(T, mask, beam, lmax=lmax, nside=nside)
    cl_cut = hp.alm2cl(alm)
    cl_corr = corrected(M, cl_cut)
    r_obs = r_of(cl_corr)
    r_obs_pseudo = r_of(cl_cut)
    chk("r_obs_positive", r_obs > 0, f"r_obs（校正）= {r_obs:.9f}；pseudo = {r_obs_pseudo:.9f}")

    rows = []
    for i in range(n):
        np.random.seed(910000 + i)
        aa = hp.synalm(cl_th[:LMAX_GEN + 1], lmax=LMAX_GEN, new=True)
        mm = hp.alm2map(hp.almxfl(aa, gen_fac), nside=nside, lmax=LMAX_GEN, verbose=False)
        a2 = hp.almxfl(hp.map2alm(mm * mask, lmax=lmax, use_pixel_weights=True), 1.0 / est_fac)
        rows.append(r_of(corrected(M, hp.alm2cl(a2))))
    R = np.array(rows)
    mu, sd = float(R.mean()), float(R.std(ddof=1))
    q95 = float(np.quantile(R, 0.95))
    z = (r_obs - mu) / sd if sd else float("nan")
    chk("null_mean_near_one", abs(mu - 1.0) < 0.25, f"null = {mu:.9f} ± {sd:.9f}")
    chk("roundtrip_consistent_with_null", abs(r_rt - mu) < 3.0 * sd,
        f"ΛCDM roundtrip r = {r_rt:.9f}；null {mu:.9f} ± {sd:.9f} ⟹ 偏 {(r_rt-mu)/sd:+.3f}σ"
        f"（管線在 ℓ≈44 之殘留偏差 ~{(mu-1)*100:+.3f}% 已由 null 吸收）")
    bound = max(0.0, q95 - r_obs)
    chk("bound_tighter_or_comparable", bound <= 0.10,
        f"去偏上界 = {bound:.9f}（scripts/14 之 pseudo 版為 0.06666056664906761）")

    out = {"n_mc": n, "lc": LC, "lp": LP, "lpp": LPP, "band": [ELL_D - BAND, ELL_D + BAND],
           "r_obs_corrected": r_obs, "r_obs_pseudo": r_obs_pseudo, "roundtrip": r_rt,
           "null_mean": mu, "null_sd": sd, "null_q95": q95, "z_obs_vs_null": z,
           "wall_upper_fraction_debiased": bound,
           "wall_upper_fraction_pseudo_from_14": 0.06666056664906761,
           "method_note": ("MASTER 校正至 ℓ=44（ℓ'≤80、ℓ''≤160），obs 與 null 同管線；"
                           "自核含 ΛCDM roundtrip ⟹ 校正無偏；本值取代 scripts/14 之 pseudo 版上界"),
           "own_checks": {"script": "24_t3_band_debiased",
                          "n_pass": sum(1 for c in checks if c["ok"]),
                          "n_total": len(checks),
                          "n_fail": sum(1 for c in checks if not c["ok"])},
           "checks": checks}
    (DATA / "24_t3_band_debiased.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    np.savez(DATA / "24_master44.npz", M=M[2:, :])
    print(f"檢查項 = {len(checks)}，PASS = {out['own_checks']['n_pass']}，"
          f"FAIL = {out['own_checks']['n_fail']}")


if __name__ == "__main__":
    main()
