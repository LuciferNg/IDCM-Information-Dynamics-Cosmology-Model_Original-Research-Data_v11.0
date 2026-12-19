#!/usr/bin/python3
# M52 R22 -- R-J: WHY is the cross-rep matrix rank exactly 1 on the 5-cycle-fixed line, at every degree?
#
# Structure verified here (group data exact q(sqrt5); invariant spaces solved mod p = 1e9+9):
#   (L1) V5 = the traceless part of Sym^2(V3)   [character identity, exact, 60 elements, both 3-dim irreps]
#        => an axis-fixed vector in V5 is the QUADRUPOLE of that rotation axis.
#   (L2) at ANY axis point the whole invariant space evaluates into a 2-dimensional subspace of Mat3
#        of the shape span{I, M} (measured for every sector and every m = 2..5, both axes)
#        => the 9-dim matrix space collapses to 2 at the axes, at EVERY degree.
#   (L3) cross-rep x 5-cycle: tr Y(v) = 0 identically AND rank(M) = 1
#        => every Y(v) = b*M is rank <= 1  => one massless quark, at EVERY degree.
#   (L4) same-rep and Majorana keep a rank-3 element at both axes, every degree => no forced degeneracy.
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
comp = G['comp']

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

# ---------------------------------------------------------------- (L1) character identity (exact)
BAD = 0
for kk in (k3, k3p):
    for gi in range(60):
        c = tr(REPS[kk][gi])
        g2 = A5.index(comp(A5[gi], A5[gi]))
        c2 = tr(REPS[kk][g2])
        if not ((c * c + c2) / Q5(2) - Q5(1) == tr(REPS[k5][gi])):
            BAD += 1
ck('S1 ★ (L1) V5 is the TRACELESS part of Sym^2(V3): chi(Sym^2 V3) - 1 = chi(V5), exact q(sqrt5), '
   'all 60 elements and BOTH 3-dim irreps => an axis-fixed VEV is a QUADRUPOLE',
   BAD == 0, 'mismatches=%d' % BAD)


def fix_basis_exact(gi):
    rr = []
    for r in range(5):
        row = list(REPS[k5][gi][r])
        row[r] = row[r] - O
        rr.append(row)
    return nullspace_exact(rr)


V5FIX = fix_basis_exact(g5i)[0]
V3FIX = fix_basis_exact(g3i)[0]
lg('point stabilisers of the two axis lines', (G['order'](A5[g5i]), G['order'](A5[g3i])))


# ---------------------------------------------------------------- invariant spaces (mod p)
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
        K = np.kron(np.kron(Ra, Rb) % P, A) % P      # reduce between the two krons (int64 overflow guard)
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


def eval_at(basis, mons, nm, v):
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


TRIALS = ((1, 0, 0), (0, 1, 0), (1, 1, 0), (1, 2, 3), (3, 5, 7), (5, 7, 11), (2, 9, 23), (4, 6, 15),
          (7, 11, 13), (3, 7, 19))


