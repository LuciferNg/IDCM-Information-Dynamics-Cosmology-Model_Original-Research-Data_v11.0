#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M35 scripts/08 — R3 phase-2a：域壁網絡之宇宙學標度（標準 scaling 估計，非 M22 管線）
產物: data/08_wall_scaling.json

輸入：σ = 41√2 M₀³ = 1.2596e6 MeV³（scripts/07 精確值）
公式（標準，radiative era）：
    ρ_wall ≈ σ / t ，  t ≈ 0.66 M_Pl / (√g_* T²)   （自然單位）
    ρ_rad  = (π²/30) g_* T⁴
    壁—輻射相等 ⟹ T_dom ≈ √( σ √g_* / (0.66 M_Pl) )
⚠ 本節只作【標度】；不作 CMB 份額預言（份額需 M17/M22 管線 + 域體積分數）。
"""
import json
import os
from mpmath import mp, mpf, sqrt, nstr

mp.dps = 40
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
os.makedirs(OUT, exist_ok=True)

M0 = mpf("27.900915")                       # MeV
sigma_M03 = 41 * sqrt(2)                    # 精確（scripts/07）
sigma_MeV3 = sigma_M03 * M0 ** 3            # MeV³
M_Pl = mpf("1.220910e22")                   # MeV（非約化 Planck 質量）

def T_dom(g_star):
    # 由 ρ_wall = ρ_rad：σ √g_* T²/(0.66 M_Pl) = (π²/30) g_* T⁴
    # ⟹ T² = σ √g_* · 30 /(0.66 M_Pl π² g_*) = σ·30 /(0.66 M_Pl π² √g_*)
    return sqrt(sigma_MeV3 * 30 / (mpf("0.66") * M_Pl * mp.pi ** 2 * sqrt(g_star)))

rows = []
for g in [mpf(10), mpf(30), mpf(100), mpf("106.75")]:
    T = T_dom(g)
    rows.append({"g_star": nstr(g, 6), "T_dom_MeV": nstr(T, 8),
                 "T_dom_eV": nstr(T * mpf("1e6"), 8)})

# 對照：σ/(1 MeV)³ 之倍數
ratio_to_MeV3 = sigma_MeV3
rep = {
    "inputs": {"sigma_M0_cubed": nstr(sigma_M03, 12), "sigma_MeV3": nstr(sigma_MeV3, 10),
               "M0_MeV": nstr(M0, 9), "M_Pl_MeV": nstr(M_Pl, 9)},
    "scaling_rows": rows,
    "interpretation": (
        "σ = 1.2596e6 MeV³ = (108.0 MeV)³。以標準 scaling（ρ_wall ≈ σ/t）計，"
        "壁—輻射相等溫度 T_dom ≈ 1e−8 MeV 量級（≈0.01 eV，g_* 依賴）。"
        "⟹ 若 SSB 後壁網絡存活，其主導時刻在極晚（物質時代），BBN 不受威脅；"
        "但晚期網絡會構成額外能量成分——此即 M17 ℓ≈44 帶所要檢之對象。"
    ),
    "crucial_caveat": (
        "★ 上述【存活與否】完全取決於一項未註冊假設：A₅ SSB 相對暴脹之先後。"
        "若 SSB 在暴脹前 ⟹ 壁被稀釋（無訊號，T3 通道自動空）；若在暴脹後 ⟹ 網絡存活（可測）。"
        "IDCM 現行記錄【未登錄此假設】⟹ 用 T3 通道作預言，必然多一個 dof。"
    ),
    "verdict": ("R3 phase-2a：σ 精確、晚期標度已算；但 T3 之可測性取決於 SSB／暴脹次序（未註冊）"
                "⟹ 在補登此假設之前，T3 不可作零參數預言；只能作【條件性命題】。"),
}

with open(os.path.join(OUT, "08_wall_scaling.json"), "w", encoding="utf-8") as f:
    json.dump(rep, f, ensure_ascii=False, indent=2)

print("=== M35 scripts/08 — R3 phase-2a：域壁網絡標度 ===")
print(f"σ = {nstr(sigma_M03,10)} M₀³ = {nstr(sigma_MeV3,8)} MeV³ = ({nstr(sigma_MeV3**(mpf(1)/3),6)} MeV)³")
for r in rows:
    print(f"  g_*={r['g_star']:>7s} ⟹ T_dom = {r['T_dom_MeV']:>12s} MeV = {r['T_dom_eV']:>10s} eV")
print(f"\n判：{rep['verdict']}")
print(f"★ {rep['crucial_caveat']}")
print(f"data -> {os.path.join(OUT,'08_wall_scaling.json')}")
