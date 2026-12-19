#!/usr/bin/python3
# M52 R31 -- MA1: the R24 closed forms are degree-independent AS EXPLICIT MATRICES (m = 2..5).
#
#   R25 compared the image SUBSPACES (canonical rref) across m and found them identical.
#   That leaves open whether the published closed forms (M0, A1, A2, B1, B2) actually LIE in the
#   image at m = 4, 5 and GENERATE it -- i.e. whether the same explicit golden-ratio matrices
#   reappear, not merely some basis of the same space.
#
#   Test:  membership  rank(span + [v]) == rank(span)      and generation  dim(span{forms}) == dim(image)
#   for every published closed form, at every m = 2, 3, 4, 5.
import os, json, io, contextlib
from fractions import Fraction
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, 'data')
S1 = os.path.join(HERE, 'scripts', '01_r1_operator_set.py')
src = open(S1).read()
ns = {'__name__': '__r1head__', '__file__': S1, '__package__': None}
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    exec(compile(src.split('# G12:')[0], 'r1_head', 'exec'), ns)
G = ns
Q5, Z, O, qstr = G['Q5'], G['Z'], G['O'], G['qstr']
A5, REPS, DIMS = G['A5'], G['REPS'], G['DIMS']
monomials, monomial_rep, nullspace_exact = G['monomials'], G['monomial_rep'], G['nullspace']

P = 1000000009
NP = NF = 0
ROWS = []
OUT = {}


def ck(tag, ok, detail=''):
    global NP, NF
    ok = bool(ok)
    NP += 1 if ok else 0
    NF += 0 if ok else 1
    print(('[PASS] ' if ok else '[FAIL] ') + tag + ((' | ' + str(detail)) if detail != '' else ''))
    ROWS.append({'gate': tag, 'ok': ok, 'detail': str(detail)})


lg = lambda t, d='': print('[INFO] ' + t + ((' | ' + str(d)) if d != '' else ''))
ck('R0 machinery reproduction (head of 01_r1 silent)',
   buf.getvalue().count('[PASS]') == 40 and buf.getvalue().count('[FAIL]') == 2, '')


def fr(f, p=P):
    return (int(f.numerator) % p) * pow(int(f.denominator) % p, p - 2, p) % p


