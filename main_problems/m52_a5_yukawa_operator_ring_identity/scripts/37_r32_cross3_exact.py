#!/usr/bin/python3
# M52 R32 -- MA1 (last cell): exact q(sqrt5) generators for cross-rep x 3-cycle, and their
# degree independence (m = 2..5).
#
#   R31 covered every cell whose closed forms were published in R24 (M0, A1, A2, B1, B2).
#   cross-rep x 3-cycle never had explicit generators printed.  Here they are computed EXACTLY:
#   the m = 2 constraint is solved over q(sqrt5) (135 unknowns), evaluated at the 3-cycle axis,
#   and two independent image matrices are extracted.  Then, mod p, they are shown to lie in --
#   and generate -- the cross x 3-cycle image at m = 3, 4, 5 as well.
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

# ---------------- exact constraint over q(sqrt5) at m = 2, cross-rep
M_ = 2
mons = monomials(5, M_)
nm = len(mons)
A5M = monomial_rep(REPS[k5], 5, M_, mons)
n = 9 * nm
rows = []
for gi in (1, 15):
    Ra, Rb = REPS[k3][gi], REPS[k3p][gi]
    for i in range(3):
        for j in range(3):
            for s in range(nm):
                # (K - I) row for output index (i,j,s)
                row = [Z] * n
                row[(i * 3 + j) * nm + s] = Z + Q5(1)
                for a in range(3):
                    ca = Ra[i][a]
                    if ca.a == 0 and ca.b == 0:
                        continue
                    for b in range(3):
                        cb = Rb[j][b]
                        if cb.a == 0 and cb.b == 0:
                            continue
                        for s2 in range(nm):
                            cf = A5M[gi][s][s2]      # row s, column s2 (matches the mod-p kron order)
                            if cf.a == 0 and cf.b == 0:
                                continue
                            row[(a * 3 + b) * nm + s2] = row[(a * 3 + b) * nm + s2] - ca * cb * cf
                rows.append(row)
lg('exact constraint built', '%d rows x %d cols' % (len(rows), n))
basis = nullspace_exact(rows)
lg('exact invariant space dim (m=2, cross)', len(basis))
ck('X1 the exact q(sqrt5) nullspace at m = 2 for the cross-rep has dimension 3 (matches R25)',
   len(basis) == 3, len(basis))


def eval_exact(vec, v):
    mv = []
    for si in range(nm):
        t = Z + Q5(1)
        for idx in range(5):
            for _ in range(mons[si][idx]):
                t = t * v[idx]
        mv.append(t)
    Mx = [[Z] * 3 for _ in range(3)]
    for i in range(3):
        for j in range(3):
            acc = Z
            for si in range(nm):
                acc = acc + vec[(i * 3 + j) * nm + si] * mv[si]
            Mx[i][j] = acc
    return Mx


imgs = [eval_exact(b, V3FIX) for b in basis]
# pick two independent ones (rank over q(sqrt5) via two-prime check later; here take first two
# whose mod-p images are independent)
def flat_mod(Mx):
    return [cv(Mx[i][j]) for i in range(3) for j in range(3)]


found = []
for idx, Mx in enumerate(imgs):
    fm = flat_mod(Mx)
    cand = found + [fm]
    if rank_mod(cand) == len(cand):
        found.append(fm)
rank_exact = rank_mod(found)
lg('exact image dim at the 3-cycle axis', rank_exact)
ck('X2 the exact evaluation at the 3-cycle axis has image dimension 2', rank_exact == 2, rank_exact)

# the two independent exact matrices
picks = []
fmts = []
for Mx in imgs:
    fm = flat_mod(Mx)
    cand = picks + [fm]
    if rank_mod(cand) == len(cand):
        picks.append(fm)
        fmts.append(Mx)
    if len(picks) == 2:
        break

C = {}
for name, Mx in zip(('C1', 'C2'), fmts):
    C[name] = [[(Mx[i][j].a, Mx[i][j].b) for j in range(3)] for i in range(3)]
