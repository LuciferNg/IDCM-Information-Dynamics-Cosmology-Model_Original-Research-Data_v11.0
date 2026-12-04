#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M35 scripts/18 — M28 裁定之重算（壁張力正典）
產物: data/18_wall_tension_recompute.json

M28 裁定（docs/07、docs/11）：
  (i)  前因子：V = λφ⁴ 型 ⟹ 4√2/3；2√2/3 只配 V = (λ/4)φ⁴（差 2×）
  (ii) v ↔ m_h：v = m_h·√123/4 ⟹ v = √61.5 M₀ 配 m_h = √8 M₀（非 √2 M₀）
  正典（λ_C = 2/123、⟨φ⟩ = M₀）：σ = 8M₀³/(3√123)
  層 C 唯一自洽：m_h = 4M₀/√123；層 A ⟨W⟩²=32/λ=1/32、層 B ⟨W⟩²=512/λ=1/512 皆雙違註冊 ⟹ 排除
"""
import json
import os
from mpmath import mp, mpf, sqrt, nstr

mp.dps = 35
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
os.makedirs(OUT, exist_ok=True)

M0 = mpf("27.900915")
W2 = mpf("61.5")                 # ⟨W⟩² 已註冊 = 123/2
lam = mpf(2) / 123               # λ_C
v = sqrt(W2) * M0                # = √61.5 M₀

m_h = 4 * M0 / sqrt(123)
# ⚠ 上一版此處寫 assert v == m_h·√123/4，係把公約 B 之 v↔m_h 關係誤用於 v=⟨W⟩；
# 正確：公約 B 下 v = m_h·√123/4 只在 v = M₀ 時成立。本腳本保留為【真值表先驅】，
# 最終正典見 scripts/19（兩公約×三 v）與 scripts/20（兩錨唯一解）。

sigma = 8 * M0 ** 3 / (3 * sqrt(123))
sigma_alt = mpf("0.2404452") * M0 ** 3

old = 41 * sqrt(2) * M0 ** 3     # 本 M 舊值（docs/12/13）

sigma_A = mpf("19289.54")        # M28 層 A 對照

rep = {
    "inputs": {"M0_MeV": nstr(M0, 10), "W_sq": nstr(W2, 6), "lambda": "2/123",
               "v_MeV": nstr(v, 10), "m_h_MeV": nstr(m_h, 10)},
    "sigma_canonical_MeV3": nstr(sigma, 10),
    "sigma_canonical_in_M0_3": nstr(sigma / M0 ** 3, 10),
    "sigma_one_third_MeV": nstr(sigma ** (mpf(1) / 3), 8),
    "sigma_old_MeV3": nstr(old, 10),
    "ratio_old_over_new": nstr(old / sigma, 8),
    "sigma_A_MeV3": nstr(sigma_A, 8),
    "sigma_A_over_canonical": nstr(sigma_A / sigma, 8),
    "cross_check_0.2404452_coef": nstr(sigma_alt / M0 ** 3, 10),
    "T_dom_scaling_note": ("T_dom ∝ (σ/t)^{1/4} ⟹ 舊值高估 " + nstr(old / sigma, 6) +
                          "× ⟹ T_dom 應下修 " + nstr((old / sigma) ** (mpf(1) / 4), 6) + "×"),
    "verdict": ("【SUPERSEDED — 見 scripts/19–20】本腳本重現 M28 之三個數（σ=8M₀³/(3√123)=5222.4166 MeV³、"
                "σ^{1/3}=17.3496 MeV、層A比 3.6936），但其前提 v = M₀ 與 M28 自報 ⟨W⟩²=61.5 互斥"
                "（σ ∝ v³，漏乘 482.295）。scripts/19 真值表 + scripts/20 兩錨唯一解已改判："
                "正典 = 公約 B + v²=61.5 ⟹ σ = 115.966 M₀³ = 2,518,744.9 MeV³ = (136.059 MeV)³、"
                "m_h = √8 M₀ = 78.915705 MeV。本 M 舊值 41√2 M₀³ 亦錯（公約 A，μ²=1≠2，低 2×）。"),
}

with open(os.path.join(OUT, "18_wall_tension_recompute.json"), "w", encoding="utf-8") as f:
    json.dump(rep, f, ensure_ascii=False, indent=2)

print("=== scripts/18 — M28 裁定重算 ===")
print(f"M₀={nstr(M0,8)} MeV｜⟨W⟩²={nstr(W2,4)}｜λ=2/123")
print(f"v = √61.5·M₀ = {nstr(v,8)} MeV；m_h = 4M₀/√123 = {nstr(m_h,8)} MeV")
print(f"σ（正典）= 8M₀³/(3√123) = {nstr(sigma,8)} MeV³ = {nstr(sigma/M0**3,6)} M₀³")
print(f"σ^(1/3) = {nstr(sigma**(mpf(1)/3),6)} MeV")
print(f"σ（本 M 舊值 41√2M₀³）= {nstr(old,8)} MeV³")
print(f"舊/新 = {nstr(old/sigma,6)}")
print(f"層 A σ_A = {nstr(sigma_A,4)} MeV³ ⟹ σ_A/σ = {nstr(sigma_A/sigma,6)}")
print(f"{rep['T_dom_scaling_note']}")
print(f"判：{rep['verdict']}")
print(f"data -> {os.path.join(OUT,'18_wall_tension_recompute.json')}")