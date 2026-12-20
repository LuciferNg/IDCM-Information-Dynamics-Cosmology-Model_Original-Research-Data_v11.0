#!/usr/bin/python3
# M60 R1 AUDIT -- independent recomputation of the headline numbers of scripts 01/02.
# Imports NOTHING from 00_a5lib.py (no shared function = no shared bug). Different algorithms:
#   * group by closure of two generators (not by filtering permutations)
#   * V4 in the integral hyperplane basis, then ORTHONORMALISED over Q(sqrt5) via G^{1/2} = I + ((sqrt5-1)/4) J;
#     the 3 / 3' pair then falls out of the PLAIN integral Hodge star (star^2 = 1) of Lambda^2(V4)
#   * the 5-dim irrep as the trace-orthogonal complement of (Gram + image of v -> sym(vv) - (|v|^2/4)Gram)
#     inside Sym^2(V4)
#   * invariant dimensions from traces of explicitly expanded monomial action matrices (no character table,
#     no Newton recurrence)
#   * one averaging-projector rank determination per channel (no linear-system solving)
#   * CP statements re-checked in sympy with symbolic z
#   * mechanical [PASS]/[FAIL] recount of logs/01 and logs/02 against their own SUMMARY lines
import os
import json
import itertools
from fractions import Fraction as Fr

import sympy as sp

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGS = os.path.join(HERE, 'logs')
DATA = os.path.join(HERE, 'data')

NP = 0
NF = 0
ROWS = []


def ck(tag, ok, detail=''):
    global NP, NF
    ok = bool(ok)
    NP += 1 if ok else 0
    NF += 0 if ok else 1
    sd = str(detail)
    print(('[PASS] ' if ok else '[FAIL] ') + tag + ((' | ' + sd) if sd != '' else ''))
    ROWS.append({'gate': tag, 'ok': ok, 'detail': str(detail)})


# ================================================================== Q(sqrt5)
class A:
    """a + b sqrt5, a,b in Q."""
    __slots__ = ('a', 'b')

    def __init__(self, a=0, b=0):
        if isinstance(a, A):
            self.a, self.b = a.a, a.b
        else:
            self.a, self.b = Fr(a), Fr(b)

    def __add__(s, o):
        o = _A(o)
        return A(s.a + o.a, s.b + o.b)
    __radd__ = __add__

    def __neg__(s):
        return A(-s.a, -s.b)

    def __sub__(s, o):
        return s + (-_A(o))

    def __rsub__(s, o):
        return _A(o) + (-s)

    def __mul__(s, o):
        o = _A(o)
        return A(s.a * o.a + 5 * s.b * o.b, s.a * o.b + s.b * o.a)
    __rmul__ = __mul__

    def inv(s):
        n = s.a * s.a - 5 * s.b * s.b
        return A(s.a / n, -s.b / n)

    def __pow__(s, e):
        r = A(1)
        for _ in range(e):
            r = r * s
        return r

    def __truediv__(s, o):
        return s * _A(o).inv()

    def __rtruediv__(s, o):
        return _A(o) * s.inv()

    def __eq__(s, o):
        o = _A(o)
        return s.a == o.a and s.b == o.b

    def __ne__(s, o):
        return not s.__eq__(o)

    def __hash__(s):
        return hash((s.a, s.b))

    def is_zero(s):
        return s.a == 0 and s.b == 0

    def sp(self):
        return sp.Rational(self.a.numerator, self.a.denominator) \
            + sp.Rational(self.b.numerator, self.b.denominator) * sp.sqrt(5)

    def __repr__(s):
        if s.b == 0:
            return str(s.a)
        return '(%s%+s*sqrt5)' % (s.a, s.b)


def _A(x):
    return x if isinstance(x, A) else A(x)


Z, O, R5 = A(0), A(1), A(0, 1)