lg('C1', [[(str(a), str(b)) for (a, b) in row] for row in C['C1']])
lg('C2', [[(str(a), str(b)) for (a, b) in row] for row in C['C2']])

# height check: denominators and numerators small
den = set()
for name in C:
    for row in C[name]:
        for (a, b) in row:
            den.add(a.denominator)
            den.add(b.denominator)
lg('denominators appearing', sorted(den))
ck('X3 the exact generators have small height (all denominators <= 240)',
   max(den) <= 240, sorted(den))

# ---------------- mod p: membership and generation at m = 2..5
def build_constraint_mod(m, ra, rb, sym):
    mons2 = monomials(5, m)
    nm2 = len(mons2)
    A5M2 = monomial_rep(REPS[k5], 5, m, mons2)
    nn = 9 * nm2
    eye = np.eye(nn, dtype=np.int64)
    out = []
    for gi in (1, 15):
        A = np.array([[cv(A5M2[gi][s][s2]) for s2 in range(nm2)] for s in range(nm2)], dtype=np.int64)
        Ra, Rb = qmat(REPS[ra][gi]), qmat(REPS[rb][gi])
        K = np.kron(np.kron(Ra, Rb) % P, A) % P
        out.append((K - eye) % P)
    return np.vstack(out), mons2, nm2


def image_vecs(basis2, mons2, nm2, v):
    mv = []
    for si in range(nm2):
        t = 1
        for idx in range(5):
            for _ in range(mons2[si][idx]):
                t = t * v[idx] % P
        mv.append(t)
    ops = []
    for vec in basis2:
        Mx = np.zeros(9, dtype=np.int64)
        for i in range(3):
            for j in range(3):
                s = 0
                for si in range(nm2):
                    c = int(vec[(i * 3 + j) * nm2 + si])
                    if c and mv[si]:
                        s = (s + c * mv[si]) % P
                Mx[i * 3 + j] = s % P
        ops.append([int(x) for x in Mx])
    return ops


Cmods = {name: [((fr(a) + fr(b) * S5) % P) for row in C[name] for (a, b) in row] for name in C}
detail = {}
ok_all = True
for m in (2, 3, 4, 5):
    cons, mons2, nm2 = build_constraint_mod(m, k3, k3p, False)
    Rm, piv = rref_mod(cons, P)
    ps = set(piv)
    bas = []
    for f in range(9 * nm2):
        if f in ps:
            continue
        vv = np.zeros(9 * nm2, dtype=np.int64)
        vv[f] = 1
        for i2, c2 in enumerate(piv):
            vv[c2] = (-Rm[i2, f]) % P
        bas.append(vv)
    span = image_vecs(bas, mons2, nm2, [cv(x) for x in V3FIX])
    d = rank_mod(span)
    member = [rank_mod(span + [Cmods[nm_]]) == d for nm_ in ('C1', 'C2')]
    gen = rank_mod([Cmods['C1'], Cmods['C2']])
    detail['m%d' % m] = {'image_dim': d, 'membership': member, 'span_of_forms': gen}
    ok_all = ok_all and d == 2 and all(member) and gen == 2

ck('X4 ★★ the two exact q(sqrt5) generators lie in the cross x 3-cycle image AND generate it at '
   'every m = 2, 3, 4, 5 => this cell is degree-independent at the level of explicit matrices too',
   ok_all, detail)

OUT['C'] = {k: [[(str(a), str(b)) for (a, b) in row] for row in v] for k, v in C.items()}
OUT['detail'] = detail
OUT['denominators'] = sorted(int(x) for x in den)
OUT['rows'] = ROWS
OUT['summary'] = {'pass': NP, 'fail': NF}
print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
with open(os.path.join(DATA, '37_r32_cross3_exact.json'), 'w', encoding='utf-8') as f:
    json.dump(OUT, f, indent=1, ensure_ascii=False)
if NF:
    raise SystemExit(1)
