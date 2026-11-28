#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""02 — 結構證：γ₁ 之次數（單元素生成全 span）＋ ζ₁₇₆² = ζ₈₈ 身份，零浮點

判準（跑前寫死）：
  G1 deg γ₁(m=88, 存在於 ℚ(ζ₈₈)) = 20          [span = 20 由單元素達成 ⟹ 結構必然]
  G2 minpoly(ζ₁₇₆²) = Φ₈₈（係數逐一相等）        [ℚ(ζ₁₇₆²) = ℚ(ζ₈₈)，次數 40]
  G3 分形身份 γ_n(88) = γ_{2n}(176)（n=1..43，逐座標精確相等）
  G4 六鏈 deg γ₁ 全表（記錄；檢定「γ₁ 生成」
"""
import json
import os
import sys
from fractions import Fraction

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib_cyclo as C

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DATA = os.path.join(HERE, "data")

print("=" * 78)
print("M32/02 — 結構證：deg γ₁、ζ₁₇₆² = ζ₈₈、γ_n(88) = γ_{2n}(176)")
print("=" * 78)

res = {"gates": [], "deg_gamma1": {}}
fail = 0


def gate(name, cond, detail=""):
    global fail
    if not cond:
        fail += 1
    res["gates"].append({"name": name, "pass": bool(cond), "detail": detail})
    print(("  [PASS] " if cond else "  [FAIL] ") + name + (f"  {detail}" if detail else ""))


# G1：γ₁(m=88)，在 ℚ(ζ₈₈) 內求最小多項式
vecs88 = C.power_vectors(88)
g1_88 = C.gamma_vec(88, 1, vecs88)
coeffs, deg = C.minpoly_coeffs(88, g1_88)
res["minpoly_gamma1_m88"] = {"deg": deg, "coeffs_low_to_high": [str(x) for x in coeffs]}
gate("G1 deg γ₁(m=88) = 20", deg == 20, f"got={deg}")
print("       γ₁ = 2 − 2cos(2π/88) ∈ ℚ(ζ₈₈)⁺；minpoly 次數 20 ⟹ γ₁ 單獨已張滿 ℚ(ζ₈₈)⁺（20 維）")

# G2：minpoly(ζ₁₇₆²) 是否 Φ₈₈
vecs176 = C.power_vectors(176)
z2 = vecs176[2]                                    # ζ₁₇₆² = ζ₈₈
coef_z2, deg_z2 = C.minpoly_coeffs(176, z2)
phi88 = C.cyclotomic(88)
same = ([Fraction(x) for x in phi88] == [Fraction(x) for x in coef_z2])
res["minpoly_zeta176_sq"] = {"deg": deg_z2, "equals_Phi88": same}
gate("G2 minpoly(ζ₁₇₆²) = Φ₈₈（deg 40）", deg_z2 == 40 and same,
     f"deg={deg_z2}, 同係數={same}")
print("       ⟹ ζ₁₇₆² 之極小多項式即 Φ₈₈ ⟹ ℚ(ζ₁₇₆²) = ℚ(ζ₈₈)，[ℚ(ζ₁₇₆):ℚ(ζ₈₈)] = 2")

# G3：分形身份 γ_n(88) = γ_{2n}(176)（同一 ℚ(ζ₁₇₆) 座標系下逐位相等）
bad = []
for n in range(1, 44):
    left = [Fraction(0)] * C.phi(176)
    left[0] = Fraction(2)
    for k in (2 * n, (-2 * n) % 176):
        w = vecs176[k]
        for i in range(C.phi(176)):
            left[i] -= w[i]
    right = C.gamma_vec(176, 2 * n, vecs176)
    if left != right:
        bad.append(n)
res["fractal_identity_bad_n"] = bad
gate("G3 γ_n(88) = γ_{2n}(176)，n = 1..43 逐座標", not bad, f"違例 {len(bad)}")
print("       ⟹ 「88 鏈 γ 落於 ℚ(ζ₁₇₆)」係真命題（包含），但 span 仍只 20 維")

# G4：六鏈 deg γ₁
print("-" * 78)
print("  六鏈 deg γ₁（minpoly 次數）")
for m in (45, 60, 88, 90, 176, 180):
    v = C.gamma_vec(m, 1, C.power_vectors(m))
    cf, dg = C.minpoly_coeffs(m, v)
    res["deg_gamma1"][str(m)] = dg
    print(f"    m = {m:<4} deg γ₁ = {dg:<3} ｜ φ(m)/2 = {C.phi(m)//2:<3} "
          f"{'（= 上界 ⟹ γ₁ 生成全 span）' if dg == C.phi(m)//2 else ''}")
print("-" * 78)

res["gate_fail"] = fail
with open(os.path.join(OUT_DATA, "02_structural_identity.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  data/02_structural_identity.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
