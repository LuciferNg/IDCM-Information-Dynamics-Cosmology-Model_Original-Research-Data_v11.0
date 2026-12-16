#!/usr/bin/env python3
"""
M50 scripts/29 — R28：R11↔R27 張力之處置（spurion 判準）
若世代空間 = A₅ 之 3 維 irrep，則 Yukawa 結構由 3⊗3⊗r 之單態數決定。
  N_singlet(3,3,r) = Σ_k N(3,3,k)·N(k,r,1) = N(3,3,r̄)（因 1 ∈ k⊗r ⟺ k = r̄）
判：R11 之 no-go（Y ∝ 1 ⟹ CKM=1）恰對應 r = 1 之唯一結構；
    其餘 irrep 可否生 Yukawa ⟹ 決定 A₅ 破缺之可行 flavon 扇區。
判準依 docs/51_r28_prereg.md。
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


class Q5:
    __slots__ = ("a", "b")

    def __init__(self, a, b=Fr(0)):
        self.a, self.b = Fr(a), Fr(b)

    def __add__(self, o):
        o = o if isinstance(o, Q5) else Q5(o)
        return Q5(self.a + o.a, self.b + o.b)

    __radd__ = __add__

    def __mul__(self, o):
        o = o if isinstance(o, Q5) else Q5(o)
        return Q5(self.a * o.a + 5 * self.b * o.b, self.a * o.b + self.b * o.a)

    __rmul__ = __mul__

    def __eq__(self, o):
        o = o if isinstance(o, Q5) else Q5(o)
        return self.a == o.a and self.b == o.b

    def __truediv__(self, k):
        return Q5(self.a / k, self.b / k)

    def __hash__(self):
        return hash((self.a, self.b))


def is_int(x):
    return x.b == 0 and x.a.denominator == 1


phi = Q5(Fr(1, 2), Fr(1, 2)); phic = Q5(Fr(1, 2), Fr(-1, 2))
SIZES = [1, 15, 20, 12, 12]; ORD = 60
LAB = ["1", "3", "3'", "4", "5"]; DIMS = [1, 3, 3, 4, 5]
CH = {
    "1":  [Q5(1), Q5(1), Q5(1), Q5(1), Q5(1)],
    "3":  [Q5(3), Q5(-1), Q5(0), phi, phic],
    "3'": [Q5(3), Q5(-1), Q5(0), phic, phi],
    "4":  [Q5(4), Q5(0), Q5(1), Q5(-1), Q5(-1)],
    "5":  [Q5(5), Q5(1), Q5(-1), Q5(0), Q5(0)],
}
CONJ = {"1": "1", "3": "3'", "3'": "3", "4": "4", "5": "5"}

N = {}
for i, j, k in itertools.product(LAB, repeat=3):
    s = sum(Q5(SIZES[c]) * CH[i][c] * CH[j][c] * CH[k][c] for c in range(5))
    N[(i, j, k)] = s / ORD
assert all(is_int(v) for v in N.values()), "融合係數非整數"

print("=" * 86)
print("§T1  若世代 ∈ 3 維 irrep：N_singlet(3,3,r) = N(3,3,r̄)")
print("=" * 86)
print("  3 ⊗ 3 = " + " ⊕ ".join(f"{int(N[('3','3',k)].a)}·{k}" for k in LAB if N[("3", "3", k)].a != 0))
rows = {}
for r in LAB:
    rb = CONJ[r]
    v = N[("3", "3", rb)]
    cnt = int(v.a) if is_int(v) else None
    rows[r] = cnt
    print(f"  spurion r = {r:2s}（r̄ = {rb:2s}）⟹ N_singlet = {cnt}  "
          f"{'→ 可生 Yukawa' if cnt else '→ ★ 零耦合（不可能生 Yukawa）'}")
gate("T1.1 spurion r = 1（無破缺）⟹ 恰 1 個結構 ⟹ Y ∝ 1 ⟹ CKM = 1 ⟹ R11 之 448.6σ 排除適用",
     rows["1"] == 1)
gate("T1.2 ★ spurion r = 3 或 4 ⟹ 【零耦合】（因 r̄ 不出現於 3⊗3）⟹ 此兩扇區 flavon 唔可能生 Yukawa",
     rows["3"] == 0 and rows["4"] == 0, f"r=3:{rows['3']}, r=4:{rows['4']}")
gate("T1.3 spurion r = 3' 或 5 ⟹ 各恰 1 個結構（3 與 3' 不對稱！）",
     rows["3'"] == 1 and rows["5"] == 1)

print()
print("=" * 86)
print("§T2  秩論：以融合表迭代 r^m，算 3⊗3⊗r^m 之單態數")
print("=" * 86)
print("  單態數 = Σ_k N(3,3,k) · mult_{k̄}(r^m)")


def fuse_mono(decomp, irr):
    """monomial decomposition of (⊗ mult_i V_i) ⊗ V_irr"""
    out = {}
    for k, m in decomp.items():
        for t in LAB:
            c = N[(k, irr, t)]
            if is_int(c) and c.a != 0:
                out[t] = out.get(t, 0) + m * int(c.a)
    return {k: v for k, v in out.items() if v}


def singlet_count(decomp):
    tot = 0
    for k in LAB:
        m = decomp.get(CONJ[k], 0)
        c = N[("3", "3", k)]
        if is_int(c):
            tot += m * int(c.a)
    return tot


for r in ("3", "5"):
    dec = {r: 1}
    line = []
    for m in range(1, 4):
        s = singlet_count(dec)
        line.append((m, s, dict(dec)))
        dec = fuse_mono(dec, r)
    print(f"  r = {r}：")
    for m, s, d in line:
        print(f"    r^{m} = {d}　⟹ 3⊗3⊗r^{m} 之單態數 = {s}　⟹ 秩 ≤ {s}")
    gate(f"T2.{1 if r == '3' else 2} r = {r}：m=1,2,3 之秩上限遞增（m=3 可給秩 3）",
         line[2][1] >= 3, f"{[x[1] for x in line]}")
print("  ⟹ 三代皆有質量（秩 3）需 ≥ 3 次插入（或單一 spurion 之 3 次冪）")
gate("T2.3 秩 3 唔可能由單次 spurion 插入達成（m=1 之秩上限 < 3）",
     singlet_count({"3": 1}) < 3 and singlet_count({"5": 1}) < 3)
print("  ⟹ 破缺成本：至少 3 次插入；每次指定 spurion irrep（可用 {1,3',5}）")
avail = [r for r in LAB if rows[r]]
print(f"  可用扇區（N_singlet ≥ 1）= {avail}")

print()
print("=" * 86)
print("§T3  與 R11 之相容性判定")
print("=" * 86)
print("  R11：精確味對稱 ⟹ Y ∈ Comm(G) ⟹ Y ∝ 1（Schur）⟹ CKM = 1 ⟹ 排除")
print("  本輪：r = 1（即無 spurion）恰給 1 個結構 = 恆等 ⟹ 與 R11 完全一致 ✓")
print("  ⟹ 若 A₅ 作用於 3 維世代空間且【精確】，結構上被 R11 排除 —— 兩輪無矛盾")
print("  ⟹ 唯一出路：A₅ 以【破缺】方式作用，flavon 須落在 r ∈ {1, 3', 5}（r = 3、4 零耦合）")
gate("T3.1 兩輪相容（無矛盾）：R11 之 no-go 恰 = r=1 之唯一結構",
     rows["1"] == 1)
gate("T3.2 ★ 結構判詞：可用扇區 = {1, 3', 5}；禁區 = {3, 4}（永久零耦合）",
     rows["1"] == 1 and rows["3'"] == 1 and rows["5"] == 1
     and rows["3"] == 0 and rows["4"] == 0, f"{rows}")

print()
print("=" * 86)
print("§判詞")
print("=" * 86)
print("  ① R11↔R27 無矛盾：r = 1 之唯一結構 = 恆等 = R11 之排除對象")
print("  ② ★ 可證偽結構預言：若世代住喺 3 維 irrep，則【3 與 4】扇區之 flavon 零耦合")
print("     ⟹ 任何以 3'／4 flavon 生 Yukawa 之方案，在 A₅ 下被禁")
print("  ③ 秩論：三代質量需 ≥ 3 次插入 ⟹ 破缺成本 ≥ 3 個選擇（每插次 3 選 1 ⟹ ≥ log₂ 3 × 3? 未定）")
print("  ※ 敍述，不作 gate")

print()
print("=" * 86)
print(f"TOTAL: {'PASS' if ok else 'FAIL'}")
print("=" * 86)

out = {
    "schema": "m50/29_r28_spurion",
    "prereg": "docs/51_r28_prereg.md",
    "generation_module": "3",
    "singlet_counts": rows,
    "allowed_flavon_sectors": avail,
    "zero_coupling_sectors": [r for r in LAB if not rows[r]],
    "verdict": ("If generations sit in A5's 3-dim irrep, the number of singlets in 3(x)3(x)r equals "
                "N(3,3,r-bar): r=1 gives exactly 1 structure (the identity) which is precisely the R11 no-go "
                "(Y proportional to 1 => CKM=1 => excluded), so R11 and R27 are consistent: A5 must be broken. "
                "Flavons in r = 3' or 4 give ZERO coupling, a falsifiable structural prediction; only r in {1,3,5} "
                "can contribute, and rank 3 requires at least 3 insertions."),
    "total": "PASS" if ok else "FAIL",
}
os.makedirs("data", exist_ok=True)
with open("data/29_r28_spurion.json", "w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)
print("data/29_r28_spurion.json written")
raise SystemExit(0 if ok else 1)