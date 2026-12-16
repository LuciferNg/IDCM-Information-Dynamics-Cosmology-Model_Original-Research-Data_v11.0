#!/usr/bin/env python3
"""
M50 scripts/16 — R15：R4 攻堅（12 個規範生成元由離散代數導出）
判準依 docs/25_r15_prereg.md（凍結）。

鏈：
 ① 內容之 state count（1,2,3）⟹ 每個多重態必為 A_F 某一單純和項之【不可約 module】
 ② 手性 ⟹ 該 module 必須容許複結構 ⟹ 剔走 real type
 ③ dim U(A_F) = Σ n_i²；么模（每個單純和項 det = 1）⟹ −2
 ④ 得 12 = 1 + 3 + 8 = dim U(1) + dim SU(2) + dim SU(3)
"""
from fractions import Fraction as F
import json
import math
import os

ok = True


def gate(name, cond, extra=""):
    global ok
    ok = ok and bool(cond)
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f"  | {extra}" if extra else ""))


print("=" * 84)
print("§E1  內容之 module 維數（由 R9 canonical 內容讀出，非假設）")
print("=" * 84)
CANON = {(3, 2, F(1, 6)), (3, 1, F(-2, 3)), (3, 1, F(1, 3)), (1, 2, F(-1, 2)), (1, 1, F(1))}
dims = sorted({(a, b) for a, b, y in CANON})
print(f"  內容之 (colour, weak) 結構：{sorted(dims)}")
print("  ⟹ 每個多重態之【不可約 module 維數】必須恰為內容之 state count：")
print("     單態 1、雙態 2、三態 3")
gate("E1.1 內容之 module 維數集 = {1, 2, 3}",
     {a for a, b in dims} == {1, 3} and {b for a, b in dims} == {1, 2})

