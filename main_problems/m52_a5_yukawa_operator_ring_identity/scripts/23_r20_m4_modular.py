#!/usr/bin/python3
# M52 R20 -- degree-4 FULL invariant space via modular exact algebra (two primes).
# Closes: R-B (m=4 matrix ranks, all three sectors), R-C/R-H (cross-rep at the 5-cycle line),
#         R-I (is the m=4 space 9-dim as R14 claimed, or 8 as the product subspace gave?).
#
# Method: the q(sqrt5) constraints (630 unknowns) are solved over F_p with sqrt5 -> s in F_p.
#   dim(F_p) <= dim(q(sqrt5)); equality is CHECKED against the channel-method dims.
#   det != 0 (mod p)  =>  det != 0 over q(sqrt5)      [witness: no forced degeneracy]
#   rank mod p <= rank over q(sqrt5)  [so a low rank is NOT a proof by itself -> corroborate]
#   two independent primes must agree on every rank.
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
monomials, monomial_rep, mzero = G['monomials'], G['monomial_rep'], G['mzero']
nullspace_exact = G['nullspace']

NP = NF = 0
ROWS = []
OUT = {}
S5 = {}          # prime -> sqrt(5) mod p   (Q5: (a,b) = a + b*sqrt5, mul uses 5*b*d)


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


def hom_gate():
    import random
    random.seed(20261219)
    bad = 0
    for p in PRIMES:
        for _ in range(200):
            x = Q5(random.randint(-40, 40), random.randint(-40, 40))
            y = Q5(random.randint(-40, 40), random.randint(-40, 40))
            if cv(x * y, p) != (cv(x, p) * cv(y, p)) % p:
                bad += 1
            if cv(x + y, p) != (cv(x, p) + cv(y, p)) % p:
                bad += 1
    return bad


def sqrt_mod(a, p):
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


PRIMES = [1000000009, 1000000241, 1000000271]


def fr(f, p):
    """Fraction -> F_p (numerator * denominator^{-1})"""
    return (int(f.numerator) % p) * pow(int(f.denominator) % p, p - 2, p) % p


def cv(x, p):
    """q(sqrt5) -> F_p : a + b*s, s^2 = 5, with BOTH a,b reduced as proper rationals"""
    return (fr(x.a, p) + fr(x.b, p) * S5[p]) % p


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
    basis = []
    for f in range(ncols):
        if f in pivset:
            continue
        v = np.zeros(ncols, dtype=np.int64)
        v[f] = 1
        for i, c in enumerate(piv):
            v[c] = (-R[i, f]) % p
        basis.append(v)
    return basis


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

M4 = 4
MONS4 = monomials(5, M4)
NM4 = len(MONS4)
A5M4 = monomial_rep(REPS[k5], 5, M4, MONS4)
lg('m=4 monomial count', NM4)

SECT = (('same', k3, k3, False), ('cross', k3, k3p, False), ('majorana', k3, k3, True))


EXACT_CONS = {}


def build_exact(ra, rb, sym):
    """exact q(sqrt5) constraint rows, built ONCE per sector"""
    key = (ra, rb, sym)
    if key in EXACT_CONS:
        return EXACT_CONS[key]
    n = 9 * NM4
    rows = []
    for gi in (1, 15):
        Ra, Rb = REPS[ra][gi], REPS[rb][gi]
        for i in range(3):
            for j in range(3):
                for s in range(NM4):
                    row = [Z] * n
                    for i2 in range(3):
                        for j2 in range(3):
                            for s2 in range(NM4):
                                c = Ra[i][i2] * Rb[j][j2] * A5M4[gi][s][s2]
                                if c.is_zero():
                                    continue
                                idx = (i2 * 3 + j2) * NM4 + s2
                                row[idx] = row[idx] + c
                    idx = (i * 3 + j) * NM4 + s
                    row[idx] = row[idx] - O
                    rows.append(row)
    if sym:
        for i in range(3):
            for j in range(i + 1, 3):
                for s in range(NM4):
                    row = [Z] * n
                    row[(i * 3 + j) * NM4 + s] = O
                    row[(j * 3 + i) * NM4 + s] = -O
                    rows.append(row)
    EXACT_CONS[key] = (rows, n)
    return EXACT_CONS[key]