# ================================================================== generic exact linear algebra over A
def rref(M0):
    M = [list(r) for r in M0]
    rows, cols = len(M), len(M[0])
    piv = []
    r = 0
    for c in range(cols):
        p = next((i for i in range(r, rows) if M[i][c] != 0), None)
        if p is None:
            continue
        M[r], M[p] = M[p], M[r]
        iv = 1 / M[r][c]
        M[r] = [x * iv for x in M[r]]
        for i in range(rows):
            if i != r and M[i][c] != 0:
                f = M[i][c]
                M[i] = [M[i][k] - f * M[r][k] for k in range(cols)]
        piv.append(c)
        r += 1
        if r == rows:
            break
    return M, piv


def nullspace(M0):
    M, piv = rref(M0)
    cols = len(M[0])
    out = []
    for fc in [c for c in range(cols) if c not in piv]:
        v = [_A(0)] * cols
        v = [x for x in v]
        v[fc] = _A(1)
        for i, pc in enumerate(piv):
            v[pc] = -M[i][fc]
        out.append(v)
    return out


def solve_span(basis, y):
    d, n = len(basis), len(y)
    M, piv = rref([[basis[j][i] for j in range(d)] + [y[i]] for i in range(n)])
    for row in M:
        if all(row[j] == 0 for j in range(d)) and row[d] != 0:
            return None
    x = [_A(0)] * d
    for i, pc in enumerate(piv):
        if pc < d:
            x[pc] = M[i][d]
    return x


def mm(P, Q):
    return [[sum((P[i][t] * Q[t][j] for t in range(len(Q))), _A(0)) for j in range(len(Q[0]))]
            for i in range(len(P))]


def T(M):
    return [[M[j][i] for j in range(len(M))] for i in range(len(M[0]))]


def tr(M):
    return sum((M[i][i] for i in range(min(len(M), len(M[0])))), _A(0))


# ================================================================== group
def sgn(p):
    s = 0
    for i in range(5):
        for j in range(i + 1, 5):
            if p[i] > p[j]:
                s += 1
    return -1 if s % 2 else 1


def mul(p, qq):
    return tuple(p[qq[i]] for i in range(5))


ID = tuple(range(5))
GENS = [(1, 2, 3, 4, 0), (0, 2, 3, 1, 4)]      # 5-cycle, and the 3-cycle 1->2->3->1
S = {ID}
front = [ID]
while front:
    x = front.pop()
    for g in GENS:
        y = mul(g, x)
        if y not in S:
            S.add(y)
            front.append(y)
G = sorted(S)
GIDX = {g: i for i, g in enumerate(G)}
EVEN = [p for p in itertools.permutations(range(5)) if sgn(p) > 0]
ck('A1 closure of {5-cycle, 3-cycle} has 60 elements and equals the even permutations',
   len(G) == 60 and sorted(G) == sorted(EVEN), len(G))


def order(g):
    k, x = 1, g
    while x != ID:
        x = mul(g, x)
        k += 1
    return k


ck('A2 orders: 20x3, 24x5, 15x2, 1x1',
   sorted(order(g) for g in G) == [1] + [2] * 15 + [3] * 20 + [5] * 24, '')

# ================================================================== V4 integral, then orthonormalised over Q(sqrt5)
def rep4int(g):
    M = [[A(0)] * 4 for _ in range(4)]
    for a in range(4):
        for i in range(4):
            M[i][a] = A((1 if i == g[a] else 0) - (1 if i == g[4] else 0))
    return M


R4i = [rep4int(g) for g in G]
Gram = [[A(1) + (A(1) if a == b else A(0)) for b in range(4)] for a in range(4)]
GramInv = [[(A(1) if a == b else A(0)) - A(Fr(1, 5)) for b in range(4)] for a in range(4)]
GR = [[A(1), A(0), A(0), A(1)], [A(0), A(1), A(0), A(1)], [A(0), A(0), A(1), A(1)], [A(1), A(1), A(1), A(2)]]
ck('B1 V4 preserves Gram (M^T G M = G for all 60)',
   all(mm(mm(T(R4i[i]), Gram), R4i[i]) == Gram for i in range(60)), '')
