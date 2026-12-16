#!/usr/bin/env python3
"""
M50 共用機具（由 scripts/37、38、40 抽出；數值路徑完全相同）
提供：
  Q5                         ℚ(√5) 精確算術
  A5, LAB, LAB2C, CHI, CHIG  A₅ 與特徵標
  R3, R5                     3／5 維 irrep（12 維頂點置換表示投影）
  SYM, RS, P33               Sym²V₅（未正規化基）與 3⊗3
  XB                         等變解 X: 3⊗3 → Sym²5 之 3 個基底
  texture(phi)               給定 φ ⟹ 三個 3×3 基底矩陣
  annihilator(mats)          9 維條目空間之零化子（= 關係）
  fixed_space(g)             R5(g) 之 +1 特徵空間
"""
from fractions import Fraction as Fr
import itertools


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
        assert den != 0, "除零"
        return Q5((self.a * k.a - 5 * self.b * k.b) / den, (self.b * k.a - self.a * k.b) / den)

    def __neg__(self):
        return Q5(-self.a, -self.b)

    def __eq__(self, o):
        o = o if isinstance(o, Q5) else Q5(o)
        return self.a == o.a and self.b == o.b

    def __hash__(self):
        return hash((self.a, self.b))

    def is_zero(self):
        return self.a == 0 and self.b == 0

    def __repr__(self):
        return "0" if self.is_zero() else (str(self.a) if self.b == 0 else f"({self.a}+{self.b}r5)")


ZERO, ONE = Q5(0), Q5(1)
PHI = Q5(Fr(1, 2), Fr(1, 2)); PHIC = Q5(Fr(1, 2), Fr(-1, 2))

N = 5
ALLP = list(itertools.permutations(range(N)))
E5 = tuple(range(N))


def _parity(p):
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


A5 = [p for p in ALLP if _parity(p) == 0]
_classes, _rem = [], set(A5)
while _rem:
    x = next(iter(_rem))
    orb = {comp(comp(g, x), inv(g)) for g in A5}
    _classes.append(orb); _rem -= orb
CLS = sorted(_classes, key=lambda c: (len(c), order(next(iter(c)))))
LAB = ["1A", "2A", "3A", "5A", "5B"]
LAB2C = {"1A": CLS[0], "2A": CLS[3], "3A": CLS[4], "5A": CLS[1], "5B": CLS[2]}
CHI = {"1": [Q5(1)] * 5,
       "3": [Q5(3), Q5(-1), Q5(0), PHI, PHIC],
       "3'": [Q5(3), Q5(-1), Q5(0), PHIC, PHI],
       "4": [Q5(4), Q5(0), Q5(1), Q5(-1), Q5(-1)],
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


# ---------- 12 維頂點置換表示 ----------
_H = None
for _p in A5:
    if order(_p) == 5:
        _H = {E5}; _q = _p
        while _q != E5:
            _H.add(_q); _q = comp(_q, _p)
        break
_cosets, _seen = [], set()
for _g in A5:
    _c = frozenset(comp(_g, _h) for _h in _H)
    if _c not in _seen:
        _seen.add(_c); _cosets.append(sorted(_c))
NPT = len(_cosets)


def _perm_matrix(g):
    M = [[0] * NPT for _ in range(NPT)]
    for a, cs in enumerate(_cosets):
        img = frozenset(comp(g, x) for x in cs)
        b = next(i for i, d in enumerate(_cosets) if frozenset(d) == img)
        M[b][a] = 1
    return M


RHO = {g: _perm_matrix(g) for g in A5}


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


def _restrict(B, g):
    d = len(B)
    V = [[B[j][i] for j in range(d)] for i in range(NPT)]
    G = matmul(RHO[g], V)
    return solve_square(matmul(T(V), V), matmul(T(V), G))


B3 = col_basis(projector("3"), 3)
B5 = col_basis(projector("5"), 5)
R3 = {g: _restrict(B3, g) for g in A5}
R5 = {g: _restrict(B5, g) for g in A5}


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


def fixed_space(g):
    rows = [[R5[g][i][j] - (ONE if i == j else ZERO) for j in range(5)] for i in range(5)]
    return nullspace(rows, 5)


# ---------- Sym²V₅（未正規化基）----------
SYM = [(i, j) for i in range(5) for j in range(i, 5)]
NS = len(SYM)
SI = {p: k for k, p in enumerate(SYM)}


def _sym_action(g):
    A = R5[g]
    M = [[ZERO] * NS for _ in range(NS)]
    for (i, j) in SYM:
        for (a, b) in SYM:
            if i == j:
                c = A[a][i] * A[b][i]
            else:
                c = A[a][i] * A[b][j] + A[b][i] * A[a][j]
            M[SI[(a, b)]][SI[(i, j)]] = M[SI[(a, b)]][SI[(i, j)]] + c
    return M


RS = {g: _sym_action(g) for g in A5}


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


def _solve_X():
    rows = []
    for g in A5[:2] + [A5[10], A5[25]]:
        A = RS[g]; B = P33[g]
        for r in range(NS):
            for j in range(9):
                coef = [ZERO] * (NS * 9)
                for s in range(NS):
                    if not A[r][s].is_zero():
                        coef[s * 9 + j] = coef[s * 9 + j] + A[r][s]
                for i in range(9):
                    if not B[i][j].is_zero():
                        coef[r * 9 + i] = coef[r * 9 + i] - B[i][j]
                if any(not x.is_zero() for x in coef):
                    rows.append(coef)
    basis = nullspace(rows, NS * 9)
    valid = []
    for v in basis:
        X = [[v[s * 9 + j] for j in range(9)] for s in range(NS)]
        if all(matmul(RS[g], X) == matmul(X, P33[g]) for g in A5):
            valid.append(X)
    return valid


XB = _solve_X()


def texture(phi):
    """給定 φ（5 個 Q5）⟹ 3 個 3×3 基底矩陣（Y_ij = Σ_{k≤l} X[kl][ij](1+δ_kl)φ_kφ_l）"""
    sp = [ZERO] * NS
    for (i, j) in SYM:
        sp[SI[(i, j)]] = phi[i] * phi[j]
    mats = []
    for X in XB:
        Y = [[ZERO] * 3 for _ in range(3)]
        for (k, l) in SYM:
            w = sp[SI[(k, l)]] * (ONE if k == l else Q5(2))
            for ij in range(9):
                if not X[SI[(k, l)]][ij].is_zero():
                    Y[ij // 3][ij % 3] = Y[ij // 3][ij % 3] + X[SI[(k, l)]][ij] * w
        mats.append(Y)
    return mats


def annihilator(mats):
    rows = [[m[i][j] for i in range(3) for j in range(3)] for m in mats]
    return nullspace(rows, 9)


def flat(m):
    return [m[i][j] for i in range(3) for j in range(3)]


def is_symmetric(m):
    return all(m[i][j] == m[j][i] for i in range(3) for j in range(3))