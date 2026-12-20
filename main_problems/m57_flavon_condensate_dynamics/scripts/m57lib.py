#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
m57lib — M57 共用機具（全部精確：Fraction）
============================================
提供：A₅（60 偶置換）→ W₄ → Sym²(W₄) → V₅（5 維 irrep, ρ₅）→
      η 之不變形 M、不變量計數 n_m、四次不變量基底 I₁ I₂（Sym⁴ 座標）

★ 與 scripts/01_r1_mu2_spectral.py 各自獨立：本 lib 為 02/03 輪重建；
  01 之 33/33 輸出不受影響（其自足）。
"""

import itertools
from fractions import Fraction

# ── A₅ ────────────────────────────────────────────────────────────
def parity(p):
    n = len(p)
    seen = [False] * n
    sgn = 1
    for i in range(n):
        if seen[i]:
            continue
        L, j = 0, i
        while not seen[j]:
            seen[j] = True
            j = p[j]
            L += 1
        if L % 2 == 0:
            sgn = -sgn
    return sgn


A5 = [p for p in itertools.permutations(range(5)) if parity(p) == 1]
IDX = {tuple(p): k for k, p in enumerate(A5)}


def compose(p, q):
    return tuple(p[q[i]] for i in range(5))


def inverse(p):
    r = [0] * len(p)
    for i, x in enumerate(p):
        r[x] = i
    return tuple(r)


def order(p):
    e = tuple(range(len(p)))
    q, k = p, 1
    while q != e:
        q = compose(p, q)
        k += 1
    return k


# ── 線性代數（Fraction）────────────────────────────────────────────
def matmul(A, B):
    n, k, m = len(A), len(B), len(B[0])
    return [[sum((A[i][t] * B[t][j] for t in range(k)), Fraction(0)) for j in range(m)]
            for i in range(n)]


def matT(A):
    return [[A[j][i] for j in range(len(A))] for i in range(len(A[0]))]


def rref(M, ncols):
    A = [row[:] for row in M]
    nrows = len(A)
    piv = []
    r = 0
    for c in range(ncols):
        pr = None
        for i in range(r, nrows):
            if A[i][c] != 0:
                pr = i
                break
        if pr is None:
            continue
        A[r], A[pr] = A[pr], A[r]
        pv = A[r][c]
        A[r] = [x / pv for x in A[r]]
        for i in range(nrows):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [A[i][j] - f * A[r][j] for j in range(ncols)]
        piv.append(c)
        r += 1
        if r == nrows:
            break
    return r, piv, A


def nullspace(rows, ncols):
    r, piv, A = rref(rows, ncols)
    free = [c for c in range(ncols) if c not in piv]
    basis = []
    for f in free:
        v = [Fraction(0)] * ncols
        v[f] = Fraction(1)
        for i in range(r - 1, -1, -1):
            pc = piv[i]
            s = sum((A[i][c] * v[c] for c in range(ncols) if c != pc), Fraction(0))
            v[pc] = -s
        basis.append(v)
    return r, piv, basis


# ── W₄ ────────────────────────────────────────────────────────────
def w4_of(p):
    cols = []
    for i in range(4):
        a, b = p[i], p[i + 1]
        cols.append([Fraction((1 if a <= k else 0) - (1 if b <= k else 0)) for k in range(4)])
    return [[cols[j][i] for j in range(4)] for i in range(4)]


W4 = [w4_of(p) for p in A5]


# ── Sym²(W₄) ──────────────────────────────────────────────────────
S2 = list(itertools.combinations_with_replacement(range(4), 2))
S2IDX = {b: k for k, b in enumerate(S2)}


def sym2_mat(R):
    M = [[Fraction(0)] * 10 for _ in range(10)]
    for (i, j) in S2:
        for a in range(4):
            for b in range(4):
                coef = R[a][i] * R[b][j]
                if coef == 0:
                    continue
                M[S2IDX[tuple(sorted((a, b)))]][S2IDX[(i, j)]] += coef
    return M


SYM2 = [sym2_mat(R) for R in W4]


def trace(M):
    return sum((M[i][i] for i in range(len(M))), Fraction(0))


chi5 = [trace(SYM2[k]) - trace(W4[k]) - 1 for k in range(60)]


def build_v5():
    P = [[Fraction(0)] * 10 for _ in range(10)]
    for k in range(60):
        c = chi5[k]
        for i in range(10):
            for j in range(10):
                P[i][j] += c * SYM2[k][i][j]
    r, piv, Pr = rref(P, 10)
    B = [Pr[i] for i in range(r) if any(x != 0 for x in Pr[i])]
    # Gram–Schmidt（ℚ）
    out = []
    for v in B:
        w = [Fraction(x) for x in v]
        for u, uu in out:
            ip = sum((w[k] * u[k] for k in range(10)), Fraction(0))
            w = [w[k] - (ip / uu) * u[k] for k in range(10)]
        nrm2 = sum((x * x for x in w), Fraction(0))
        w = [x / nrm2 for x in w]
        out.append((w, Fraction(1) / nrm2))
    B = [w for (w, _) in out]
    BT = matT(B)
    G = matmul(B, BT)
    n = len(B)
    A = [G[i][:] + [Fraction(int(i == j)) for j in range(n)] for i in range(n)]
    _, _, Ar = rref(A, 2 * n)
    GINV = [Ar[i][n:] for i in range(n)]
    R5 = []
    for k in range(60):
        tmp = matmul(SYM2[k], BT)
        R5.append(matmul(GINV, matmul(B, tmp)))
    return B, R5


BASIS_V5, R5 = build_v5()
DIM = 5


# ── 不變形 M、不變量計數、四次基底 ────────────────────────────────
def invariant_form():
    PAIRS = [(i, j) for i in range(DIM) for j in range(i, DIM)]
    PIDX = {p: k for k, p in enumerate(PAIRS)}
    rows = []
    for k in range(60):
        R = R5[k]
        for a in range(DIM):
            for b in range(a, DIM):
                row = [Fraction(0)] * len(PAIRS)
                for (i, j) in PAIRS:
                    c = R[i][a] * R[j][b]
                    if i != j:
                        c += R[j][a] * R[i][b]
                    if c != 0:
                        row[PIDX[(i, j)]] += c
                row[PIDX[(a, b)]] -= 1
                if any(x != 0 for x in row):
                    rows.append(row)
    r, piv, basis = nullspace(rows, len(PAIRS))
    v = basis[0]
    M = [[Fraction(0)] * DIM for _ in range(DIM)]
    for (i, j), x in zip(PAIRS, v):
        M[i][j] = x
        M[j][i] = x
    s = M[0][0] if M[0][0] != 0 else M[1][1]
    return [[x / s for x in row] for row in M]


MAT_ETA = invariant_form()


def sym_power_mat(R, m, d=DIM):
    basis = list(itertools.combinations_with_replacement(range(d), m))
    idx = {b: k for k, b in enumerate(basis)}
    M = [[Fraction(0)] * len(basis) for _ in range(len(basis))]
    for col, b in enumerate(basis):
        cur = {tuple(): Fraction(1)}
        for t in range(m):
            nxt = {}
            for mono, c in cur.items():
                for j in range(d):
                    co = R[b[t]][j]
                    if co == 0:
                        continue
                    key = tuple(sorted(mono + (j,)))
                    nxt[key] = nxt.get(key, Fraction(0)) + c * co
            cur = nxt
        for mono, c in cur.items():
            M[idx[mono]][col] += c
    return M, basis


def inv_counts(mmax=8):
    pmax = 2 * mmax + 4
    POW = []
    for k in range(60):
        seq = [None]
        cur = [[Fraction(int(i == j)) for j in range(DIM)] for i in range(DIM)]
        for t in range(1, pmax + 1):
            cur = R5[k] if t == 1 else matmul(R5[k], cur)
            seq.append(trace(cur))
        POW.append(seq)
    out = []
    for m in range(mmax + 1):
        tot = Fraction(0)
        for k in range(60):
            h = [Fraction(1)]
            for t in range(1, m + 1):
                s = sum((Fraction(POW[k][kk]) * h[t - kk] for kk in range(1, t + 1)), Fraction(0))
                h.append(s / t)
            tot += h[m]
        out.append(tot / 60)
    return [int(x) for x in out]


def quartic_basis():
    """回傳 (I₁, I₂) 之 Sym⁴ 座標（invariant 像空間之基底）與單項式基底。"""
    tot = None
    basis = None
    for k in range(60):
        Mk, basis = sym_power_mat(R5[k], 4)
        if tot is None:
            tot = [[Fraction(0)] * len(basis) for _ in range(len(basis))]
        for i in range(len(basis)):
            for j in range(len(basis)):
                tot[i][j] += Mk[i][j]
    # 像空間 = totT 之列空間
    totT = matT(tot)
    r, piv, Ar = rref(totT, len(basis))
    rows = [Ar[i][:] for i in range(r)]
    return rows, basis


def poly_eval(vec, basis, x):
    s = Fraction(0)
    for c, mono in zip(vec, basis):
        if c == 0:
            continue
        t = Fraction(1)
        for i in mono:
            t *= x[i]
        s += c * t
    return s


def eta(x, M=None):
    M = MAT_ETA if M is None else M
    return sum((x[i] * M[i][j] * x[j] for i in range(DIM) for j in range(DIM)), Fraction(0))


def stabilizer(R5_, v):
    """Stab(v) = {k : ρ(g_k) v = v}（精確）。"""
    out = []
    for k in range(60):
        R = R5_[k]
        if all(sum((R[i][j] * v[j] for j in range(DIM)), Fraction(0)) == v[i] for i in range(DIM)):
            out.append(k)
    return out


def fixed_space(k, tol=Fraction(0)):
    """ρ(g_k) 之 +1 特徵空間（精確 nullspace of (R−I)ᵀ）。"""
    R = R5[k]
    rows = [[R[i][j] - Fraction(int(i == j)) for j in range(DIM)] for i in range(DIM)]
    r, piv, basis = nullspace(rows, DIM)
    return basis
