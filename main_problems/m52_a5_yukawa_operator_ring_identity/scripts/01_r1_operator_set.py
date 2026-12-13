#!/usr/bin/python3
# M52 R1 -- Q1: A5-invariant Yukawa operator universe, exact over Q(sqrt5).
# Prereg: docs/01_r1_prereg.md (G1..G15 frozen before this run).
# All group data derived from 5-point even permutations; no character/Clebsch table is copied.
import sys, os, json, itertools
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, 'data')
LOGS = os.path.join(HERE, 'logs')

NPASS = 0
NFAIL = 0
ROWS = []
BLOB = {}


def ck(tag, ok, detail=''):
    global NPASS, NFAIL
    ok = bool(ok)
    if ok:
        NPASS += 1
    else:
        NFAIL += 1
    line = ('[PASS] ' if ok else '[FAIL] ') + tag + ((' | ' + str(detail)) if detail != '' else '')
    print(line)
    ROWS.append({'gate': tag, 'ok': ok, 'detail': str(detail)})


def lg(tag, detail=''):
    print('[INFO] ' + tag + ((' | ' + str(detail)) if detail != '' else ''))


# ---------------------------------------------------------------- Q(sqrt5)
class Q5:
    __slots__ = ('a', 'b')

    def __init__(self, a=0, b=0):
        if isinstance(a, Q5):
            self.a, self.b = a.a, a.b
        else:
            self.a, self.b = Fr(a), Fr(b)

    def __add__(s, o):
        o = _q(o)
        return Q5(s.a + o.a, s.b + o.b)

    __radd__ = __add__

    def __neg__(s):
        return Q5(-s.a, -s.b)

    def __sub__(s, o):
        o = _q(o)
        return Q5(s.a - o.a, s.b - o.b)

    def __rsub__(s, o):
        return _q(o) - s

    def __mul__(s, o):
        o = _q(o)
        return Q5(s.a * o.a + 5 * s.b * o.b, s.a * o.b + s.b * o.a)

    __rmul__ = __mul__

    def inv(s):
        n = s.a * s.a - 5 * s.b * s.b
        if n == 0:
            raise ZeroDivisionError('Q5 inverse of zero norm')
        return Q5(s.a / n, -s.b / n)

    def __truediv__(s, o):
        return s * _q(o).inv()

    def __rtruediv__(s, o):
        return _q(o) * s.inv()

    def __eq__(s, o):
        o = _q(o)
        return s.a == o.a and s.b == o.b

    def __ne__(s, o):
        return not s.__eq__(o)

    def __hash__(s):
        return hash((s.a, s.b))

    def is_zero(s):
        return s.a == 0 and s.b == 0

    def key(s):
        return (s.a, s.b)

    def __repr__(s):
        if s.b == 0:
            return str(s.a)
        return '(%s%+d*sqrt5)' % (s.a, 1 if s.b > 0 else -1) if False else '(%s%s*sqrt5)' % (
            s.a, '+' if s.b >= 0 else '')


def _q(x):
    return x if isinstance(x, Q5) else Q5(x)


Z = Q5(0)
O = Q5(1)
R5 = Q5(0, 1)


def qstr(x):
    x = _q(x)
    if x.b == 0:
        return str(x.a)
    if x.a == 0:
        return ('-' if x.b < 0 else '') + ('sqrt5' if abs(x.b) == 1 else '%s*sqrt5' % abs(x.b))
    return '(%s%s%s*sqrt5)' % (x.a, '+' if x.b > 0 else '-',
                               '' if abs(x.b) == 1 else str(abs(x.b)))


# ---------------------------------------------------------------- matrices
def mzero(n, m):
    return [[Z for _ in range(m)] for _ in range(n)]


def mident(n):
    M = mzero(n, n)
    for i in range(n):
        M[i][i] = O
    return M


def mmul(A, B):
    n, k, m = len(A), len(B), len(B[0])
    out = [[Z] * m for _ in range(n)]
    for i in range(n):
        Ai, Oi = A[i], out[i]
        for t in range(k):
            a = Ai[t]
            if a.a == 0 and a.b == 0:
                continue
            Bt = B[t]
            for j in range(m):
                if not Bt[j].is_zero():
                    Oi[j] = Oi[j] + a * Bt[j]
    return out


def madd(A, B):
    return [[A[i][j] + B[i][j] for j in range(len(A[0]))] for i in range(len(A))]


def mscale(c, A):
    c = _q(c)
    return [[c * x for x in row] for row in A]


def mtr(A):
    return [[A[j][i] for j in range(len(A))] for i in range(len(A[0]))]


def meq(A, B):
    return all(A[i][j] == B[i][j] for i in range(len(A)) for j in range(len(A[0])))


def minv(M):
    n = len(M)
    A = [list(M[i]) + [O if i == j else Z for j in range(n)] for i in range(n)]
    for c in range(n):
        p = next((i for i in range(c, n) if not A[i][c].is_zero()), None)
        if p is None:
            raise ZeroDivisionError('singular matrix')
        A[c], A[p] = A[p], A[c]
        iv = A[c][c].inv()
        A[c] = [x * iv for x in A[c]]
        for i in range(n):
            if i != c and not A[i][c].is_zero():
                f = A[i][c]
                A[i] = [A[i][k] - f * A[c][k] for k in range(2 * n)]
    return [row[n:] for row in A]


def minvT(M):
    return mtr(minv(M))


