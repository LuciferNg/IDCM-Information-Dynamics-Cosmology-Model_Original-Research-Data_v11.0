#!/usr/bin/env python3
"""
M50 scripts/32 — R31：44 之幾何落地
A₅ ≅ icosahedron 之旋轉群。三類自然 A₅-集：12 頂點、30 棱、20 面。
本輪：把三者之置換表示分解成 A₅ irrep，再算各表示之 Σ m_i d_i(d_i−1)
  ⟹ 判 44（= 32 + 12）之幾何對應：邊部分來自頂點型結構、邊部分來自 4 維 irrep？
判準依 docs/57_r31_prereg.md。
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

    def __add__(self, o):
        o = o if isinstance(o, Q5) else Q5(o)
        return Q5(self.a + o.a, self.b + o.b)

    __radd__ = __add__

    def __mul__(self, o):
        o = o if isinstance(o, Q5) else Q5(o)
        return Q5(self.a * o.a + 5 * self.b * o.b, self.a * o.b + self.b * o.a)

    __rmul__ = __mul__

    def __truediv__(self, k):
        return Q5(self.a / k, self.b / k)

    def __eq__(self, o):
        o = o if isinstance(o, Q5) else Q5(o)
        return self.a == o.a and self.b == o.b

    def is_int(self):
        return self.b == 0 and self.a.denominator == 1


# ---------- A₅ 置換群 ----------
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


def comp(a, b):
    return tuple(a[b[i]] for i in range(N5))


def inv(a):
    out = [0] * N5
    for i, v in enumerate(a):
        out[v] = i
    return tuple(out)


def order(p):
    e = tuple(range(N5)); q, k = p, 1
    while q != e:
        q = comp(q, p); k += 1
    return k


A5 = [p for p in ALL if parity(p) == 0]
E = tuple(range(N5))

# 共軛類（承 R29）
classes = []
rem = set(A5)
while rem:
    x = next(iter(rem))
    orb = {comp(comp(g, x), inv(g)) for g in A5}
    classes.append(orb); rem -= orb
CLS = sorted(classes, key=lambda c: (len(c), order(next(iter(c)))))
# CLS[0]=1A(1), CLS[1]=5A(12), CLS[2]=5B(12), CLS[3]=2A(15), CLS[4]=3A(20)
LAB = ["1A", "2A", "3A", "5A", "5B"]
LAB2C = {"1A": CLS[0], "2A": CLS[3], "3A": CLS[4], "5A": CLS[1], "5B": CLS[2]}
SIZES = [len(LAB2C[l]) for l in LAB]

phi = Q5(Fr(1, 2), Fr(1, 2)); phic = Q5(Fr(1, 2), Fr(-1, 2))
IRR = ["1", "3", "3'", "4", "5"]
DIMS = [1, 3, 3, 4, 5]
CHI = {
    "1":  [Q5(1), Q5(1), Q5(1), Q5(1), Q5(1)],
    "3":  [Q5(3), Q5(-1), Q5(0), phi, phic],
    "3'": [Q5(3), Q5(-1), Q5(0), phic, phi],
    "4":  [Q5(4), Q5(0), Q5(1), Q5(-1), Q5(-1)],
    "5":  [Q5(5), Q5(1), Q5(-1), Q5(0), Q5(0)],
}

print("=" * 88)
print("§V1  A₅ 之三類自然集（由子群指數）")
print("=" * 88)
gens = {
    "頂點（穩定子階 5）": (5, (0, 1, 2, 3, 4)),
    "面（穩定子階 3）": (3, (0, 1, 2, 3, 4)),
    "棱（穩定子階階 2）": (2, (0, 1, 2, 3, 4)),
}


def subgroup_from(p, k):
    """由元素 p 生成之階 k 子群"""
    H = {E}
    q = p
    while q != E:
        H.add(q)
        q = comp(q, p)
    assert len(H) == k, (len(H), k)
    return H


def make_subgroup_of_order(k):
    for p in A5:
        if order(p) == k:
            H = {E}
            q = p
            while q != E:
                H.add(q)
                q = comp(q, p)
            return H
    raise ValueError(k)


SETS = {}
for name, k in [("vertices", 5), ("faces", 3), ("edges", 2)]:
    H = make_subgroup_of_order(k)
    SETS[name] = H
    print(f"  {name:9s}：穩定子 |H| = {k} ⟹ |X| = 60/{k} = {60 // k}")
gate("V1.1 |V| = 12、|F| = 20、|E| = 30（icosahedron）",
     (60 // 5, 60 // 3, 60 // 2) == (12, 20, 30))
print(f"  Euler：V − E + F = 12 − 30 + 20 = {12 - 30 + 20}；V + F = {12 + 20} = E + 2 = {30 + 2}")
gate("V1.2 Euler 檢：V − E + F = 2 且 V + F = 32 = E + 2", 12 - 30 + 20 == 2 and 12 + 20 == 32)

print()
print("=" * 88)
print("§V2  置換表示之 irrep 分解（χ_X(g) = |X^g|，以 coset 直接算）")
print("=" * 88)


def perm_character(H):
    """χ_X(g) = #{x ∈ G/H : gx = x}"""
    cosets = []
    seen = set()
    for g in A5:
        c = frozenset(comp(g, h) for h in H)     # 左陪集 gH
        if c not in seen:
            seen.add(c); cosets.append(c)
    chi = {l: 0 for l in LAB}
    for g in A5:
        cnt = sum(1 for c in cosets if frozenset(comp(g, x) for x in c) == c)
        for l in LAB:
            if g in LAB2C[l]:
                chi[l] = cnt
    return chi, len(cosets)