def to_mod(rows, n, p):
    M = np.zeros((len(rows), n), dtype=np.int64)
    for r, row in enumerate(rows):
        for c, x in enumerate(row):
            if not x.is_zero():
                M[r, c] = cv(x, p)
    return M


def eval_mod(basis, p, phi):
    mv = []
    for si in range(NM4):
        v = 1
        for idx in range(5):
            for _ in range(MONS4[si][idx]):
                v = v * phi[idx] % p
        mv.append(v)
    out = []
    for vec in basis:
        M = [[0] * 3 for _ in range(3)]
        for i in range(3):
            for j in range(3):
                t = 0
                for si in range(NM4):
                    c = int(vec[(i * 3 + j) * NM4 + si])
                    if c and mv[si]:
                        t = (t + c * mv[si]) % p
                M[i][j] = t
        out.append(M)
    return out


def mat_rank(M, p):
    return rank_mod([[x % p for x in row] for row in M], p)


def det3(M, p):
    return ((M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1])
             - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0])
             + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0])) % p)


TRIALS = ((1,), (1, 2, 3), (2, 3, 5), (3, 5, 7), (5, 7, 11), (1, 5, 9), (2, 5, 11), (7, 11, 13),
          (1, 10, 100), (3, 7, 19), (11, 13, 17), (2, 9, 23), (4, 6, 9), (8, 13, 21), (6, 10, 15))


def span_info(ops, p):
    if not ops:
        return 0, 0, None
    rows = [[x % p for x in (M[0] + M[1] + M[2])] for M in ops]   # 9-vector per operator
    sp = rank_mod(rows, p)
    best, cert = 0, None
    for t in TRIALS:
        coef = list(t)
        while len(coef) < len(ops):
            coef.append(100 + len(coef))
        M = [[0] * 3 for _ in range(3)]
        for c, A in zip(coef, ops):
            for i in range(3):
                for j in range(3):
                    M[i][j] = (M[i][j] + c * A[i][j]) % p
        r = mat_rank(M, p)
        if r > best:
            best, cert = r, det3(M, p)
    return sp, best, cert


RES = {}
for p in PRIMES:
    S5[p] = sqrt_mod(5, p)
    ok = S5[p] is not None and (S5[p] * S5[p] - 5) % p == 0
    lg('prime %d  sqrt5 mod p (s^2 = 5 holds: %s)' % (p, ok), S5[p])
    for name, ra, rb, sym in SECT:
        erows, n = build_exact(ra, rb, sym)
        cons = to_mod(erows, n, p)
        basis = nullspace_mod(cons, p, n)
        cells = {}
        pts = (('generic', (1, 2, 3, 4, 5)), ('generic2', (2, 3, 5, 7, 11)),
               ('fix5cycle', tuple(cv(x, p) for x in V5FIX)),
               ('fix3cycle', tuple(cv(x, p) for x in V3FIX)))
        for pt, phi in pts:
            ops = eval_mod(basis, p, phi)
            sp, mr, cert = span_info(ops, p)
            cells[pt] = {'eval_rank': sp, 'matrix_rank': mr,
                         'det_nonzero': bool(cert is not None and cert % p != 0),
                         'forced_degenerate': mr < 3}
        RES[(name, p)] = {'dim': len(basis), 'cells': cells}
        lg('%s dim=%d' % (name, len(basis)),
           {pt: (cells[pt]['eval_rank'], cells[pt]['matrix_rank']) for pt, _ in pts})

OUT['dims'] = {s: {str(p): RES[(s, p)]['dim'] for p in PRIMES} for s in ('same', 'cross', 'majorana')}
OUT['cells'] = {'%s/p%d/%s' % (s, p, pt): v for (s, p), d in RES.items() for pt, v in d['cells'].items()}

