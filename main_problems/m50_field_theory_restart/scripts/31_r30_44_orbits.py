#!/usr/bin/env python3
"""
M50 scripts/31 — R30：44 之空間落地（Out(A₅) 在 44 方向上的軌道結構）
44 = Σ d(d−1) = A₅ 全 irrep 空間中【有序相異基向量對】之總數（R23）
本輪：Out(A₅) ≅ ℤ₂（R29）之交換 3 ↔ 3' 在該 44-集上之作用
  ⟹ 固定點（手性盲） vs 2-點軌道（手性帶）
  ⟹ 倍增後 88 = 2×44 之分解；與 5-cycle 數（24 = 12+12）之關係
判準依 docs/55_r30_prereg.md。
"""
from fractions import Fraction as Fr
import itertools
import json
import os

ok = True


def gate(name, cond, extra=""):
    global ok
    ok = ok and bool(cond)
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f"  | {extra}" if extra else ""))


LAB = ["1", "3", "3'", "4", "5"]
DIMS = [1, 3, 3, 4, 5]
# R29 機核：Out(A₅) 之交換只換 3 ↔ 3'，固定 1、4、5
OUT = {"1": "1", "3": "3'", "3'": "3", "4": "4", "5": "5"}

print("=" * 86)
print("§U1  44-集 = {(irrep i, 有序相異基向量對 (a,b))}")
print("=" * 86)
per = {nm: DIMS[LAB.index(nm)] * (DIMS[LAB.index(nm)] - 1) for nm in LAB}
for nm in LAB:
    print(f"  irrep {nm:2s}（d = {DIMS[LAB.index(nm)]}）⟹ d(d−1) = {per[nm]:2d}")
tot = sum(per.values())
print(f"  合計 = {tot}")
gate("U1.1 Σ d(d−1) = 44（承 R23）", tot == 44, f"{tot}")

print()
print("=" * 86)
print("§U2  Out(A₅) 在 44-集上之軌道結構")
print("=" * 86)
fixed = sum(per[nm] for nm in LAB if OUT[nm] == nm)
moved_irr = [nm for nm in LAB if OUT[nm] != nm]
moved = sum(per[nm] for nm in moved_irr)
print(f"  Out 固定之 irrep = {[nm for nm in LAB if OUT[nm] == nm]} ⟹ 固定點 = {fixed}")
print(f"  Out 交換之 irrep = {moved_irr} ⟹ 被移動之元素 = {moved}（= {moved // 2} 個 2-點軌道）")
print(f"  檢查：{fixed} + {moved} = {fixed + moved}")
gate("U2.1 固定點 = 32（1、4、5 之內部對：0 + 12 + 20）", fixed == 32, f"{fixed}")
gate("U2.2 被移動 = 12（3 與 3' 各 6，成 6 個 2-點軌道）", moved == 12 and moved % 2 == 0, f"{moved}")
gate("U2.3 分解 44 = 32（手性盲） + 12（手性帶）", fixed + moved == 44)

print()
print("=" * 86)
print("§U3  倍增：88 = 2 × 44 之分解")
print("=" * 86)
print(f"  2 × 32 = {2 * fixed}（手性盲部分之倍增）")
print(f"  2 × 12 = {2 * moved}（手性帶部分之倍增）")
print(f"  合計 = {2 * fixed + 2 * moved} = 88 ✓")
gate("U3.1 88 = 64 + 24（= 2×32 + 2×12）", 2 * fixed + 2 * moved == 88)

# 5-cycle 數（由置換算）
N5 = 5
ALL = list(itertools.permutations(range(N5)))


def parity(p):
    s, seen = 0, [False] * N5
    for i in range(N5):
        if not seen[i]:
            j, L = i, 0
            while not seen[j]:
                seen[j] = True
                j = p[j]
                L += 1
            s += L - 1
    return s % 2


def order(p):
    e = tuple(range(N5)); q, k = p, 1
    while q != e:
        q = tuple(p[q[i]] for i in range(N5)); k += 1
    return k


A5 = [p for p in ALL if parity(p) == 0]
fives = [p for p in A5 if order(p) == 5]
print(f"\n  A₅ 中 5-cycle 之數 = {len(fives)}（R29 已證分成 12 + 12）")
gate("U3.2 ★ 2 × 12 = 24 = A₅ 之 5-cycle 總數（手性帶之倍增 = 5-cycle 數）",
     2 * moved == len(fives), f"{2*moved} vs {len(fives)}")

