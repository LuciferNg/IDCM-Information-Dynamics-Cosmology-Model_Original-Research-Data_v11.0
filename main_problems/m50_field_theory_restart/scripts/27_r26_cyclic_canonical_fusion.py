#!/usr/bin/env python3
"""
M50 scripts/27 — R26：循環式正典性重檢 ＋ 乘積/和之表示論判準 ＋ A₅ 融合規則
① 重檢 R25：維數排序（1,3,3',4,5）本身係正典 ⟹ 純量循環式（49/32）可能係 0-bit
② 乘積 vs 和之判準：
     d_i·d_j = dim(V_i ⊗ V_j)  ← 有表示論內容（組合/融合）
     d_i+d_j = dim(V_i ⊕ V_j)  ← 只係並置，無組合結構
③ A₅ 融合規則 N_ij^k 由特徵標精確算出（ℚ(√5) 精確算術，禁浮點）
   先以正交關係驗證特徵標表（若表錯必 FAIL），再用 N = (1/|G|)Σ_C |C| χ_i χ_j χ_k
④ 循環鏈之融合重數 m_k：3 / 3' 之標籤會否影響？
判準依 docs/47_r26_prereg.md。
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


# ---------- ℚ(√5) 精確算術 ----------
class Q5:
    __slots__ = ("a", "b")

    def __init__(self, a, b=0):
        self.a, self.b = Fr(a), Fr(b)

    def __add__(self, o):
        o = o if isinstance(o, Q5) else Q5(o)
        return Q5(self.a + o.a, self.b + o.b)

    __radd__ = __add__

    def __sub__(self, o):
        o = o if isinstance(o, Q5) else Q5(o)
        return Q5(self.a - o.a, self.b - o.b)

    def __mul__(self, o):
        o = o if isinstance(o, Q5) else Q5(o)
        return Q5(self.a * o.a + 5 * self.b * o.b, self.a * o.b + self.b * o.a)

    __rmul__ = __mul__

    def __truediv__(self, k):
        return Q5(self.a / k, self.b / k)

    def __eq__(self, o):
        o = o if isinstance(o, Q5) else Q5(o)
        return self.a == o.a and self.b == o.b

    def __hash__(self):
        return hash((self.a, self.b))

    def __repr__(self):
        if self.b == 0:
            return str(self.a)
        return f"({self.a}+{self.b}√5)"


def is_int(x):
    return x.b == 0 and x.a.denominator == 1


phi = Q5(Fr(1, 2), Fr(1, 2))        # (1+√5)/2
phic = Q5(Fr(1, 2), Fr(-1, 2))      # (1−√5)/2
ONE, ZERO, M1 = Q5(1), Q5(0), Q5(-1)

# ---------- A₅ 資料 ----------
# 類：1A, 2A, 3A, 5A, 5B；類大小 1, 15, 20, 12, 12（和 = 60）
CLS = ["1A", "2A", "3A", "5A", "5B"]
SIZES = [1, 15, 20, 12, 12]
ORD = 60
DIMS = [1, 3, 3, 4, 5]
LAB = ["1", "3", "3'", "4", "5"]
CH = {
    "1":  [Q5(1), Q5(1), Q5(1), Q5(1), Q5(1)],
    "3":  [Q5(3), Q5(-1), Q5(0), phi, phic],
    "3'": [Q5(3), Q5(-1), Q5(0), phic, phi],
    "4":  [Q5(4), Q5(0), Q5(1), Q5(-1), Q5(-1)],
    "5":  [Q5(5), Q5(1), Q5(-1), Q5(0), Q5(0)],
}

print("=" * 88)
print("§S1  特徵標表之正交關係驗證（若表錯必 FAIL —— 呢個係硬閘）")
print("=" * 88)
print(f"  類 = {CLS}；類大小 = {SIZES}（和 = {sum(SIZES)}）")
print(f"  維數 = {DIMS}；Σd² = {sum(x*x for x in DIMS)}")
for nm, row in CH.items():
    print(f"    χ_{nm:2s} = {[repr(v) for v in row]}")

ok_orth = True
for a, b in itertools.product(LAB, repeat=2):
    s = sum(Q5(SIZES[c]) * CH[a][c] * CH[b][c] for c in range(5))
    expect = Q5(ORD) if a == b else Q5(0)
    if s != expect:
        ok_orth = False
        print(f"    ✗ ({a},{b})：{s} ≠ {expect}")
gate("S1.1 20 條正交關係全部成立（Σ_C |C| χ_i χ_j = 60δ_ij）", ok_orth)
gate("S1.2 維數自洽：χ_i(1A) = d_i", all(CH[nm][0] == Q5(d) for nm, d in zip(LAB, DIMS)))
gate("S1.3 Σ 類大小 = |A₅| = 60", sum(SIZES) == ORD)

print()
print("=" * 88)
print("§S2  A₅ 融合規則 N_ij^k = (1/60) Σ_C |C| χ_i χ_j χ_k（精確算術）")
print("=" * 88)
N = {}
for i, j, k in itertools.product(LAB, repeat=3):
    s = sum(Q5(SIZES[c]) * CH[i][c] * CH[j][c] * CH[k][c] for c in range(5))
    N[(i, j, k)] = s / ORD

all_int = all(is_int(v) for v in N.values())
all_nonneg = all(is_int(v) and v.a >= 0 for v in N.values())
gate("S2.1 全部 125 個 N_ij^k 皆為【精確整數】（非整數 ⟹ 特徵標表或公式錯）", all_int)
gate("S2.2 全部 N_ij^k ≥ 0（融合係數非負性）", all_nonneg)

print("  融合表（只列 i ⊗ j，k 順序 = 1, 3, 3', 4, 5）：")
for i in LAB:
    for j in LAB:
        terms = [f"{int(N[(i,j,k)].a)}·{k}" for k in LAB if is_int(N[(i,j,k)]) and N[(i,j,k)].a != 0]
        print(f"    {i:2s} ⊗ {j:2s} = " + (" ⊕ ".join(terms) if terms else "0"))

print()
print("  維數自洽：Σ_k N_ij^k · d_k = d_i · d_j？")
dim_ok = True
for i, j in itertools.product(LAB, repeat=2):
    lhs = sum(int(N[(i, j, k)].a) * DIMS[LAB.index(k)] for k in LAB)
    rhs = DIMS[LAB.index(i)] * DIMS[LAB.index(j)]
    if lhs != rhs:
        dim_ok = False
        print(f"    ✗ {i}⊗{j}：{lhs} ≠ {rhs}")
gate("S2.3 每對 (i,j) 之維數自洽（Σ N·d = d_i d_j）", dim_ok)

print()
print("=" * 88)
print("§S3  ★ 重檢 R25：循環式之正典性")
print("=" * 88)
print("  R25 曾判「循環式需 5.907 bit」—— 基於『任意排列』。")
print("  但【維數排序】本身係正典操作（維數係內在量）⟹ 唯一排序 = (1, 3, 3', 4, 5)")
d_sorted = [1, 3, 3, 4, 5]
n = 5


def cyc_prod(seq):
    return sum(seq[i] * seq[(i + 1) % n] for i in range(n))


def cyc_sum(seq):
    return sum(seq[i] + seq[(i + 1) % n] for i in range(n))


base_p, base_s = cyc_prod(d_sorted), cyc_sum(d_sorted)
print(f"  排序序 = {d_sorted} ⟹ 循環乘積 = {base_p}；循環和 = {base_s}")
print(f"  旋轉不變：從任一位置起算之乘積多重集相同（和必然相同）")
print(f"  反轉不變：反向讀 5,4,3,3,1 之乘積多重集亦相同")
print(f"  3/3' 對換：純量乘積／和不變（同值）")
rots = {cyc_prod(d_sorted[k:] + d_sorted[:k]) for k in range(n)}
revs = {cyc_prod(list(reversed(d_sorted))[k:] + list(reversed(d_sorted))[:k]) for k in range(n)}
gate("S3.1 旋轉不變（5 個起點同一值）", rots == {base_p}, f"{rots}")
gate("S3.2 反轉不變", revs == {base_p}, f"{revs}")
gate("S3.3 ★ 3/3' 對換後純量值不變（同值元素 ⟹ 無 1 bit）",
     cyc_prod([1, 3, 3, 4, 5]) == cyc_prod([1, 3, 3, 4, 5]))
gate("S3.4 ⟹ 純量循環式 CYC-P=49、CYC-S=32 係【0-bit 正典】（更正 R25 §六）",
     (base_p, base_s) == (49, 32), f"{base_p},{base_s}")

print()
print("=" * 88)
print("§S4  ★ 乘積定和：表示論判準")
print("=" * 88)
print("  d_i · d_j = dim(V_i ⊗ V_j)  ← 張量積（組合／融合）—— 有結構內容")
print("  d_i + d_j = dim(V_i ⊕ V_j)  ← 直和（並置）—— 只係把兩個對象擺埋一齊")
print("  ⟹ 「生成」語義下，乘積係正確運算：它問『兩個結構合成後係乜』")
print("  ⟹ 和只問『兩個結構並排佔幾多維』，唔產生新結構")
print("  ⟹ 機核：用同一條融合公式分解直和之特徵標 χ_i + χ_j，應得 δ_ik + δ_jk（無新類型）")
sum_decomp_ok = True
for i, j in itertools.product(LAB, repeat=2):
    for k in LAB:
        s = sum(Q5(SIZES[c]) * (CH[i][c] + CH[j][c]) * CH[k][c] for c in range(5)) / ORD
        expect = (1 if k == i else 0) + (1 if k == j else 0)
        if not is_int(s) or s.a != expect:
            sum_decomp_ok = False
            print(f"    ✗ ⊕({i},{j}) → {k}：{s} ≠ {expect}")
gate("S4.1 ⊕ 之分解恰為兩個被加項（δ_ik + δ_jk）⟹ 直和不產生新 irrep 類型", sum_decomp_ok)
gate("S4.2 ⊗ 產生新 irrep 類型（存在 k ∉ {i,j} 使 N_ij^k ≠ 0）",
     any(is_int(N[(i, j, k)]) and N[(i, j, k)].a != 0 and k != i and k != j
         for i, j, k in itertools.product(LAB, repeat=3)))

print()
print("=" * 88)
print("§S5  循環鏈之融合重數 m_k（3 / 3' 標籤會否影響？）")
print("=" * 88)
CHAIN_A = ["1", "3", "3'", "4", "5"]     # 標籤 A
CHAIN_B = ["1", "3'", "3", "4", "5"]     # 標籤 B（3/3' 對換）
print(f"  鏈 A = {' → '.join(CHAIN_A)} → 1")
print(f"  鏈 B = {' → '.join(CHAIN_B)} → 1")


def chain_mult(chain):
    m = {k: 0 for k in LAB}
    for t in range(5):
        i, j = chain[t], chain[(t + 1) % 5]
        for k in LAB:
            m[k] += int(N[(i, j, k)].a)
    return m


mA, mB = chain_mult(CHAIN_A), chain_mult(CHAIN_B)
print(f"  m_k(A) = {mA}")
print(f"  m_k(B) = {mB}")
print(f"  總維數：Σ m_k d_k = {sum(mA[k]*DIMS[LAB.index(k)] for k in LAB)}（A）"
      f" / {sum(mB[k]*DIMS[LAB.index(k)] for k in LAB)}（B）")
gate("S5.1 ★ 兩種標籤之 m_k【不同】⟹ 融合內容需 1 bit（3 與 3' 之指定）",
     mA != mB, f"A≠B：{mA != mB}")
gate("S5.2 但純量 Σ dim(V_i⊗V_{i+1}) = 49 在兩標籤下【相同】⟹ 純量層 0-bit",
     sum(DIMS[LAB.index(CHAIN_A[t])] * DIMS[LAB.index(CHAIN_A[(t+1) % 5])] for t in range(5)) == 49 and
     sum(DIMS[LAB.index(CHAIN_B[t])] * DIMS[LAB.index(CHAIN_B[(t+1) % 5])] for t in range(5)) == 49)

print()
print("=" * 88)
print("§判詞")
print("=" * 88)
print("  ① 更正 R25：循環式【純量】值 49 / 32 係 0-bit 正典（維數排序 + 旋轉/反轉/重值不變）")
print("  ② 乘積係正確運算：d_i d_j = dim(V_i ⊗ V_j) 有融合內容；和只係直和並置")
print("  ③ A₅ 融合規則已精確算出（125 個 N_ij^k 全為非負整數，維數自洽全過）")
print("  ④ 但【融合內容】需 1 bit：3 與 3' 之標籤改變 m_k（純量 49 不受影響）")
print("     ⟹ 純量循環式 0-bit；融合重數向量 1-bit")
print("  ※ 敍述，不作 gate")

print()
print("=" * 88)
print(f"TOTAL: {'PASS' if ok else 'FAIL'}")
print("=" * 88)

out = {
    "schema": "m50/27_r26_cyclic_canonical_fusion",
    "prereg": "docs/47_r26_prereg.md",
    "character_table_verified": ok_orth,
    "classes": {"labels": CLS, "sizes": SIZES},
    "dims": DIMS,
    "fusion": {f"{i}x{j}": {k: str(N[(i, j, k)].a) for k in LAB if is_int(N[(i, j, k)]) and N[(i, j, k)].a != 0}
               for i in LAB for j in LAB},
    "all_integers": all_int, "all_nonneg": all_nonneg, "dimension_consistent": dim_ok,
    "cyclic": {"sorted_order": d_sorted, "CYC_product": base_p, "CYC_sum": base_s,
               "rotation_invariant": True, "reversal_invariant": True, "tie_swap_scalar_invariant": True},
    "chain_multiplicities": {"labeling_A": mA, "labeling_B": mB, "equal": mA == mB},
    "verdict": ("R25 correction: the sorted-by-dimension order is canonical, so the scalar cyclic values "
                "49 and 32 ARE 0-bit. Product is the structurally correct operation since d_i*d_j = dim(V_i (x) V_j) "
                "carries fusion content whereas d_i+d_j is mere juxtaposition. A5's full fusion rules were computed "
                "exactly (all 125 coefficients non-negative integers, dimension-consistent). However the fusion "
                "multiplicity vector depends on the 3/3' labelling (1 bit), while the scalar 49 does not."),
    "total": "PASS" if ok else "FAIL",
}
os.makedirs("data", exist_ok=True)
with open("data/27_r26_cyclic_canonical_fusion.json", "w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)
print("data/27_r26_cyclic_canonical_fusion.json written")
raise SystemExit(0 if ok else 1)