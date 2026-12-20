#!/usr/bin/python3
# M60 shared exact machinery -- Q(sqrt5) arithmetic, A5 from even permutations,
# irreps built explicitly (Hodge split of Lambda^2(4) + projector), no character table copied.
# All numbers exact: Fraction / Q5 (a + b*sqrt5) / C5 (complex over Q5).
import itertools
from fractions import Fraction as Fr

# ------------------------------------------------------------------ Q(sqrt5)


class Q5:
    __slots__ = ('a', 'b')

    def __init__(self, a=0, b=0):
        if isinstance(a, Q5):
            self.a, self.b = a.a, a.b
        else:
            self.a, self.b = Fr(a), Fr(b)

    def __add__(s, o):
        o = q(o)
        return Q5(s.a + o.a, s.b + o.b)
    __radd__ = __add__

    def __neg__(s):
        return Q5(-s.a, -s.b)

    def __sub__(s, o):
        o = q(o)
        return Q5(s.a - o.a, s.b - o.b)

    def __rsub__(s, o):
        return q(o) - s

    def __mul__(s, o):
        o = q(o)
        return Q5(s.a * o.a + 5 * s.b * o.b, s.a * o.b + s.b * o.a)
    __rmul__ = __mul__

    def inv(s):
        n = s.a * s.a - 5 * s.b * s.b
        if n == 0:
            raise ZeroDivisionError('Q5: inverse of zero norm')
        return Q5(s.a / n, -s.b / n)

    def __truediv__(s, o):
        return s * q(o).inv()

    def __rtruediv__(s, o):
        return q(o) * s.inv()

    def __pow__(s, e):
        r = Q5(1)
        for _ in range(e):
            r = r * s
        return r

    def __eq__(s, o):
        o = q(o)
        return s.a == o.a and s.b == o.b

    def __ne__(s, o):
        return not s.__eq__(o)

    def __hash__(s):
        return hash((s.a, s.b))

    def is_zero(s):
        return s.a == 0 and s.b == 0

    def __repr__(s):
        return qstr(s)


def q(x):
    return x if isinstance(x, Q5) else Q5(x)


Z = Q5(0)
O = Q5(1)
R5 = Q5(0, 1)


def qstr(x):
    x = q(x)
    if x.b == 0:
        return str(x.a)
    if x.a == 0:
        return ('-' if x.b < 0 else '') + ('sqrt5' if abs(x.b) == 1 else '%s*sqrt5' % abs(x.b))
    return '(%s%s%s*sqrt5)' % (x.a, '+' if x.b > 0 else '-', '' if abs(x.b) == 1 else str(abs(x.b)))


# ------------------------------------------------------------------ complex over Q5
class C5:
    __slots__ = ('re', 'im')

    def __init__(self, re=0, im=0):
        if isinstance(re, C5):
            self.re, self.im = re.re, re.im
            return
        self.re = q(re)
        self.im = q(im)

    def __add__(s, o):
        o = c(o)
        return C5(s.re + o.re, s.im + o.im)
    __radd__ = __add__

    def __neg__(s):
        return C5(-s.re, -s.im)

    def __sub__(s, o):
        o = c(o)
        return C5(s.re - o.re, s.im - o.im)

    def __rsub__(s, o):
        return c(o) - s

    def __mul__(s, o):
        o = c(o)
        return C5(s.re * o.re - s.im * o.im, s.re * o.im + s.im * o.re)
    __rmul__ = __mul__

    def conj(s):
        return C5(s.re, -s.im)

    def inv(s):
        d = s.re * s.re + s.im * s.im
        if d.is_zero():
            raise ZeroDivisionError('C5: inverse of zero')
        di = d.inv()
        return C5(s.re * di, -s.im * di)

    def __truediv__(s, o):
        return s * c(o).inv()

    def is_zero(s):
        return s.re.is_zero() and s.im.is_zero()

    def is_real(s):
        return s.im.is_zero()

    def __eq__(s, o):
        o = c(o)
        return s.re == o.re and s.im == o.im

    def __repr__(s):
        return '(%s%+si)' % (qstr(s.re), qstr(s.im))


def c(x):
    return x if isinstance(x, C5) else C5(x)


# ------------------------------------------------------------------ matrices over any of the above
def mzero(n, m):
    return [[Z for _ in range(m)] for _ in range(n)]


def mident(n):
    M = mzero(n, n)
    for i in range(n):
        M[i][i] = O
    return M


