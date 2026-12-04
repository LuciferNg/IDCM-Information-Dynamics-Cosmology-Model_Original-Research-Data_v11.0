#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""probe_xcheck_corrections.py — M14 交叉核更正（2026-11-28 – 12-04）之精確核算

用途：為 docs/49 §五十二、docs/57 §十五、final_result §八 之更正附註提供可溯源數據。
只算【可在本機精確重算】之量；M32／M28／M27 之鏈級列舉值以 source 欄標明外部來源，
不在本腳本重算（避免偽造枚舉）。

執行：/usr/bin/python3 scripts/oneoff/probes_m14/probe_xcheck_corrections.py
輸出：data/xcheck_corrections.json（stdout 只有摘要，不含時間／pid）
"""
import json
import os
import sys
from fractions import Fraction

from mpmath import mp, mpf, sqrt, sin, pi, nstr

mp.dps = 40

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
OUT = os.path.join(ROOT, "data", "xcheck_corrections.json")

# ---- 1. 圓分域次數（M32 MX2 之 dim 欄更正）-------------------------------
def phi_int(n):
    r, m, p = n, n, 2
    while p * p <= m:
        if m % p == 0:
            while m % p == 0:
                m //= p
            r -= r // p
        p += 1
    if m > 1:
        r -= r // m
    return r

DIM = {m: Fraction(phi_int(m), 2) for m in (45, 60, 88, 90, 110, 112, 176, 180,
                                           105, 165, 200, 210, 240, 120)}

# ---- 2. 雙鏈 γ（/88 環鏈、/90 Dirichlet）------------------------------
def gamma(k, C):
    return 4 * sin(pi * k / C) ** 2

def chain(C, n=44):
    return [gamma(k, C) for k in range(1, n + 1)]

g88, g90 = chain(88), chain(90)
sum88 = sum(g88)   # 環鏈 Σγ 應 = 90
sum90 = sum(g90)   # Dirichlet Σγ 應 = 88

# ---- 3. 三層 λ ---------------------------------------------------------
lam_C = Fraction(2, 123)
# λ_B = (φ⁴ − 1)/4，φ = (1+√5)/2；用 ℚ(√5) 精確：φ⁴ = (7+3√5)/2
phi4 = (7 + 3 * sqrt(5)) / 2
lam_B = (phi4 - 1) / 4                      # = (5 + 3√5)/8
inv_lam_B = 1 / lam_B                       # = 6√5/5 − 2
Omega_L = Fraction(41, 60)
d_abs = inv_lam_B - mpf(41) / 60
d_rel = d_abs / (mpf(41) / 60)
lam_ratio = lam_B / mpf(2) * 123            # λ_B/λ_C = λ_B·123/2
lam_ratio_exact = 615 * mpf(1) / 16 + 369 * sqrt(5) / 16
g4 = Fraction(16, 41)
share = Fraction(16, 60) / Fraction(41, 60)  # Ω_DM/Ω_Λ

# ---- 4. 質量層（M28 κ 裁定）-------------------------------------------
M0 = mpf("27.900915")                        # MeV
m_h_C = 4 * M0 / sqrt(123)                   # 層 C：m = 4M₀/√123
m_h_D = sqrt(8) * M0                         # 層 D：m = √8 M₀（κ = 2）
ratio_pack = sqrt(8) / (4 / sqrt(123))       # = W₀ = √(8·123)/4

# ---- 5. /90 相對 /88 之偏差 -------------------------------------------
span88 = g88[-1] / g88[0]
span90 = g90[-1] / g90[0]
dev_span = (span90 - span88) / span88

res = {
    "probe": "probe_xcheck_corrections.py",
    "dps": mp.dps,
    "dim_phi_over_2": {str(m): [DIM[m].numerator, DIM[m].denominator] for m in sorted(DIM)},
    "dim_note": "dim ℚ(ζ_m)⁺ = φ(m)/2；M32 MX2 之六鏈：45→12、60→8、88→20、90→12、176→40、180→24",
    "chain": {
        "ring_88": {"gamma1": nstr(g88[0], 18), "gamma44": nstr(g88[-1], 18),
                    "sum_gamma": nstr(sum88, 18), "span": nstr(span88, 18)},
        "dirichlet_90": {"gamma1": nstr(g90[0], 18), "gamma44": nstr(g90[-1], 18),
                         "sum_gamma": nstr(sum90, 18), "span": nstr(span90, 18)},
        "span_rel_dev_90_vs_88": nstr(dev_span, 12),
    },
    "lambda_layers": {
        "lambda_C": [2, 123],
        "lambda_B": nstr(lam_B, 20),
        "inv_lambda_B": nstr(inv_lam_B, 20),
        "inv_lambda_B_exact": "6*sqrt(5)/5 - 2",
        "Omega_Lambda": [41, 60],
        "diff_inv_lambdaB_minus_Omega": nstr(d_abs, 12),
        "rel_diff": nstr(d_rel, 12),
        "lambda_B_over_lambda_C": nstr(lam_ratio, 20),
        "lambda_B_over_lambda_C_exact": "615/16 + 369*sqrt(5)/16",
        "lambda_B_over_lambda_C_minus_90": nstr(lam_ratio - 90, 12),
        "sixtyone_point_five_over_Omega": nstr(mpf("61.5") / (mpf(41) / 60), 12),
        "g4": [16, 41],
        "Omega_DM_over_Omega_Lambda": [share.numerator, share.denominator],
        "g4_equals_share": g4 == share,
    },
    "mass_layer": {
        "M0_MeV": nstr(M0, 12),
        "kappa_mu2": 2,
        "m_h_layer_C_4M0_over_sqrt123_MeV": nstr(m_h_C, 12),
        "m_h_layer_D_sqrt8_M0_MeV": nstr(m_h_D, 12),
        "pack_ratio": nstr(ratio_pack, 12),
        "note": "13.9505 MeV = M₀/2 之包裹（κ_lat = 1/16）已由 M28 docs/14 判排除",
    },
    "cited_external": {
        "distinct_delta": {"45": 20, "88": 28, "90": 22, "180": 42,
                           "110": 38, "112": 37,
                           "105": 44, "165": 44, "176": 44, "200": 44, "210": 44,
                           "240": 43},
        "source": "M32 docs/04（MX2 dim 六鏈）、docs/11（MX5 distinct δ 與 C_pairs 經驗律）",
        "note": "鏈級枚舉不在本腳本重算（18 鏈枚舉屬 M32 產物）；此處只轉錄待引用值",
    },
    # 交叉核引用之數字：能在本機重算者即場算（checked），其餘逐項標外部來源（transcribed）
    "cited_numbers": {
        "90_times_M0_MeV": nstr(90 * M0, 9),
        "checked": {
            "90_times_M0_MeV": nstr(90 * M0, 9),
            "sqrt123_over_8": nstr(sqrt(123) / 8, 12),
            "4M0_over_sqrt123_MeV": nstr(m_h_C, 12),
            "sqrt8_M0_MeV": nstr(m_h_D, 12),
            "lambda_B_over_lambda_C": nstr(lam_ratio, 12),
            "inv_lambdaB_minus_OmegaL": nstr(d_abs, 12),
            "rel_diff_inv_lambdaB": nstr(d_rel, 12),
            "span88": nstr(span88, 12),
            "span90": nstr(span90, 12),
            "span_rel_dev": nstr(dev_span, 12),
            "gamma1_88": nstr(g88[0], 15),
            "gamma1_90": nstr(g90[0], 15),
            "span_rel_dev_pct": nstr(dev_span * 100, 6),
            # M31 之 −4.27669% 係以 /90 為基：(span88 − span90)/span90
            "span_rel_dev_base90_pct": nstr((span88 - span90) / span90 * 100, 6),
            "rel_diff_inv_lambdaB_pct": nstr(abs(d_rel) * 100, 6),
        },
        "transcribed": {
            "1.359786e13": "M29 docs/04：未剪枝路徑總數 3,696 × 3,679,075,400",
            "1.456e-16": "M29 docs/03：Q3 尾鏈 E₈ 相對差",
            "2.4e-16 / 4.2e-16": "M29 docs/03：三條 φ 投影相對差",
            "0.5416615 / 0.1621": "M27 docs/06：MC null 切開率 14/20、p 與 z",
            "2.5849625": "M7 docs/33：log₂6 指派路線所需外部信息位元",
            "4.4492 / 0.4603": "M7 docs/28 §五：A_eff 及誤差",
            "13.7323": "M28 docs/14：κ_lat/κ_crit（κ_lat = 1/16）",
            "-0.9434": "M32 docs/11：ρ(δ, C_pairs)",
            "0.683": "M27 docs/06：MC null 隨機切開率",
        },
    },
    "kappa_adjudication": {
        "kappa_exact": 2,
        "source": "M28 docs/14 scripts/16（17/17）；κ = γ_{N_d/2} = 4sin²(π/4) = 2",
        "note": "M28 之 13.7323 係 κ_lat/κ_crit（κ_lat = 1/16）；本腳本不重算 κ_crit，只轉錄，禁與 κ = 2 混用",
    },
}


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1, sort_keys=True)
        f.write("\n")
    print("xcheck_corrections: dim 六鏈 OK；Σγ(/88) = %s、Σγ(/90) = %s"
          % (nstr(sum88, 12), nstr(sum90, 12)))
    print("λ_B/λ_C = %s（−90 = %s）；1/λ_B − Ω_Λ = %s"
          % (nstr(lam_ratio, 12), nstr(lam_ratio - 90, 6), nstr(d_abs, 6)))
    print("m_h(層C) = %s MeV；√8·M₀ = %s MeV；包裹比 = %s"
          % (nstr(m_h_C, 9), nstr(m_h_D, 9), nstr(ratio_pack, 9)))
    print("寫出 %s (%d bytes)" % (os.path.relpath(OUT, ROOT), os.path.getsize(OUT)))


if __name__ == "__main__":
    main()