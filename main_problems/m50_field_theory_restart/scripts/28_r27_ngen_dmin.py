#!/usr/bin/env python3
"""
M50 scripts/28 — R27：N_gen = dim(最小忠實模) ＋ 內容 16 = 全 irrep 各一
① 簡單群 ⟹ 任何非平凡 irrep 皆忠實（定理）；以特徵標【機核】A₅ 之 5 個 irrep
   （kernel = {g : χ(g) = χ(1)} ⟹ 只含單位 ⟺ 忠實）
② N_gen = dim(最小非平凡 irrep) = d_min(A₅) = 3
③ 選擇力：21 群之 d_min；簡單群中哪些給 3
④ 內容 16 = ⊕_{i∈Irr(A₅)} V_i（各一次）；以 irrep 為單位證明唯一性
⑤ 內容區塊結構（6,3,3,2,1）分解成 A₅ 維數 —— 是否唯一（ill-posed 檢定）
判準依 docs/49_r27_prereg.md。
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


# ---------- ℚ(√5) ----------
class Q5:
    __slots__ = ("a", "b")

    def __init__(self, a, b=Fr(0)):
        self.a, self.b = Fr(a), Fr(b)

    def __eq__(self, o):
        o = o if isinstance(o, Q5) else Q5(o)
        return self.a == o.a and self.b == o.b

    def __hash__(self):
        return hash((self.a, self.b))

    def __repr__(self):
        return str(self.a) if self.b == 0 else f"({self.a}+{self.b}√5)"


phi = Q5(Fr(1, 2), Fr(1, 2)); phic = Q5(Fr(1, 2), Fr(-1, 2))
CLS = ["1A", "2A", "3A", "5A", "5B"]; SIZES = [1, 15, 20, 12, 12]
LAB = ["1", "3", "3'", "4", "5"]; DIMS = [1, 3, 3, 4, 5]
CH = {
    "1":  [Q5(1), Q5(1), Q5(1), Q5(1), Q5(1)],
    "3":  [Q5(3), Q5(-1), Q5(0), phi, phic],
    "3'": [Q5(3), Q5(-1), Q5(0), phic, phi],
    "4":  [Q5(4), Q5(0), Q5(1), Q5(-1), Q5(-1)],
    "5":  [Q5(5), Q5(1), Q5(-1), Q5(0), Q5(0)],
}

print("=" * 88)
print("§A1  忠實性機核：kernel = {g : χ(g) = χ(1)}")
print("=" * 88)
faithful = {}
for nm in LAB:
    d = CH[nm][0]
    kern = [CLS[c] for c in range(5) if CH[nm][c] == d]
    faithful[nm] = (kern == ["1A"])
    print(f"  χ_{nm:2s}(1A) = {d}；χ = χ(1A) 之非單位類 = "
          f"{[k for k in kern if k != '1A'] or '無'} ⟹ {'忠實 ✓' if faithful[nm] else '非忠實 ✗'}")
gate("A1.1 非平凡 irrep（3,3',4,5）全部忠實；平凡 irrep 非忠實",
     all(faithful[nm] for nm in ("3", "3'", "4", "5")) and not faithful["1"])
print("  ⟹ 與定理一致：簡單群之任何非平凡 irrep 皆忠實（kernel 係正規子群，簡單 ⟹ 平凡）")

print()
print("=" * 88)
print("§A2  d_min = 最小非平凡 irrep 維數")
print("=" * 88)
dmin = min(DIMS[LAB.index(nm)] for nm in LAB if nm != "1")
print(f"  A₅ dims = {DIMS} ⟹ d_min（非平凡）= {dmin}")
gate("A2.1 ★ d_min(A₅) = 3 ⟹ N_gen = 3（代數空間之最小忠實模）", dmin == 3)
print(f"  判：世代空間 = 最小忠實 A₅-模 ⟹ dim = 3 ⟹ N_gen = 3")
print(f"  註：3 與 3' 皆為 3 維且皆忠實 ⟹ 選哪個係 1 bit，但【維數】不受影響 ⟹ 對 N_gen 而言 0 bit")

print()
print("=" * 88)
print("§A3  選擇力：21 群之 d_min")
print("=" * 88)
G = {
    "Z_2": (2, [1, 1]), "S_3": (6, [1, 1, 2]), "D_4": (8, [1, 1, 1, 1, 2]),
    "Q_8": (8, [1, 1, 1, 1, 2]), "D_5": (10, [1, 1, 2, 2]), "A_4": (12, [1, 1, 1, 3]),
    "D_6": (12, [1, 1, 1, 1, 2, 2]), "D_7": (14, [1, 1, 2, 2, 2]),
    "D_8": (16, [1, 1, 1, 1, 2, 2, 2]), "F_20": (20, [1, 1, 1, 1, 4]),
    "D_10": (20, [1, 1, 1, 1, 2, 2, 2, 2]), "S_4": (24, [1, 1, 2, 3, 3]),
    "SL(2,3)": (24, [1, 1, 1, 2, 2, 2, 3]), "D_12": (24, [1, 1, 1, 1, 2, 2, 2, 2, 2]),
    "A_5": (60, [1, 3, 3, 4, 5]), "A_5xZ_2": (120, [1, 1, 3, 3, 3, 3, 4, 4, 5, 5]),
    "S_5": (120, [1, 1, 4, 4, 5, 5, 6]), "SL(2,5)": (120, [1, 2, 2, 3, 3, 4, 4, 5, 6]),
    "PSL(2,7)": (168, [1, 3, 3, 6, 7, 8]),
    "A_5xZ_3": (180, [1] * 3 + [3] * 6 + [4] * 3 + [5] * 3),
    "A_6": (360, [1, 5, 5, 8, 8, 9, 10]),
}
rows = []
for k, (n, d) in G.items():
    dm = min(x for x in d if x != 1) if any(x != 1 for x in d) else None
    rows.append((k, n, dm))
    print(f"  {k:10s} |G| = {n:4d}  d_min = {dm}")
hits3 = [k for k, n, dm in rows if dm == 3]
print(f"\n  d_min = 3 之群：{hits3}")
gate("A3.1 21 群中 d_min = 3 者依實算列出（見上）", "A_5" in hits3, f"{hits3}")
print("  但 A₄、SL(2,3) 非簡單（R21/R24 已判）⟹ 剩簡單群；簡單群中 d_min = 3 者 = {A₅, PSL(2,7)}")
gate("A3.2 簡單群中 d_min = 3 者有兩個（A₅ 60、PSL(2,7) 168）⟹ 最小性取 A₅",
     set(hits3) & {"A_5", "PSL(2,7)"} == {"A_5", "PSL(2,7)"})
print("  ⟹ 依最小 |G| ⟹ A₅（60 < 168）⟹ N_gen = 3 係 0 bit（承 R24 之 A₅ 選擇）")

print()
print("=" * 88)
print("§B1  內容 16 = ⊕ 全 irrep 各一（以 irrep 為單位之唯一性）")
print("=" * 88)
allirr = [1, 3, 3, 4, 5]   # 注意：以【irrep】計，3 與 3' 係兩個不同對象
print(f"  全 irrep 各一：{{{', '.join(LAB)}}} ⟹ 維數和 = {sum(allirr)} = 16 ✓")
print("  唯一性：任一『各 irrep 最多一次』之子多重集，其維數和 ≤ 16，等號僅當取全部")
subsets = [s for r in range(6) for s in itertools.combinations(range(5), r)
           if sum(allirr[i] for i in s) == 16]
print(f"  枚舉『各最多一次』之子集、和 = 16 者：{len(subsets)} 個 ⟹ {subsets}")
gate("B1.1 ★ 各 irrep 最多一次且和 = 16 ⟹ 【唯一】= 全取（無其他選擇）", len(subsets) == 1)
d15 = [s for r in range(6) for s in itertools.combinations(range(5), r)
       if sum(allirr[i] for i in s) == 15]
print(f"  同法、和 = 15 者：{len(d15)} 個 ⟹ {d15}（即全取後減平凡 irrep）")
gate("B1.2 各最多一次且和 = 15 ⟹ 【唯一】= 全取後減平凡 irrep（非空）",
     len(d15) == 1 and list(d15[0]) == [1, 2, 3, 4], f"{d15}")

print()
print("=" * 88)
print("§B2  內容區塊（6,3,3,2,1）分解成 A₅ 維數 —— 唯一性檢定")
print("=" * 88)
VALS = [1, 3, 3, 4, 5]


def comps(t):
    out = []
    def rec(rem, start, cur):
        if rem == 0:
            out.append(tuple(cur)); return
        if rem < 0:
            return
        for i in range(start, len(VALS)):
            rec(rem - VALS[i], i, cur + [VALS[i]])
    rec(t, 0, [])
    return out


BLOCKS = [("Q(3,2) = 6", 6), ("ū(3̄,1) = 3", 3), ("d̄(3̄,1) = 3", 3), ("L(1,2) = 2", 2), ("ē(1,1) = 1", 1)]
tot_ways = 1
for nm, v in BLOCKS:
    cs = comps(v)
    tot_ways *= len(cs)
    print(f"  {nm:14s} 之 A₅ 分解 = {len(cs)} 種：{cs}")
print(f"\n  區塊組合之總解數 = {tot_ways}")
gate("B2.1 ★ 區塊結構【非唯一】（每塊皆多解，總解數 > 1）⟹ 以區塊匹配 A₅ 係 ill-posed",
     tot_ways > 1, f"{tot_ways} 種")
gate("B2.2 但【總量和】唯一：16 = ⊕全 irrep 各一（B1.1）⟹ A₅ 只定總量，唔定區塊",
     len(subsets) == 1)

print()
print("=" * 88)
print("§判詞")
print("=" * 88)
print("  ① ★ N_gen = 3 = d_min(A₅) = 最小忠實模之維數")
print("     A₅（承 R24 最小非阿貝爾簡單群）+ 簡單群非平凡 irrep 皆忠實（定理＋機核）")
print("     ⟹ 世代空間 = 最小忠實模 ⟹ dim = 3 ⟹ 【0 bit】（3 與 3' 之選擇只影響 1 bit，不影響維數）")
print("     選擇力：簡單群中 d_min = 3 者有 {A₅, PSL(2,7)} ⟹ 最小 |G| 取 A₅")
print("  ② 內容 16 = ⊕_{i∈Irr(A₅)} V_i（各 irrep 一次）—— 以 irrep 為單位【唯一】（機核 B1.1）")
print("     15 = 全取 − 平凡 irrep（各最多一次時和 = 15 亦唯一，機核 B1.2）")
print("  ③ 但內容之【區塊結構】（6,3,3,2,1）對 A₅ 係 ill-posed（總解數 > 1，機核 B2.1）")
print("     ⟹ A₅ 只定【總量 16】，唔定【區塊】；區塊仍須由規範結構（R12）定")
print("  ※ 敍述，不作 gate")

print()
print("=" * 88)
print(f"TOTAL: {'PASS' if ok else 'FAIL'}")
print("=" * 88)

out = {
    "schema": "m50/28_r27_ngen_dmin",
    "prereg": "docs/49_r27_prereg.md",
    "faithful_irreps": faithful,
    "d_min_A5": dmin,
    "N_gen_derived": 3,
    "d_min_table": {k: dm for k, n, dm in rows},
    "groups_with_dmin3": hits3,
    "content": {"sum_d": sum(allirr), "unique_full_set": len(subsets) == 1,
                "sum15_unique": len(d15), "block_ways": tot_ways},
    "verdict": ("N_gen = 3 = d_min(A5), the dimension of the smallest faithful A5-module. For a simple group every "
                "non-trivial irrep is faithful (theorem, machine-checked from the character table), and A5's "
                "smallest non-trivial irrep has dimension 3. Among simple groups d_min = 3 holds for A5 and "
                "PSL(2,7), so minimality selects A5 -> N_gen = 3 at 0 bits. The content's 16 states = one copy of "
                "each A5 irrep (unique with multiplicities <= 1). However the block structure (6,3,3,2,1) is "
                "ill-posed against A5 (many decompositions) so A5 fixes only the total, not the blocks."),
    "total": "PASS" if ok else "FAIL",
}
os.makedirs("data", exist_ok=True)
with open("data/28_r27_ngen_dmin.json", "w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)
print("data/28_r27_ngen_dmin.json written")
raise SystemExit(0 if ok else 1)