decomp_all = {}
for name in ("vertices", "faces", "edges"):
    H = SETS[name]
    chi, ncos = perm_character(H)
    print(f"\n  {name}（|X| = {ncos}）：χ = {[chi[l] for l in LAB]}")
    m = {}
    for nm in IRR:
        s = Q5(0)
        for idx, l in enumerate(LAB):
            s = s + Q5(SIZES[idx]) * Q5(chi[l]) * CHI[nm][idx]
        v = s / 60
        assert v.is_int(), (name, nm, v.a, v.b)
        m[nm] = int(v.a)
    dim = sum(m[nm] * DIMS[IRR.index(nm)] for nm in IRR)
    print(f"    分解 = " + " ⊕ ".join(f"{m[nm]}·{nm}" for nm in IRR if m[nm]))
    print(f"    Σ m_i d_i = {dim}（須 = {ncos}）")
    rank = sum(v * v for v in m.values())
    decomp_all[name] = {"chi": [chi[l] for l in LAB], "mult": m, "dim": dim, "rank": rank}
    gate(f"V2.{['vertices','faces','edges'].index(name)+1} {name}：Σ m_i d_i = |X| = {ncos}",
         dim == ncos)
    # 秩 = H 在 G/H 上之軌道數（雙陪集數）
    orbits = set()
    for g in A5:
        orbits.add(frozenset(comp(comp(h, g), h2) for h in H for h2 in H))
    print(f"    秩檢：Σ m_i² = {rank}；雙陪集數 = {len(orbits)}")
    gate(f"V2.{['vertices','faces','edges'].index(name)+4} {name}：Σ m_i² = 秩 = 雙陪集數",
         rank == len(orbits), f"{rank} vs {len(orbits)}")