def rref(M):
    A = [row[:] for row in M]
    rows = len(A)
    cols = len(A[0]) if rows else 0
    piv = []
    r = 0
    for c in range(cols):
        p = None
        for i in range(r, rows):
            if not A[i][c].is_zero():
                p = i
                break
        if p is None:
            continue
        A[r], A[p] = A[p], A[r]
        iv = A[r][c].inv()
        A[r] = [x * iv for x in A[r]]
        for i in range(rows):
            if i != r and not A[i][c].is_zero():
                f = A[i][c]
                Ar = A[r]
                A[i] = [A[i][j] - f * Ar[j] for j in range(cols)]
        piv.append(c)
        r += 1
        if r == rows:
            break
    return A, piv


def rank(M):
    if not M or not M[0]:
        return 0
    return len(rref(M)[1])


def nullspace(M):
    rows, cols = len(M), len(M[0])
    A, piv = rref(M)
    free = [c for c in range(cols) if c not in piv]
    out = []
    for fc in free:
        v = [Z] * cols
        v[fc] = O
        for i, pc in enumerate(piv):
            v[pc] = -A[i][fc]
        out.append(v)
    return out


def colspace(M):
    A, piv = rref(M)
    return [[M[i][c] for i in range(len(M))] for c in piv]


def solve_span(Bcols, y):
    n, d = len(y), len(Bcols)
    M = [[Bcols[j][i] for j in range(d)] + [y[i]] for i in range(n)]
    A, piv = rref(M)
    for row in A:
        if all(row[j].is_zero() for j in range(d)) and not row[d].is_zero():
            return None
    x = [Z] * d
    for i, pc in enumerate(piv):
        if pc < d:
            x[pc] = A[i][d]
    return x


# ---------------------------------------------------------------- group A5
P5 = list(itertools.permutations(range(5)))


def sgn(p):
    s = 0
    for i in range(5):
        for j in range(i + 1, 5):
            if p[i] > p[j]:
                s += 1
    return -1 if s % 2 else 1


A5 = [p for p in P5 if sgn(p) > 0]


def comp(p, q):
    return tuple(p[q[i]] for i in range(5))


def pinv(p):
    r = [0] * 5
    for i in range(5):
        r[p[i]] = i
    return tuple(r)


IDENT = tuple(range(5))


def power(p, k):
    r = IDENT
    for _ in range(k):
        r = comp(r, p)
    return r


def order(p):
    k = 1
    while power(p, k) != IDENT:
        k += 1
    return k


A5SET = set(A5)
ck('G1a |A5| = 60', len(A5) == 60, len(A5))
ck('G1b closed', all(comp(p, q) in A5SET for p in A5 for q in A5), '')
ck('G1c inverse', all(pinv(p) in A5SET for p in A5), '')
ck('G1d identity', IDENT in A5SET, '')

# classes by explicit conjugation
classes = []
seen = set()
for g in A5:
    if g in seen:
        continue
    C = frozenset(comp(comp(h, g), pinv(h)) for h in A5)
    classes.append(sorted(C))
    seen |= set(C)
CLASSES = sorted(classes, key=lambda C: (len(C), order(C[0])))
CDATA = [(len(C), order(C[0]), C[0]) for C in CLASSES]
NC = len(CLASSES)
ck('G2a #classes = 5', NC == 5, NC)
ck('G2b class sizes {1,15,20,12,12}', sorted(d[0] for d in CDATA) == [1, 12, 12, 15, 20],
   [d[0] for d in CDATA])
ck('G2c sum sizes = 60', sum(d[0] for d in CDATA) == 60, sum(d[0] for d in CDATA))
cindex = {}
for ci, (sz, od, rep) in enumerate(CDATA):
    for g in CLASSES[ci]:
        cindex[g] = ci

# class multiplication constants
ai = [[[0] * NC for _ in range(NC)] for _ in range(NC)]
for i in range(NC):
    for x in CLASSES[i]:
        for j in range(NC):
            for y in CLASSES[j]:
                ai[i][j][cindex[comp(x, y)]] += 1
okai = all(isinstance(v, int) and v >= 0 for i in range(NC) for j in range(NC) for v in ai[i][j])
ck('G3a a_ijk nonneg integers', okai, '')
okdim = all(sum(ai[i][j]) == CDATA[i][0] * CDATA[j][0] for i in range(NC) for j in range(NC))
ck('G3b sum_k #{pairs in C_k} = |C_i||C_j|', okdim, '')
# class-sum structure constants c_ijk = count in class k / |C_k|  (must be integers)
aic = [[[0] * NC for _ in range(NC)] for _ in range(NC)]
okint = True
for i in range(NC):
    for j in range(NC):
        for k in range(NC):
            if ai[i][j][k] % CDATA[k][0] != 0:
                okint = False
            aic[i][j][k] = ai[i][j][k] // CDATA[k][0]
ck('G3c c_ijk = a_ijk/|C_k| are integers', okint, '')

# ---------------------------------------------------------------- characters from class algebra
import sympy as sp

_S = sp.Symbol('s')


def to_q5(x):
    y = sp.simplify(sp.radsimp(sp.expand(x)))
    y = y.subs(sp.sqrt(5), _S)
    y = sp.radsimp(sp.simplify(sp.expand(y)))
    den = sp.denom(sp.together(y))
    if den.has(_S):
        y = sp.radsimp(sp.together(y))
        den = sp.denom(sp.together(y))
    if den.has(_S):
        raise ValueError('denominator still has sqrt5: %s' % y)
    p = sp.Poly(sp.together(y), _S)
    if p.degree() > 1:
        raise ValueError('degree>1 in sqrt5: %s' % y)
    co = p.all_coeffs()[::-1]
    a = co[0] if len(co) > 0 else 0
    b = co[1] if len(co) > 1 else 0
    return Q5(Fr(sp.Rational(a)), Fr(sp.Rational(b)))


