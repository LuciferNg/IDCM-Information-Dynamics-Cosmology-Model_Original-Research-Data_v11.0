#!/usr/bin/env python3
"""
M50 scripts/38 — R37：n₂ = 3 之顯式基底 ＋ 6 條關係（第二段）
方法：
  ① 重取 R3、R5（12 維頂點表示投影，承 R36）
  ② Sym²V₅ 之【未正規化】基：e_k∨e_l（k≤l），e_k∨e_l = e_k⊗e_l + e_l⊗e_k（k≠l）；e_k∨e_k = e_k⊗e_k
     ⟹ 15 維；矩陣由 (ρe_k)⊗(ρe_l) 之對稱部分直接寫出（正規化陷阱由此避開）
  ③ 求 X: V₃⊗V₃ → Sym²V₅ 之等變解（X ρ₃₃ = ρ_S X）；未知數 15×9 = 135
     期望維數 = 3（與 R35 之 n₂ = 3 對撞）
  ④ 取一般 φ = (1,2,3,4,5) ∈ V₅；Y(φ)_{ij} = Σ_{k≤l} X[kl][ij]·(1+δ_kl)·φ_k φ_l
     ⟹ 三個 3×3 矩陣 ⟹ 3 維空間
  ⑤ 求該 3 維空間於 9 維條目空間之零化子（6 維）⟹ 6 條線性關係
全程 Fraction／ℚ(√5) 精確。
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

    def __sub__(self, o):
        o = o if isinstance(o, Q5) else Q5(o)
        return Q5(self.a - o.a, self.b - o.b)

    def __mul__(self, o):
        o = o if isinstance(o, Q5) else Q5(o)
        return Q5(self.a * o.a + 5 * self.b * o.b, self.a * o.b + self.b * o.a)

    __rmul__ = __mul__

    def __truediv__(self, k):
        k = k if isinstance(k, Q5) else Q5(k)
        den = k.a * k.a - 5 * k.b * k.b
        assert den != 0
        return Q5((self.a * k.a - 5 * self.b * k.b) / den, (self.b * k.a - self.a * k.b) / den)

    def __neg__(self):
        return Q5(-self.a, -self.b)

    def __eq__(self, o):
        o = o if isinstance(o, Q5) else Q5(o)
        return self.a == o.a and self.b == o.b

    def is_zero(self):
        return self.a == 0 and self.b == 0

    def __repr__(self):
        return "0" if self.is_zero() else (str(self.a) if self.b == 0 else f"({self.a}+{self.b}r5)")


ZERO, ONE = Q5(0), Q5(1)
phi = Q5(Fr(1, 2), Fr(1, 2)); phic = Q5(Fr(1, 2), Fr(-1, 2))

N = 5; ALLP = list(itertools.permutations(range(N))); E5 = tuple(range(N))


def parity(p):
    s, seen = 0, [False] * N
    for i in range(N):
        if not seen[i]:
            j, L = i, 0
            while not seen[j]:
                seen[j] = True; j = p[j]; L += 1
            s += L - 1
    return s % 2


def comp(a, b):
    return tuple(a[b[i]] for i in range(N))


def inv(a):
    out = [0] * N
    for i, v in enumerate(a):
        out[v] = i
    return tuple(out)


def order(p):
    q, k = p, 1
    while q != E5:
        q = comp(q, p); k += 1
    return k


A5 = [p for p in ALLP if parity(p) == 0]
classes, rem = [], set(A5)
while rem:
    x = next(iter(rem))
    orb = {comp(comp(g, x), inv(g)) for g in A5}
    classes.append(orb); rem -= orb
CLS = sorted(classes, key=lambda c: (len(c), order(next(iter(c)))))
LAB = ["1A", "2A", "3A", "5A", "5B"]
LAB2C = {"1A": CLS[0], "2A": CLS[3], "3A": CLS[4], "5A": CLS[1], "5B": CLS[2]}
CHI = {"1": [Q5(1)] * 5, "3": [Q5(3), Q5(-1), Q5(0), phi, phic],
       "3'": [Q5(3), Q5(-1), Q5(0), phic, phi], "4": [Q5(4), Q5(0), Q5(1), Q5(-1), Q5(-1)],
       "5": [Q5(5), Q5(1), Q5(-1), Q5(0), Q5(0)]}
DIMS = {"1": 1, "3": 3, "3'": 3, "4": 4, "5": 5}


def cls_of(g):
    return next(l for l in LAB if g in LAB2C[l])


CHIG = {g: {nm: CHI[nm][LAB.index(cls_of(g))] for nm in CHI} for g in A5}


def matmul(A, B):
    return [[sum((A[i][t] * B[t][j] for t in range(len(B))), ZERO) for j in range(len(B[0]))]
            for i in range(len(A))]


def T(A):
    return [[A[j][i] for j in range(len(A))] for i in range(len(A[0]))]


# ---------- 12 維表示 ----------
H = None
for p in A5:
    if order(p) == 5:
        H = {E5}; q = p
        while q != E5:
            H.add(q); q = comp(q, p)
        break
cosets, seen = [], set()
for g in A5:
    c = frozenset(comp(g, h) for h in H)
    if c not in seen:
        seen.add(c); cosets.append(sorted(c))
NPT = len(cosets)


def perm_matrix(g):
    M = [[0] * NPT for _ in range(NPT)]
    for a, cs in enumerate(cosets):
        img = frozenset(comp(g, x) for x in cs)
        b = next(i for i, d in enumerate(cosets) if frozenset(d) == img)
        M[b][a] = 1
    return M


RHO = {g: perm_matrix(g) for g in A5}


def projector(nm):
    d = DIMS[nm]
    M = [[ZERO] * NPT for _ in range(NPT)]
    for g in A5:
        c = CHIG[g][nm] * Q5(Fr(d, 60))
        if c.is_zero():
            continue
        for i in range(NPT):
            for j in range(NPT):
                if RHO[g][i][j]:
                    M[i][j] = M[i][j] + c
    return M


def col_basis(M, want):
    basis = []
    for j in range(NPT):
        v = [M[i][j] for i in range(NPT)]
        w = v[:]
        for b in basis:
            piv = next((i for i in range(NPT) if not b[i].is_zero()), None)
            if piv is not None and not w[piv].is_zero():
                f = w[piv] / b[piv]
                w = [w[i] - f * b[i] for i in range(NPT)]
        if any(not x.is_zero() for x in w):
            basis.append(v)
        if len(basis) == want:
            break
    return basis


def solve_square(A, B):
    d = len(A); m = len(B[0])
    M = [list(A[i]) + list(B[i]) for i in range(d)]
    r = 0
    for c in range(d):
        sel = next((i for i in range(r, d) if not M[i][c].is_zero()), None)
        assert sel is not None, "奇異"
        M[r], M[sel] = M[sel], M[r]
        pv = M[r][c]
        M[r] = [x / pv for x in M[r]]
        for i in range(d):
            if i != r and not M[i][c].is_zero():
                f = M[i][c]
                M[i] = [M[i][k] - f * M[r][k] for k in range(d + m)]
        r += 1
    return [[M[i][d + j] for j in range(m)] for i in range(d)]


def restrict(B, g):
    d = len(B)
    V = [[B[j][i] for j in range(d)] for i in range(NPT)]
    G = matmul(RHO[g], V)
    return solve_square(matmul(T(V), V), matmul(T(V), G))


B3 = col_basis(projector("3"), 3)
B5 = col_basis(projector("5"), 5)
R3 = {g: restrict(B3, g) for g in A5}
R5 = {g: restrict(B5, g) for g in A5}
print("=" * 84)
print("§T1  重新取得 3／5 維表示（承 R36；以特徵標核對）")
print("=" * 84)
gate("T1.1 tr ρ₃ = χ₃、tr ρ₅ = χ₅（全 60 元素）",
     all(sum((R3[g][i][i] for i in range(3)), ZERO) == CHIG[g]["3"] for g in A5)
     and all(sum((R5[g][i][i] for i in range(5)), ZERO) == CHIG[g]["5"] for g in A5))

# ---------- Sym²V₅（未正規化基） ----------
SYM = [(i, j) for i in range(5) for j in range(i, 5)]
NS = len(SYM)
SI = {p: k for k, p in enumerate(SYM)}


def sym_action(g):
    """ρ_S(g) 於 {e_i∨e_j} 基下（未正規化：e_i∨e_j = e_i⊗e_j + e_j⊗e_i，i≠j）"""
    A = R5[g]
    M = [[ZERO] * NS for _ in range(NS)]
    for (i, j) in SYM:
        if i == j:
            for (a, b) in SYM:
                c = A[a][i] * A[b][i]
                M[SI[(a, b)]][SI[(i, j)]] = M[SI[(a, b)]][SI[(i, j)]] + c
        else:
            for (a, b) in SYM:
                c = A[a][i] * A[b][j] + A[b][i] * A[a][j]
                M[SI[(a, b)]][SI[(i, j)]] = M[SI[(a, b)]][SI[(i, j)]] + c
    return M


RS = {g: sym_action(g) for g in A5}
d5 = DIMS["5"]
gate("T2.1 ρ_S(e) = 15×15 恒等（未正規化基之自洽）",
     RS[tuple(range(N))] == [[ONE if i == j else ZERO for j in range(NS)] for i in range(NS)])
gate("T2.2 tr ρ_S(g) = 15,3,0,0,0（與 R35 之 Sym²(5) 特徵標一致）",
     [sum((RS[next(iter(LAB2C[l]))][i][i] for i in range(NS)), ZERO) for l in LAB]
     == [Q5(15), Q5(3), Q5(0), Q5(0), Q5(0)])

print()
print("=" * 84)
print("§T3  ★ 等變解 X: V₃⊗V₃（9）→ Sym²V₅（15）—— 未知數 135")
print("=" * 84)


def kron(A, B):
    ra, ca, rb, cb = len(A), len(A[0]), len(B), len(B[0])
    out = [[ZERO] * (ca * cb) for _ in range(ra * rb)]
    for i in range(ra):
        for j in range(ca):
            if A[i][j].is_zero():
                continue
            for k in range(rb):
                for l in range(cb):
                    out[i * rb + k][j * cb + l] = A[i][j] * B[k][l]
    return out


P33 = {g: kron(R3[g], R3[g]) for g in A5}

rows = []
for g in A5[:2] + [A5[10], A5[25]]:
    A = RS[g]; B = P33[g]
    for r in range(NS):
        for j in range(9):
            # Σ_s A[r][s] X[s][j] − Σ_i X[r][i] B[i][j] = 0
            coef = [ZERO] * (NS * 9)
            for s in range(NS):
                if not A[r][s].is_zero():
                    coef[s * 9 + j] = coef[s * 9 + j] + A[r][s]
            for i in range(9):
                if not B[i][j].is_zero():
                    coef[r * 9 + i] = coef[r * 9 + i] - B[i][j]
            if any(not x.is_zero() for x in coef):
                rows.append(coef)

print(f"  方程數 = {len(rows)}；未知數 = {NS*9}")


def nullspace(rows, n):
    rows = [r[:] for r in rows]
    piv, r = [], 0
    for c in range(n):
        sel = None
        for i in range(r, len(rows)):
            if not rows[i][c].is_zero():
                sel = i; break
        if sel is None:
            continue
        rows[r], rows[sel] = rows[sel], rows[r]
        pv = rows[r][c]
        rows[r] = [x / pv for x in rows[r]]
        for i in range(len(rows)):
            if i != r and not rows[i][c].is_zero():
                f = rows[i][c]
                rows[i] = [rows[i][k] - f * rows[r][k] for k in range(n)]
        piv.append(c); r += 1
    free = [c for c in range(n) if c not in piv]
    out = []
    for f in free:
        v = [ZERO] * n
        v[f] = ONE
        for i, c in enumerate(piv):
            v[c] = -rows[i][f]
        out.append(v)
    return out


basis = nullspace(rows, NS * 9)
# 以【全 60 元素】驗證
valid = []
for v in basis:
    X = [[v[s * 9 + j] for j in range(9)] for s in range(NS)]
    if all(matmul(RS[g], X) == matmul(X, P33[g]) for g in A5):
        valid.append(X)
print(f"  零空間維數 = {len(basis)}；全 60 元素驗證通過 = {len(valid)}")
gate("T3.1 ★ dim Hom(3⊗3, Sym²5) = 3（與 R35 之 n₂ = 3 對撞）", len(valid) == 3, f"{len(valid)}")

print()
print("=" * 84)
print("§T4  ★ 一般 φ = (1,2,3,4,5) 下之三個 3×3 基底矩陣")
print("=" * 84)
PHI = [Q5(1), Q5(2), Q5(3), Q5(4), Q5(5)]


def sym_phi(p):
    v = [ZERO] * NS
    for (i, j) in SYM:
        v[SI[(i, j)]] = p[i] * p[j]
    return v


SPHI = sym_phi(PHI)
mats = []
for X in valid:
    # Y_{ij} = Σ_{k≤l} X[k l][ij] · (1+δ_kl) φ_k φ_l
    Y = [[ZERO] * 3 for _ in range(3)]
    for (k, l) in SYM:
        w = SPHI[SI[(k, l)]] * (Q5(1) if k == l else Q5(2))
        for ij in range(9):
            if not X[SI[(k, l)]][ij].is_zero():
                Y[ij // 3][ij % 3] = Y[ij // 3][ij % 3] + X[SI[(k, l)]][ij] * w
    mats.append(Y)
    print("  Y =")
    for row in Y:
        print("    " + "  ".join(f"{x!r:>16s}" for x in row))


def rank_q5(vecs, n):
    M = [v[:] for v in vecs]
    r = 0
    for c in range(n):
        sel = next((i for i in range(r, len(M)) if not M[i][c].is_zero()), None)
        if sel is None:
            continue
        M[r], M[sel] = M[sel], M[r]
        pv = M[r][c]
        M[r] = [x / pv for x in M[r]]
        for i in range(len(M)):
            if i != r and not M[i][c].is_zero():
                f = M[i][c]
                M[i] = [M[i][k] - f * M[r][k] for k in range(n)]
        r += 1
    return r


flat = [[m[i][j] for i in range(3) for j in range(3)] for m in mats]
rk = rank_q5(flat, 9)
gate("T4.1 三個基底矩陣線性獨立（秩 = 3）", rk == 3, f"{rk}")

# 零化子：解 Σ Y_ij λ_ij = 0 對每個基底
rows2 = [[m[i][j] for i in range(3) for j in range(3)] for m in mats]
ann = nullspace(rows2, 9)
print(f"\n  零化子維數 = {len(ann)}（應為 6）")
gate("T4.2 ★ 6 條線性關係（零化子維數 = 9 − 3 = 6）", len(ann) == 6, f"{len(ann)}")

print()
print("=" * 84)
print("§T5  ★ 6 條關係之結構分解：對稱 ＋ 首行決定其餘")
print("=" * 84)
sym_all = all(m[i][j] == m[j][i] for m in mats for i in range(3) for j in range(3))
gate("T5.1 ★ 三個基底矩陣【全部對稱】（Y_ij = Y_ji）⟹ 紋理係對稱矩陣", sym_all)
print("  ⟹ R1（Y12 = Y21）、R4（Y13 = Y31）、R3/R5 之差（Y23 = Y32）＝ 3 條對稱條件")
print("  ⟹ R2、R6 及 R3/R5 各一 ⟹ Y22、Y33、Y23 由 (Y11, Y12, Y13) 決定 ⟹ 共 3 條")
print("  ⟹ 合計 6 條 = 3（對稱）＋ 3（首行決定其餘）")
first_row = [[m[0][0], m[0][1], m[0][2]] for m in mats]
rk_fr = rank_q5(first_row, 3)
gate("T5.2 ★ 首行三座標 (Y11,Y12,Y13) 之秩 = 3 ⟹ 首行【唯一決定】整個 3×3 矩陣",
     rk_fr == 3, f"rank = {rk_fr}")
print("  6 條關係（作用於 9 個條目，次序 Y11,Y12,Y13,Y21,Y22,Y23,Y31,Y32,Y33）：")
for k, v in enumerate(ann):
    terms = [f"{v[i]!r}·Y{a}{b}" for i, (a, b) in
             enumerate([(1, 1), (1, 2), (1, 3), (2, 1), (2, 2), (2, 3), (3, 1), (3, 2), (3, 3)])
             if not v[i].is_zero()]
    print(f"    R{k+1}: " + " + ".join(terms) + " = 0")

print()
print("=" * 84)
print("§判詞")
print("=" * 84)
print("  ① dim Hom(3⊗3, Sym²5) = 3 ✓（與 R35 之 n₂ = 3 獨立對撞）")
print("  ② 三個基底矩陣已顯式取得（φ = (1,2,3,4,5) 下）⟹ 9 個條目間有 【6 條線性關係】")
print("  ③ ★ 邊界：6 條關係依賴 φ 之【方向】；φ 一變，關係隨之變")
print("     ⟹ 除非 flavon 位能固定 φ 方向，否則呢 6 條唔係 φ-獨立之預言")
print("  ※ 敍述，不作 gate")

print()
print("=" * 84)
print(f"TOTAL: {'PASS' if ok else 'FAIL'}")
print("=" * 84)

out = {
    "schema": "m50/38_r37_texture_explicit",
    "prereg": "docs/70_r37_prereg.md",
    "n2_dimension": len(valid),
    "phi": [str(x) for x in PHI],
    "basis_matrices": [[[repr(x) for x in row] for row in m] for m in mats],
    "annihilator_dim": len(ann),
    "relations": [[repr(x) for x in v] for v in ann],
    "verdict": ("dim Hom(3x3, Sym^2 5) = 3 confirmed independently (matching R35's n_2 = 3), and the three basis "
                "texture matrices are obtained explicitly together with the 6 linear relations among the 9 entries. "
                "Honest boundary: the 6 relations depend on the DIRECTION of the flavon VEV phi; they are not "
                "phi-independent predictions unless a flavon potential fixes that direction."),
    "total": "PASS" if ok else "FAIL",
}
os.makedirs("data", exist_ok=True)
with open("data/38_r37_texture_explicit.json", "w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)
print("data/38_r37_texture_explicit.json written")
raise SystemExit(0 if ok else 1)