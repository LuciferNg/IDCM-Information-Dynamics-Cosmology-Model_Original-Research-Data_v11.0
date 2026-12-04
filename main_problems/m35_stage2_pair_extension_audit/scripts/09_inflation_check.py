#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M35 scripts/09 — 暴脹可行性核（以 IDCM 現有 W-field 位勢 λ = 2/123）
產物: data/09_inflation_check.json

判準（三閘）：
  I1 同一 W-field 能否作 inflaton？（quartic slow-roll）
  I2 若能，r 是否已被觀測排除？
  I3 若不能，暴脹是否必引新部門（新常數 / 新 Λ 型實體）？
"""
import json
import os
from mpmath import mp, mpf, sqrt, nstr

mp.dps = 40
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
os.makedirs(OUT, exist_ok=True)

lam = mpf(2) / 123
v2 = mpf("61.5")
M0 = mpf("27.900915")          # MeV
M_Pl = mpf("1.220910e22")      # MeV
v = sqrt(v2) * M0

# quartic V = (λ/4)φ⁴ 之 slow-roll（N = φ²/(8M_Pl²)）
rows = []
for N in (50, 60):
    eps = mpf(1) / N
    r = 16 * eps
    ns = 1 - 6 * eps + 2 * (mpf(3) / (2 * N))
    rows.append({"N": N, "eps": nstr(eps, 6), "r": nstr(r, 6), "n_s": nstr(ns, 6)})

# 現行觀測上界（BICEP/Keck 2021 級）：r < 0.036
r_bound = mpf("0.036")
r_pred = mpf(rows[1]["r"])
excluded_factor = r_pred / r_bound

# 小場慢滾條件：|η| = M_Pl² V''/V ~ M_Pl² λ（量級）
eta_scale = M_Pl ** 2 * lam

rep = {
    "inputs": {"lambda": "2/123", "v0_squared": "123/2", "M0_MeV": nstr(M0, 9),
               "M_Pl_MeV": nstr(M_Pl, 9), "v_MeV": nstr(v, 10)},
    "I1_quartic_slow_roll": rows,
    "I2_tensor_bound": {"r_pred_N60": nstr(r_pred, 6), "r_bound": nstr(r_bound, 4),
                        "excluded_factor": nstr(excluded_factor, 6),
                        "verdict": "🔴 r ≈ 0.267 vs 上界 0.036 ⟹ 被排除 7.4×（>5σ 級）"},
    "small_field_gate": {"M_Pl_squared_times_lambda": nstr(eta_scale, 6),
                         "verdict": "|η| ~ M_Pl²λ ≫ 1 ⟹ 任何 φ ≪ M_Pl 之小場慢滾都不可能"},
    "I3_consequence": ("W-field 自身既不能作 quartic inflaton（r 被排除），亦不能作小場慢滾（η ≫ 1）"
                       "⟹ 暴脹必須引入新部門（inflaton + 其位勢）⟹ 新常數 + 新 Λ 型真空能實體"),
    "verdict": ("IDCM 現有 W-field 位勢【不能】提供暴脹；接受暴脹 = 新增部門（違零參數）"
                "＋ 重新引入獨立真空能（與 Ω_Λ = 41/60 之結構會計重複）"),
}

with open(os.path.join(OUT, "09_inflation_check.json"), "w", encoding="utf-8") as f:
    json.dump(rep, f, ensure_ascii=False, indent=2)

print("=== M35 scripts/09 — 暴脹可行性核（W-field λ = 2/123） ===")
print(f"v = {nstr(v,8)} MeV｜M_Pl/v = {nstr(M_Pl/v,6)}")
print("[I1] quartic slow-roll（V = (λ/4)φ⁴）")
for r in rows:
    print(f"  N={r['N']}: ε={r['eps']}, r={r['r']}, n_s={r['n_s']}")
print(f"[I2] r(N=60) = {nstr(r_pred,5)} vs 上界 {nstr(r_bound,4)} ⟹ 差 {nstr(excluded_factor,4)}× ⟹ 🔴")
print(f"[I2b] 小場閘：M_Pl²λ = {nstr(eta_scale,5)} ⟹ |η|≫1 ⟹ 小場慢滾不可能")
print(f"[I3] {rep['I3_consequence']}")
print(f"判：{rep['verdict']}")
print(f"data -> {os.path.join(OUT,'09_inflation_check.json')}")