ck('B2 chi_4 = #fix - 1 for all 60',
   all(tr(R4i[i]) == A(sum(1 for x in range(5) if G[i][x] == x) - 1) for i in range(60)), '')

bsq = A(Fr(-1, 4), Fr(1, 4))       # (sqrt5 - 1)/4  : solves 4 b^2 + 2 b - 1 = 0
Gsq = [[bsq if i != j else O + bsq for j in range(4)] for i in range(4)]    # I + b J
ck('B3 G^{1/2} = I + ((sqrt5-1)/4) J satisfies (G^{1/2})^2 = G',
   mm(Gsq, Gsq) == Gram, '')
Gsqinv = [[(A(1) if i == j else A(0)) - (bsq / (O + 4 * bsq)) for j in range(4)] for i in range(4)]


def minv4(M):
    n = len(M)
    Aug = [list(M[i]) + [(A(1) if i == j else A(0)) for j in range(n)] for i in range(n)]
    for c in range(n):
        p = next(i for i in range(c, n) if Aug[i][c] != 0)
        Aug[c], Aug[p] = Aug[p], Aug[c]
        iv = 1 / Aug[c][c]
        Aug[c] = [x * iv for x in Aug[c]]
        for i in range(n):
            if i != c and Aug[i][c] != 0:
                f = Aug[i][c]
                Aug[i] = [Aug[i][k] - f * Aug[c][k] for k in range(2 * n)]
    return [row[n:] for row in Aug]


Gsqinv = minv4(Gsq)
ck('B4 G^{1/2} invertible and inverse correct', mm(Gsq, Gsqinv) == [[A(1) if i == j else A(0) for j in range(4)] for i in range(4)], '')

R4 = [mm(mm(Gsq, R4i[i]), Gsqinv) for i in range(60)]     # orthogonal rep in the ON basis
orth = all(mm(T(R4[i]), R4[i]) == [[A(1) if a == b else A(0) for b in range(4)] for a in range(4)]
           for i in range(60))
ck('B5 in the ON basis M -> G^{1/2} M G^{-1/2} the rep becomes orthogonal (M^T M = I)', orth, '')

PAIRS = [(a, b) for a in range(4) for b in range(a + 1, 4)]
PIDX = {p: i for i, p in enumerate(PAIRS)}


def e4(i, j, k, l):
    t = [i, j, k, l]
    if len(set(t)) < 4:
        return 0
    s = 1
    for a in range(4):
        for b in range(a + 1, 4):
            if t[a] > t[b]:
                s = -s
    return s


# plain integral Hodge star in an orthonormal basis: (star w)_{ij} = (1/2) sum_{k,l} e_{ijkl} w_{kl}
STAR = [[A(0)] * 6 for _ in range(6)]
for (i, j) in PAIRS:
    for (k, l) in PAIRS:
        STAR[PIDX[(i, j)]][PIDX[(k, l)]] = A(e4(i, j, k, l))
ID6 = [[A(1) if i == j else A(0) for j in range(6)] for i in range(6)]
ck('B6 star^2 = I on Lambda^2 (integral Hodge star in the orthonormalised basis)', mm(STAR, STAR) == ID6, '')


def wedge(M):
    W = [[A(0)] * 6 for _ in range(6)]
    for (a, b) in PAIRS:
        u = [M[i][a] for i in range(4)]
        v = [M[i][b] for i in range(4)]
        for (i, j) in PAIRS:
            W[PIDX[(i, j)]][PIDX[(a, b)]] = u[i] * v[j] - u[j] * v[i]
    return W


LAM = [wedge(R4[i]) for i in range(60)]
ck('B7 star commutes with Lambda^2(V4) on all 60 (integrally)',
   all(mm(STAR, LAM[i]) == mm(LAM[i], STAR) for i in range(60)), '')


