#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M35 scripts/43 — 暴脹「新部門」成本表（回應 M66 VB5 發還 2026-12-30T23:23）
產物: data/43_inflation_cost_table.json

問題：W-field（λ = 2/123）不能作 inflaton（r 0.267 vs 上界 0.036；小場 |η| ≫ 1，scripts/09）。
      若接受暴脹，最小代價 = ？
方法：以 quartic slow-roll 反解觀測（A_s、r 上界、N）所需之 λ，再逐項計成本。
      全部數值由 mpmath 算；觀測輸入 A_s = 2.1e−9、r 上界 0.036（BICEP/Keck）。
"""
import json
import os
from mpmath import mp, mpf, sqrt, log, pi

mp.dps = 40
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data")

M_PL = mpf("1.22089e22")        # MeV
V0 = mpf("218.8043762")         # MeV（√61.5 M₀）
LAM_W = mpf(2) / 123
A_S = mpf("2.1e-9")
R_BOUND = mpf("0.036")
GEV = mpf("1e-3")               # GeV → MeV? (1 GeV = 1000 MeV) 反向：MeV → GeV = ×1e−3

rows = []

# ---- quartic: V = (λ/4) φ⁴ ----
# N = φ²/(8 M_Pl²) ⟹ φ = √(8N) M_Pl ; ε = 8 M_Pl²/φ² = 1/N ; r = 16/N
# A_s = V/(24π² M_Pl⁴ ε) = (λ/4)(8N)²M_Pl⁴ /(24π² M_Pl⁴ · 1/N) = 16λN³/(96π²) = λN³/(6π²)
for N in (50, 60):
    lam_req = 6 * pi ** 2 * A_S / mpf(N) ** 3
    phi_Mpl = sqrt(8 * N)
    r_pred = mx_r = mpf(16) / N
    tun = LAM_W / lam_req
    rows.append({
        "N": N,
        "lambda_required": mp.nstr(lam_req, 10),
        "lambda_required_str": mp.nstr(lam_req, 8),
        "phi_over_M_Pl": mp.nstr(phi_Mpl, 8),
        "r_pred": mp.nstr(r_pred, 6),
        "r_over_bound": mp.nstr(r_pred / R_BOUND, 6),
        "lambda_struct_over_required": mp.nstr(tun, 8),
        "tuning_bits": mp.nstr(log(tun, 2), 8),
    })

# ---- 關鍵成本（取 N = 60）----
N = 60
lam_req = 6 * pi ** 2 * A_S / mpf(N) ** 3
tun_bits = log(LAM_W / lam_req, 2)
phi_Mpl = sqrt(8 * N)

# 真空能：ρ_inf = V(φ) = (λ/4)(8N)² M_Pl⁴
rho_inf_MeV4 = (lam_req / 4) * (8 * N) ** 2 * M_PL ** 4
rho_inf_q = rho_inf_MeV4 ** (mpf(1) / 4)          # MeV
lam_obs_q = mpf("2.3e-3") * mpf("1e-6")           # 2.3 meV → MeV
dup_ratio = rho_inf_q / lam_obs_q
dup_bits_4th = log(dup_ratio, 2)
dup_bits_density = 4 * dup_bits_4th

# 離散輸入：e-fold 窗 [50,60]
n_bits = log(mpf(11), 2)

# 裡德門（reheating）：docs/13 之 T_dom 窗
T_lo, T_hi = mpf("6.78e-9"), mpf("1.23e-8")       # MeV
reh_bits_window = log(T_hi / T_lo, 2)

table = [
    {"item": "① 新場（inflaton）", "minimal": "1 個實純量（SM 單態）", "count": 1,
     "unit": "field", "note": "與 W-field 不同部門（W-field 已判不能作 inflaton）"},
    {"item": "② 新連續常數 λ", "minimal": "V=(λ/4)φ⁴", "count": 1,
     "unit": "constant", "note": f"須 λ ≃ {mp.nstr(lam_req,6)}（N=60）；結構值 2/123 ⟹ 調諧 {mp.nstr(tun_bits,6)} bits"},
    {"item": "③ 場行程", "minimal": f"φ = {mp.nstr(phi_Mpl,5)} M_Pl（N=60）", "count": 1,
     "unit": "trans-Planckian", "note": "超普朗克行程 ⟹ 有效場論失效，須 UV 完備"},
    {"item": "④ 初始條件 N", "minimal": "N ∈ [50,60] ⟹ 邊界輸入", "count": 1,
     "unit": "boundary datum", "note": f"窗內 log₂11 = {mp.nstr(n_bits,6)} bits（與「味＝邊界條件」同類）"},
    {"item": "⑤ 裡德門（reheating）", "minimal": "需 portal 耦合 ＋ T_reh", "count": 1,
     "unit": "constant", "note": f"v11 corpus 無暴脹／裡德門記錄（scripts/08 查）；T_dom 窗 {mp.nstr(T_lo,3)}–{mp.nstr(T_hi,3)} MeV ⟹ log₂ 窗寬 {mp.nstr(reh_bits_window,5)} bits"},
    {"item": "⑥ 真空能實體（與 Ω_Λ=41/60 重複）", "minimal": "第二個 Λ 型實體", "count": 1,
     "unit": "entity", "note": f"ρ_inf^(1/4) = {mp.nstr(rho_inf_q,5)} MeV ∈ {mp.nstr(dup_ratio,5)} × Λ_obs^(1/4) ⟹ 4 次根 {mp.nstr(dup_bits_4th,6)} bits、能量密度 {mp.nstr(dup_bits_density,6)} bits 之微調（graceful exit）"},
]

totals = {
    "new_fields": 1,
    "new_continuous_constants": 2,          # λ + portal
    "new_entities": 1,                      # 第二個真空能實體
    "new_boundary_datums": 1,               # N
    "tuning_bits_lambda": mp.nstr(tun_bits, 8),
    "tuning_bits_vacuum_4th_root": mp.nstr(dup_bits_4th, 8),
    "tuning_bits_vacuum_density": mp.nstr(dup_bits_density, 8),
    "discrete_bits_window": mp.nstr(n_bits, 8),
}

verdict = ("成本可量化，非『不可量化』：最小實現＝1 新純量場 ＋ 2 新連續常數（λ、portal）＋ 1 新真空能實體 ＋ 1 邊界輸入（N）；"
           f"其中 λ 須調諧 {mp.nstr(tun_bits,5)} bits（λ=2/123 → {mp.nstr(lam_req,5)}），"
           f"真空能與 Ω_Λ=41/60 重複且須微調 {mp.nstr(dup_bits_density,5)} bits（密度）／{mp.nstr(dup_bits_4th,5)} bits（4 次根），"
           "場行程 21.9 M_Pl 超普朗克。⟹ 違零參數（3 新常數中 2 個為連續），且重複唯一真空能實體 ⟹ 判【不可在 IDCM 內關閉】。")

rep = {
    "question": "M66 VB5：暴脹新部門成本表（vs Ω_Λ=41/60 重複）",
    "inputs": {"A_s": "2.1e-9", "r_bound": "0.036", "lambda_W": "2/123",
               "v_MeV": "218.8043762", "M_Pl_MeV": "1.22089e22"},
    "quartic_rows": rows,
    "cost_table": table,
    "totals": totals,
    "verdict": verdict,
}
with open(os.path.join(OUT, "43_inflation_cost_table.json"), "w", encoding="utf-8") as f:
    json.dump(rep, f, ensure_ascii=False, indent=2)

print("=== scripts/43 — 暴脹新部門成本表（M66 VB5 發還） ===")
for r in rows:
    print(f"[N={r['N']}] λ_req = {r['lambda_required_str']}｜φ = {r['phi_over_M_Pl']} M_Pl｜"
          f"r = {r['r_pred']}（{r['r_over_bound']}× 上界）｜調諧 {r['tuning_bits']} bits")
print(f"真空能：ρ_inf^(1/4) = {mp.nstr(rho_inf_q,5)} MeV｜= {mp.nstr(dup_ratio,5)} × Λ_obs^(1/4)⟹ {mp.nstr(dup_bits_4th,6)} / {mp.nstr(dup_bits_density,6)} bits")
print(f"N 窗 [50,60]：{mp.nstr(n_bits,6)} bits｜T_dom 窗：{mp.nstr(reh_bits_window,5)} bits")
print("成本總計：1 場 ＋ 2 連續常數 ＋ 1 真空能實體 ＋ 1 邊界輸入")
print("判：" + verdict)
print(f"data -> {os.path.join(OUT,'43_inflation_cost_table.json')}")
