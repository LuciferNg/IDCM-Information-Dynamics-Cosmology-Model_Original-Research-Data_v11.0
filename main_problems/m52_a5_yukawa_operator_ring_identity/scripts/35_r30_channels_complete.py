#!/usr/bin/python3
# M52 R30 -- MA2 + MA3: complete the channel picture.
#
#   MA2: Majorana (Sym^2 3) channel split.  Sym^2 3 lives in the 9-slot (i,j) layout with the
#        symmetry constraint M = M^T, so a 6x6 projector cannot act directly.  Fix: conjugate it
#        through the incidence matrix B (9x6), G = B^T B = diag(1,1,1,2,2,2):
#              P9_r = B P6_r G^{-1} B^T      (sum_r P9_r = Pi, the symmetriser -- not the identity)
#   MA3: why is the same-rep image 2-dimensional when R27's character bound allows 3?
#        Measured per-channel: 1-channel -> 1, 5-channel -> 1.  Test the sharper rule
#              image dim of channel r  <=  min( n_r , mult(trivial in V_r|H) )
#        over every measured cell, and test that the 5-channel reaches its full 2 at a GENERIC point
#        (so the deficiency is axis-specific, not structural).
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

CHI = {r: [tr(REPS[r][gi]) for gi in range(60)] for r in ('1', '3', '3p', '4', '5')}
DR = {'1': 1, '3': 3, '3p': 3, '4': 4, '5': 5}
INV60 = pow(60, P - 2, P)


def projector_on(r, mats, dim):
    acc = np.zeros((dim, dim), dtype=np.int64)
    for gi in range(60):
        acc = (acc + (cv(CHI[r][gi]) % P) * mats[gi]) % P
    return (acc * (DR[r] * INV60 % P)) % P


# ---- incidence matrix B (9x6) for the symmetric basis
SB = [(0, 0), (1, 1), (2, 2), (0, 1), (0, 2), (1, 2)]
B = np.zeros((9, 6), dtype=np.int64)
for s, (a, b) in enumerate(SB):
    B[a * 3 + b, s] = 1
    B[b * 3 + a, s] = 1
Gm = (B.T @ B) % P
invG = np.zeros((6, 6), dtype=np.int64)
for i in range(6):
    invG[i, i] = pow(int(Gm[i, i]), P - 2, P)
ck('U0 incidence matrix: G = B^T B = diag(1,1,1,2,2,2) as expected',
   [int(Gm[i, i]) for i in range(6)] == [1, 1, 1, 2, 2, 2] and int(np.abs(Gm - np.diag(np.diag(Gm))).sum()) == 0,
   [int(Gm[i, i]) for i in range(6)])


def sym2_mat(R):
    """6x6 action of R on symmetric 3x3 matrices in the basis {E_aa, E_ab+E_ba};
    coefficient = (c,d) entry of R E_s R^T (Gram diag(1,1,1,2,2,2) cancels exactly)."""
    Mx = np.zeros((6, 6), dtype=np.int64)
    for s, (a, b) in enumerate(SB):
        E = np.zeros((3, 3), dtype=np.int64)
        E[a, b] = 1
        if a != b:
            E[b, a] = 1
        T = (R @ E % P) @ R.T % P
        for t, (c, d) in enumerate(SB):
            Mx[t, s] = int(T[c, d]) % P
    return Mx


PI9 = (B @ invG % P) @ B.T % P          # symmetriser onto the symmetric subspace

KRON = {}
for name, ra, rb in (('same', k3, k3), ('cross', k3, k3p), ('majorana', k3, k3)):
    KRON[name] = [np.kron(qmat(REPS[ra][gi]), qmat(REPS[rb][gi])) % P for gi in range(60)]

# majorana channel projectors via conjugation through B
SYM2 = [sym2_mat(qmat(REPS[k3][gi])) for gi in range(60)]
P6 = {r: projector_on(r, SYM2, 6) for r in ('1', '5')}
PROJ = {}
for r in ('1', '5'):
    PROJ[r] = (B @ P6[r] % P) @ invG % P
    PROJ[r] = (PROJ[r] @ B.T) % P