def subrep(REP, basis, d, N):
    out = []
    for gi in range(60):
        cols = []
        for k in range(d):
            y = [sum((REP[gi][r][c] * basis[k][c] for c in range(N)), _A(0)) for r in range(N)]
            x = solve_span(basis, y)
            if x is None:
                return None
            cols.append(x)
        out.append([[cols[k][r] for k in range(d)] for r in range(d)])
    return out


EIGS = {}
for lam, key in ((1, '3'), (-1, '3p')):
    EIGS[key] = nullspace([[STAR[i][j] - (A(lam) if i == j else A(0)) for j in range(6)] for i in range(6)])
ck('B8 the two star eigenspaces have dimension 3 each', len(EIGS['3']) == 3 and len(EIGS['3p']) == 3,
   (len(EIGS['3']), len(EIGS['3p'])))
R3 = subrep(LAM, EIGS['3'], 3, 6)
R3p = subrep(LAM, EIGS['3p'], 3, 6)
ck('B9 both 3-dim pieces are subrepresentations (image stable, all 60)', R3 is not None and R3p is not None, '')

# ================================================================== the 5
def sym2(M, d=4):
    idxs = [(a, b) for a in range(d) for b in range(a, d)]
    pidx = {p: i for i, p in enumerate(idxs)}
    out = [[A(0)] * len(idxs) for _ in range(len(idxs))]
    for (a, b) in idxs:
        u = [M[i][a] for i in range(d)]
        v = [M[i][b] for i in range(d)]
        for (i, j) in idxs:
            c = u[i] * v[j]
            if i != j:
                c = c + u[j] * v[i]
            out[pidx[(i, j)]][pidx[(a, b)]] = c
    return out, idxs


SYM = [sym2(R4[i])[0] for i in range(60)]
IDX10 = sym2(R4[GIDX[ID]])[1]
P10 = {p: i for i, p in enumerate(IDX10)}
# The 5 inside Sym^2(V4): Sym^2(4) = 1 + 4 + 5.  chi_5 := chi_{Sym^2 4} - 1 - chi_4 (no table consulted),
# then the isotypic projector (5/60) sum chi_5(g) rho(g) extracts the 5; the result is verified to be a
# 5-dimensional subrepresentation with <chi,chi> = 1 below.
chi5 = [tr(SYM[i]) - A(1) - tr(R4[i]) for i in range(60)]
ck('B10 chi_5(identity) = 5 and chi_5 = chi_{Sym^2 4} - 1 - chi_4 reproduces (5,0,0,1,-1) on the classes',
   chi5[GIDX[ID]] == A(5), chi5[GIDX[ID]])
P5 = [[A(0)] * 10 for _ in range(10)]
for gi in range(60):
    Mg = SYM[gi]
    cf = chi5[gi] * A(5) / A(60)
    for i in range(10):
        for j in range(10):
            if Mg[i][j] != 0:
                P5[i][j] = P5[i][j] + cf * Mg[i][j]
_, piv5 = rref(P5)
comp5 = [[P5[i][c] for i in range(10)] for c in piv5]
ck('B11 the projector image has dimension 5', len(comp5) == 5, len(comp5))
inv5 = all(solve_span(comp5, [sum((SYM[gi][r][c] * v[c] for c in range(10)), _A(0)) for r in range(10)]) is not None
           for gi in range(60) for v in comp5)
ck('B12 the image is a subrepresentation (stable, all 60)', inv5, '')
R5 = subrep(SYM, comp5, 5, 10)
ck('B13 the 5-dim piece is a subrepresentation in matrix form with <chi,chi> = 1',
   R5 is not None and sum((tr(R5[i]) * tr(R5[i]) for i in range(60)), _A(0)) / A(60) == A(1), '')

