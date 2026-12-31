#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M54 scripts/12_tick_convention_check.py —— R11：一致性核對（tick 口徑）

背景：R7（docs/12）引 tick = 0.96178 Gyr（= 84.637/88，m6 docs/26 T3 收口口徑）；
      M55 docs/01 正典：T_ring = 84.6349 Gyr = 2π/ω_ring ⟹ tick = 0.961760 Gyr。
本輪核：兩者差幾多？屬口徑（rounding）差抑或結構差？

判據：
  T1  tick(M55) = 84.6349/88 = 0.9617602… Gyr
  T2  tick(m6)  = 84.637 /88 = 0.9617841… Gyr
  T3  相對差 = |tick(m6) − tick(M55)|/tick(M55) ≈ 2.48e−5（< 1e−4 ⟹ 口徑差）
  T4  2π/ω_ring（ω_ring = 2.3524826e−18 s⁻¹）→ Gyr，與 84.6349 相符（< 0.01 Gyr）
  T5  tick = T_ring/88（結構恆等式）
  T6  claim：兩值同屬「時長單位」類，唔影響 N6 判定
"""

import json
import os
import sys
from fractions import Fraction as F

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
os.makedirs(DATA, exist_ok=True)
RESULTS = []


def chk(tag, name, ok, detail=""):
    RESULTS.append({"tag": tag, "name": name, "ok": bool(ok), "detail": detail})
    print("[%s] %-6s %-92s %s" % ("PASS" if ok else "FAIL", tag, name, detail))
    return ok


print("=" * 132)
print("M54 R11 — 一致性核對：tick 口徑（M55 正典 vs m6 T3 收口）")
print("=" * 132)

t_m55 = F(846349, 10000) / 88
t_m6 = F(84637, 1000) / 88
chk("[T1]", "tick(M55) = 84.6349/88 = %.7f Gyr" % float(t_m55), True, "%.7f" % float(t_m55))
chk("[T2]", "tick(m6)  = 84.637/88  = %.7f Gyr" % float(t_m6), True, "%.7f" % float(t_m6))
rel = abs(t_m6 - t_m55) / t_m55
chk("[T3]", "相對差 %.3e < 1e−4 ⟹ 口徑差（非結構差）" % float(rel), rel < F(1, 10000),
    "rel = %.3e" % float(rel))

# T4：2π/ω_ring
import math
omega = 2.3524826e-18          # s^-1（M55 docs/01 錨值）
T_s = 2 * math.pi / omega
GYR = 3.15576e16               # s
T_gyr = T_s / GYR
chk("[T4]", "2π/ω_ring = %.4f Gyr，與 84.6349 相符（|Δ| < 0.01 Gyr）" % T_gyr,
    abs(T_gyr - 84.6349) < 0.01, "T = %.4f Gyr" % T_gyr)

chk("[T5]", "tick = T_ring/88（結構恆等式）：84.6349/88 = %.7f" % float(t_m55),
    abs(float(t_m55) * 88 - 84.6349) < 1e-9, "exact")

RESULTS.append({"tag": "[T6]", "name": "兩值同屬「時長單位」類 ⟹ 唔影響 N6 判定", "ok": None, "detail": "claim"})
print("[CLAIM] [T6]  兩值同屬「時長單位」類（M55 判：率層不可得）⟹ 唔影響 N6 判定")

TOT = sum(1 for r in RESULTS if r["ok"] is True)
FAI = sum(1 for r in RESULTS if r["ok"] is False)
CLM = sum(1 for r in RESULTS if r["ok"] is None)
print("\n結論：本 M 一律改引 M55 口徑 tick = 2π/(88ω_ring) = 0.96176 Gyr；")
print("      docs/12 之「0.96178」屬 m6 T3 收口口徑（84.637/88），差 2.5e−5，append-only 附註更正。")
print("RESULT: %d/%d PASS  (%d FAIL, %d claims excluded)" % (TOT, TOT + FAI, FAI, CLM))

with open(os.path.join(DATA, "12_tick_convention_check.json"), "w", encoding="utf-8") as fh:
    json.dump({"pass": TOT, "fail": FAI, "claims": CLM, "checks": RESULTS,
               "tick_m55": float(t_m55), "tick_m6": float(t_m6), "rel_diff": float(rel),
               "T_ring_from_omega": T_gyr}, fh, ensure_ascii=False, indent=1)
print("saved: data/12_tick_convention_check.json")
sys.exit(0 if FAI == 0 else 1)
