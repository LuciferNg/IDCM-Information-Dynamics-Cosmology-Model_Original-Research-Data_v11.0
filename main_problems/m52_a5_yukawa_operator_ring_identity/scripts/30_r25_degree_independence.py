#!/usr/bin/python3
# M52 R25 -- degree independence of the AXIS IMAGE SUBSPACE, m = 2..5 (basis independent).
#
#   For each (sector, axis) the image of the evaluation map is a subspace of Mat3.
#   Claim: that subspace is the SAME for m = 2, 3, 4, 5.
#   Test: put each image in reduced row echelon form (rref of the flattened operator list) -- a
#         canonical form of the SUBSPACE -- and compare across m. Basis independent by construction.
import os, json, io, contextlib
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

NP = NF = 0
ROWS = []
OUT = {}
P = 1000000009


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


def rank_mod(rows, p=P):
    if len(rows) == 0:
        return 0
    M = np.array(rows, dtype=np.int64) % p
    if M.ndim == 1:
        M = M.reshape(1, -1)
    return len(rref_mod(M, p)[1])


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


def image_canonical(basis, mons, nm, v):
    """canonical form (rref) of the image subspace, as a list of rows of 9 ints"""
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
        ops.append(M)
    R, piv = rref_mod([list(M.reshape(-1)) for M in ops])
    return [tuple(int(x) % P for x in R[i]) for i in range(len(piv))]


SECTS = (('cross', k3, k3p, False), ('same', k3, k3, False), ('majorana', k3, k3, True))
MS = (2, 3, 4, 5)
IMG = {}
DIMS_ = {}
SPACEDIM = {}
for name, ra, rb, sym in SECTS:
    for m in MS:
        cons, mons, nm = build_constraint(m, ra, rb, sym)
        basis = nullspace_mod(cons, 9 * nm)
        SPACEDIM['%s/m%d' % (name, m)] = len(basis)
        for pt, vec5 in (('fix5cycle', V5FIX), ('fix3cycle', V3FIX)):
            key = '%s/m%d/%s' % (name, m, pt)
            IMG[key] = image_canonical(basis, mons, nm, [cv(x) for x in vec5])
            DIMS_[key] = len(IMG[key])
    lg('%s: (space dim, image dim @5, image dim @3)' % name,
       {m: (SPACEDIM['%s/m%d' % (name, m)],
            DIMS_['%s/m%d/fix5cycle' % (name, m)], DIMS_['%s/m%d/fix3cycle' % (name, m)])
        for m in MS})
OUT['space_dims'] = SPACEDIM

OUT['dims'] = DIMS_

ck('A1 image dimensions: cross x 5-cycle = 1, all other cells = 2, at EVERY m = 2..5',
   all(DIMS_['%s/m%d/fix5cycle' % (s, m)] == (1 if s == 'cross' else 2) for s in ('cross', 'same', 'majorana') for m in MS)
   and all(DIMS_['%s/m%d/fix3cycle' % (s, m)] == 2 for s in ('cross', 'same', 'majorana') for m in MS),
   {k: v for k, v in DIMS_.items() if v != (1 if k.startswith('cross/m') and k.endswith('fix5cycle') else 2)})

same_all = {}
for s in ('cross', 'same', 'majorana'):
    for pt in ('fix5cycle', 'fix3cycle'):
        base = IMG['%s/m2/%s' % (s, pt)]
        same_all['%s/%s' % (s, pt)] = all(IMG['%s/m%d/%s' % (s, m, pt)] == base for m in MS)

ck('A2 ★★ the axis image SUBSPACE (canonical rref form) is IDENTICAL for m = 2, 3, 4, 5 '
   'in all six sector x axis cells => degree independence to m = 5',
   all(same_all.values()), same_all)

def is_rank1(r):
    M = np.array(r, dtype=np.int64).reshape(3, 3)
    return rank_mod(M.tolist()) == 1


ck('A3 cross x 5-cycle at every m is spanned by a single RANK-1 matrix',
   all(len(IMG['cross/m%d/fix5cycle' % m]) == 1 and is_rank1(IMG['cross/m%d/fix5cycle' % m][0])
       for m in MS),
   {m: (len(IMG['cross/m%d/fix5cycle' % m]), is_rank1(IMG['cross/m%d/fix5cycle' % m][0])) for m in MS})

ck('A4 same-rep and Majorana give the SAME image subspace in both axes (at m=2..5)',
   all(IMG['same/m%d/%s' % (m, pt)] == IMG['majorana/m%d/%s' % (m, pt)]
       for m in MS for pt in ('fix5cycle', 'fix3cycle')),
   {m: {pt: IMG['same/m%d/%s' % (m, pt)] == IMG['majorana/m%d/%s' % (m, pt)]
            for pt in ('fix5cycle', 'fix3cycle')} for m in MS})

print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
OUT['rows'] = ROWS
OUT['images'] = {k: [list(r) for r in v] for k, v in IMG.items()}
OUT['summary'] = {'pass': NP, 'fail': NF}
with open(os.path.join(DATA, '30_r25_degree_independence.json'), 'w') as f:
    json.dump(OUT, f, indent=1, ensure_ascii=False)
if NF:
    raise SystemExit(1)
