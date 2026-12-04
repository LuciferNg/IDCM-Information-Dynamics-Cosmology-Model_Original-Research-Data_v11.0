#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M35 scripts/20 — 壁張力正典（兩錨同時滿足者）＋ T_dom 標度更新
產物: data/20_wall_tension_canonical.json
判準：唯一同時滿足 μ² = 2 與 g₄ = 24λ 之組合
"""
import json
import os
from mpmath import mp, mpf, sqrt, nstr

mp.dps = 35
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
os.makedirs(OUT, exist_ok=True)

M0 = mpf("27.900915")
lam = mpf(2) / 123
W2 = mpf("61.5")
v = sqrt(W2) * M0

sigma = (4 * sqrt(2) / 3) * sqrt(lam) * v ** 3        # 公約 B（g₄ = 24λ）
m_h = sqrt(8 * lam * W2) * M0                          # = √8 M₀
sigma_old = 41 * sqrt(2) * M0 ** 3                     # 本 M 舊值（公約 A）
sigma_m28 = mpf("0.2404452") * M0 ** 3                 # M28 值（v=M₀ 行）

T_old_lo, T_old_hi = mpf("0.0067808"), mpf("0.012256714")   # eV（docs/13）
scale = (sigma / sigma_old) ** (mpf(1) / 4)

rep = {
    "convention": "B: V = λ(φ²−v²)²（g₄ = 24λ）；v² = ⟨W⟩² = 61.5（μ² = 2λv² = 2 ✓）",
    "m_h_MeV": nstr(m_h, 10),
    "sigma_MeV3": nstr(sigma, 10),
    "sigma_in_M0_3": nstr(sigma / M0 ** 3, 10),
    "sigma_one_third_MeV": nstr(sigma ** (mpf(1) / 3), 8),
    "ratio_to_old_A": nstr(sigma / sigma_old, 8),
    "ratio_to_M28": nstr(sigma / sigma_m28, 8),
    "T_dom_old_eV": [nstr(T_old_lo, 6), nstr(T_old_hi, 8)],
    "T_dom_scale_factor": nstr(scale, 8),
    "T_dom_new_eV": [nstr(T_old_lo * scale, 6), nstr(T_old_hi * scale, 8)],
    "verdict": ("兩錨（μ²=2、g₄=24λ）同時滿足者唯一：公約 B + v=⟨W⟩。"
                "σ = " + nstr(sigma, 6) + " MeV³ = (" + nstr(sigma ** (mpf(1) / 3), 5) + " MeV)³；"
                "m_h = " + nstr(m_h, 5) + " MeV。本 M 舊值（公約 A）低 2×；M28 值（v=M₀）低 "
                + nstr(sigma / sigma_m28, 5) + "×。T3 仍屬架構內空集（docs/13 §七），此值僅備檔。"),
}

with open(os.path.join(OUT, "20_wall_tension_canonical.json"), "w", encoding="utf-8") as f:
    json.dump(rep, f, ensure_ascii=False, indent=2)

print("=== scripts/20 — 壁張力正典（兩錨唯一）===")
print(f"m_h = {nstr(m_h,8)} MeV（= √8 M₀）")
print(f"σ = {nstr(sigma,8)} MeV³ = {nstr(sigma/M0**3,6)} M₀³ = ({nstr(sigma**(mpf(1)/3),6)} MeV)³")
print(f"σ / 本M舊值(41√2M₀³) = {nstr(sigma/sigma_old,6)}")
print(f"σ / M28值(0.2404452M₀³) = {nstr(sigma/sigma_m28,6)}")
print(f"T_dom：舊 {nstr(T_old_lo,4)}–{nstr(T_old_hi,4)} eV ⟹ 新 {nstr(T_old_lo*scale,4)}–{nstr(T_old_hi*scale,4)} eV（×{nstr(scale,5)}）")
print(f"判：{rep['verdict']}")
print(f"data -> {os.path.join(OUT,'20_wall_tension_canonical.json')}")