# 5-cycle 之兩類（chirality）
def comp(a, b):
    return tuple(a[b[i]] for i in range(N5))


def inv(a):
    out = [0] * N5
    for i, v in enumerate(a):
        out[v] = i
    return tuple(out)


rem = set(fives); orbs = []
while rem:
    x = next(iter(rem))
    o = {comp(comp(g, x), inv(g)) for g in A5}
    orbs.append(o); rem -= o
print(f"  5-cycle 之兩類大小 = {sorted(len(o) for o in orbs)}")
gate("U3.3 5-cycle 之 12 + 12 = 手性兩類（與 U3.2 之 24 一致）",
     sorted(len(o) for o in orbs) == [12, 12])

print()
print("=" * 86)
print("§U4  判：44 之可分辨性")
print("=" * 86)
print("  ① 任何只由【32-部分】構成之量 ⟹ 對 3↔3' 完全盲（例：Σ_{1,4,5} d(d−1) = 32）")
print("  ② 手性資訊只住喺【12-部分】（= 3 與 3' 之內部對）")
print("  ③ 44 本身 = 32 + 12 ⟹ 44 對手性【敏感於分解，不敏感於總值】")
gate("U4.1 32-部分對 Out 不變（手性盲）", sum(per[nm] for nm in ("1", "4", "5")) == 32)
gate("U4.2 12-部分係唯一之手性載體", moved == 12 and fixed == 32)
print("  ⟹ 若某物理量只依賴 44（或其整數倍），則它【不能】區分手性")
print("  ⟹ 要帶手性，必須使用 12 之分解（3 vs 3' 之分別）")

print()
print("=" * 86)
print("§U5  與既有結果之對帳")
print("=" * 86)
print("  R22：88 = 2 × 44（ℤ₂ 倍增）⟹ 一致 ✓")
print("  R29：ℤ₂ = Out(A₅) = 5-cycle 手性 ⟹ 本輪 U3.2：2×12 = 24 = #5-cycle ✓ 同源")
print("  R23：44 = Σd(d−1) ⟹ 本輪細分為 32 + 12")
print("  R19：real-type（1,4,5）之 Σd(d−1) = 32 —— 與本輪之固定部分 32 同值")
print("       註：二者成因不同（R19 用 FS 型；本輪用 Out-軌道），但在此巧合相同")
gate("U5.1 R19 之「real-type Σd(d−1) = 32」與本輪固定部分 32 同值（成因不同，須標明）",
     sum(per[nm] for nm in ("1", "4", "5")) == 32)

print()
print("=" * 86)
print("§判詞")
print("=" * 86)
print("  ① 44 = 32（手性盲） + 12（手性帶）；88 = 64 + 24")
print("  ② 24 = A₅ 之 5-cycle 數（= 12 + 12 手性兩類）⟹ 倍增部分正好等於 5-cycle 集")
print("  ③ 故：88 之「額外 44」在結構上 = 5-cycle 集之大小（手性東道主）")
print("  ④ 可證偽：任何只依賴 44／88 之總值之物理量，皆不能區分 3 與 3'")
print("     ⟹ 要檢手性，須用【結構分解】（如 32 vs 12、或 m_k 向量）而唔係總量")
print("  ※ 敍述，不作 gate")

print()
print("=" * 86)
print(f"TOTAL: {'PASS' if ok else 'FAIL'}")
print("=" * 86)

out = {
    "schema": "m50/31_r30_44_orbits",
    "prereg": "docs/55_r30_prereg.md",
    "per_irrep_pairs": per,
    "total": tot,
    "out_fixed": fixed, "out_moved": moved,
    "doubling": {"blind": 2 * fixed, "chiral": 2 * moved, "sum": 2 * fixed + 2 * moved},
    "five_cycles": len(fives), "five_class_sizes": sorted(len(o) for o in orbs),
    "verdict": ("On the 44-element ordered-pair set, Out(A5) fixes 32 elements (pairs inside 1, 4, 5) and moves 12 "
                "(6 two-element orbits from 3 and 3'). Hence 44 = 32 (chirality-blind) + 12 (chirality-carrying), "
                "and the doubling gives 88 = 64 + 24 where 24 equals the number of 5-cycles of A5 (itself 12 + 12 "
                "by chirality). Any quantity depending only on the totals 44 or 88 is chirality-blind."),
    "total": "PASS" if ok else "FAIL",
}
os.makedirs("data", exist_ok=True)
with open("data/31_r30_44_orbits.json", "w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)
print("data/31_r30_44_orbits.json written")
raise SystemExit(0 if ok else 1)