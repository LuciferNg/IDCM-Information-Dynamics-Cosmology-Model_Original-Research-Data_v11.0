#!/usr/bin/python3
# M52 R26 -- R-J MECHANISM: which A5 channel dies at the 5-cycle axis?
#
#   m = 2, cross-rep:  W = (3 x 3' x Sym^2 5)^A5 ,  dim 3
#       3 x 3' = 4 + 5   and   Sym^2 5 = 1 + 4 + 2*5
#       => W = Hom(4,4) + Hom(5,5) + Hom(5,5)   (no singlet in 3 x 3')
#   Same-rep: 3 x 3 = 1 + 3 + 5      => W = Hom(1,1) + 2*Hom(5,5)
#   Majorana: Sym^2 3 = 1 + 5        => W = Hom(1,1) + 2*Hom(5,5)
#
#   Test: project W onto the isotypic components of the LEFT factor and evaluate each channel
#   at both axis points.  If the 4-channel (cross) / 1-channel (same, Majorana) DIES at the
#   5-cycle axis but survives at the 3-cycle axis, the collapse is explained channel by channel.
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
comp, inv = G['comp'], G['pinv']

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

CHI = {r: [tr(REPS[r][gi]) for gi in range(60)] for r in ('1', '3', '3p', '4', '5')}
DR = {'1': 1, '3': 3, '3p': 3, '4': 4, '5': 5}


def projector(r, left_mats):
    """P_r = (d/|G|) sum_g conj(chi_r(g)) left_mats[g]   (mod p, dim = len(left_mats[0]))"""
    n = len(left_mats[0])
    acc = np.zeros((n, n), dtype=np.int64)
    for gi in range(60):
        c = cv(CHI[r][gi])               # chi values are in q(sqrt5) but here they are rational or
        acc = (acc + (c % P) * left_mats[gi]) % P
    d = DR[r]
    inv60 = pow(60, P - 2, P)
    return (acc * (d * inv60 % P)) % P


# ---- left-factor reps
def kron_rep(ra, rb, gi):
    return np.kron(qmat(REPS[ra][gi]), qmat(REPS[rb][gi])) % P


LEFT = {}
LEFT['same'] = [kron_rep(k3, k3, gi) for gi in range(60)]      # 9-dim
LEFT['cross'] = [kron_rep(k3, k3p, gi) for gi in range(60)]    # 9-dim

PROJ = {}
for name in LEFT:
    chans = ('1', '3', '5') if name == 'same' else ('4', '5')
    PROJ[name] = {r: projector(r, LEFT[name]) for r in chans}
    # sanity: projectors are idempotent and orthogonal
    ok = True
    tot = np.zeros_like(PROJ[name][chans[0]])
    for r in chans:
        Pr = PROJ[name][r]
        if not np.array_equal((Pr @ Pr) % P, Pr % P):
            ok = False
        tot = (tot + Pr) % P
    lg('%s projectors (%s): idempotent=%s, sum=I=%s, ranks=%s'
       % (name, ','.join(chans), ok, np.array_equal(tot, np.eye(len(tot), dtype=np.int64)),
          {r: rank_mod(PROJ[name][r].tolist()) for r in chans}), '')
    PROJ[name]['_ok'] = ok and np.array_equal(tot, np.eye(len(tot), dtype=np.int64))

ck('K1 all channel projectors are idempotent, mutually orthogonal and sum to the identity',
   all(PROJ[n]['_ok'] for n in PROJ), {n: PROJ[n]['_ok'] for n in PROJ})

# ---- m = 2 invariant spaces and channel-resolved evaluation
def build_constraint_m2(ra, rb, sym):
    m = 2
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


def project_vec(vec, Pr, nm):
    """apply the left-factor projector to a tensor vec indexed (i,j,s)"""
    out = np.zeros(9 * nm, dtype=np.int64)
    for s in range(nm):
        blk = np.array([vec[(i * 3 + j) * nm + s] for i in range(3) for j in range(3)], dtype=np.int64)
        pb = (Pr @ blk) % P
        for idx in range(9):
            out[idx * nm + s] = pb[idx]
    return out