def mmul(A, B):
    n, k, m = len(A), len(B), len(B[0])
    zero = C5(0) if isinstance(A[0][0], C5) else Z
    out = [[zero for _ in range(m)] for _ in range(n)]
    for i in range(n):
        Ai, Oi = A[i], out[i]
        for t in range(k):
            a = Ai[t]
            if getattr(a, 'is_zero', lambda: a == 0)():
                continue
            Bt = B[t]
            for j in range(m):
                b = Bt[j]
                if not getattr(b, 'is_zero', lambda: b == 0)():
                    Oi[j] = Oi[j] + a * b
    return out


def madd(A, B):
    return [[A[i][j] + B[i][j] for j in range(len(A[0]))] for i in range(len(A))]


def mscale(s, A):
    return [[s * x for x in row] for row in A]


def mtr(A):
    return [[A[j][i] for j in range(len(A))] for i in range(len(A[0]))]


def meq(A, B):
    return all(A[i][j] == B[i][j] for i in range(len(A)) for j in range(len(A[0])))


def _field_units(M):
    """neutral 0/1 of whichever exact field the matrix lives in."""
    e = M[0][0]
    if isinstance(e, C5):
        return C5(0), C5(1)
    return Z, O


def minv(M):
    n = len(M)
    zero, one = _field_units(M)
    A = [list(M[i]) + [one if i == j else zero for j in range(n)] for i in range(n)]
    for col in range(n):
        p = next((i for i in range(col, n) if not A[i][col].is_zero()), None)
        if p is None:
            raise ZeroDivisionError('singular matrix')
        A[col], A[p] = A[p], A[col]
        iv = A[col][col].inv()
        A[col] = [x * iv for x in A[col]]
        for i in range(n):
            if i != col and not A[i][col].is_zero():
                f = A[i][col]
                A[i] = [A[i][k] - f * A[col][k] for k in range(2 * n)]
    return [row[n:] for row in A]


def det(M):
    n = len(M)
    zero, one = _field_units(M)
    A = [list(r) for r in M]
    d = one
    for col in range(n):
        p = next((i for i in range(col, n) if not A[i][col].is_zero()), None)
        if p is None:
            return zero
        if p != col:
            A[col], A[p] = A[p], A[col]
            d = -d
        d = d * A[col][col]
        iv = A[col][col].inv()
        A[col] = [x * iv for x in A[col]]
        for i in range(col + 1, n):
            if not A[i][col].is_zero():
                f = A[i][col]
                A[i] = [A[i][k] - f * A[col][k] for k in range(n)]
    return d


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
    return [[M[i][cc] for i in range(len(M))] for cc in piv]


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


# ------------------------------------------------------------------ group A5
P5 = list(itertools.permutations(range(5)))


def sgn(p):
    s = 0
    for i in range(5):
        for j in range(i + 1, 5):
            if p[i] > p[j]:
                s += 1
    return -1 if s % 2 else 1


A5 = [p for p in P5 if sgn(p) > 0]
IDENT = tuple(range(5))
A5IDX = {g: i for i, g in enumerate(A5)}


def comp(p, qq):
    return tuple(p[qq[i]] for i in range(5))


def pinv(p):
    r = [0] * 5
    for i in range(5):
        r[p[i]] = i
    return tuple(r)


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


# classes
_CL = []
_seen = set()
for _g in A5:
    _C = frozenset(comp(comp(h, _g), pinv(h)) for h in A5)
    if _C in _seen:
        continue
    _seen.add(_C)
    _CL.append((len(_C), order(_g), _g))
CL = sorted(_CL, key=lambda t: (t[0], t[1]))
CDATA = [(sz, od) for sz, od, _ in CL]
NC = len(CL)
CINDEX = {}
for _ci, (_, _, _rep) in enumerate(CL):
    _C = frozenset(comp(comp(h, _rep), pinv(h)) for h in A5)
    for _g in _C:
        CINDEX[_g] = _ci
POWCL = [[CINDEX[power(CL[i][2], k)] for k in range(0, 25)] for i in range(NC)]


def generators():
    """two elements that generate A5 (verified)."""
    g1 = next(p for p in A5 if order(p) == 5)
    g2 = next(p for p in A5 if order(p) == 3)
    return [A5IDX[g1], A5IDX[g2]]


