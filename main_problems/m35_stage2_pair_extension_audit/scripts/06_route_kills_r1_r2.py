#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M35 scripts/06 — 進攻路線首輪判死：R1（繞數標籤）／R2（90|88 扇區角色）
產物: data/06_route_kills_r1_r2.json

R1 判準：繞數 w 之可用值集若 (a) 由晶格 Nyquist 限 ⟹ |w| ≤ 43（87 值，6.44 bit = 自由整數，dof）
        若 (b) 由能量 ∝ w² 限 ⟹ 只有 |w| ≤ 1「自然」（3 值，1.585 bit < 2.32）⟹ 不足。
        兩者皆唔會自然落在 5 值（log₂5 = 2.321928）—— 除非外加後驗截斷。
R2 判準：90／88 兩扇區之歸一化差 = 2/90 = 2.22%；若此差 < y_f 超界所需倍數 ⟹ 扇區角色無法修復線性 Yukawa。
"""
import json
import os
from mpmath import mp, mpf, log, nstr, sqrt

mp.dps = 40
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
os.makedirs(OUT, exist_ok=True)

# ---------- R1：繞數容量 ----------
M_sites = 88
# 格點可表示性：每 bond 相位差 |2πw/88| < π（Nyquist）⟹ |w| < 44 ⟹ |w| ≤ 43
w_max_nyquist = 43
n_vals_nyquist = 2 * w_max_nyquist + 1
bits_nyquist = log(n_vals_nyquist) / log(2)
# 能量 ∝ w² ⟹ E(2)/E(1) = 4；無結構性截斷
E_ratio_2_over_1 = 4
bits_energy_natural = log(3) / log(2)      # |w| ≤ 1
bits_target = log(5) / log(2)              # M34 地板
r1 = {
    "w_max_by_nyquist": w_max_nyquist,
    "n_values_nyquist": n_vals_nyquist,
    "bits_nyquist": nstr(bits_nyquist, 8),
    "energy_ratio_w2_w1": E_ratio_2_over_1,
    "bits_if_only_w_le_1": nstr(bits_energy_natural, 8),
    "bits_target_log2_5": nstr(bits_target, 8),
    "verdict": ("兩難：Nyquist 容許 87 值（6.44 bit，即自由整數 ⟹ 需後驗選擇 = dof）；"
                "能量自然只得 3 值（1.59 bit < 2.32）。冇任何結構理由把 w 截在 |w|=2（5 值）。"
                "⟹ R1 死於「容量未固定」而非容量不足。"),
}

# ---------- R2：扇區角色 ----------
Sigma_gamma_integer = mpf(90)
Sigma_gamma_half = mpf(88)
sector_shift = (Sigma_gamma_integer - Sigma_gamma_half) / Sigma_gamma_integer
y = {"u": mpf("0.07742"), "d": mpf("0.16738"), "s": mpf("3.3476"),
     "c": mpf("45.518"), "b": mpf("149.82"), "t": mpf("5842.1"),
     "e": mpf("0.01832"), "mu": mpf("3.7869"), "tau": mpf("63.685")}
y_over = {k: v for k, v in y.items() if v > 1}
# 若以半整數扇區歸一化（Σγ=88），最樂觀之縮放 = 88/90
shift_factor = Sigma_gamma_half / Sigma_gamma_integer
y_shifted = {k: v * shift_factor for k, v in y.items()}
still_over = {k: v for k, v in y_shifted.items() if v > 1}
# 要使 y_t ≤ 1 所需之標度倍數
needed_scale = y["t"]
r2 = {
    "sector_sum_gamma": {"integer": str(Sigma_gamma_integer), "half": str(Sigma_gamma_half)},
    "sector_shift_frac": nstr(sector_shift, 8),
    "y_f": {k: nstr(v, 8) for k, v in y.items()},
    "n_over_1": len(y_over),
    "shift_factor_88_over_90": nstr(shift_factor, 10),
    "y_t_after_shift": nstr(y_shifted["t"], 10),
    "n_still_over_1_after_shift": len(still_over),
    "scale_needed_for_y_t_le_1": nstr(needed_scale, 8),
    "verdict": (f"扇區歸一化只差 2.22%（90→88）；y_t = {nstr(y['t'], 8)} 需 ×{nstr(needed_scale, 8)} 才降 ≤1 ⟹ "
                "扇區角色在量級上完全無效：B2 之「90|88 角色」唔可以修復線性 Yukawa；"
                "同時意味着扇區角色不可由質量譜判別（效應 ≤2.22%，遠低於 5.5 個數量級）"),
}

rep = {"R1_winding_capacity": r1, "R2_sector_role": r2,
       "conclusion": "兩條首選路線首輪即判死；下一條上線 = R3（T3 域壁 σ，需 M22 8.11% 管線接口）"}

with open(os.path.join(OUT, "06_route_kills_r1_r2.json"), "w", encoding="utf-8") as f:
    json.dump(rep, f, ensure_ascii=False, indent=2)

print("=== M35 scripts/06 — 進攻路線首輪判死（R1／R2） ===")
print("\n[R1] 繞數容量")
print(f"  Nyquist 上限：|w| ≤ {w_max_nyquist} ⟹ {n_vals_nyquist} 值 ⟹ log₂ = {nstr(bits_nyquist,6)} bit（自由整數）")
print(f"  能量 ∝ w²：E(2)/E(1) = {E_ratio_2_over_1}；自然只得 |w|≤1 ⟹ 3 值 ⟹ {nstr(bits_energy_natural,6)} bit")
print(f"  需求 log₂5 = {nstr(bits_target,6)} bit ⟹ 冇結構理由截在 5 值")
print(f"  判：{r1['verdict']}")
print("\n[R2] 90|88 扇區角色")
print(f"  Σγ：整數 {Sigma_gamma_integer} / 半整數 {Sigma_gamma_half} ⟹ 差 {nstr(sector_shift*100,6)}%")
print(f"  y_f：{r2['y_f']}")
print(f"  超出 1 者 = {len(y_over)}/9；以 88/90 縮放後仍 {len(still_over)}/9（y_t → {r2['y_t_after_shift']}）")
print(f"  要使 y_t ≤ 1 需 ×{r2['scale_needed_for_y_t_le_1']}")
print(f"  判：{r2['verdict']}")
print(f"\ndata -> {os.path.join(OUT,'06_route_kills_r1_r2.json')}")