def derive_characters():
    Ms = []
    for i in range(NC):
        M = sp.zeros(NC, NC)
        for j in range(NC):
            for k in range(NC):
                M[k, j] = sp.Integer(aic[i][j][k])
        Ms.append(M)
    cands = [(1, 2, 3, 5, 7), (1, 3, 4, 9, 13), (2, 5, 7, 11, 17), (1, 3, 9, 27, 81)]
    T = None
    roots = None
    for t in cands:
        Tc = sum((sp.Integer(t[i]) * Ms[i] for i in range(NC)), sp.zeros(NC, NC))
        cp = Tc.charpoly()
        rr = sp.roots(cp)
        if sum(rr.values()) == NC:
            T, roots = Tc, rr
            break
    if T is None:
        return None
    table = []
    for lam in roots:
        N = T - lam * sp.eye(NC)
        ns = N.nullspace()
        if not ns:
            continue
        vec = ns[0]
        k0 = None
        for idx in range(NC):
            if sp.simplify(vec[idx]) != 0:
                k0 = idx
                break
        if k0 is None:
            continue
        w = []
        for i in range(NC):
            w.append(sp.simplify((Ms[i] * vec)[k0] / vec[k0]))
        s2 = sp.simplify(sum(w[i] ** 2 / CDATA[i][0] for i in range(NC)))
        d2 = sp.simplify(60 / s2)
        d = sp.sqrt(d2)
        d = sp.simplify(sp.radsimp(d))
        chi = [sp.simplify(d * w[i] / CDATA[i][0]) for i in range(NC)]
        table.append((d, chi))
    return table


raw = derive_characters()
ck('G4a character derivation produced 5 homomorphisms', raw is not None and len(raw) == 5,
   None if raw is None else len(raw))

CH = []
DIM = []
if raw:
    for d, chi in raw:
        CH.append([to_q5(x) for x in chi])
        DIM.append(to_q5(sp.simplify(d)))
_G5 = next(p for p in A5 if order(p) == 5)
CI5A = cindex[_G5]
CI5B = cindex[power(_G5, 2)]
lg('5-cycle class indices (5A,5B)', (CI5A, CI5B))
assert CI5A != CI5B
# sort irreps: by dimension, then by sqrt5-coefficient at the reference class 5A
pairs = sorted(zip(DIM, CH), key=lambda dc: (dc[0].a, -dc[1][CI5A].b))
DIM = [p[0] for p in pairs]
CH = [p[1] for p in pairs]
lg('class order (size,order,rep)', [(d[0], d[1]) for d in CDATA])
lg('dimensions', [qstr(d) for d in DIM])
lg('character table rows [chi_1A, 2A, 3A, 5A, 5B]',
   [[qstr(x) for x in row] for row in CH])

ck('G4b dims are integers {1,3,3,4,5}', sorted(int(d.a) for d in DIM) == [1, 3, 3, 4, 5]
   and all(d.b == 0 and d.a.denominator == 1 for d in DIM), [qstr(d) for d in DIM])

# orthogonality 25/25
north = 0
for p in range(NC):
    for q in range(NC):
        s = Z
        for i in range(NC):
            s = s + Q5(CDATA[i][0]) * CH[p][i] * CH[q][i]
        if s == (Q5(60) if p == q else Z):
            north += 1
ck('G5 orthogonality 25/25', north == 25, '%d/25' % north)
ck('G6a sum d^2 = 60', sum(d * d for d in DIM) == Q5(60), qstr(sum(d * d for d in DIM)))
ck('G6b chi_1 == 1', all(CH[0][i] == O for i in range(NC)), [qstr(x) for x in CH[0]])

# power class map (by explicit powers, no hand table)
POWCL = [[cindex[power(CDATA[i][2], k)] for k in range(0, 25)] for i in range(NC)]

IDX1 = next(i for i in range(NC) if int(DIM[i].a) == 1)
IDX4 = next(i for i in range(NC) if int(DIM[i].a) == 4)
IDX5 = next(i for i in range(NC) if int(DIM[i].a) == 5)
_T3 = [i for i in range(NC) if int(DIM[i].a) == 3]
IDX3A, IDX3B = _T3[0], _T3[1]
ck('G4c irrep labels consistent',
   len(_T3) == 2 and int(DIM[IDX1].a) == 1 and int(DIM[IDX4].a) == 4 and int(DIM[IDX5].a) == 5
   and int(DIM[IDX3A].a) == 3 and int(DIM[IDX3B].a) == 3,
   'idx 1/3A/3B/4/5 = %s' % ([IDX1, IDX3A, IDX3B, IDX4, IDX5],))
# distinguish 3 vs 3': chi(5A) coefficient of sqrt5
ck('G4d 3 / 3\' distinguished by 5-cycle chirality',
   CH[IDX3A][CI5A].a == Fr(1, 2) and CH[IDX3A][CI5A].b == Fr(1, 2)
   and CH[IDX3B][CI5A].a == Fr(1, 2) and CH[IDX3B][CI5A].b == Fr(-1, 2),
   'chi3(5A)=%s chi3p(5A)=%s' % (qstr(CH[IDX3A][CI5A]), qstr(CH[IDX3B][CI5A])))

# ---------------------------------------------------------------- explicit reps
def perm_matrix(g):
    M = mzero(5, 5)
    for j in range(5):
        M[g[j]][j] = O
    return M


def build_V4():
    # sum-zero hyperplane, basis b_a = e_a - e_4 (a = 0..3)
    rep = []
    for g in A5:
        M = mzero(4, 4)
        for a in range(4):
            for i in range(4):
                M[i][a] = Q5((1 if i == g[a] else 0) - (1 if i == g[4] else 0))
        rep.append(M)
    return rep