bad_h = 0
for gi in range(60):
    gj = (gi * 7 + 11) % 60
    gk = A5.index(G['comp'](A5[gi], A5[gj]))
    if not np.array_equal((SYM2[gi] @ SYM2[gj]) % P, SYM2[gk]):
        bad_h += 1
ck('U0b the 6x6 Sym^2 3 representation is a homomorphism (60 pairs) and its 1/5 projectors have '
   'ranks 1 and 5 with P1+P5 = I', bad_h == 0
   and rank_mod(P6['1'].tolist()) == 1 and rank_mod(P6['5'].tolist()) == 5
   and np.array_equal((P6['1'] + P6['5']) % P, np.eye(6, dtype=np.int64)), {'bad': bad_h})

ok_idem = all(np.array_equal((PROJ[r] @ PROJ[r]) % P, PROJ[r]) for r in PROJ)
ok_sum = np.array_equal((PROJ['1'] + PROJ['5']) % P, PI9)
lg('majorana 9-slot projectors', {'idempotent': ok_idem, 'sum=Pi': ok_sum,
                                  'ranks': {r: rank_mod(PROJ[r].tolist()) for r in PROJ}})
ck('U1 ★ majorana projectors (9-slot, via B conjugation) are idempotent and sum to the symmetriser Pi',
   ok_idem and ok_sum, {'ranks': {r: rank_mod(PROJ[r].tolist()) for r in PROJ}})

# ---- invariants and per-channel evaluation
def build_constraint(ra, rb, sym):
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


def channel_dims(name, ra, rb, sym, chans, proj):
    cons, mons, nm = build_constraint(ra, rb, sym)
    W = nullspace_mod(cons, 9 * nm)
    cells = {}
    pts = {'fix5cycle': V5FIX, 'fix3cycle': V3FIX,
           'generic': [Q5(1), Q5(2), Q5(3), Q5(5), Q5(7)]}
    for pt, vec5 in pts.items():
        v = [cv(x) for x in vec5]
        per = {}
        for r in chans:
            ops = [eval_vec(project_vec(w, proj[r], nm), mons, nm, v) for w in W]
            per[r] = rank_mod([list(M.reshape(-1)) for M in ops]) if ops else 0
        cells[pt] = per
    return cells, len(W)


CROSS, d_cross = channel_dims('cross', k3, k3p, False, ('4', '5'),
                              {'4': projector_on('4', KRON['cross'], 9),
                               '5': projector_on('5', KRON['cross'], 9)})
SAME, d_same = channel_dims('same', k3, k3, False, ('1', '3', '5'),
                            {r: projector_on(r, KRON['same'], 9) for r in ('1', '3', '5')})
MAJ, d_maj = channel_dims('majorana', k3, k3, True, ('1', '5'), PROJ)
lg('per-channel image dims', {'cross': CROSS, 'same': SAME, 'majorana': MAJ})
lg('space dims', {'cross': d_cross, 'same': d_same, 'majorana': d_maj})

ck('U2 ★ MA2 CLOSED: majorana channel split now measurable -- 1-channel and 5-channel both give '
   'a 1-dimensional image at BOTH axes (total 2, matching R25)',
   MAJ['fix5cycle'] == {'1': 1, '5': 1} and MAJ['fix3cycle'] == {'1': 1, '5': 1},
   {'5cycle': MAJ['fix5cycle'], '3cycle': MAJ['fix3cycle']})

ck('U3 ★ MA3: the same-rep 5-channel reaches its FULL 2 at a generic point but only 1 at the axes '
   '=> the deficiency is axis-specific (a C_k fixed-point effect), not structural',
   SAME['generic']['5'] == 2 and SAME['fix5cycle']['5'] == 1 and SAME['fix3cycle']['5'] == 1,
   {'generic': SAME['generic'], '5cycle': SAME['fix5cycle'], '3cycle': SAME['fix3cycle']})

# multiplicity of the trivial rep inside V_r restricted to <h>   (from R27)
def mult_trivial(r, k):
    return {('1', 5): 1, ('3', 5): 1, ('3p', 5): 1, ('4', 5): 0, ('5', 5): 1,
            ('1', 3): 1, ('3', 3): 1, ('3p', 3): 1, ('4', 3): 2, ('5', 3): 1}[(r, k)]