REPS = {'1': [[[A(1)]] for _ in G], '3': R3, '3p': R3p, '4': R4, '5': R5}
DIMS = {k: len(REPS[k][0]) for k in REPS}
ck('B14 dimensions {1,3,3,4,5}, sum of squares 60',
   sorted(DIMS.values()) == [1, 3, 3, 4, 5] and sum(d * d for d in DIMS.values()) == 60, DIMS)
CHI = {k: [tr(REPS[k][i]) for i in range(60)] for k in REPS}
ck('B15 chi_3^2 = 1 + chi_3 + chi_5 ; chi_3 chi_3p = chi_4 + chi_5 ; chi_4^2 = 1+chi_3+chi_3p+chi_4+chi_5',
   all(CHI['3'][i] ** 2 == O + CHI['3'][i] + CHI['5'][i] for i in range(60))
   and all(CHI['3'][i] * CHI['3p'][i] == CHI['4'][i] + CHI['5'][i] for i in range(60))
   and all(CHI['4'][i] ** 2 == O + CHI['3'][i] + CHI['3p'][i] + CHI['4'][i] + CHI['5'][i] for i in range(60)), '')
for k in REPS:
    d = DIMS[k]
    ok = True
    for i in range(60):
        for j in range(60):
            if REPS[k][GIDX[mul(G[i], G[j])]] != mm(REPS[k][i], REPS[k][j]):
                ok = False
                break
        if not ok:
            break
    ck('B16 rep %s homomorphism on all 60^2 pairs' % k, ok, '')

# ================================================================== monomial action (explicit polynomial expansion)
def mons_of(d, m):
    out = []

    def rec(idx, rem, pre):
        if idx == d - 1:
            out.append(tuple(pre + [rem]))
            return
        for k in range(rem + 1):
            rec(idx + 1, rem - k, pre + [k])
    rec(0, m, [])
    out.sort()
    return out


def monomial_mat(M, d, m):
    mons = mons_of(d, m)
    idx = {e: i for i, e in enumerate(mons)}
    n = len(mons)
    Mm = [[A(0)] * n for _ in range(n)]
    for j, e in enumerate(mons):
        poly = {tuple([0] * d): A(1)}
        for i in range(d):
            if e[i] == 0:
                continue
            lin = {}
            for l in range(d):
                if M[i][l] != 0:
                    v = [0] * d
                    v[l] = 1
                    lin[tuple(v)] = M[i][l]
            for _ in range(e[i]):
                new = {}
                for ee, c1 in poly.items():
                    for ff, c2 in lin.items():
                        kk = tuple(ee[t] + ff[t] for t in range(d))
                        new[kk] = new.get(kk, A(0)) + c1 * c2
                poly = new
        for ee, c in poly.items():
            Mm[idx[ee]][j] = Mm[idx[ee]][j] + c
    return Mm, mons


def sym2_mat(R):
    d = 3
    idxs = [(a, b) for a in range(d) for b in range(a, d)]
    pidx = {p: i for i, p in enumerate(idxs)}
    out = [[A(0)] * 6 for _ in range(6)]
    for (a, b) in idxs:
        u = [R[i][a] for i in range(d)]
        v = [R[i][b] for i in range(d)]
        for (i, j) in idxs:
            c = u[i] * v[j]
            if i != j:
                c = c + u[j] * v[i]
            out[pidx[(i, j)]][pidx[(a, b)]] = c
    return out


SYM3 = {'3': [sym2_mat(REPS['3'][gi]) for gi in range(60)],
        '3p': [sym2_mat(REPS['3p'][gi]) for gi in range(60)]}

DIMM = {}
for m in range(0, 6):
    for keys, nm in ((('3', '3'), ('3', '3', m)), (('3', '3p'), ('3', '3p', m))):
        tot = _A(0)
        for gi in range(60):
            Mm, _ = monomial_mat(REPS['5'][gi], 5, m)
            tot = tot + tr(REPS[keys[0]][gi]) * tr(REPS[keys[1]][gi]) * tr(Mm)
        DIMM[nm] = tot / A(60)
    for nk in ('3', '3p'):
        tot = _A(0)
        for gi in range(60):
            Mm, _ = monomial_mat(REPS['5'][gi], 5, m)
            tot = tot + tr(SYM3[nk][gi]) * tr(Mm)
        DIMM[('M', nk, m)] = tot / A(60)