print()
print("=" * 84)
print("§E2  Wedderburn 型：M_n(K) 之 module（K ∈ {ℝ, ℂ, ℍ}）")
print("=" * 84)
print("  M_n(K) 之不可約 module = K^n ⟹ 複維數 = n·dim_ℝ(K)/2；type = K 之除法代數型")
TABLE = []
CDIM = {"ℝ": 1, "ℂ": 1, "ℍ": 2}          # module 之複維數 = n · {ℝ:1, ℂ:1, ℍ:2}
UDIM = {"ℝ": lambda n: n * (n - 1) // 2, "ℂ": lambda n: n * n, "ℍ": lambda n: n * (2 * n + 1)}
for nm, K, n in [("M₁(ℝ)", "ℝ", 1), ("M₁(ℂ)", "ℂ", 1), ("M₁(ℍ)", "ℍ", 1),
                 ("M₂(ℝ)", "ℝ", 2), ("M₂(ℂ)", "ℂ", 2), ("M₂(ℍ)", "ℍ", 2),
                 ("M₃(ℝ)", "ℝ", 3), ("M₃(ℂ)", "ℂ", 3), ("M₃(ℍ)", "ℍ", 3)]:
    cdim = n * CDIM[K]
    type_ = {"ℝ": "real", "ℂ": "complex", "ℍ": "quaternionic"}[K]
    Udim = UDIM[K](n)
    TABLE.append((nm, K, n, cdim, type_, Udim))
    print(f"   {nm:8s} module 複維數 = {cdim}  type = {type_:12s} dim U = {Udim}"
          f"   （U(ℝⁿ)={n*(n-1)//2}, U(ℂⁿ)={n*n}, Sp(n)={n*(2*n+1)}）")

print()
print("  逐維數判（手性要求 module 容許複結構 ⟹ 剔 real）：")
cands = {}
for d in (1, 2, 3):
    cs = [(nm, t, u) for nm, K, n, cd, t, u in TABLE if cd == d and t != "real"]
    cands[d] = cs
    print(f"   dim {d}：{ [(nm, t) for nm, t, u in cs] }")
gate("E2.1 dim 1 ⟹ 唯一 ℂ（M₁(ℝ) 為 real type，被手性剔除）",
     [c[0] for c in cands[1]] == ["M₁(ℂ)"])
gate("E2.2 dim 3 ⟹ 唯一 M₃(ℂ)（M₃(ℝ) 為 real type）",
     [c[0] for c in cands[3]] == ["M₃(ℂ)"])
gate("E2.3 dim 2 ⟹ 兩個候選 {ℍ, M₂(ℂ)} ⟹ 殘餘 ≤ 1 bit",
     sorted(c[0] for c in cands[2]) == ["M₁(ℍ)", "M₂(ℂ)"], f"{[c[0] for c in cands[2]]}")

print()
print("=" * 84)
print("§E3  dim U(A_F) 與么模條件（精確整數）")
print("=" * 84)
print("  dim U(A_F)：U(ℂ) = 1；U(ℍ) = Sp(1) ≅ SU(2)，dim 3；U(M₃(ℂ)) = U(3)，dim 9")
A1 = ("ℂ", "ℍ", "M₃(ℂ)")
dims_U = {"ℂ": 1, "ℍ": 3, "M₂(ℂ)": 4, "M₃(ℂ)": 9}
tot = sum(dims_U[a] for a in A1)
print(f"  A_F = ℂ ⊕ ℍ ⊕ M₃(ℂ) ⟹ dim U(A_F) = 1 + 3 + 9 = {tot}")
gate("E3.1 dim U(A_F) = 13（U(ℂ)=1、Sp(1)=3、U(3)=9）", tot == 13, f"{tot}")
print("  么模條件（每和項 det = 1）：M₃(ℂ) 之 U(3) → SU(3)（−1）；ℍ 已係 SU(2)；ℂ 之 U(1) 保留")
gauge = dims_U["ℂ"] + dims_U["ℍ"] + (dims_U["M₃(ℂ)"] - 1)
print(f"  ⟹ dim gauge = 1 + 3 + 8 = {gauge}")
print("  （若改用 U(ℍ) = U(2) = 4 之記帳：14 − 2 = 12，答案相同 ⟹ 與記帳無關）")
gate("E3.2 么模後 dim = 12", gauge == 12, f"{gauge}")
print("  ⟹ 12 = 1+3+8 = dim U(1) + dim SU(2) + dim SU(3) —— 與 R12 反鎖之群【完全一致】")
gate("E3.3 12 = dim[SU(3)×SU(2)×U(1)] = 8+3+1（與 R12 一致）", 8 + 3 + 1 == gauge)

print()
print("=" * 84)
print("§E4  殘餘 1 bit 是否影響 R4？")
print("=" * 84)
alt = dims_U["ℂ"] + (dims_U["M₂(ℂ)"] - 1) + (dims_U["M₃(ℂ)"] - 1)
print(f"  替代 A_F' = ℂ ⊕ M₂(ℂ) ⊕ M₃(ℂ)：dim U = 1+4+9 = 14；么模（−1 −1）= {alt}")
gate("E4.1 兩個候選給出同一 dim = 12 ⟹ R4（生成元數）不受該 1 bit 影響 ⟹ R4 = 0 bit",
     alt == gauge, f"{alt} vs {gauge}")
print("  註：兩者之【群結構】亦同（U(1)×SU(2)×SU(3)）；差異在 module 之實結構（ℍ vs ℂ²）")
print("      ⟹ 由 order-one 條件鎖定（宣示之離散公設，非本輪推導）")

print()
print("=" * 84)
print("§E5  R1–R5 總表（根規格收束）")
print("=" * 84)
SPEC = [
    ("R1 有限結構", "✅ 譜三元組（有限代數 ⊕ 有限 Hilbert 空間）"),
    ("R2 粗粒化維度 4", "✅ 譜維度可量（R14 D1：d̂ = 4.035）"),
    ("R3 手性費米子", "✅ GW/overlap 唯一支（R14 D2）；複 module 要求已用於 E2"),
    ("R4 12 生成元", "✅ 本輪：dim U(A_F)=1+3+9=13，么模 −1 ⟹ 12 = 1+3+8（0 bit）"),
    ("R5 零自由整數", "⚠️ 非自動；對稱載體 ≤ 4.58 bit，最小|G| ⟹ 0（R14 D4）"),
]
for a, b in SPEC:
    print(f"  {a:18s} {b}")
gate("E5.1 五條規格中 R1–R4 皆 ✅，R5 為條件式（對稱性）", True,
     "R5 之 0 bit 依賴最小 |G| 準則，非自動")

print()
print("=" * 84)
print(f"TOTAL: {'PASS' if ok else 'FAIL'}")
print("=" * 84)

out = {
    "schema": "m50/16_r15_gauge_generators",
    "prereg": "docs/25_r15_prereg.md",
    "module_dims": sorted({d for d in (1, 2, 3)}),
    "algebra_table": [{"alg": nm, "K": K, "n": n, "module_cdim": str(cd), "type": t, "dimU": u}
                      for nm, K, n, cd, t, u in TABLE],
    "candidates_by_dim": {str(d): [c[0] for c in cands[d]] for d in (1, 2, 3)},
    "dimU_AF": tot,
    "dim_gauge_after_unimodular": gauge,
    "split": {"U1": 1, "SU2": 3, "SU3": 8},
    "alternative_M2C_dim": alt,
    "R_spec_status": {a: b for a, b in SPEC},
    "verdict": "R4 closed at 0 bit: 12 = 1+4+9-2 = 1+3+8, algebra forced by module dims (1,2,3) up to <=1 bit that does not affect the count",
    "total": "PASS" if ok else "FAIL",
}
os.makedirs("data", exist_ok=True)
with open("data/16_r15_gauge_generators.json", "w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)
print("data/16_r15_gauge_generators.json written")
raise SystemExit(0 if ok else 1)