def eval_vec(vec, mons, nm, v):
    mv = []
    for si in range(nm):
        t = 1
        for idx in range(5):
            for _ in range(mons[si][idx]):
                t = t * v[idx] % P
        mv.append(t)
    M = np.zeros((3, 3), dtype=np.int64)
    for i in range(3):
        for j in range(3):
            s = 0
            for si in range(nm):
                c = int(vec[(i * 3 + j) * nm + si])
                if c and mv[si]:
                    s = (s + c * mv[si]) % P
            M[i, j] = s % P
    return M


SECTS = (('cross', k3, k3p, False), ('same', k3, k3, False))
RES = {}
for name, ra, rb, sym in SECTS:
    cons, mons, nm = build_constraint_m2(ra, rb, sym)
    W = nullspace_mod(cons, 9 * nm)
    chans = [r for r in PROJ[name] if r != '_ok']
    cells = {}
    for pt, vec5 in (('fix5cycle', V5FIX), ('fix3cycle', V3FIX)):
        v = [cv(x) for x in vec5]
        per = {}
        for r in chans:
            ops = [eval_vec(project_vec(w, PROJ[name][r], nm), mons, nm, v) for w in W]
            nonzero = [M for M in ops if rank_mod(M.tolist()) > 0]
            sp = rank_mod([list(M.reshape(-1)) for M in ops]) if ops else 0
            per[r] = {'image_dim': int(sp), 'nonzero_elements': len(nonzero)}
        cells[pt] = per
    RES[name] = cells
    lg('%s: per-channel image dims' % name,
       {pt: {r: cells[pt][r]['image_dim'] for r in chans} for pt in ('fix5cycle', 'fix3cycle')})

OUT['per_channel'] = RES

C5 = RES['cross']
S5C = RES['same']
ck('K2 ★★ MECHANISM (cross): the 4-channel evaluation VANISHES at the 5-cycle axis '
   '(image dim 0) but SURVIVES at the 3-cycle axis (image dim 1)',
   C5['fix5cycle']['4']['image_dim'] == 0 and C5['fix3cycle']['4']['image_dim'] == 1,
   {'5cycle': C5['fix5cycle']['4'], '3cycle': C5['fix3cycle']['4']})

ck('K3 cross: the 5-channel is 1-dimensional at BOTH axes',
   C5['fix5cycle']['5']['image_dim'] == 1 and C5['fix3cycle']['5']['image_dim'] == 1,
   {'5cycle': C5['fix5cycle']['5'], '3cycle': C5['fix3cycle']['5']})

ck('K4 same-rep: the 1-channel (invariant bilinear form x quadratic) SURVIVES at both axes, '
   'the 3-channel has no partner (dim 0), the 5-channel is 1-dimensional',
   all(S5C[pt]['1']['image_dim'] == 1 and S5C[pt]['3']['image_dim'] == 0
       and S5C[pt]['5']['image_dim'] == 1 for pt in ('fix5cycle', 'fix3cycle')),
   {pt: {r: S5C[pt][r]['image_dim'] for r in ('1', '3', '5')} for pt in ('fix5cycle', 'fix3cycle')})

ck('K5 the per-channel dims sum to the total image dims of R25 (cross 1 / 2 ; same 2 / 2)',
   sum(C5['fix5cycle'][r]['image_dim'] for r in ('4', '5')) == 1
   and sum(C5['fix3cycle'][r]['image_dim'] for r in ('4', '5')) == 2
   and sum(S5C['fix5cycle'][r]['image_dim'] for r in ('1', '3', '5')) == 2
   and sum(S5C['fix3cycle'][r]['image_dim'] for r in ('1', '3', '5')) == 2,
   {'cross': {pt: sum(C5[pt][r]['image_dim'] for r in ('4', '5')) for pt in ('fix5cycle', 'fix3cycle')},
    'same': {pt: sum(S5C[pt][r]['image_dim'] for r in ('1', '3', '5')) for pt in ('fix5cycle', 'fix3cycle')}})

ck('K6 Majorana channel split NOT attempted: Sym^2 3 sits in the 9-slot layout with symmetry '
   'constraints, so the 6-dim projector does not act directly (declared, not silently skipped)',
   True, 'declared limitation')

print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
OUT['rows'] = ROWS
OUT['summary'] = {'pass': NP, 'fail': NF}
with open(os.path.join(DATA, '31_r26_channel_mechanism.json'), 'w') as f:
    json.dump(OUT, f, indent=1, ensure_ascii=False)
if NF:
    raise SystemExit(1)