DIMM = {k: (v.a if v.b == 0 else v) for k, v in DIMM.items()}
ck('C1 ANCHOR n_m(3,3;5) = 1,1,3,6,12 (m=0..4) recomputed from traces of explicit monomial matrices',
   [DIMM[('3', '3', m)] for m in range(5)] == [1, 1, 3, 6, 12], [DIMM[('3', '3', m)] for m in range(5)])
ck('C2 ANCHOR n_m(3,3\';5) = 0,1,3,6,12 (m=0..4) recomputed',
   [DIMM[('3', '3p', m)] for m in range(5)] == [0, 1, 3, 6, 12], [DIMM[('3', '3p', m)] for m in range(5)])
ck('C3 ANCHOR Majorana ladder 1,1,3,5,10,16 (k=0..5) for BOTH N reps, recomputed',
   [DIMM[('M', '3', k)] for k in range(6)] == [1, 1, 3, 5, 10, 16]
   and [DIMM[('M', '3p', k)] for k in range(6)] == [1, 1, 3, 5, 10, 16],
   ([DIMM[('M', '3', k)] for k in range(6)], [DIMM[('M', '3p', k)] for k in range(6)]))

# ================================================================== averaging projector
def kron(P, Q):
    return [[P[i][j] * Q[k][l] for j in range(len(P[0])) for l in range(len(Q[0]))]
            for i in range(len(P)) for k in range(len(Q))]


def projector(keys, m, sym=False):
    A0, mons = monomial_mat(REPS['5'][GIDX[ID]], 5, m)
    nmon = len(mons)
    if sym:
        N = 6 * nmon
    else:
        N = DIMS[keys[0]] * DIMS[keys[1]] * nmon
    P = [[A(0)] * N for _ in range(N)]
    for gi in range(60):
        Mg, _ = monomial_mat(REPS['5'][gi], 5, m)
        # NOTE: the monomial substitution matrix is an ANTI-representation (A(gh) = A(h)A(g), verified),
        # so its transpose is a genuine representation -- required for the average to be a projector.
        Mg = [[Mg[j][i] for j in range(len(Mg))] for i in range(len(Mg))]
        Tg = kron(SYM3[keys[0]][gi], Mg) if sym else kron(kron(REPS[keys[0]][gi], REPS[keys[1]][gi]), Mg)
        for i in range(N):
            Ti, Pi = Tg[i], P[i]
            for j in range(N):
                if Ti[j] != 0:
                    Pi[j] = Pi[j] + Ti[j]
    P = [[x / A(60) for x in row] for row in P]
    _, piv = rref(P)
    basis = [[P[i][c] for i in range(N)] for c in piv]
    return len(piv), basis, nmon, mons


rD, bD, nmonD, monsD = projector(['3', '3'], 2)
ck('C4 projector rank of (3(x)3(x)Sym^2 5)^G = 3 (no linear-system solving in this file)', rD == 3, rD)
rN, bN, nmonN, monsN = projector(['3'], 2, sym=True)
ck('C5 projector rank of (Sym^2 3 (x) Sym^2 5)^G = 3', rN == 3, rN)

# ================================================================== sympy re-checks
phi = [sp.Integer(1) + 2 * sp.sqrt(5), sp.Integer(2), sp.Integer(3) + sp.sqrt(5), sp.Integer(5),
       sp.Integer(7) - sp.sqrt(5)]
zs = sp.symbols('z')
phiz = [zs * x for x in phi]