def image_cell(ops):
    """structure of the image: work in an IMAGE BASIS (rref of the flattened evaluations),
       not on random combinations of the space basis (that sampling is a known debt, cf. N-C)."""
    if not ops:
        return {'dim': 0, 'in_span_I_M': True, 'trace_zero': True, 'M_rank': 0, 'matrix_rank': 0}
    flat = [list(M.reshape(-1)) for M in ops]
    R, piv = rref_mod(flat)
    dim = len(piv)
    img = []
    for i in range(dim):
        M = np.zeros((3, 3), dtype=np.int64)
        for idx in range(9):
            M[idx // 3, idx % 3] = int(R[i][idx]) % P
        img.append(M)
    trace_zero = all(int(np.trace(M)) % P == 0 for M in img)
    # generic element of the image (combination of the image basis)
    Mg = np.zeros((3, 3), dtype=np.int64)
    for c, Mk in zip((1, 3, 5, 7, 11, 13, 17, 19), img):
        Mg = (Mg + c * Mk) % P
    rM = rank_mod(Mg.tolist())
    in_span = True
    for M in img:
        b = None
        for (i, j) in ((0, 1), (0, 2), (1, 2), (1, 0), (2, 0), (2, 1)):
            if int(Mg[i][j]) % P:
                b = int(M[i][j]) * pow(int(Mg[i][j]), P - 2, P) % P
                break
        if b is None:
            d = (int(Mg[0][0]) - int(Mg[1][1])) % P
            b = 0 if not d else ((int(M[0][0]) - int(M[1][1])) % P * pow(d, P - 2, P) % P)
        a = (int(M[0][0]) - b * int(Mg[0][0])) % P
        for i in range(3):
            for j in range(3):
                if ((a if i == j else 0) + b * int(Mg[i][j])) % P != int(M[i][j]) % P:
                    in_span = False
    best = max([rank_mod(M.tolist()) for M in img] +
               [rank_mod(((c1 * img[0] + c2 * img[1]) % P).tolist())
                for (c1, c2) in ((1, 0), (0, 1), (1, 1), (1, 2), (2, 3), (3, 5), (5, 8), (7, 11))]
               if len(img) >= 2 else [rank_mod(M.tolist()) for M in img])
    return {'dim': int(dim), 'in_span_I_M': bool(in_span), 'trace_zero': bool(trace_zero),
            'M_rank': int(rM), 'matrix_rank': int(best)}


SECT = (('same', k3, k3, False), ('cross', k3, k3p, False), ('majorana', k3, k3, True))
MS = (2, 3, 4, 5)
RES = {}
for name, ra, rb, sym in SECT:
    for m in MS:
        cons, mons, nm = build_constraint(m, ra, rb, sym)
        basis = nullspace_mod(cons, 9 * nm)
        cells = {}
        for pt, vec5 in (('fix5cycle', V5FIX), ('fix3cycle', V3FIX)):
            cells[pt] = image_cell(eval_at(basis, mons, nm, [cv(x) for x in vec5]))
        RES[(name, m)] = {'dim': len(basis), 'cells': cells}
    lg('%s: m -> (space dim, image dim @5, rank @5, image dim @3, rank @3)' % name,
       {m: (RES[(name, m)]['dim'], RES[(name, m)]['cells']['fix5cycle']['dim'],
            RES[(name, m)]['cells']['fix5cycle']['matrix_rank'],
            RES[(name, m)]['cells']['fix3cycle']['dim'],
            RES[(name, m)]['cells']['fix3cycle']['matrix_rank']) for m in MS})

OUT['table'] = {'%s/m%d/%s' % (a, b, pt): d for (a, b), dd in RES.items() for pt, d in dd['cells'].items()}
OUT['dims'] = {'%s/m%d' % k: v['dim'] for k, v in RES.items()}

ck('S2 space dims at m=4 reproduce R20 (same 12 / cross 12 / majorana 10)',
   (RES[('same', 4)]['dim'], RES[('cross', 4)]['dim'], RES[('majorana', 4)]['dim']) == (12, 12, 10),
   (RES[('same', 4)]['dim'], RES[('cross', 4)]['dim'], RES[('majorana', 4)]['dim']))

ck('S3 ★ (L2) every sector, every m = 2..5, BOTH axes: the image lies in span{I, M} with dim <= 2 '
   '=> the 9-dim matrix space collapses to 2 at the axes at EVERY degree',
   all(RES[(s, m)]['cells'][pt]['in_span_I_M'] and RES[(s, m)]['cells'][pt]['dim'] <= 2
       for s in ('same', 'cross', 'majorana') for m in MS for pt in ('fix5cycle', 'fix3cycle')),
   'violations=%d' % sum(1 for s in ('same', 'cross', 'majorana') for m in MS
                         for pt in ('fix5cycle', 'fix3cycle')
                         if not (RES[(s, m)]['cells'][pt]['in_span_I_M']
                                 and RES[(s, m)]['cells'][pt]['dim'] <= 2)))

ck('S4 ★ (L3) cross-rep x 5-cycle: trace vanishes identically AND the generic image element has rank 1 '
   '=> every Y(v) has rank <= 1, at EVERY m = 2..5',
   all(RES[('cross', m)]['cells']['fix5cycle']['trace_zero']
       and RES[('cross', m)]['cells']['fix5cycle']['M_rank'] == 1 for m in MS),
   {m: (RES[('cross', m)]['cells']['fix5cycle']['trace_zero'],
        RES[('cross', m)]['cells']['fix5cycle']['M_rank'],
        RES[('cross', m)]['cells']['fix5cycle']['matrix_rank']) for m in MS})

ck('S5 (L4) same-rep and Majorana: a rank-3 element exists at BOTH axes for every m = 2..5 '
   '=> no forced degeneracy at any degree',
   all(RES[(s, m)]['cells'][pt]['matrix_rank'] == 3 for s in ('same', 'majorana')
       for m in MS for pt in ('fix5cycle', 'fix3cycle')),
   {s: {m: (RES[(s, m)]['cells']['fix5cycle']['matrix_rank'],
               RES[(s, m)]['cells']['fix3cycle']['matrix_rank']) for m in MS} for s in ('same', 'majorana')})

ck('S6 cross-rep x 3-cycle: rank 3 at every m = 2..5 (the 5-cycle collapse does NOT transfer)',
   all(RES[('cross', m)]['cells']['fix3cycle']['matrix_rank'] == 3 for m in MS),
   {m: RES[('cross', m)]['cells']['fix3cycle']['matrix_rank'] for m in MS})

print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
OUT['rows'] = ROWS
OUT['summary'] = {'pass': NP, 'fail': NF}
with open(os.path.join(DATA, '26_r22_rj_theorem.json'), 'w') as f:
    json.dump(OUT, f, indent=1, ensure_ascii=False)
if NF:
    raise SystemExit(1)