def wedge_rep(base, d):
    pairs = [(a, b) for a in range(d) for b in range(a + 1, d)]
    pidx = {p: i for i, p in enumerate(pairs)}
    rep = []
    for M in base:
        W = mzero(len(pairs), len(pairs))
        for (a, b) in pairs:
            u = [M[i][a] for i in range(d)]
            v = [M[i][b] for i in range(d)]
            for i in range(d):
                for j in range(i + 1, d):
                    W[pidx[(i, j)]][pidx[(a, b)]] = u[i] * v[j] - u[j] * v[i]
        rep.append(W)
    return rep, pairs


def sym2_rep(base, d):
    idxs = [(a, b) for a in range(d) for b in range(a, d)]
    pidx = {p: i for i, p in enumerate(idxs)}
    rep = []
    for M in base:
        S = mzero(len(idxs), len(idxs))
        for (a, b) in idxs:
            u = [M[i][a] for i in range(d)]
            v = [M[i][b] for i in range(d)]
            for i in range(d):
                for j in range(i, d):
                    c = u[i] * v[j]
                    if i != j:
                        c = c + u[j] * v[i]
                    S[pidx[(i, j)]][pidx[(a, b)]] = c
        rep.append(S)
    return rep, idxs


def project_iso(rep, chi, d, nch):
    # e_rho = (d/|G|) sum_g chi(g) rho(g)
    P = mzero(len(rep[0]), len(rep[0]))
    for gi in range(len(rep)):
        c = chi[cindex[A5[gi]]] * d / nch
        P = madd(P, mscale(c, rep[gi]))
    return P


def extract_subrep(rep, P, d):
    B = colspace(P)
    if len(B) != d:
        return None, 'colspace dim %d != %d' % (len(B), d)
    sub = []
    for gi in range(len(rep)):
        cols = []
        for k in range(d):
            yk = [sum((rep[gi][r][c] * B[k][c] for c in range(len(B[0]))), Z) for r in range(len(rep[gi]))]
            x = solve_span(B, yk)
            if x is None:
                return None, 'vector not in span at g=%d' % gi
            cols.append(x)
        M = [[cols[k][r] for k in range(d)] for r in range(d)]
        sub.append(M)
    return sub, ''


def check_rep(rep, chi, d, tag):
    oktr = all(sum(rep[gi][i][i] for i in range(d)) == chi[cindex[A5[gi]]] for gi in range(len(A5)))
    okhom = True
    for gi in range(len(A5)):
        for gj in range(len(A5)):
            p = comp(A5[gi], A5[gj])
            gp = A5.index(p)
            if not meq(mmul(rep[gi], rep[gj]), rep[gp]):
                okhom = False
                break
        if not okhom:
            break
    ck(tag + ' trace = chi (all 60)', oktr, '')
    ck(tag + ' homomorphism (all 60^2 pairs)', okhom, '')
    return oktr and okhom


REP4 = build_V4()
ok4 = all(sum(REP4[gi][i][i] for i in range(4)) == Q5(len([x for x in range(5) if A5[gi][x] == x]) - 1)
          for gi in range(60))
ck('G7 V4 trace = #fix-1 (all 60)', ok4, '')
check_rep(REP4, CH[IDX4], 4, 'G7b V4')

LAM2, PAIRS = wedge_rep(REP4, 4)
ck('G8a Lambda2(V4) dim = 6 (= 3 xor 3p)', len(LAM2[0]) == 6, len(LAM2[0]))
SUBS = {}
for label, idx in (('3', IDX3A), ('3p', IDX3B)):
    d = int(DIM[idx].a)
    P = project_iso(LAM2, CH[idx], Q5(d), Q5(60))
    sub, err = extract_subrep(LAM2, P, d)
    ck('G8b iso projector rank for %s in Lambda2(V4) = %d' % (label, d),
       err == '', err)
    if sub is not None:
        SUBS[label] = sub
        check_rep(sub, CH[idx], d, 'G8c ' + label)

SYM2, S2IDX = sym2_rep(REP4, 4)
ck('G9a Sym2(V4) dim 10', len(SYM2[0]) == 10, len(SYM2[0]))
for label, idx in (('4', IDX4), ('5', IDX5)):
    d = int(DIM[idx].a)
    P = project_iso(SYM2, CH[idx], Q5(d), Q5(60))
    sub, err = extract_subrep(SYM2, P, d)
    ck('G9b iso projector rank for %s in Sym2(V4) = %d' % (label, d), err == '', err)
    if sub is not None:
        SUBS[label] = sub
        check_rep(sub, CH[idx], d, 'G9c ' + label)

REPS = {'1': [[[O]] for _ in A5], '3': SUBS.get('3'), '3p': SUBS.get('3p'),
        '4': SUBS.get('4'), '5': SUBS.get('5')}
DIMS = {'1': 1, '3': 3, '3p': 3, '4': 4, '5': 5}
CHI = {'1': CH[IDX1], '3': CH[IDX3A], '3p': CH[IDX3B], '4': CH[IDX4], '5': CH[IDX5]}

# ---------------------------------------------------------------- Sym^m characters (Newton)
def powcls(i, k):
    return POWCL[i][k % CDATA[i][1] if k % CDATA[i][1] != 0 else CDATA[i][1]]


def symchar(fkey, m):
    """chi_{Sym^m V_f} per class, exact, Newton recurrence."""
    chi = CHI[fkey]
    p = {}
    for k in range(1, m + 1):
        p[k] = [chi[powcls(i, k)] for i in range(NC)]
    h = {0: [O for _ in range(NC)]}
    for k in range(1, m + 1):
        row = [Z for _ in range(NC)]
        for i in range(1, k + 1):
            for c in range(NC):
                row[c] = row[c] + h[k - i][c] * p[i][c]
        h[k] = [x / Q5(k) for x in row]
    return h[m]