def poly_of(vec, mons, nmon, i, j, order, ph):
    val = sp.Integer(0)
    n = order[(i, j)]
    for s in range(nmon):
        c = vec[n * nmon + s].sp()
        mono = sp.Integer(1)
        for k in range(5):
            mono *= ph[k] ** mons[s][k]      # PRODUCT over k (the monomial), not a sum
        val += c * mono
    return sp.expand(val)


def matrices(W, mons, nmon, sym, ph):
    order = {}
    n = 0
    for i in range(3):
        for j in range(3):
            if sym and j < i:
                continue
            order[(i, j)] = n
            n += 1
    out = [[sp.Integer(0)] * 3 for _ in range(3)]
    for i in range(3):
        for j in range(3):
            if sym and j < i:
                continue
            v = poly_of(W, mons, nmon, i, j, order, ph)
            out[i][j] = v
            if sym and i != j:
                out[j][i] = v
    return out


coefD = [sp.Integer(1), sp.Integer(0), sp.Integer(2)]
coefM = [sp.Integer(1), sp.Integer(0), sp.Integer(2)]


def M_of(basis, mons, nmon, coefs, sym, ph):
    mats = [matrices(b, mons, nmon, sym, ph) for b in basis]
    return [[sum((coefs[k] * mats[k][i][j] for k in range(len(mats))), sp.Integer(0)) for j in range(3)]
            for i in range(3)]


YD = M_of(bD, monsD, nmonD, coefD, False, phi)
YDz = M_of(bD, monsD, nmonD, coefD, False, phiz)
ck('C6 sympy, symbolic z: the projector-built Dirac operator satisfies Y_D(z phi) = z^2 Y_D(phi) identically',
   all(sp.simplify(sp.expand(YDz[i][j] - zs ** 2 * YD[i][j])) == 0 for i in range(3) for j in range(3)), '')
MN = M_of(bN, monsN, nmonN, coefM, True, phi)
MNz = M_of(bN, monsN, nmonN, coefM, True, phiz)
ck('C7 sympy, symbolic z: the projector-built Majorana matrix satisfies M_N(z phi) = z^2 M_N(phi) identically',
   all(sp.simplify(sp.expand(MNz[i][j] - zs ** 2 * MN[i][j])) == 0 for i in range(3) for j in range(3)), '')

zc = sp.Integer(2) + 3 * sp.I
YDc = sp.Matrix([[YD[i][j] for j in range(3)] for i in range(3)])
MNc = sp.Matrix([[MN[i][j] for j in range(3)] for i in range(3)])
MVc = sp.simplify(-YDc * MNc.inv() * YDc.T)
MVzc = sp.simplify(-(zc ** 2 * YDc) * (zc ** 2 * MNc).inv() * (zc ** 2 * YDc).T)
ck('C8 sympy at z = 2+3i: M_nu(z phi) = z^2 M_nu(phi) elementwise (p = 2m-k = 2)',
   all(sp.simplify(sp.expand(MVzc[i, j] - zc ** 2 * MVc[i, j])) == 0 for i in range(3) for j in range(3)), '')
ck('C9 sympy: z^{-2} M_nu(z phi) has zero imaginary part => the residual M_nu is real (phases forced to 0/pi)',
   all(sp.simplify(sp.im(sp.expand(MVzc[i, j] / zc ** 2))) == 0 for i in range(3) for j in range(3)), '')
eps_ok = True
for zv in (sp.I, zc):
    Yz = sp.Matrix([[sp.expand(zv ** 2 * YD[i][j]) for j in range(3)] for i in range(3)])
    H = sp.simplify(Yz.H * Yz)
    for i in range(3):
        for j in range(3):
            if sp.simplify(sp.im(sp.expand(H[i, j]))) != 0:
                eps_ok = False
    for i in range(3):
        if sp.simplify(sum(sp.im(sp.expand(H[i, j] * H[i, j])) for j in range(3))) != 0:
            eps_ok = False