def _closure(gens):
    S = {IDENT}
    frontier = [IDENT]
    while frontier:
        x = frontier.pop()
        for g in gens:
            y = comp(A5[g], x)
            if y not in S:
                S.add(y)
                frontier.append(y)
    return S


GEN2 = generators()
assert len(_closure(GEN2)) == 60, 'chosen generators do not generate A5'

# Gram of the integral hyperplane basis b_a = e_a - e_4:  (e_a - e_4).(e_b - e_4) = delta_ab + 1
GRAM4 = [[Q5(1) + (Q5(1) if i == j else Z) for j in range(4)] for i in range(4)]

# ------------------------------------------------------------------ irreps


def rep4_on(g):
    """4-dim sum-zero hyperplane rep in the integral basis b_a = e_a - e_4 (a = 0..3):
    M[i][a] = delta(i,g(a)) - delta(i,g(4)).  Basis is NOT orthonormal (Gram = I + J) --
    that is harmless: traces and character projectors are basis independent.
    (An orthonormal rational basis of this hyperplane does not exist, so the Hodge-star route
    is deliberately not used.)"""
    M = mzero(4, 4)
    for a in range(4):
        for i in range(4):
            M[i][a] = Q5((1 if i == g[a] else 0) - (1 if i == g[4] else 0))
    return M


def wedge(M, d):
    pairs = [(a, b) for a in range(d) for b in range(a + 1, d)]
    pidx = {p: i for i, p in enumerate(pairs)}
    W = mzero(len(pairs), len(pairs))
    for (a, b) in pairs:
        u = [M[i][a] for i in range(d)]
        v = [M[i][b] for i in range(d)]
        for (i, j) in pairs:
            W[pidx[(i, j)]][pidx[(a, b)]] = u[i] * v[j] - u[j] * v[i]
    return W, pairs


def sym2(M, d):
    idxs = [(a, b) for a in range(d) for b in range(a, d)]
    pidx = {p: i for i, p in enumerate(idxs)}
    S = mzero(len(idxs), len(idxs))
    for (a, b) in idxs:
        u = [M[i][a] for i in range(d)]
        v = [M[i][b] for i in range(d)]
        for (i, j) in idxs:
            cc = u[i] * v[j]
            if i != j:
                cc = cc + u[j] * v[i]
            S[pidx[(i, j)]][pidx[(a, b)]] = cc
    return S, idxs


def _epsilon(i, j, k, l):
    t = [i, j, k, l]
    s = 1
    for a in range(4):
        for b in range(a + 1, 4):
            if t[a] > t[b]:
                s = -s
    return s


def q5_sqrt(c):
    """find p + q*sqrt5 in Q(sqrt5) with (p+q*sqrt5)^2 = c  (systematic small search)."""
    c = q(c)
    cands = [Fr(n, d) for d in range(1, 13) for n in range(-40, 41)]
    for p in cands:
        for qq in cands:
            if p * p + 5 * qq * qq == c.a and 2 * p * qq == c.b:
                return Q5(p, qq)
    raise ValueError('no sqrt in Q(sqrt5) for %s' % qstr(c))


def _extract_subrep(rep, P, d):
    B = colspace(P)
    if len(B) != d:
        return None, 'colspace dim %d != %d' % (len(B), d)
    sub = []
    for gi in range(len(rep)):
        cols = []
        for k in range(d):
            yk = [sum((rep[gi][r][cc] * B[k][cc] for cc in range(len(B[0]))), Z) for r in range(len(rep[gi]))]
            x = solve_span(B, yk)
            if x is None:
                return None, 'image not stable at g=%d' % gi
            cols.append(x)
        sub.append([[cols[k][r] for k in range(d)] for r in range(d)])
    return sub, ''


def _chi(rep):
    return [sum(rep[gi][i][i] for i in range(len(rep[gi]))) for gi in range(len(rep))]


def _chi_cls(chi_g):
    return [chi_g[A5IDX[CL[i][2]]] for i in range(NC)]