# Newton self checks
okn = True
dets = []
for fkey in ('3', '3p', '4', '5'):
    df = DIMS[fkey]
    for m in range(0, 5):
        sc = symchar(fkey, m)
        want = sp.binomial(m + df - 1, m)
        if sc[0] != Q5(int(want)):
            okn = False
            dets.append((fkey, m, qstr(sc[0]), int(want)))
ck('G10a chi_{Sym^m f}(1) = C(m+d-1,m)', okn, dets)

# n_m table via characters
PAIRKEYS = [('1', '1'), ('3', '3'), ('3', '3p'), ('3', '4'), ('3', '5'),
            ('3p', '3p'), ('3p', '4'), ('3p', '5'), ('4', '4'), ('4', '5'), ('5', '5')]


def nm_char(ri, rj, fkey, m):
    sc = symchar(fkey, m)
    s = Z
    for c in range(NC):
        s = s + Q5(CDATA[c][0]) * sc[c] * CHI[ri][c] * CHI[rj][c]
    return s / Q5(60)


NMTAB = {}
for (ri, rj) in PAIRKEYS:
    for fkey in ('3', '3p', '4', '5'):
        for m in range(0, 5):
            NMTAB['%s|%s|%s|%d' % (ri, rj, fkey, m)] = nm_char(ri, rj, fkey, m)

ANCHOR = [int(NMTAB['3|3|5|%d' % m].a) for m in range(5)]
ck('G11 REGRESSION ANCHOR n_m(3,3;5) = 1,1,3,6,12', ANCHOR == [1, 1, 3, 6, 12], ANCHOR)
for k, v in sorted(NMTAB.items()):
    if v.b != 0 or v.a.denominator != 1:
        ck('G10b n_m integer: ' + k, False, qstr(v))
NBAD = sum(1 for v in NMTAB.values() if v.b != 0 or v.a.denominator != 1)
ck('G10c all n_m integers', NBAD == 0, '%d non-integer entries' % NBAD)

# anti-symmetric channel (G15)
ANTI = {}
for rk in ('3', '3p', '4', '5'):
    for fkey in ('3', '3p', '4', '5'):
        for m in range(0, 5):
            sc = symchar(fkey, m)
            s = Z
            for c in range(NC):
                lam2 = (CHI[rk][c] * CHI[rk][c] - CHI[rk][powcls(c, 2)]) / Q5(2)
                s = s + Q5(CDATA[c][0]) * sc[c] * lam2
            ANTI['%s|%s|%d' % (rk, fkey, m)] = s / Q5(60)
NBAD = sum(1 for v in ANTI.values() if v != Z)
ck('G15a no invariant in Sym^m f (x) Lambda^2 V_r  (all pairs, m<=4)', NBAD == 0,
   '%d nonzero of %d' % (NBAD, len(ANTI)))
ck('G15b consequence: Y^{ij} = Y^{ji} is a ring identity, not a direction accident',
   NBAD == 0, 'antisymmetric channel empty -> every invariant is symmetric')
# ---- POSTHOC (declared AFTER G15a/G15b FAILED as stated; original FAILs kept): exact support
ANTI_NZ = {k: qstr(v) for k, v in ANTI.items() if v != Z}
lg('POSTHOC anti-channel nonzero entries', ANTI_NZ)
ck('POSTHOC-1 anti channel vanishes for the physical case (r=3, f=5, m<=2)',
   all(ANTI['3|5|%d' % m] == Z for m in (0, 1, 2)),
   [qstr(ANTI['3|5|%d' % m]) for m in (0, 1, 2)])
ck('POSTHOC-2 same channel is NON-empty at m=3,4 for (r=3, f=5) -> symmetry forced only through m=2',
   ANTI['3|5|3'] != Z and ANTI['3|5|4'] != Z,
   [qstr(ANTI['3|5|3']), qstr(ANTI['3|5|4'])])
ck('POSTHOC-3 support is f-dependent: (r=3,f=5,m=1) empty but (r=3,f=3,m=1) non-empty',
   ANTI['3|5|1'] == Z and ANTI['3|3|1'] != Z,
   [qstr(ANTI['3|5|1']), qstr(ANTI['3|3|1'])])
BLOB['anti_support_posthoc'] = ANTI_NZ

BLOB['dims'] = {k: DIMS[k] for k in DIMS}
BLOB['character_table'] = {k: [qstr(x) for x in CHI[k]] for k in CHI}
BLOB['class_sizes_orders'] = [[d[0], d[1]] for d in CDATA]
BLOB['n_m_table'] = {k: qstr(v) for k, v in NMTAB.items()}
BLOB['n_m_anchor'] = ANCHOR

# ---------------------------------------------------------------- monomial rep + explicit operators
def monomials(nvar, m):
    out = []

    def rec(pref, idx, left):
        if idx == nvar - 1:
            out.append(tuple(pref + [left]))
            return
        for k in range(left + 1):
            rec(pref + [k], idx + 1, left - k)

    rec([], 0, m)
    return out


def pmul(P, Q):
    out = {}
    for e1, c1 in P.items():
        for e2, c2 in Q.items():
            e = tuple(e1[i] + e2[i] for i in range(len(e1)))
            out[e] = out.get(e, Z) + c1 * c2
    return {e: c for e, c in out.items() if not c.is_zero()}


