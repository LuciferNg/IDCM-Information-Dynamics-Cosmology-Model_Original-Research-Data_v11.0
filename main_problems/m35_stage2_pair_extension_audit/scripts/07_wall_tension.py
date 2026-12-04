#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M35 scripts/07 — R3 第一階段：域壁張力 σ 之零參數解析值（由 λ = 2/123、⟨W⟩² = 123/2）
產物: data/07_wall_tension.json

位勢（M14 §四十八 所用者）：V = (λ/4)(|W|² − v²)²，λ = μ²/(2v²)、μ² = 2、v² = ⟨W⟩² = 123/2
⟹ v²λ = 1（精確）⟹ v√λ = 1
⟹ φ⁴ kink：σ = (2√2/3)·v³·√λ = (2√2/3)·v²·(v√λ) = (2√2/3)·(123/2) = 41√2   【M₀³ 單位】
⟹ 壁厚 δ = √2/(v√λ) = √2 M₀⁻¹
⚠ 此位勢之徑向質量 m_h = √2 M₀ = 39.4579 MeV，與 M28 兩個候選值（10.063／13.950）皆不同
   ⟹ 位勢歸一化未統一；未統一之前不得餵 8.11% 管線。
"""
import json
import os
from fractions import Fraction
from mpmath import mp, mpf, sqrt, nstr

mp.dps = 40
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
os.makedirs(OUT, exist_ok=True)

lam = Fraction(2, 123)      # λ
v2 = Fraction(123, 2)       # ⟨W⟩²

# 精確代數
v2_lam = v2 * lam           # 應 = 1
v2_mp = mpf(v2.numerator) / v2.denominator
sqrt_lam = sqrt(mpf(lam.numerator) / lam.denominator)
sigma = (2 * sqrt(2) / 3) * (v2_mp ** mpf("1.5")) * sqrt_lam
delta = sqrt(2) / sqrt(mpf(v2_lam.numerator) / v2_lam.denominator)

M0 = mpf("27.900915")       # MeV（M28 之 ⟨φ⟩）
hbarc = mpf("197.3269804")  # MeV·fm
fm_per_invM0 = hbarc / M0
sigma_phys = sigma * M0 ** 3 * hbarc ** 2       # MeV/fm²
delta_fm = delta * fm_per_invM0
m_h_this = sqrt(2) * M0                          # 此位勢之徑向質量

rep = {
    "input": {"lambda": "2/123", "v_squared": "123/2", "mu_squared": "2"},
    "exact_identities": {
        "v2_times_lambda": str(v2_lam),
        "v_sqrt_lambda": "1（因 v²λ = 1）",
    },
    "wall_tension": {
        "formula": "σ = (2√2/3)·v³·√λ",
        "value_in_M0_cubed": nstr(sigma, 15),
        "closed_form": "41√2",
        "check_41sqrt2": nstr(41 * sqrt(2), 15),
        "value_MeV_per_fm2": nstr(sigma_phys, 10),
        "value_N_per_m": nstr(sigma_phys * mpf("1.602176634e-13") / mpf("1e-30"), 8),
    },
    "wall_thickness": {
        "formula": "δ = √2/(v√λ)",
        "value_in_inverse_M0": nstr(delta, 15),
        "value_fm": nstr(delta_fm, 10),
        "note": "v²λ = 1 ⟹ δ = √2/M₀ = 10.002 fm",
    },
    "convention_conflict": {
        "relation": "m_h² = 2λv²（V = (λ/4)(|W|²−v²)² 之徑向質量）；λ = 2/123 固定",
        "m_h_this_potential_MeV": nstr(m_h_this, 10),
        "m_h_to_v_map": {
            "√2 M₀ = 39.4579": "v = √(123/2) M₀ = √61.5 M₀（= 已註冊 ⟨W⟩）",
            "4M₀/√123 = 10.0630": "v = 2 M₀（未註冊）",
            "M₀/2 = 13.9505": f"v = (√123/4) M₀ = {nstr(sqrt(123)/4, 8)} M₀（未註冊）",
        },
        "resolution": ("以已註冊 ⟨W⟩² = 123/2 為準 ⟹ v = √61.5 M₀ ⟹ m_h = √2 M₀ = 39.4579 MeV；"
                       "M28 層 C 之 10.063 隱含 v = 2M₀、O37 之 13.9505 隱含 v = √123/4 M₀ ⟹ 兩者皆非註冊 v"),
        "sigma_sensitivity": "σ ∝ v³√λ；三組 v 給 σ = 57.983／0.9618／2.5625 M₀³（最大／最小差 60.29×）⟹ 位勢未釘則 σ 差兩個數量級",
    },
    "verdict": ("R3 phase-1 完成：在已註冊位勢（λ = 2/123、v = ⟨W⟩ = √61.5 M₀）下，"
                "σ = 41√2 M₀³（精確）、δ = √2/M₀ = 10.002 fm；並裁定 M28／O37 兩個 m_h 對應未註冊 v。"),
}

with open(os.path.join(OUT, "07_wall_tension.json"), "w", encoding="utf-8") as f:
    json.dump(rep, f, ensure_ascii=False, indent=2)

print("=== M35 scripts/07 — R3 phase-1：域壁張力 σ（零參數解析） ===")
print(f"輸入：λ = 2/123、⟨W⟩² = 123/2（μ² = 2）")
print(f"恆等：v²λ = {v2_lam} ⟹ v√λ = 1")
print(f"σ = (2√2/3)·v³√λ = {nstr(sigma, 15)} M₀³ = 41√2（核 {nstr(41*sqrt(2),15)}）")
print(f"  = {nstr(sigma_phys, 8)} MeV/fm² = {nstr(sigma_phys*mpf('1.602176634e-13')/mpf('1e-30'), 6)} N/m")
print(f"δ = √2/(v√λ) = {nstr(delta, 10)} M₀⁻¹ = {nstr(delta_fm, 8)} fm")
print(f"⚠ 此位勢 m_h = √2 M₀ = {nstr(m_h_this, 8)} MeV")
print(f"  與 M28 層C 10.0629631（舊層 C，已作廢）／O37 13.9504575（舊層 C，已作廢）皆不同 ⟹ 位勢歸一化衝突")
print(f"  裁定：{rep['convention_conflict']['resolution']}")
print(f"  敏感度：{rep['convention_conflict']['sigma_sensitivity']}")
print(f"data -> {os.path.join(OUT,'07_wall_tension.json')}")