NC = {'4': 1, '5': 2, '1': 1, '3': 0}     # number of invariants per channel (from the fusion rules)
viol = []
for cells, chans, kk in ((CROSS, ('4', '5'), 5), (CROSS, ('4', '5'), 3),
                         (SAME, ('1', '5'), 5), (SAME, ('1', '5'), 3),
                         (MAJ, ('1', '5'), 5), (MAJ, ('1', '5'), 3)):
    pt = 'fix%dcycle' % kk
    for r in chans:
        bound = min(NC[r], mult_trivial(r, kk))
        if cells[pt][r] > bound:
            viol.append((pt, r, cells[pt][r], bound))
ck('U4 ★★ SHARPER RULE: per-channel image dim <= min( n_r , mult(trivial in V_r|C_k) ) -- '
   'holds in all 12 measured cells (R27 only bounded the total)',
   not viol, {'violations': viol})

ck('U5 totals reproduce R25 (cross 1 @5-cycle / 2 @3-cycle; same 2 / 2; majorana 2 / 2)',
   (sum(CROSS['fix5cycle'].values()), sum(CROSS['fix3cycle'].values()),
    sum(SAME['fix5cycle'].values()), sum(SAME['fix3cycle'].values()),
    sum(MAJ['fix5cycle'].values()), sum(MAJ['fix3cycle'].values())) == (1, 2, 2, 2, 2, 2),
   {'cross': (sum(CROSS['fix5cycle'].values()), sum(CROSS['fix3cycle'].values())),
    'same': (sum(SAME['fix5cycle'].values()), sum(SAME['fix3cycle'].values())),
    'majorana': (sum(MAJ['fix5cycle'].values()), sum(MAJ['fix3cycle'].values()))})

# ---- what IS the same-rep 1-channel image?  (my first guess "proportional to B" was REFUTED)
cons, mons, nm = build_constraint(k3, k3, False)
W = nullspace_mod(cons, 9 * nm)
op1 = [eval_vec(project_vec(w, projector_on('1', KRON['same'], 9), nm), mons, nm, [cv(x) for x in V5FIX])
       for w in W]
op1 = [M for M in op1 if rank_mod(M.tolist()) > 0]
MF = np.array(op1[0], dtype=np.int64).reshape(3, 3)

Bform = np.zeros((3, 3), dtype=np.int64)
for gi in range(60):
    Rg = qmat(REPS[k3][gi])
    Bform = (Bform + Rg.T @ Rg) % P
BF = Bform.reshape(3, 3).copy()
Binv = np.zeros((3, 3), dtype=np.int64)          # explicit 3x3 inverse mod p (augmented rref)
Aw = np.hstack([BF.copy(), np.eye(3, dtype=np.int64)])
Rw, piv = rref_mod(Aw)
ok_inv = piv == [0, 1, 2]
Binv = Rw[:, 3:6] % P
ck('U6a the invariant form B is invertible mod p (so the dual form is well defined)',
   ok_inv and np.array_equal((BF @ Binv) % P, np.eye(3, dtype=np.int64)), 'ok')

ck('U6 ★★ the same-rep 1-channel image at the 5-cycle axis is proportional to the DUAL invariant '
   'form B^{-1} (equivalently ∝ I - J/5), NOT to B itself -- the first guess was refuted by the data',
   rank_mod([list(MF.reshape(-1)), list(Binv.reshape(-1))]) == 1
   and rank_mod([list(MF.reshape(-1)), list(BF.reshape(-1))]) == 2,
   {'image': MF.tolist(), 'B': BF.tolist(), 'B_inv': Binv.tolist(),
    'rank(image,Binv)': rank_mod([list(MF.reshape(-1)), list(Binv.reshape(-1))]),
    'rank(image,B)': rank_mod([list(MF.reshape(-1)), list(BF.reshape(-1))])})

OUT['per_channel'] = {'cross': CROSS, 'same': SAME, 'majorana': MAJ}
OUT['space_dims'] = {'cross': d_cross, 'same': d_same, 'majorana': d_maj}
OUT['rows'] = ROWS
OUT['summary'] = {'pass': NP, 'fail': NF}
print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
with open(os.path.join(DATA, '35_r30_channels_complete.json'), 'w', encoding='utf-8') as f:
    json.dump(OUT, f, indent=1, ensure_ascii=False)
if NF:
    raise SystemExit(1)
