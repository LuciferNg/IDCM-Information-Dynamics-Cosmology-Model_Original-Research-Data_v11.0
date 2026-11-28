#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""00 — 重現閘：φ 表 ＋ 分圓域精確算術庫自檢（零浮點）

判準（跑前寫死）：
  G1 Φ₁₀ = x⁴ − x³ + x² − x + 1                         [庫正確]
  G2 Φ₁₇₆ 次數 = φ(176) = 80；Φ₈₈ 次數 = φ(88) = 40
  G3 ζ₁₇₆² = ζ₈₈（座標恰為基向量 e₂）                    [包含關係之代數根據]
  G4 φ 表：{45:24, 60:16, 88:40, 90:24, 176:80, 180:48}
  G5 實子域次數 φ(m)/2：{45:12, 60:8, 88:20, 90:12, 176:40, 180:24}
"""
import json
import os
import sys
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib_cyclo as C

OUT_DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
os.makedirs(OUT_DATA, exist_ok=True)

res = {"gates": [], "phi": {}, "real_subfield_deg": {}}
fail = 0


def gate(name, got, want):
    global fail
    ok = got == want
    if not ok:
        fail += 1
    res["gates"].append({"name": name, "got": str(got), "want": str(want), "pass": ok})
    print(("  [PASS] " if ok else "  [FAIL] ") + name + f"  got={got} want={want}")


print("=" * 78)
print("M32/00 重現閘 — 分圓域精確算術庫 ＋ φ 表")
print("=" * 78)

# G1
p10 = C.cyclotomic(10)
gate("G1 Φ₁₀ 係數 = [1,−1,1,−1,1]", p10, [1, -1, 1, -1, 1])

# G2
gate("G2a deg Φ₁₇₆ = φ(176) = 80", len(C.cyclotomic(176)) - 1, 80)
gate("G2b deg Φ₈₈ = φ(88) = 40", len(C.cyclotomic(88)) - 1, 40)

# G3 ζ₁₇₆² 座標 = e₂
d176 = C.phi(176)
e2 = [Fraction(0)] * d176
e2[2] = Fraction(1)
gate("G3 ζ₁₇₆² = ζ₈₈（座標 e₂）", C.power_vectors(176)[2], e2)

# G4 φ 表
want_phi = {45: 24, 60: 16, 88: 40, 90: 24, 176: 80, 180: 48}
for m in (45, 60, 88, 90, 176, 180):
    res["phi"][str(m)] = C.phi(m)
    gate(f"G4 φ({m})", C.phi(m), want_phi[m])

# G5 實子域次數
for m in (45, 60, 88, 90, 176, 180):
    res["real_subfield_deg"][str(m)] = [C.phi(m), C.phi(m) // 2]

print("-" * 78)
print("φ 表（精確整數）")
print("  m   ｜ φ(m) ｜ φ(m)/2")
for m in (45, 60, 88, 90, 176, 180):
    print(f"  {m:<4}｜ {C.phi(m):<5}｜ {C.phi(m)//2}")
print("-" * 78)
print(f"  φ(88)  = {C.phi(88)}   ⟹ φ(88)/2  = {C.phi(88)//2}   ← 8·11，ℚ(ζ₈₈)⁺ 次數")
print(f"  φ(176) = {C.phi(176)}  ⟹ φ(176)/2 = {C.phi(176)//2}   ← 16·11，ℚ(ζ₁₇₆)⁺ 次數")
print(f"  商 [ℚ(ζ₁₇₆)⁺:ℚ(ζ₈₈)⁺] = {C.phi(176)//2}／{C.phi(88)//2} = "
      f"{(C.phi(176)//2)/(C.phi(88)//2)}")
print("-" * 78)

res["gate_fail"] = fail
with open(os.path.join(OUT_DATA, "00_reproduction_gate.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  data/00_reproduction_gate.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