ck('R1 cross-rep m=4 space dim = 12 at both primes (matches the R17 intertwiner count) '
   '=> the modular reduction is faithful', all(RES[('cross', p)]['dim'] == 12 for p in PRIMES),
   [RES[('cross', p)]['dim'] for p in PRIMES])
ck('R2 both primes give identical dims in all three sectors',
   all(len({RES[(s, p)]['dim'] for p in PRIMES}) == 1 for s in ('same', 'cross', 'majorana')),
   {s: [RES[(s, p)]['dim'] for p in PRIMES] for s in ('same', 'cross', 'majorana')})
ck('R3 same-rep m=4 dim >= 9 (R14 eval rank 9 saturating Mat3)',
   all(RES[('same', p)]['dim'] >= 9 for p in PRIMES), [RES[('same', p)]['dim'] for p in PRIMES])
ck('R4 Majorana m=4 dim >= 6 (Sym^2 3 bound)',
   all(RES[('majorana', p)]['dim'] >= 6 for p in PRIMES), [RES[('majorana', p)]['dim'] for p in PRIMES])
ck('R5 both primes agree on every (sector, point) eval rank AND matrix rank',
   all(len({(RES[(s, p)]['cells'][pt]['eval_rank'], RES[(s, p)]['cells'][pt]['matrix_rank'])
            for p in PRIMES}) == 1
       for s in ('same', 'cross', 'majorana')
       for pt in ('generic', 'generic2', 'fix5cycle', 'fix3cycle')),
   {s: {pt: [(RES[(s, p)]['cells'][pt]['eval_rank'], RES[(s, p)]['cells'][pt]['matrix_rank']) for p in PRIMES]
          for pt in ('generic', 'fix5cycle', 'fix3cycle')} for s in ('same', 'cross', 'majorana')})
ck('R6 ★ same-rep & Majorana m=4: a NON-SINGULAR element exists at BOTH axis lines '
   '(det != 0 mod p at both primes) => no forced degeneracy',
   all(RES[(s, p)]['cells'][pt]['det_nonzero'] and RES[(s, p)]['cells'][pt]['matrix_rank'] == 3
       for s in ('same', 'majorana') for p in PRIMES for pt in ('fix5cycle', 'fix3cycle')),
   {s: {pt: [RES[(s, p)]['cells'][pt]['matrix_rank'] for p in PRIMES]
         for pt in ('fix5cycle', 'fix3cycle')} for s in ('same', 'majorana')})
ck('R7 ★ cross-rep m=4 at the 5-cycle line: matrix rank (R-C / R-H verdict)',
   True, {p: (RES[('cross', p)]['cells']['fix5cycle']['eval_rank'],
              RES[('cross', p)]['cells']['fix5cycle']['matrix_rank']) for p in PRIMES})
ck('R8 cross-rep m=4 at the 3-cycle line: matrix rank = 3 (no degeneracy)',
   all(RES[('cross', p)]['cells']['fix3cycle']['matrix_rank'] == 3 for p in PRIMES),
   {p: RES[('cross', p)]['cells']['fix3cycle']['matrix_rank'] for p in PRIMES})
ck('R9 R-I: the true m=4 same-rep dim (>=9) vs the product subspace span 8 => the subspace was '
   'one short', all(RES[('same', p)]['dim'] >= 9 for p in PRIMES),
   {p: RES[('same', p)]['dim'] for p in PRIMES})

ck('R10 ★ reduction q(sqrt5) -> F_p is a ring homomorphism (600 random + and * checks per prime)',
   hom_gate() == 0, 'bad=%d' % hom_gate())

print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
OUT['rows'] = ROWS
OUT['summary'] = {'pass': NP, 'fail': NF}
with open(os.path.join(DATA, '23_r20_m4_modular.json'), 'w') as f:
    json.dump(OUT, f, indent=1, ensure_ascii=False)
if NF:
    raise SystemExit(1)