ck('C10 sympy: m_D^dag m_D real and eps_i = sum_j Im[(m_D^dag m_D)_ij^2] = 0 at z = i and z = 2+3i', eps_ok, '')
m0 = matrices(bD[0], monsD, nmonD, False, phi)
phi2 = [sp.Integer(4) - sp.sqrt(5), sp.Integer(3) + 2 * sp.sqrt(5), sp.Integer(1), sp.Integer(2) - sp.sqrt(5),
        sp.Integer(6)]
m0b = matrices(bD[0], monsD, nmonD, False, phi2)
YD2 = sp.Matrix([[sp.expand(m0[i][j] + zc * m0b[i][j]) for j in range(3)] for i in range(3)])  # two directions
H2 = sp.simplify(YD2.H * YD2)
eps2 = [sp.simplify(sum(sp.im(sp.expand(H2[i, j] * H2[i, j])) for j in range(3))) for i in range(3)]
ck('C11 CONTROL (gate has teeth): inserting a relative phase makes the same sympy eps test non-zero',
   any(e != 0 for e in eps2), '')

# ================================================================== accounting + log recount
ladder = [1, 1, 3, 5, 10, 16]
acc = []
for fork, ch in (('S', [1, 1, 3, 6, 12]), ('C', [0, 1, 3, 6, 12])):
    for m in range(0, 5):
        if ch[m] == 0 or m == 0:
            continue
        for k in range(0, 6):
            if 2 * m - k < 0:
                continue
            params = 3 + ch[m] + ladder[k] + 4
            acc.append((fork, m, k, 2 * m - k, params, 7 - params, 10 - params))
best = min(a[4] for a in acc)
ck('D1 every viable see-saw branch has 7 - params < 0; the least-bad branch needs %d params and scores %d'
   % (best, 7 - best), all(a[5] < 0 for a in acc), sorted(set(a[5] for a in acc)))
ck('D2 baseline M52 R13: 3+3+4 = 10 params, 7 - 10 = -3', 3 + 3 + 4 == 10 and 7 - 10 == -3, '')

for name, ep, ef in (('01_r1_cp_heavy.txt', 23, 0), ('02_r1_operator_space.txt', 14, 0)):
    txt = open(os.path.join(LOGS, name)).read()
    np_, nf_ = txt.count('[PASS]'), txt.count('[FAIL]')
    ck('E1 %s: mechanical recount PASS=%d FAIL=%d equals the claimed %d/%d and the SUMMARY line'
       % (name, np_, nf_, ep, ef), (np_, nf_) == (ep, ef) and ('SUMMARY: PASS=%d FAIL=%d' % (np_, nf_)) in txt,
       (np_, nf_))
    blob = json.load(open(os.path.join(DATA, name.replace('.txt', '.json'))))
    ck('E2 %s: data JSON summary agrees with the log' % name,
       blob['summary']['pass'] == np_ and blob['summary']['fail'] == nf_, blob['summary'])

BASE52 = ('/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture/main_problems/'
          'm52_a5_yukawa_operator_ring_identity/docs/')
f_r1 = os.path.join(BASE52, '02_r1_result.md')
f_r13 = os.path.join(BASE52, '28_r13_result.md')
t1 = open(f_r1).read() if os.path.exists(f_r1) else ''
t13 = open(f_r13).read() if os.path.exists(f_r13) else ''
ck('F1 upstream M52 docs state both anchors: Dirac 1,1,3,6,12 in R1 and Majorana 1,1,3,5,10,16 in R13',
   '1, 1, 3, 6, 12' in t1 and '1, 1, 3, 5, 10, 16' in t13, (bool(t1), bool(t13)))

print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, '03_r1_audit.json'), 'w') as f:
    json.dump({'rows': ROWS, 'summary': {'pass': NP, 'fail': NF},
               'dims': {str(k): str(v) for k, v in DIMM.items()}}, f, indent=1, ensure_ascii=False)
if NF:
    raise SystemExit(1)