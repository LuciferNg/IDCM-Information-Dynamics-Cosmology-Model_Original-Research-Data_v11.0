#!/usr/bin/env python3
"""M65 shared library — A5 = icosahedral rotation group, exact rational V5, invariant theory.

用途：01_r1_charge.py / 02_r2_lambda_mix.py / 03_r3_sector_count.py 共用。
全程 Fraction 精確（無浮點；只有顯示用 float）。
約定：ρ₅ 由 12-coset 置換表示（A5 / <5-cycle>，= 頂點表示 12 = 1⊕3⊕3'⊕5）之
     V5-isotypic 投影取得；Sym^k 作用一律 pushforward（C → C∘ρ，即 y_i = Σ_a R[i][a] x_a）。
"""
from fractions import Fraction as Fr
import itertools


# ---------------------------------------------------------------- group
def parity(p):
    n = len(p)
    inv = 0
    for i in range(n):
        for j in range(i + 1, n):
            if p[i] > p[j]:
                inv += 1
    return inv % 2


A5 = [p for p in itertools.permutations(range(5)) if parity(p) == 0]
ID = (0, 1, 2, 3, 4)


def mul(p, q):
    return tuple(p[q[i]] for i in range(5))


def inv(p):
    r = [0] * 5
    for i, v in enumerate(p):
        r[v] = i
    return tuple(r)


def order(p):
    k, x = 1, p
    while x != ID:
        x = mul(x, p)
        k += 1
    return k


CHI5 = {1: 5, 2: 1, 3: -1, 5: 0}


def chi5(g):
    return CHI5[order(g)]


# ---------------------------------------------------------------- rational linear algebra
def rref(mat):
    A = [[Fr(x) for x in row] for row in mat]
    rows, cols = len(A), len(A[0])
    pivots = []
    r = 0
    for cc in range(cols):
        piv = None
        for rr in range(r, rows):
            if A[rr][cc] != 0:
                piv = rr
                break
        if piv is None:
            continue
        A[r], A[piv] = A[piv], A[r]
        pv = A[r][cc]
        A[r] = [x / pv for x in A[r]]
        for rr in range(rows):
            if rr != r and A[rr][cc] != 0:
                f = A[rr][cc]
                A[rr] = [a - f * b for a, b in zip(A[rr], A[r])]
        pivots.append(cc)
        r += 1
        if r == rows:
            break
    return A, pivots


def rank(mat):
    return len(rref(mat)[1])


def nullspace(mat):
    A, piv = rref(mat)
    cols = len(mat[0])
    free = [j for j in range(cols) if j not in piv]
    basis = []
    for f in free:
        v = [Fr(0)] * cols
        v[f] = Fr(1)
        for i, pc in enumerate(piv):
            v[pc] = -A[i][f]
        basis.append(v)
    return basis


# ---------------------------------------------------------------- V5 representation
def build_rho5():
    c = (1, 2, 3, 4, 0)
    H = {ID}
    x = ID
    for _ in range(4):
        x = mul(c, x)
        H.add(x)
    cosets, idx = [], {}
    for g in A5:
        s = frozenset(mul(g, h) for h in H)
        if s not in idx:
            idx[s] = len(cosets)
            cosets.append(s)
    coset_of = {}
    for i, s in enumerate(cosets):
        for y in s:
            coset_of[y] = i
    PM = {}
    for g in A5:
        M = [[0] * 12 for _ in range(12)]
        for j, s in enumerate(cosets):
            y = mul(g, next(iter(s)))
            M[coset_of[y]][j] = 1
        PM[g] = M
    # projector (×12): sum_g chi5(g) P(g)
    M = [[0] * 12 for _ in range(12)]
    for g in A5:
        w = chi5(g)
        if w:
            P = PM[g]
            for i in range(12):
                for j in range(12):
                    if P[i][j]:
                        M[i][j] += w
    cols = [[M[i][j] for i in range(12)] for j in range(12)]
    basis = []
    for v in cols:
        test = [[Fr(x) for x in b] for b in basis] + [[Fr(x) for x in v]]
        if rank(test) > len(basis):
            basis.append(v)
    B = [[Fr(basis[j][i]) for j in range(len(basis))] for i in range(12)]

    def solve(y):
        aug = [[B[i][j] for j in range(len(basis))] + [Fr(y[i])] for i in range(12)]
        A, piv = rref(aug)
        for row in A:
            if all(row[j] == 0 for j in range(len(basis))) and row[-1] != 0:
                return None
        sol = [Fr(0)] * len(basis)
        for i, pc in enumerate(piv):
            if pc < len(basis):
                sol[pc] = A[i][-1]
        return sol

    RHO = {}
    for g in A5:
        P = PM[g]
        mat = [[Fr(0)] * len(basis) for _ in range(len(basis))]
        for j in range(len(basis)):
            y = [sum(P[i][k] * basis[j][k] for k in range(12)) for i in range(12)]
            s = solve(y)
            if s is None:
                raise RuntimeError("basis not invariant")
            for i in range(len(basis)):
                mat[i][j] = s[i]
        RHO[g] = mat
    return RHO, len(basis)


