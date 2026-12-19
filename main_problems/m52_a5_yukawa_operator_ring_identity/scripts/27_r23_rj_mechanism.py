#!/usr/bin/python3
# M52 R23 -- R-J mechanism, diagnostic step (NOT an ansatz fit):
#   hypothesis H: at the 5-cycle-fixed line, the CROSS-REP image is the rank-1 map
#                 "onto the h-fixed line of V3, killing the h-fixed line of V3'".
#   If H holds for every m = 2..5 while the same-rep / Majorana images (dim 2) do not have this
#   form, then the 5-vs-3 dichotomy is explained by WHICH invariant line survives -- not by taste.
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


def fixed_vec(rep_key, gi):
    """h-fixed vectors of a 3x3 rep (kernel of rho(gi) - I) mod p"""
    R = qmat(REPS[rep_key][gi])
    D = (R - np.eye(3, dtype=np.int64)) % P
    return nullspace_mod(D, 3)


FX = {('3', 'fix5'): fixed_vec(k3, g5i), ('3p', 'fix5'): fixed_vec(k3p, g5i),
      ('3', 'fix3'): fixed_vec(k3, g3i), ('3p', 'fix3'): fixed_vec(k3p, g3i)}
lg('dim of h-fixed lines in V3 / V3-prime',
   {k: len(v) for k, v in FX.items()})
ck('M1 each 3-dim rep has a 1-dim fixed line on both axes (the axis direction)',
   all(len(v) == 1 for v in FX.values()), {k: len(v) for k, v in FX.items()})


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


def image_mats(basis, mons, nm, v):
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
    return ops


def image_basis(ops):
    if not ops:
        return []
    R, piv = rref_mod([list(M.reshape(-1)) for M in ops])
    out = []
    for i in range(len(piv)):
        M = np.zeros((3, 3), dtype=np.int64)
        for idx in range(9):
            M[idx // 3, idx % 3] = int(R[i][idx]) % P
        out.append(M)
    return out


def col_space(M):
    """basis of the column space of a 3x3 matrix"""
    return nullspace_mod(np.array(M, dtype=np.int64).T, 3) if rank_mod(M.tolist()) < 3 else None


def in_span_upto(M, vecs):
    """is every column of M in span(vecs)?"""
    rows = [list(v) for v in vecs]
    for j in range(3):
        rows.append([int(M[i][j]) % P for i in range(3)])
    return rank_mod(rows) == len(vecs)


SECTS = (('cross', k3, k3p, False), ('same', k3, k3, False), ('majorana', k3, k3, True))
RES = {}
for name, ra, rb, sym in SECTS:
    for m in (2, 3, 4, 5):
        cons, mons, nm = build_constraint(m, ra, rb, sym)
        basis = nullspace_mod(cons, 9 * nm)
        cells = {}
        for pt, vec5, key3, key3p in (('fix5cycle', V5FIX, ('3', 'fix5'), ('3p', 'fix5')),
                                     ('fix3cycle', V3FIX, ('3', 'fix3'), ('3p', 'fix3'))):
            img = image_basis(image_mats(basis, mons, nm, [cv(x) for x in vec5]))
            u = FX[key3][0] if FX[key3] else None      # h-fixed line in the LEFT rep
            w = FX[key3p][0] if FX[key3p] else None    # h-fixed line in the RIGHT rep
            cells[pt] = {'dim': len(img),
                         'rank_max': max([rank_mod(M.tolist()) for M in img]) if img else 0}
            if img and u is not None:
                # H1: every image element maps INTO the h-fixed line u
                cells[pt]['into_u'] = all(in_span_upto(M, [u]) for M in img)
            if img and w is not None:
                # H2: every image element KILLS the h-fixed line w  (M w = 0)
                cells[pt]['kills_w'] = all(
                    all(sum(int(M[i][j]) * int(w[j]) for j in range(3)) % P == 0 for i in range(3))
                    for M in img)
            # H3: every image element maps INTO the h-fixed line of the LEFT rep only up to the
            #     full fixed space (sanity: a generic matrix would fail)
            cells[pt]['generic_fails_H1'] = not in_span_upto(
                np.array([[1 if i == j else 0 for j in range(3)] for i in range(3)], dtype=np.int64), [u]) \
                if u is not None else None
        RES[(name, m)] = cells
    lg('%s: ' % name, {m: (RES[(name, m)]['fix5cycle']['dim'], RES[(name, m)]['fix5cycle']['rank_max'],
                           RES[(name, m)]['fix5cycle'].get('into_u'),
                           RES[(name, m)]['fix5cycle'].get('kills_w'),
                           RES[(name, m)]['fix3cycle']['dim'], RES[(name, m)]['fix3cycle'].get('into_u'))
                        for m in (2, 3, 4, 5)})

OUT['table'] = {'%s/m%d/%s' % (a, b, pt): {k: (bool(v) if isinstance(v, (bool, np.bool_)) else v)
                                           for k, v in c.items()}
                for (a, b), cs in RES.items() for pt, c in cs.items()}

ck('M2 ★ H (cross-rep, 5-cycle line, m=2..5): every image element maps INTO the h-fixed line of V3 '
   '=> the image is the rank-1 map onto the axis direction',
   all(RES[('cross', m)]['fix5cycle'].get('into_u') for m in (2, 3, 4, 5)),
   {m: RES[('cross', m)]['fix5cycle'].get('into_u') for m in (2, 3, 4, 5)})

ck('M3 ★ H holds for the cross-rep 5-cycle line but NOT for the same-rep / Majorana images '
   '(those have dim 2 and are not confined to one line)',
   all(not RES[(s, m)]['fix5cycle'].get('into_u') for s in ('same', 'majorana') for m in (2, 3, 4)),
   {s: {m: RES[(s, m)]['fix5cycle'].get('into_u') for m in (2, 3, 4)} for s in ('same', 'majorana')})

ck('M4 cross-rep at the 3-cycle line does NOT satisfy H (it has dim 2) '
   '=> the 5-vs-3 dichotomy is exactly the survival of a single invariant line',
   all(RES[('cross', m)]['fix3cycle']['dim'] == 2 and not RES[('cross', m)]['fix3cycle'].get('into_u')
       for m in (2, 3, 4, 5)),
   {m: (RES[('cross', m)]['fix3cycle']['dim'], RES[('cross', m)]['fix3cycle'].get('into_u'))
    for m in (2, 3, 4, 5)})

ck('M5 cross-rep at the 5-cycle line also KILLS the h-fixed line of V3-prime (full rank-1 structure)',
   all(RES[('cross', m)]['fix5cycle'].get('kills_w') for m in (2, 3, 4, 5)),
   {m: RES[('cross', m)]['fix5cycle'].get('kills_w') for m in (2, 3, 4, 5)})

print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
OUT['rows'] = ROWS
OUT['summary'] = {'pass': NP, 'fail': NF}
with open(os.path.join(DATA, '27_r23_rj_mechanism.json'), 'w') as f:
    json.dump(OUT, f, indent=1, ensure_ascii=False)
if NF:
    raise SystemExit(1)
