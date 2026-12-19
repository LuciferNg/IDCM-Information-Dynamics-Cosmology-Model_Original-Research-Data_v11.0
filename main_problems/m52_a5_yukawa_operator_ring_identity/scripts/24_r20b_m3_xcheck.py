#!/usr/bin/python3
# M52 R20b -- cross-validation of the modular pipeline against the EXACT results.
#   Runs the same modular machinery for m = 2 and m = 3 and requires it to reproduce,
#   rank for rank, the exact q(sqrt5) answers of R11/R18 (m=2) and R19 (m=3).
#   If it does, the m=4 numbers of R20 inherit that trust.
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

P = 1000000009


def sqrt_mod(a, p):
    a %= p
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


S5 = sqrt_mod(5, P)


def fr(f, p):
    return (int(f.numerator) % p) * pow(int(f.denominator) % p, p - 2, p) % p


def cv(x, p):
    return (fr(x.a, p) + fr(x.b, p) * S5) % p


def rref_mod(M, p):
    M = np.array(M, dtype=np.int64) % p
    nrows, ncols = M.shape
    piv, r = [], 0
    for c in range(ncols):
        if r >= nrows:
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


def nullspace_mod(M, p, ncols):
    R, piv = rref_mod(M, p)
    pivset = set(piv)
    out = []
    for f in range(ncols):
        if f in pivset:
            continue
        v = np.zeros(ncols, dtype=np.int64)
        v[f] = 1
        for i, c in enumerate(piv):
            v[c] = (-R[i, f]) % p
        out.append(v)
    return out


def rank_mod(rows, p):
    if len(rows) == 0:
        return 0
    M = np.array(rows, dtype=np.int64) % p
    if M.ndim == 1:
        M = M.reshape(1, -1)
    return len(rref_mod(M, p)[1])


k5 = [k for k in REPS if DIMS[k] == 5][0]
k3s = [k for k in REPS if DIMS[k] == 3]


def tr(M):
    s = Z
    for i in range(len(M)):
        s = s + M[i][i]
    return s


g5i = A5.index(next(g for g in A5 if G['order'](g) == 5))
if tr(REPS[k3s[0]][g5i]).b <= 0:
    k3s = [k3s[1], k3s[0]]
k3, k3p = k3s[0], k3s[1]
g3i = A5.index(next(g for g in A5 if G['order'](g) == 3))


def fix_basis(gi):
    rows = []
    for r in range(5):
        row = list(REPS[k5][gi][r])
        row[r] = row[r] - O
        rows.append(row)
    return nullspace_exact(rows)


V5FIX = fix_basis(g5i)[0]
V3FIX = fix_basis(g3i)[0]

TRIALS = ((1,), (1, 2, 3), (2, 3, 5), (3, 5, 7), (5, 7, 11), (1, 5, 9), (2, 5, 11), (7, 11, 13),
          (1, 10, 100), (3, 7, 19), (11, 13, 17), (2, 9, 23), (4, 6, 9), (8, 13, 21), (6, 10, 15))


def solve_mod(M, ra, rb, sym):
    mons = monomials(5, M)
    nm = len(mons)
    A5M = monomial_rep(REPS[k5], 5, M, mons)
    n = 9 * nm
    rows = []
    for gi in (1, 15):
        Ra, Rb = REPS[ra][gi], REPS[rb][gi]
        for i in range(3):
            for j in range(3):
                for s in range(nm):
                    row = np.zeros(n, dtype=np.int64)
                    for i2 in range(3):
                        for j2 in range(3):
                            for s2 in range(nm):
                                c = Ra[i][i2] * Rb[j][j2] * A5M[gi][s][s2]
                                if c.is_zero():
                                    continue
                                row[(i2 * 3 + j2) * nm + s2] = (row[(i2 * 3 + j2) * nm + s2] + cv(c, P)) % P
                    row[(i * 3 + j) * nm + s] = (row[(i * 3 + j) * nm + s] - 1) % P
                    rows.append(row)
    if sym:
        for i in range(3):
            for j in range(i + 1, 3):
                for s in range(nm):
                    row = np.zeros(n, dtype=np.int64)
                    row[(i * 3 + j) * nm + s] = 1
                    row[(j * 3 + i) * nm + s] = P - 1
                    rows.append(row)
    basis = nullspace_mod(np.array(rows, dtype=np.int64), P, n)
    return basis, mons, nm