def build_irreps():
    """returns (REPS, CHI, INFO); every step self-verified.
    Chain: explicit 4 (sum-zero hyperplane) -> chi_4, Lambda^2(4)=3(+)3', Sym^2(4)=1+4+5
           -> chi_5 := chi_{Sym^2 4} - 1 - chi_4
           -> chi_3 from chi_3^2 = 1 + chi_3 + chi_5  (3(x)3 = 1+3+5), roots taken in Q(sqrt5)
           -> irreps 3, 3', 5 by character projectors on Lambda^2(4) and Sym^2(4)."""
    info = []
    R4 = [rep4_on(g) for g in A5]
    chi4g = _chi(R4)
    ok_orth = all(meq(mmul(mmul(mtr(R4[gi]), GRAM4), R4[gi]), GRAM4) for gi in range(60))
    info.append(('V4 preserves Gram = I + J (M^T G M = G, all 60)', ok_orth))
    ok_hom = all(meq(R4[A5IDX[comp(A5[i], A5[j])]], mmul(R4[i], R4[j])) for i in range(60) for j in range(60))
    info.append(('V4 homomorphism (60^2)', ok_hom))
    fix = [sum(1 for xx in range(5) if A5[gi][xx] == xx) for gi in range(60)]
    info.append(('chi_4 = #fix - 1', all(chi4g[gi] == Q5(fix[gi] - 1) for gi in range(60))))

    LAM = [wedge(rep4_on(g), 4)[0] for g in A5]
    chiLAM = _chi(LAM)
    info.append(('dim Lambda^2(4) = 6', len(LAM[0]) == 6))
    SYM = [sym2(rep4_on(g), 4)[0] for g in A5]
    chiSYM = _chi(SYM)
    info.append(('dim Sym^2(4) = 10', len(SYM[0]) == 10))
    # chi of Lambda^2 and Sym^2 from the general alternating/symmetric square formulas (cross-check)
    ok = True
    for gi in range(60):
        g2 = A5IDX[comp(A5[gi], A5[gi])]
        if chiLAM[gi] != (chi4g[gi] ** 2 - chi4g[g2]) / Q5(2):
            ok = False
        if chiSYM[gi] != (chi4g[gi] ** 2 + chi4g[g2]) / Q5(2):
            ok = False
    info.append(('chi_{Lambda^2} = (chi^2 - chi(g^2))/2 and chi_{Sym^2} = (chi^2 + chi(g^2))/2', ok))

    chi5g = [chiSYM[i] - O - chi4g[i] for i in range(60)]   # Sym^2 4 = 1 + 4 + 5
    info.append(('chi_5(1) = 5 (dim)', chi5g[0] == Q5(5)))

    # chi_3 roots of t^2 - S t + P = 0,  S = chi_{Lambda^2 4} = chi_3 + chi_3',  P = chi_4 + chi_5 = chi_3 chi_3'
    roots = []
    for gi in range(60):
        S = chiLAM[gi]
        Pp = chi4g[gi] + chi5g[gi]
        disc = S * S - Q5(4) * Pp
        try:
            sq = q5_sqrt(disc)
        except ValueError:
            sq = None
        if sq is None:
            roots.append(None)
        else:
            roots.append(((S + sq) / Q5(2), (S - sq) / Q5(2)))
    info.append(('discriminant a square in Q(sqrt5) for every class', all(r is not None for r in roots)))

    def chi_from(pick):
        out = []
        for gi in range(60):
            r = roots[gi]
            out.append(r[pick] if pick in (0, 1) else None)
        return out

    # per-class branch: forced where the two roots coincide; at 5A/5B (and any split class) try both
    split_classes = [ci for ci in range(NC) if roots[A5IDX[CL[ci][2]]][0] != roots[A5IDX[CL[ci][2]]][1]]
    info.append(('classes with two distinct roots (need a branch choice)', len(split_classes)))
    best = None
    import itertools as _it
    for combo in _it.product((0, 1), repeat=len(split_classes)):
        pickmap = {ci: combo[n] for n, ci in enumerate(split_classes)}
        chi = []
        for gi in range(60):
            ci = CINDEX[A5[gi]]
            chi.append(roots[gi][pickmap.get(ci, 0)])
        # must be a genuine character: chi(1) = 3, chi^2 = 1 + chi + chi_5, <chi,chi> = 1
        if chi[0] != Q5(3):
            continue
        if not all(chi[i] ** 2 == O + chi[i] + chi5g[i] for i in range(60)):
            continue
        ip = sum((chi[i] * chi[i] for i in range(60)), Z) / Q5(60)
        if ip != O:
            continue
        best = (pickmap, chi)
        break
    info.append(('branch choice found giving a genuine 3-dim character', best is not None))
    pickmap, chi3g = best
    chi3pg = [chiLAM[i] - chi3g[i] for i in range(60)]
    info.append(('branch map on split classes', {CL[ci][:2]: p for ci, p in pickmap.items()}))

    REPS = {'1': [[[O]] for _ in A5], '4': R4}
    for key, chi in (('3', chi3g), ('3p', chi3pg)):
        d = int(chi[0].a)
        P = mzero(6, 6)
        for gi in range(60):
            P = madd(P, mscale(chi[gi] * Q5(d) / Q5(60), LAM[gi]))
        sub, err = _extract_subrep(LAM, P, d)
        info.append(('subrep %s in Lambda^2(4): %s' % (key, err if err else 'ok'), err == ''))
        REPS[key] = sub
    P5 = mzero(10, 10)
    for gi in range(60):
        P5 = madd(P5, mscale(chi5g[gi] * Q5(5) / Q5(60), SYM[gi]))
    sub, err = _extract_subrep(SYM, P5, 5)
    info.append(('subrep 5 in Sym^2(4): %s' % (err if err else 'ok'), err == ''))
    REPS['5'] = sub

    CHI = {'1': [O] * 60, '3': chi3g, '3p': chi3pg, '4': chi4g, '5': chi5g}
    info.append(('chi_3(1) = 3, chi_3p(1) = 3, chi_5(1) = 5',
                 CHI['3'][0] == Q5(3) and CHI['3p'][0] == Q5(3) and CHI['5'][0] == Q5(5)))
    info.append(('chi_3 + chi_3p = chi_{Lambda^2 4}', all(chiLAM[i] == chi3g[i] + chi3pg[i] for i in range(60))))
    info.append(('chi_3 chi_3p = chi_4 + chi_5  (3(x)3\' = 4+5)',
                 all(chi3g[i] * chi3pg[i] == chi4g[i] + chi5g[i] for i in range(60))))
    info.append(('chi_3p^2 = 1 + chi_3p + chi_5  (3\'(x)3\' = 1+3\'+5)',
                 all(chi3pg[i] ** 2 == O + chi3pg[i] + chi5g[i] for i in range(60))))
    info.append(('chi_4^2 = 1 + chi_3 + chi_3p + chi_4 + chi_5  (4(x)4 = 1+3+3\'+4+5, dims 1+3+3+4+5 = 16)',
                 all(chi4g[i] ** 2 == O + chi3g[i] + chi3pg[i] + chi4g[i] + chi5g[i] for i in range(60))))
    # character-vs-trace agreement for the explicitly built irreps
    for key in ('3', '3p', '4', '5'):
        info.append(('built rep %s traces agree with derived character' % key,
                     _chi(REPS[key]) == CHI[key]))
    keys = ['1', '3', '3p', '4', '5']
    ok = True
    tab = []
    for a in keys:
        for b in keys:
            s = sum((CHI[a][i] * CHI[b][i] for i in range(60)), Z) / Q5(60)
            tab.append((a, b, qstr(s)))
            if s != (O if a == b else Z):
                ok = False
    info.append(('character table orthonormal (25/25)', ok))
    info.append(('sum d^2 = 60', sum(Q5(len(REPS[k][0])) ** 2 for k in keys) == Q5(60)))
    for key in ('3', '3p', '4', '5'):
        R = REPS[key]
        ok = all(meq(R[A5IDX[comp(A5[i], A5[j])]], mmul(R[i], R[j])) for i in range(60) for j in range(60))
        info.append(('rep %s homomorphism (60^2)' % key, ok))
    return REPS, CHI, info