def monomial_rep(rep, nvar, m, mons):
    midx = {e: i for i, e in enumerate(mons)}
    out = []
    for gi in range(len(rep)):
        M = rep[gi]
        lin = []
        for k in range(nvar):
            lin.append({tuple(1 if i == j else 0 for i in range(nvar)): M[k][j] for j in range(nvar)})
        cols = []
        for e in mons:
            poly = {tuple(0 for _ in range(nvar)): O}
            for k in range(nvar):
                for _ in range(e[k]):
                    poly = pmul(poly, lin[k])
            col = [Z] * len(mons)
            for ee, c in poly.items():
                col[midx[ee]] = col[midx[ee]] + c
            cols.append(col)
        A = [[cols[j][i] for j in range(len(mons))] for i in range(len(mons))]
        out.append(A)
    return out


def apply_T(A, Mr, v, nm, dr):
    """v indexed (s,i,j); returns T_g v where T = A_(x)Mr_(x)Mr."""
    u = [Z] * (nm * dr * dr)
    y = [Z] * (nm * dr * dr)
    z = [Z] * (nm * dr * dr)
    for s2 in range(nm):
        for i in range(dr):
            for j in range(dr):
                val = v[(s2 * dr + i) * dr + j]
                if val.is_zero():
                    continue
                As = A[s2]
                for s in range(nm):
                    if not As[s].is_zero():
                        u[(s * dr + i) * dr + j] = u[(s * dr + i) * dr + j] + As[s] * val
    for s in range(nm):
        for i2 in range(dr):
            for j in range(dr):
                val = u[(s * dr + i2) * dr + j]
                if val.is_zero():
                    continue
                for i in range(dr):
                    if not Mr[i][i2].is_zero():
                        y[(s * dr + i) * dr + j] = y[(s * dr + i) * dr + j] + Mr[i][i2] * val
    for s in range(nm):
        for i in range(dr):
            for j2 in range(dr):
                val = y[(s * dr + i) * dr + j2]
                if val.is_zero():
                    continue
                for j in range(dr):
                    if not Mr[j][j2].is_zero():
                        z[(s * dr + i) * dr + j] = z[(s * dr + i) * dr + j] + Mr[j][j2] * val
    return z


def build_T_matrix(A, Mr, nm, dr):
    T = mzero(nm * dr * dr, nm * dr * dr)
    for s2 in range(nm):
        for i2 in range(dr):
            for j2 in range(dr):
                col = (s2 * dr + i2) * dr + j2
                for s in range(nm):
                    if A[s][s2].is_zero():
                        continue
                    for i in range(dr):
                        if Mr[i][i2].is_zero():
                            continue
                        c1 = A[s][s2] * Mr[i][i2]
                        for j in range(dr):
                            if Mr[j][j2].is_zero():
                                continue
                            T[(s * dr + i) * dr + j][col] = c1 * Mr[j][j2]
    return T


def build_operators(ri, rj, fkey, m):
    """returns (invariant basis vectors, monomial list, dims) for Hom(Sym^m V_f, V_ri (x) V_rj)"""
    nvar = DIMS[fkey]
    mons = monomials(nvar, m)
    nm = len(mons)
    A = monomial_rep(REPS[fkey], nvar, m, mons)
    Mr = REPS[ri]
    Ms = REPS[rj]
    dr, ds = DIMS[ri], DIMS[rj]
    # ambient tensor A (x) Mr (x) Ms
    dim = nm * dr * ds

    def T_mat(gi):
        # M50-compatible convention: X: Sym^m V_f -> V_r (x) V_r equivariant, i.e.
        #   A_g X = X (rho(g) (x) rho(g))  <=>  invariance of  A_g (x) rho(g)^{-T} (x) rho(g)^{-T}
        # A_g = monomial rep under phi -> rho(g) phi (covariant)
        T = mzero(dim, dim)
        MrT = mtr(Mr[gi])
        MsT = mtr(Ms[gi])
        for s2 in range(nm):
            for i2 in range(dr):
                for j2 in range(ds):
                    col = (s2 * dr + i2) * ds + j2
                    for s in range(nm):
                        a1 = A[gi][s][s2]
                        if a1.is_zero():
                            continue
                        for i in range(dr):
                            a2 = a1 * MrT[i][i2]
                            if a2.is_zero():
                                continue
                            for j in range(ds):
                                if MsT[j][j2].is_zero():
                                    continue
                                T[(s * dr + i) * ds + j][col] = T[(s * dr + i) * ds + j][col] + a2 * MsT[j][j2]
        return T

    # two generators closing to A5
    gens = None
    for p in A5:
        for q in A5:
            S = {IDENT}
            frontier = [IDENT]
            while frontier:
                nf = []
                for x in frontier:
                    for h in (p, q):
                        y = comp(x, h)
                        if y not in S:
                            S.add(y)
                            nf.append(y)
                frontier = nf
            if len(S) == 60:
                gens = (A5.index(p), A5.index(q))
                break
        if gens:
            break
    rows = []
    for gi in gens:
        T = T_mat(gi)
        for r in range(dim):
            row = list(T[r])
            row[r] = row[r] - O
            rows.append(row)
    basis = nullspace(rows)
    # verify invariance under all 60
    allinv = True
    for gi in range(60):
        T = T_mat(gi)
        for v in basis:
            y = [sum((T[r][c] * v[c] for c in range(dim)), Z) for r in range(dim)]
            if any(y[r] != v[r] for r in range(dim)):
                allinv = False
                break
        if not allinv:
            break
    return basis, mons, (nm, dr, ds), allinv, gens