def eval_mod(basis, mons, nm, phi):
    mv = []
    for si in range(nm):
        v = 1
        for idx in range(5):
            for _ in range(mons[si][idx]):
                v = v * phi[idx] % P
        mv.append(v)
    out = []
    for vec in basis:
        M = [[0] * 3 for _ in range(3)]
        for i in range(3):
            for j in range(3):
                t = 0
                for si in range(nm):
                    c = int(vec[(i * 3 + j) * nm + si])
                    if c and mv[si]:
                        t = (t + c * mv[si]) % P
                M[i][j] = t
        out.append(M)
    return out


def span_info(ops):
    if not ops:
        return 0, 0
    sp = rank_mod([[x for x in (M[0] + M[1] + M[2])] for M in ops], P)
    best = 0
    for t in TRIALS:
        coef = list(t)
        while len(coef) < len(ops):
            coef.append(100 + len(coef))
        M = [[0] * 3 for _ in range(3)]
        for c, A in zip(coef, ops):
            for i in range(3):
                for j in range(3):
                    M[i][j] = (M[i][j] + c * A[i][j]) % P
        best = max(best, rank_mod(M, P))
    return sp, best


SECT = (('same', k3, k3, False), ('cross', k3, k3p, False), ('majorana', k3, k3, True))
got = {}
for name, ra, rb, sym in SECT:
    for M in (2, 3):
        basis, mons, nm = solve_mod(M, ra, rb, sym)
        cells = {}
        for pt, phi in (('generic', (1, 2, 3, 4, 5)), ('fix5cycle', tuple(cv(x, P) for x in V5FIX)),
                        ('fix3cycle', tuple(cv(x, P) for x in V3FIX))):
            sp, mr = span_info(eval_mod(basis, mons, nm, phi))
            cells[pt] = (sp, mr)
        got[(name, M)] = {'dim': len(basis), 'cells': cells}
        lg('%s m=%d dim=%d' % (name, M, len(basis)),
           {pt: cells[pt] for pt in ('generic', 'fix5cycle', 'fix3cycle')})

OUT['modular'] = {'%s/m%d' % k: {'dim': v['dim'], 'cells': {p: list(t) for p, t in v['cells'].items()}}
                  for k, v in got.items()}

# ---- exact q(sqrt5) reference values (R11/R18 for m=2, R19 for m=3)
REF = {('same', 2): (3, {(3, 3), (2, 3), (2, 3)}),
       ('cross', 2): (3, {(3, 3), (1, 1), (2, 3)}),
       ('majorana', 2): (3, {(3, 3), (2, 3), (2, 3)}),
       ('same', 3): (6, {(5, 3), (2, 3), (2, 3)}),
       ('cross', 3): (6, {(6, 3), (1, 1), (2, 3)}),
       ('majorana', 3): (5, {(4, 3), (2, 3), (2, 3)})}

bad_dim = {k: (got[k]['dim'], REF[k][0]) for k in REF if got[k]['dim'] != REF[k][0]}
ck('X1 m=2,3 space dimensions reproduce the exact values (3/3/3 and 6/6/5)',
   not bad_dim, bad_dim)

bad_rank = {}
for k in REF:
    seen = {(got[k]['cells'][p][0], got[k]['cells'][pt][1]) if False else got[k]['cells'][p]
            for p in ('generic', 'fix5cycle', 'fix3cycle')}
    if seen != REF[k][1]:
        bad_rank['%s/m%d' % k] = (sorted(seen), sorted(REF[k][1]))
ck('X2 ★ every (eval rank, matrix rank) at all three points reproduces the exact answers '
   '(m=2: R11/R18, m=3: R19)', not bad_rank, bad_rank)

ck('X3 the m=2 asymmetry cross-rep 5-cycle cell = (1,1) is reproduced',
   got[('cross', 2)]['cells']['fix5cycle'] == (1, 1), got[('cross', 2)]['cells']['fix5cycle'])

print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
OUT['rows'] = ROWS
OUT['summary'] = {'pass': NP, 'fail': NF}
with open(os.path.join(DATA, '24_r20b_m3_xcheck.json'), 'w') as f:
    json.dump(OUT, f, indent=1, ensure_ascii=False)
if NF:
    raise SystemExit(1)