REPS, CHI, REP_INFO = build_irreps()
DIMS = {k: len(REPS[k][0]) for k in REPS}
CHI_CLS = {k: _chi_cls(CHI[k]) for k in CHI}

# ------------------------------------------------------------------ Sym^m characters (Newton) + n_m


def symchar(fkey, m):
    chi = CHI_CLS[fkey]
    h = {0: [O for _ in range(NC)]}
    p = {k: [chi[POWCL[i][k % CDATA[i][1] if k % CDATA[i][1] != 0 else CDATA[i][1]]] for i in range(NC)]
         for k in range(1, m + 1)}
    for k in range(1, m + 1):
        row = [Z for _ in range(NC)]
        for i in range(1, k + 1):
            for cc in range(NC):
                row[cc] = row[cc] + h[k - i][cc] * p[i][cc]
        h[k] = [x / Q5(k) for x in row]
    return h[m]


def nm(ri, rj, fkey, m):
    """dim of invariants in V_ri (x) V_rj (x) Sym^m V_fkey (exact)."""
    sc = symchar(fkey, m)
    s = Z
    for cc in range(NC):
        s = s + Q5(CDATA[cc][0]) * sc[cc] * CHI_CLS[ri][cc] * CHI_CLS[rj][cc]
    return s / Q5(60)