# G12: (3,3;5;2) and (3,3p;5;2)
EXPL = {}
for (ri, rj) in (('3', '3'), ('3', '3p')):
    key = '%s|%s|5|2' % (ri, rj)
    basis, mons, dims3, allinv, gens = build_operators(ri, rj, '5', 2)
    want = int(NMTAB[key].a)
    ck('G12a explicit dim %s = %d (character formula)' % (key, want), len(basis) == want,
       'explicit %d vs char %d, gens %s' % (len(basis), want, gens))
    ck('G12b explicit basis invariant under all 60 (%s)' % key, allinv, '')
    EXPL[key] = (basis, mons, dims3)


# ---------------------------------------------------------------- evaluate operators at phi
def eval_ops(key, phi):
    basis, mons, (nm, dr, ds) = EXPL[key]
    ops = []
    for v in basis:
        M = mzero(dr, ds)
        for s in range(nm):
            mono = O
            for k in range(len(phi)):
                for _ in range(mons[s][k]):
                    mono = mono * phi[k]
            if mono.is_zero():
                continue
            for i in range(dr):
                for j in range(ds):
                    c = v[(s * dr + i) * ds + j]
                    if not c.is_zero():
                        M[i][j] = M[i][j] + c * mono
        ops.append(M)
    return ops


def polydiff_ops(key, i1, j1, i2, j2):
    """is Y[i1][j1](phi) - Y[i2][j2](phi) identically zero for every basis operator?"""
    basis, mons, (nm, dr, ds) = EXPL[key]
    bad = []
    for k, v in enumerate(basis):
        for s in range(nm):
            if v[(s * dr + i1) * ds + j1] != v[(s * dr + i2) * ds + j2]:
                bad.append(k)
                break
    return bad


def fixed_vec(rep, gi):
    """+1 eigenspace of rep(gi)"""
    d = len(rep[gi])
    rows = []
    for r in range(d):
        row = list(rep[gi][r])
        row[r] = row[r] - O
        rows.append(row)
    return nullspace(rows)


def find_elem(rng):
    for p in A5:
        if order(p) == rng:
            return p
    return None


G5E = find_elem(5)
G3E = find_elem(3)
lg('5-cycle rep', G5E)
lg('3-cycle rep', G3E)
FIX5 = fixed_vec(REPS['5'], A5.index(G5E))
FIX3 = fixed_vec(REPS['5'], A5.index(G3E))
ck('G13a dim fix(5-cycle) on V5 = 1', len(FIX5) == 1, len(FIX5))
ck('G13b dim fix(3-cycle) on V5 = 1', len(FIX3) == 1, len(FIX3))

GENERIC = [Q5(c) for c in (1, 2, 3, 4, 5)]


def analyze(key, phi, label):
    ops = eval_ops(key, phi)
    Flat = [[ops[k][i][j] for i in range(3) for j in range(3)] for k in range(len(ops))]
    rk = rank(Flat)
    sym = all(ops[k][i][j] == ops[k][j][i] for k in range(len(ops)) for i in range(3) for j in range(3))
    firstrow = [[ops[k][0][j] for j in range(3)] for k in range(len(ops))]
    frk = rank(firstrow)
    # annihilator of the span in the 9-dim dual
    ann = nullspace(Flat)
    # commutant: solve S Y_k = Y_k S for all k, S in Mat3
    rows = []
    for k in range(len(ops)):
        for i in range(3):
            for j in range(3):
                row = [Z] * 9
                for a in range(3):
                    row[i * 3 + a] = row[i * 3 + a] + ops[k][a][j]
                    row[a * 3 + j] = row[a * 3 + j] - ops[k][i][a]
                rows.append(row)
    com = nullspace(rows)
    return {'label': label, 'rank': rk, 'symmetric': sym, 'first_row_rank': frk,
            'annihilator_dim': len(Flat[0]) - rk, 'commutant_dim': len(com), 'n_ops': len(ops),
            'flat': Flat, 'commutant': com, 'annihilator': ann}


RES = {}
RES['v5'] = analyze('3|3|5|2', [x * Q5(1) for x in FIX5[0]], 'v5')
RES['v3'] = analyze('3|3|5|2', [x * Q5(1) for x in FIX3[0]], 'v3')
RES['generic'] = analyze('3|3|5|2', GENERIC, 'generic (1,2,3,4,5)')

ck('G13c v5: rank 2 / symmetric / annihilator 7 / first-row rank 2',
   RES['v5']['rank'] == 2 and RES['v5']['symmetric'] and RES['v5']['annihilator_dim'] == 7
   and RES['v5']['first_row_rank'] == 2, RES['v5'])
ck('G13d v3: rank 3 / symmetric / annihilator 6 / first-row rank 3',
   RES['v3']['rank'] == 3 and RES['v3']['symmetric'] and RES['v3']['annihilator_dim'] == 6
   and RES['v3']['first_row_rank'] == 3, RES['v3'])
ck('G13e generic: rank 3 / symmetric / annihilator 6 / first-row rank 3',
   RES['generic']['rank'] == 3 and RES['generic']['symmetric'] and RES['generic']['annihilator_dim'] == 6
   and RES['generic']['first_row_rank'] == 3, RES['generic'])

# symmetry as polynomial identity (structural, not just at sample points)
bad_sym = polydiff_ops('3|3|5|2', 0, 1, 1, 0) + polydiff_ops('3|3|5|2', 0, 2, 2, 0) \
    + polydiff_ops('3|3|5|2', 1, 2, 2, 1)
ck('G13f Y^{ij}-Y^{ji} identically zero (3 pairs, all basis operators)', len(bad_sym) == 0,
   'violating operators: %s' % bad_sym)