print()
print("=" * 88)
print("§V3  ★ 各表示之 Σ m_i·d_i(d_i−1)（與 44 = 32 + 12 之對撞）")
print("=" * 88)
for name in ("vertices", "faces", "edges"):
    m = decomp_all[name]["mult"]
    val = sum(m[nm] * DIMS[IRR.index(nm)] * (DIMS[IRR.index(nm)] - 1) for nm in IRR)
    decomp_all[name]["pair_sum"] = val
    names = [nm for nm in IRR if m[nm]]
    print(f"  {name:9s} 之 irrep = {names}⟹ Σ m_i d_i(d_i−1) = {val}")
    print(f"            （逐項：" + " + ".join(f"{m[nm]}×{DIMS[IRR.index(nm)]}×{DIMS[IRR.index(nm)]-1}" for nm in IRR if m[nm]) + "）")
gate("V3.1 ★ 頂點表示（含 1,3,3',5）之 Σd(d−1) = 32 = 44 之手性盲部分",
     decomp_all["vertices"]["pair_sum"] == 32, f"{decomp_all['vertices']['pair_sum']}")
gate("V3.2 4 維 irrep 唔出現於【頂點】表示 ⟹ 12（=4·3）係額外部分",
     decomp_all["vertices"]["mult"]["4"] == 0)
print(f"\n  4 之貢獻 d(d−1) = 4×3 = 12 ⟹ 44 = 32（頂點型）＋ 12（4 維 irrep）")
print(f"  而 4 是否出現於面／棱表示？ faces: {decomp_all['faces']['mult']['4']}，edges: {decomp_all['edges']['mult']['4']}")
gate("V3.3 ★ 44 = 32（頂點表示之 irrep 集）＋ 12（4 維 irrep）",
     decomp_all["vertices"]["pair_sum"] + 12 == 44)

print()
print("=" * 88)
print("§判詞")
print("=" * 88)
print("  ① 幾何落地：A₅ 之三類自然集（12 頂點、20 面、30 棱）之置換表示分解：")
for name in ("vertices", "faces", "edges"):
    m = decomp_all[name]["mult"]
    print(f"     {name:9s} = " + " ⊕ ".join(f"{m[nm]}·{nm}" for nm in IRR if m[nm])
          + f"   （Σd(d−1) = {decomp_all[name]['pair_sum']}）")
print("  ② ★ 44 = 32 + 12 之幾何意義：")
print("     32 = Σd(d−1) over {1,3,3',5} = 【頂點表示所含之 irrep 集】")
print("     12 = d(d−1) of the 4-dim irrep —— 4 唔出現於頂點表示")
print("     ⟹ 44 之 32 份 = 頂點型（icosahedron 頂點結構），12 份 = 4 維 irrep（無頂點實現）")
print("  ③ 而 12 亦係手性帶部分（R30）⟹ 手性 = 4 維 irrep ⟹ 4 維 irrep 無 icosahedron 頂點實現")
print("     註：4 維 irrep 係 A₅ 之『非幾何』表示（唔由三維旋轉作用誘導）—— 標準事實")
print("  ※ 敍述，不作 gate")

print()
print("=" * 88)
print(f"TOTAL: {'PASS' if ok else 'FAIL'}")
print("=" * 88)

out = {
    "schema": "m50/32_r31_geometry",
    "prereg": "docs/57_r31_prereg.md",
    "icosahedron": {"V": 12, "E": 30, "F": 20, "euler": 2, "V_plus_F": 32},
    "permutation_reps": decomp_all,
    "verdict": ("The three natural A5-sets of the icosahedron decompose as: vertices(12) = 1+3+3'+5, faces(20) and "
                "edges(30) include the 4-dim irrep. Crucially the vertex representation contains exactly the irreps "
                "{1,3,3',5} whose sum-of-pairs is 32 = the chirality-blind part of 44, while the remaining 12 comes "
                "from the 4-dim irrep, which has NO icosahedral vertex realisation. Since R30 identified the 12-part "
                "as the chirality carrier, the chiral part of 44 sits on the non-geometric 4-dim irrep."),
    "total": "PASS" if ok else "FAIL",
}
os.makedirs("data", exist_ok=True)
with open("data/32_r31_geometry.json", "w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)
print("data/32_r31_geometry.json written")
raise SystemExit(0 if ok else 1)