def sqrt_mod(a, p=P):
    a %= p
    if a == 0:
        return 0
    if pow(a, (p - 1) // 2, p) != 1:
        return None
    q, s = p - 1, 0
    while q % 2 == 0:
        q //= 2
        s += 1
    z = 2
    while pow(z, (p - 1) // 2, p) != p - 1:
        z += 1
    m, c, t, r = s, pow(z, q, p), pow(a, q, p), pow(a, (q + 1) // 2, p)
    while t != 1:
        i, t2 = 0, t
        while t2 != 1:
            t2 = t2 * t2 % p
            i += 1
        b = pow(c, 1 << (m - i - 1), p)
        m, c = i, b * b % p
        t, r = t * c % p, r * b % p
    return r


S5 = sqrt_mod(5)


def cv(x, p=P):
    return (fr(x.a, p) + fr(x.b, p) * S5) % p


def qmat(M):
    return np.array([[cv(M[i][j]) for j in range(len(M))] for i in range(len(M))], dtype=np.int64)


def rref_mod(M, p=P):
    M = np.array(M, dtype=np.int64) % p
    if M.ndim == 1:
        M = M.reshape(1, -1)
    nr, nc = M.shape
    piv, r = [], 0
    for c in range(nc):
        if r >= nr:
            break
        nz = np.nonzero(M[r:, c])[0]
        if nz.size == 0:
            continue
        i0 = r + int(nz[0])
        if i0 != r:
            M[[r, i0]] = M[[i0, r]]
        M[r] = M[r] * pow(int(M[r, c]), p - 2, p) % p
        fac = M[:, c].copy()
        fac[r] = 0
        msk = fac != 0
        if msk.any():
            M[msk] = (M[msk] - np.outer(fac[msk], M[r])) % p
        piv.append(c)
        r += 1
    return M, piv


def rank_mod(rows, p=P):
    if len(rows) == 0:
        return 0
    return len(rref_mod(rows, p)[1])


def nullspace_mod(M, ncols, p=P):
    R, piv = rref_mod(M, p)
    ps = set(piv)
    out = []
    for f in range(ncols):
        if f in ps:
            continue
        v = np.zeros(ncols, dtype=np.int64)
        v[f] = 1
        for i, c in enumerate(piv):
            v[c] = (-R[i, f]) % p
        out.append(v)
    return out


def tr(M):
    s = Z
    for i in range(len(M)):
        s = s + M[i][i]
    return s


k5 = [k for k in REPS if DIMS[k] == 5][0]
k3s = [k for k in REPS if DIMS[k] == 3]
g5i = A5.index(next(g for g in A5 if G['order'](g) == 5))
if tr(REPS[k3s[0]][g5i]).b <= 0:
    k3s = [k3s[1], k3s[0]]
k3, k3p = k3s[0], k3s[1]
g3i = A5.index(next(g for g in A5 if G['order'](g) == 3))


def fix_basis_5(gi):
    rr = []
    for r in range(5):
        row = list(REPS[k5][gi][r])
        row[r] = row[r] - O
        rr.append(row)
    return nullspace_exact(rr)


V5FIX = fix_basis_5(g5i)[0]
V3FIX = fix_basis_5(g3i)[0]

# ---- published closed forms of R24, as q(sqrt5) pairs (a + b*sqrt5)
H = Fraction
CLOSED = {
    'M0': [[(H(1), H(0)), (H(-3, 2), H(-1, 2)), (H(1), H(0))],
           [(H(-3, 2), H(1, 2)), (H(1), H(0)), (H(-3, 2), H(1, 2))],
           [(H(1), H(0)), (H(-3, 2), H(-1, 2)), (H(1), H(0))]],
    'A1': [[(H(1), H(0)), (H(0), H(0)), (H(-3, 2), H(-1, 2))],
           [(H(0), H(0)), (H(3, 2), H(1, 2)), (H(0), H(0))],
           [(H(-3, 2), H(-1, 2)), (H(0), H(0)), (H(1), H(0))]],
    'A2': [[(H(0), H(0)), (H(1), H(0)), (H(-5), H(-2))],
           [(H(1), H(0)), (H(2), H(2)), (H(1), H(0))],
           [(H(-5), H(-2)), (H(1), H(0)), (H(0), H(0))]],
    'B1': [[(H(1), H(0)), (H(0), H(0)), (H(-1, 2), H(0))],
           [(H(0), H(0)), (H(7, 8), H(-1, 8)), (H(-1, 4), H(0))],
           [(H(-1, 2), H(0)), (H(-1, 4), H(0)), (H(9, 8), H(-1, 8))]],
    'B2': [[(H(0), H(0)), (H(1), H(0)), (H(-1), H(0))],
           [(H(1), H(0)), (H(-1, 2), H(-1, 2)), (H(0), H(0))],
           [(H(-1), H(0)), (H(0), H(0)), (H(1, 2), H(-1, 2))]],
}


def closed_mod(name):
    return [[(fr(a) + fr(b) * S5) % P for (a, b) in row] for row in CLOSED[name]]


def build_constraint(m, ra, rb, sym):
    mons = monomials(5, m)
    nm = len(mons)
    A5M = monomial_rep(REPS[k5], 5, m, mons)
    n = 9 * nm
    eye = np.eye(n, dtype=np.int64)
    out = []
    for gi in (1, 15):
        A = np.array([[cv(A5M[gi][s][s2]) for s2 in range(nm)] for s in range(nm)], dtype=np.int64)
        Ra, Rb = qmat(REPS[ra][gi]), qmat(REPS[rb][gi])
        K = np.kron(np.kron(Ra, Rb) % P, A) % P
        out.append((K - eye) % P)
    cons = np.vstack(out)
    if sym:
        extra = []
        for i in range(3):
            for j in range(i + 1, 3):
                for s in range(nm):
                    row = np.zeros(n, dtype=np.int64)
                    row[(i * 3 + j) * nm + s] = 1
                    row[(j * 3 + i) * nm + s] = P - 1
                    extra.append(row)
        cons = np.vstack([cons, np.array(extra, dtype=np.int64)])
    return cons, mons, nm


def image_vecs(basis, mons, nm, v):
    mv = []
    for si in range(nm):
        t = 1
        for idx in range(5):
            for _ in range(mons[si][idx]):
                t = t * v[idx] % P
        mv.append(t)
    ops = []
    for vec in basis:
        M = np.zeros((3, 3), dtype=np.int64)
        for i in range(3):
            for j in range(3):
                s = 0
                for si in range(nm):
                    c = int(vec[(i * 3 + j) * nm + si])
                    if c and mv[si]:
                        s = (s + c * mv[si]) % P
                M[i, j] = s % P
        ops.append([int(x) for x in M.reshape(-1)])
    return ops


SECTS = {'cross': (k3, k3p, False), 'same': (k3, k3, False), 'majorana': (k3, k3, True)}
MS = (2, 3, 4, 5)
IMG = {}
SPACE = {}
for name, (ra, rb, sym) in SECTS.items():
    for m in MS:
        cons, mons, nm = build_constraint(m, ra, rb, sym)
        basis = nullspace_mod(cons, 9 * nm)
        SPACE['%s/m%d' % (name, m)] = len(basis)
        for pt, vec5 in (('fix5cycle', V5FIX), ('fix3cycle', V3FIX)):
            IMG['%s/m%d/%s' % (name, m, pt)] = image_vecs(basis, mons, nm, [cv(x) for x in vec5])
    lg('%s space dims' % name, {m: SPACE['%s/m%d' % (name, m)] for m in MS})

DIM = {k: rank_mod(v) for k, v in IMG.items()}
lg('image dims', DIM)

ck('V1 image dims reproduce R25 (cross 1 @5-cycle / 2 @3-cycle; same 2/2; majorana 2/2) at every m',
   all(DIM['cross/m%d/fix5cycle' % m] == 1 and DIM['cross/m%d/fix3cycle' % m] == 2
       and DIM['same/m%d/fix5cycle' % m] == 2 and DIM['same/m%d/fix3cycle' % m] == 2
       and DIM['majorana/m%d/fix5cycle' % m] == 2 and DIM['majorana/m%d/fix3cycle' % m] == 2
       for m in MS), {k: v for k, v in DIM.items()})


def member(v, span):
    return rank_mod(span + [v]) == rank_mod(span)


# ---- per-cell tests
cells = [('M0', 'cross', 'fix5cycle', 1), ('A1', 'same', 'fix5cycle', 2), ('A2', 'same', 'fix5cycle', 2),
         ('B1', 'same', 'fix3cycle', 2), ('B2', 'same', 'fix3cycle', 2),
         ('A1', 'majorana', 'fix5cycle', 2), ('A2', 'majorana', 'fix5cycle', 2),
         ('B1', 'majorana', 'fix3cycle', 2), ('B2', 'majorana', 'fix3cycle', 2)]

detail = {}
ok_membership = True
for form, sect, pt, _ in cells:
    v = [x for row in closed_mod(form) for x in row]
    per = {}
    for m in MS:
        span = IMG['%s/m%d/%s' % (sect, m, pt)]
        per[m] = member(v, span)
        ok_membership = ok_membership and per[m]
    detail['%s@%s/%s' % (form, sect, pt)] = per

ck('V2 ★★ every published closed form (M0, A1, A2, B1, B2) LIES IN the image at every '
   'm = 2, 3, 4, 5 (cross x 5-cycle, same x both axes, majorana x both axes)',
   ok_membership, {k: v for k, v in detail.items() if not all(v.values())} or 'all in')

gen = {}
ok_gen = True
for sect, pt, forms, expect in (('cross', 'fix5cycle', ['M0'], 1),
                                ('same', 'fix5cycle', ['A1', 'A2'], 2),
                                ('same', 'fix3cycle', ['B1', 'B2'], 2),
                                ('majorana', 'fix5cycle', ['A1', 'A2'], 2),
                                ('majorana', 'fix3cycle', ['B1', 'B2'], 2)):
    for m in MS:
        span = [[y for row in closed_mod(f) for y in row] for f in forms]   # one 9-vector per form
        d = rank_mod(span)
        gen['%s/%s/m%d' % (sect, pt, m)] = (d, expect)
        ok_gen = ok_gen and d == expect == DIM['%s/m%d/%s' % (sect, m, pt)]

ck('V3 ★★ the closed forms GENERATE the whole image at every m (dim of their span = image dim = '
   'the R25 value) => degree independence holds at the level of explicit matrices, not just subspaces',
   ok_gen, {k: v for k, v in gen.items() if v[0] != v[1]})

# ---- coefficient height: reconstruct one coefficient of the expression (sanity)
coef_detail = {}
ok_small = True
for form, sect, pt, _ in cells:
    span = [x for row in closed_mod(form) for x in row]
    for m in MS:
        basis = IMG['%s/m%d/%s' % (sect, m, pt)]
        # express the form in the image basis over F_p: solve B^T c = v  (least info: check solvable)
        A = np.array(basis, dtype=np.int64).T % P
        b = np.array(span, dtype=np.int64) % P
        # augmented consistency
        R, piv = rref_mod(np.hstack([A, b.reshape(-1, 1)]), P)
        incons = any(c == A.shape[1] for c in piv)
        coef_detail['%s@%s/%d' % (form, sect, m)] = not incons
        ok_small = ok_small and (not incons)

ck('V4 the linear system expressing each closed form in the image basis is CONSISTENT at every m '
   '(independent confirmation of V2 via augmented-rref, not just rank arithmetic)',
   ok_small, {k: v for k, v in coef_detail.items() if not v} or 'all consistent')

OUT['image_dims'] = DIM
OUT['space_dims'] = SPACE
OUT['membership'] = detail
OUT['generation'] = {k: list(v) for k, v in gen.items()}
OUT['rows'] = ROWS
OUT['summary'] = {'pass': NP, 'fail': NF}
print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
with open(os.path.join(DATA, '36_r31_closed_forms_m45.json'), 'w', encoding='utf-8') as f:
    json.dump(OUT, f, indent=1, ensure_ascii=False)
if NF:
    raise SystemExit(1)