def nm_int(ri, rj, fkey, m):
    v = nm(ri, rj, fkey, m)
    assert v.b == 0 and v.a.denominator == 1, 'n_m not an integer: %s' % qstr(v)
    return int(v.a)


def symdim(fkey, m):
    d = DIMS[fkey]
    r = 1
    for i in range(1, m + 1):
        r = r * (d + i - 1) // i
    return r


# ------------------------------------------------------------------ monomials of the flavon
def monomials(d, m):
    """all exponent vectors of length d with total degree m (sorted)."""
    out = []

    def rec(idx, remaining, prefix):
        if idx == d - 1:
            out.append(tuple(prefix + [remaining]))
            return
        for k in range(remaining + 1):
            rec(idx + 1, remaining - k, prefix + [k])
    rec(0, m, [])
    out.sort()
    return out


def _poly_mul(p, qq):
    out = {}
    for e1, c1 in p.items():
        for e2, c2 in qq.items():
            e = tuple(e1[i] + e2[i] for i in range(len(e1)))
            out[e] = out.get(e, Z) + c1 * c2
    return {e: c for e, c in out.items() if not c.is_zero()}


def monomial_action(M, d, m):
    """A[s][s2] = coeff of monomial s in mono_{s2}(M phi). s,s2 ordered as monomials(d,m)."""
    mons = monomials(d, m)
    idx = {e: i for i, e in enumerate(mons)}
    n = len(mons)
    A = mzero(n, n)
    cache = {}
    for j, e in enumerate(mons):
        poly = {tuple(0 for _ in range(d)): O}
        for i in range(d):
            if e[i] == 0:
                continue
            fac = {}
            for l in range(d):
                if not M[i][l].is_zero():
                    v = [0] * d
                    v[l] = 1                      # exponent vector: one phi_l
                    fac[tuple(v)] = M[i][l]       # coefficient
            for _ in range(e[i]):
                poly = _poly_mul(poly, fac)
        for ee, cc in poly.items():
            if ee not in idx:
                continue                          # zero polynomial contribution (fac empty)
            A[idx[ee]][j] = A[idx[ee]][j] + cc
    return A


def yukawa_space(ri, rj, fkey, m, sym=False):
    """basis of (V_ri (x) V_rj (x) Sym^m V_fkey)^G as coefficient vectors over the
    index set [(i,j,s)]; sym=True restricts to i<=j (Majorana)."""
    Ri, Rj, F = REPS[ri], REPS[rj], REPS[fkey]
    di, dj, df = DIMS[ri], DIMS[rj], DIMS[fkey]
    mons = monomials(df, m)
    nmon = len(mons)
    entries = [(i, j) for i in range(di) for j in range(dj) if (not sym or j >= i)]
    idx = {(i, j, s): n for n, (i, j) in enumerate(entries) for s in [0]}
    idx = {}
    for n, (i, j) in enumerate(entries):
        for s in range(nmon):
            idx[(i, j, s)] = n * nmon + s
    ncols = len(entries) * nmon
    gens = GEN2
    As = {gi: monomial_action(F[gi], df, m) for gi in gens}
    rows = []
    for gi in gens:
        A = As[gi]
        for (i, j) in entries:
            for s in range(nmon):
                row = [Z for _ in range(ncols)]
                row[idx[(i, j, s)]] = row[idx[(i, j, s)]] - O
                for (i2, j2) in entries:
                    f = Ri[gi][i2][i] * Rj[gi][j2][j]
                    if sym and i2 != j2:
                        f = f + Ri[gi][j2][i] * Rj[gi][i2][j]
                    if f.is_zero():
                        continue
                    base = idx[(i2, j2, 0)]
                    for s2 in range(nmon):
                        cc = f * A[s][s2]
                        if not cc.is_zero():
                            row[base + s2] = row[base + s2] + cc
                rows.append(row)
    basis = nullspace(rows)
    # verify invariance under all 60
    okall = True
    for gi in range(60):
        A = monomial_action(F[gi], df, m)
        for v in basis:
            for (i, j) in entries:
                for s in range(nmon):
                    acc = Z
                    for (i2, j2) in entries:
                        f = Ri[gi][i2][i] * Rj[gi][j2][j]
                        if sym and i2 != j2:
                            f = f + Ri[gi][j2][i] * Rj[gi][i2][j]
                        if f.is_zero():
                            continue
                        base = idx[(i2, j2, 0)]
                        for s2 in range(nmon):
                            if not A[s][s2].is_zero():
                                acc = acc + f * A[s][s2] * v[base + s2]
                    if acc != v[idx[(i, j, s)]]:
                        okall = False
                        break
                if not okall:
                    break
            if not okall:
                break
        if not okall:
            break
    return basis, entries, mons, okall