def matmul(A, B):
    n = len(A)
    return [[sum(A[i][k] * B[k][j] for k in range(n)) for j in range(n)] for i in range(n)]


def matpow(A, k):
    n = len(A)
    R = [[Fr(1) if i == j else Fr(0) for j in range(n)] for i in range(n)]
    for _ in range(k):
        R = matmul(R, A)
    return R


def tr(A):
    return sum(A[i][i] for i in range(len(A)))


# ---------------------------------------------------------------- symmetric powers
def sym_char(a, g, RHO):
    p = {k: tr(matpow(RHO[g], k)) for k in range(1, 5)}
    if a == 0:
        return Fr(1)
    if a == 1:
        return p[1]
    if a == 2:
        return (p[1] ** 2 + p[2]) / 2
    if a == 3:
        return (p[1] ** 3 + 3 * p[1] * p[2] + 2 * p[3]) / 6
    if a == 4:
        return (p[1] ** 4 + 6 * p[1] ** 2 * p[2] + 3 * p[2] ** 2 + 8 * p[1] * p[3] + 6 * p[4]) / 24
    raise ValueError(a)


def dim_inv(a, b, RHO):
    s = sum(sym_char(a, g, RHO) * sym_char(b, g, RHO) for g in A5)
    assert s % 60 == 0
    return s // 60


MONS3 = [(i, j, k) for i in range(5) for j in range(i, 5) for k in range(j, 5)]
MIDX3 = {m: n for n, m in enumerate(MONS3)}


def invariant_cubics(RHO):
    """basis of A5-invariant cubic forms on V5 (pushforward convention)"""
    S = [[Fr(0)] * 35 for _ in range(35)]
    for g in A5:
        R = RHO[g]
        M = [[Fr(0)] * 35 for _ in range(35)]
        for n, (i, j, k) in enumerate(MONS3):
            for a in range(5):
                ra = R[i][a]
                if ra == 0:
                    continue
                for b in range(5):
                    rb = R[j][b]
                    if rb == 0:
                        continue
                    for c in range(5):
                        rc = R[k][c]
                        if rc == 0:
                            continue
                        M[MIDX3[tuple(sorted((a, b, c)))]][n] += ra * rb * rc
        for i in range(35):
            for j in range(35):
                S[i][j] += M[i][j]
    S = [[x / 60 for x in row] for row in S]
    return nullspace([[S[i][j] - (1 if i == j else 0) for j in range(35)] for i in range(35)])


def eval_cubic(basis, v):
    out = []
    for b in basis:
        s = Fr(0)
        for n, (i, j, k) in enumerate(MONS3):
            if b[n]:
                s += b[n] * v[i] * v[j] * v[k]
        out.append(s)
    return out


def mv(RHO, g, v):
    R = RHO[g]
    return tuple(sum(R[i][j] * v[j] for j in range(5)) for i in range(5))


def orbit(RHO, v):
    return {mv(RHO, g, v) for g in A5}


def fixed_vec(RHO, g):
    return nullspace([[RHO[g][i][j] - (1 if i == j else 0) for j in range(5)] for i in range(5)])


def d3_fixed_vec(RHO):
    """fixed vector of an order-6 subgroup (D3 = S3 inside A5); 10 such subgroups"""
    def subgroup(gens):
        H = {ID}
        fr = [ID]
        while fr:
            x = fr.pop()
            for gg in gens:
                y = mul(x, gg)
                if y not in H:
                    H.add(y)
                    fr.append(y)
        return H

    subs = set()
    for g in A5:
        if order(g) == 3:
            for t in A5:
                if order(t) == 2 and mul(mul(t, g), inv(t)) == inv(g):
                    H = subgroup([g, t])
                    if len(H) == 6:
                        subs.add(frozenset(H))
    H = next(iter(subs))
    acc = [Fr(0)] * 5
    for h in H:
        for i in range(5):
            acc[i] += RHO[h][i][0]
    return [x / 6 for x in acc], len(subs)
