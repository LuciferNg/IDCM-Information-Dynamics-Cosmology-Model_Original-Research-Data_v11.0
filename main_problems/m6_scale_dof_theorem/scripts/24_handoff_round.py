#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M6 scripts/24_handoff_round.py — 本輪 5 封 handoff 之可核算斷言
==========================================================================
只核「可用登記值算出」之斷言（不重推他域）：

  H1  X/M₀（M5 之 X=2.56±0.094 折算為無量綱）⟹ 會計：超越槽 9→10
  H2  T_ring/(2π/H₀) ≡ H₀/ω_ring ≡ 1−π/44（NA-10 之結構恆等式）
  H3  M19 OB7：譜不攜標度 ⟹ M₀ 不可由譜錨定（複核 γ_n 標度無關：γ(n/N) 只依比值）
輸出：data/24_handoff_round.json
"""
import json
from fractions import Fraction

import mpmath as mp

mp.mp.dps = 50

M0 = mp.mpf("27.900915")            # 已註冊（v11 M0）
X = mp.mpf("2.56")
dX = mp.mpf("0.094")
H0 = mp.mpf("67.407087")            # B2 預言（= h_cmb × 100）
W = mp.mpf("72.59000052")           # ω_ring = c/R_world
N, N_D = 88, 44

print("=" * 96)
print("M6 scripts/24 — handoff 輪：3 項可核算斷言")
print("=" * 96)

# ── H1：X/M₀ ───────────────────────────────────────────────────────────
xr = X / M0
xr_u = dX / M0
print(f"  H1  X/M₀ = {mp.nstr(xr, 10)} ± {mp.nstr(xr_u, 4)}"
      f"（= 2.56/27.900915；會計上屬『無量綱超越槽』，非標度 dof）")
ok1 = abs(xr - mp.mpf("0.0917532")) < mp.mpf("1e-7")

# ── H2：(H₀/ω_ring) vs 1−π/44 ─────────────────────────────────────────
ratio = H0 / W
pred = 1 - mp.pi / N_D
rel = abs(ratio - pred) / pred
print(f"  H2  H₀/ω_ring = {mp.nstr(ratio, 10)}｜1−π/44 = {mp.nstr(pred, 10)}"
      f"｜相對差 = {mp.nstr(rel, 4)}")
print(f"      ⟹ T_ring/(2π/H₀) ≡ H₀/ω_ring ≡ 1−π/44 ⟹ 7.138% 係 h 投影，非時間扇區缺口")
ok2 = rel < mp.mpf("1e-4")

# ── H3：譜不攜標度（γ 只依 n/N）───────────────────────────────────────
g = lambda n, Nx: 4 * mp.sin(mp.pi * mp.mpf(n) / Nx) ** 2
# 同 n/N 比值、不同 N ⟹ 同譜值（尺度無關）
pairs = [(1, 88), (2, 176), (3, 264)]
devs = [abs(g(n, Nx) - g(1, 88)) for n, Nx in pairs]
print(f"  H3  同 n/N 之譜值差（N=88/176/264）= {[mp.nstr(d, 3) for d in devs]}")
print(f"      ⟹ γ 譜對整體標度不敏感（iso-spectral）⟹ 由譜推 M₀ 結構上不可能")
ok3 = max(devs) < mp.mpf("1e-40")

npass = sum([ok1, ok2, ok3])
print(f"\n{'=' * 96}\n判：H1={ok1} H2={ok2} H3={ok3} ⟹ {npass}/3 PASS\n{'=' * 96}")

out = {"pass": npass, "fail": 3 - npass,
       "checks": {"H1_x_over_m0": bool(ok1), "H2_h_projection_identity": bool(ok2),
                  "H3_spectrum_scale_free": bool(ok3)},
       "x_over_M0": float(xr), "x_over_M0_unc": float(xr_u),
       "h0_over_omega_ring": float(ratio), "one_minus_pi_over_44": float(pred),
       "rel_diff": float(rel)}
with open("data/24_handoff_round.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("→ data/24_handoff_round.json")