def mono_value(mons, s, phi):
    """product of phi_k^{e_k}; neutral element adapted to phi's field."""
    if not phi or mons[s] == tuple(0 for _ in range(len(mons[s]))):
        return C5(1) if (phi and isinstance(phi[0], C5)) else O
    mono = C5(1) if isinstance(phi[0], C5) else O
    for k in range(len(mons[s])):
        for _ in range(mons[s][k]):
            mono = mono * phi[k]
    return mono


def eval_matrix(v, entries, mons, phi, di, dj, sym=None):
    """Y[i][j] = sum_s v[(i,j,s)] * mono_s(phi); exact for any field of phi entries (Q5 or C5).
    sym=True: entries hold i<=j only, the matrix is filled symmetrically.
    sym=None: auto-detect (a symmetric space has no entry with j < i)."""
    if sym is None:
        sym = not any(j < i for (i, j) in entries)
    cplx = bool(phi) and isinstance(phi[0], C5)
    zf = C5(0) if cplx else Z
    nmon = len(mons)
    M = [[zf for _ in range(dj)] for _ in range(di)]
    for n, (i, j) in enumerate(entries):
        val = zf
        for s in range(nmon):
            cf = v[n * nmon + s]
            if cf.is_zero():
                continue
            coef = C5(cf) if cplx else cf
            val = val + coef * mono_value(mons, s, phi)
        M[i][j] = M[i][j] + val
        if sym and i != j:
            M[j][i] = M[j][i] + val
    return M


def combine(coeffs, basis):
    """linear combination of basis vectors (coefficients in any field, e.g. C5)."""
    out = [Z] * len(basis[0])
    for a, v in zip(coeffs, basis):
        for k in range(len(v)):
            if not v[k].is_zero():
                out[k] = out[k] + a * v[k]
    return out


# ------------------------------------------------------------------ self-check (runnable)
if __name__ == '__main__':
    print('M60 00_a5lib self-check -- self-built A5 / characters / irreps (no table copied)')
    bad = [t for t, ok in REP_INFO if not ok]
    for t, ok in REP_INFO:
        print(('[PASS] ' if ok else '[FAIL] ') + t)
    print('')
    print('[INFO] DIMS = %s' % DIMS)
    print('[INFO] classes (size, order) = %s' % CDATA)
    print('[INFO] generators (indices in A5) = %s' % GEN2)
    print('[INFO] chi(3)  on classes = %s' % [qstr(x) for x in CHI_CLS['3']])
    print('[INFO] chi(3p) on classes = %s' % [qstr(x) for x in CHI_CLS['3p']])
    print('[INFO] chi(4)  on classes = %s' % [qstr(x) for x in CHI_CLS['4']])
    print('[INFO] chi(5)  on classes = %s' % [qstr(x) for x in CHI_CLS['5']])
    print('[INFO] ANCHOR n_m(3,3;5),  m=0..5 = %s   (M52 R1 anchor m<=4: 1,1,3,6,12)'
          % [nm_int('3', '3', '5', m) for m in range(6)])
    print("[INFO] ANCHOR n_m(3,3';5), m=0..5 = %s   (M52 R1 anchor m<=4: 0,1,3,6,12)"
          % [nm_int('3', '3p', '5', m) for m in range(6)])
    print('[INFO] ANCHOR n_m(3,4;5) m=0, n_m(3,5;5) m=0 = %s,%s  (no Dirac singlet for R=4,5)'
          % (nm_int('3', '4', '5', 0), nm_int('3', '5', '5', 0)))
    print('')
    print('SUMMARY: PASS=%d FAIL=%d' % (len(REP_INFO) - len(bad), len(bad)))
    raise SystemExit(1 if bad else 0)