KEEP = ('label', 'rank', 'symmetric', 'first_row_rank', 'annihilator_dim', 'commutant_dim', 'n_ops')
BLOB['regression'] = {k: {kk: v[kk] for kk in KEEP} for k, v in RES.items()}
BLOB['relations'] = {k: {'annihilator': [[qstr(x) for x in r] for r in v['annihilator']],
                         'commutant': [[qstr(x) for x in r] for r in v['commutant']]}
                     for k, v in RES.items()}

# ---- POSTHOC: structural rank bound (characters) + union structure at the two axes
def sym2chi(rk):
    return [(CHI[rk][c] * CHI[rk][c] + CHI[rk][powcls(c, 2)]) / Q5(2) for c in range(NC)]


def inv_dim_sym2(rk, gi):
    n = CDATA[cindex[A5[gi]]][1]
    s = Z
    for k in range(n):
        s = s + sym2chi(rk)[cindex[power(A5[gi], k)]]
    return s / Q5(n)


B5 = inv_dim_sym2('3', A5.index(G5E))
B3 = inv_dim_sym2('3', A5.index(G3E))
ck('POSTHOC-4 dim Inv_{<g>}(Sym^2 V3) = 2 for BOTH a 5-cycle and a 3-cycle '
   '(=> rank <= 2 at ANY direction fixed by such g)', B5 == Q5(2) and B3 == Q5(2),
   'Z5: %s  Z3: %s' % (qstr(B5), qstr(B3)))
ck('POSTHOC-5 our v3 (fix of rho_5(3-cycle)) gives rank 2, NOT 3 as M50 R42 states',
   RES['v3']['rank'] == 2 and RES['v3']['annihilator_dim'] == 7,
   'rank=%d ann=%d' % (RES['v3']['rank'], RES['v3']['annihilator_dim']))
uni = rank(RES['v5']['flat'] + RES['v3']['flat'])
ck('POSTHOC-6 the two axis texture spaces differ (union rank > max rank)',
   uni > max(RES['v5']['rank'], RES['v3']['rank']),
   'union=%d inter=%d' % (uni, RES['v5']['rank'] + RES['v3']['rank'] - uni))
BLOB['posthoc'] = {'bound_Z5': qstr(B5), 'bound_Z3': qstr(B3), 'v3_rank': RES['v3']['rank'],
                   'v3_ann': RES['v3']['annihilator_dim'], 'union_rank': uni}

# ---------------------------------------------------------------- G14: verify M50 doc numbers independently
def m50_ops():
    h = Q5(1, 0)
    r = R5
    half = Q5(Fr(1, 2))
    Y1 = dict(a=Q5(17) * half - r * half, b=Q5(-17) * half + Q5(5) * r * half,
              c=Q5(7) * half - Q5(7) * r * half)
    Y2 = dict(a=Q5(2) * r, b=Q5(10) - Q5(12) * r, c=Q5(10) + Q5(12) * r)
    Y3 = dict(a=Q5(17) * half + r * half, b=Q5(-7) * half - Q5(7) * r * half,
              c=Q5(17) * half + Q5(5) * r * half)
    out = []
    for Y in (Y1, Y2, Y3):
        M = [[Y['a'], Y['b'], Y['b']], [Y['b'], Y['a'], Y['c']], [Y['b'], Y['c'], Y['a']]]
        out.append(M)
    return out


M50 = m50_ops()
symok = all(M[i][j] == M[j][i] for M in M50 for i in range(3) for j in range(3))
formok = all(M[0][1] == M[0][2] == M[1][0] == M[2][0] and M[0][0] == M[1][1] == M[2][2]
             for M in M50)
rk50 = rank([[M[i][j] for i in range(3) for j in range(3)] for M in M50])
VEC = [Z, O, -O]
eig = True
for M in M50:
    w = [sum((M[i][j] * VEC[j] for j in range(3)), Z) for i in range(3)]
    if not (w[0].is_zero() and (w[1] + w[2]).is_zero()):
        eig = False
swap = [[O, Z, Z], [Z, Z, O], [Z, O, Z]]
swapok = all(meq(mmul(mmul(swap, M), swap), M) for M in M50)
ck('G14a M50 R40 doc numbers: all three symmetric', symok, '')
ck('G14b M50 R40 doc numbers: form [[a,b,b],[b,a,c],[b,c,a]]', formok, '')
ck('G14c M50 R40 doc numbers: three matrices linearly dependent (rank 2)', rk50 == 2, rk50)
ck('G14d M50 R40 doc numbers: 2<->3 swap commutes with all three', swapok, '')
ck('G14f M50 R40 doc numbers: (0,1,-1) is an eigenvector of all three', eig, '')
# explicit dependence coefficient
Y1, Y2, Y3 = M50
alpha = None
for cand in [(O, Q5(Fr(1, 2))), (O, Z), (Q5(2), Z)]:
    if all(Y3[i][j] == cand[0] * Y1[i][j] + cand[1] * Y2[i][j] for i in range(3) for j in range(3)):
        alpha = cand
        break
ck('G14e M50 R40 doc numbers: Y3 = Y1 + (1/2)Y2 exactly', alpha is not None, alpha)
BLOB['m50_doc_check'] = {'symmetric': symok, 'form': formok, 'rank': rk50, 'swap_commutes': swapok,
                         'dependence': None if alpha is None else [qstr(alpha[0]), qstr(alpha[1])]}

# ---------------------------------------------------------------- summary
print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NPASS, NFAIL))
BLOB['summary'] = {'pass': NPASS, 'fail': NFAIL}
BLOB['rows'] = ROWS
with open(os.path.join(DATA, '01_r1_operator_set.json'), 'w') as f:
    json.dump(BLOB, f, indent=1, ensure_ascii=False)
if NFAIL:
    sys.exit(1)
