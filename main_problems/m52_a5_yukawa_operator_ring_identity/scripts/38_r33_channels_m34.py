#!/usr/bin/python3
# M52 R33 -- MA3: does the PER-CHANNEL split survive at m = 3, 4?  (the total image is m-independent
# per R25/R31, but the split between channels could in principle redistribute.)
#
#   Same projectors as R30 (they act on the 3x3 fermion factor only, so they are m-independent):
#     cross   : 4-channel and 5-channel
#     same    : 1-, 3- and 5-channel
#     majorana: 1- and 5-channel (via the B-conjugation of R30)
#   For each m = 2, 3, 4 and each axis (5-cycle, 3-cycle) plus one generic point, measure the
#   image dimension of every channel.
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
GENV = [Q5(1), Q5(2), Q5(3), Q5(5), Q5(7)]

CHI = {r: [tr(REPS[r][gi]) for gi in range(60)] for r in ('1', '3', '3p', '4', '5')}
DR = {'1': 1, '3': 3, '3p': 3, '4': 4, '5': 5}
INV60 = pow(60, P - 2, P)


def projector_on(r, mats):
    n = len(mats[0])
    acc = np.zeros((n, n), dtype=np.int64)
    for gi in range(60):
        acc = (acc + (cv(CHI[r][gi]) % P) * mats[gi]) % P
    return (acc * (DR[r] * INV60 % P)) % P


SB = [(0, 0), (1, 1), (2, 2), (0, 1), (0, 2), (1, 2)]
Binc = np.zeros((9, 6), dtype=np.int64)
for s, (a, b) in enumerate(SB):
    Binc[a * 3 + b, s] = 1
    Binc[b * 3 + a, s] = 1
Gm = (Binc.T @ Binc) % P
invG = np.zeros((6, 6), dtype=np.int64)
for i in range(6):
    invG[i, i] = pow(int(Gm[i, i]), P - 2, P)


def sym2_mat(R):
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


SYM2 = [sym2_mat(qmat(REPS[k3][gi])) for gi in range(60)]
KRON = {'same': [np.kron(qmat(REPS[k3][gi]), qmat(REPS[k3][gi])) % P for gi in range(60)],
        'cross': [np.kron(qmat(REPS[k3][gi]), qmat(REPS[k3p][gi])) % P for gi in range(60)]}

PROJ = {'cross': {r: projector_on(r, KRON['cross']) for r in ('4', '5')},
        'same': {r: projector_on(r, KRON['same']) for r in ('1', '3', '5')}}
PROJ['majorana'] = {}
for r in ('1', '5'):
    P6r = projector_on(r, SYM2)
    M9 = (Binc @ P6r % P) @ invG % P
    PROJ['majorana'][r] = (M9 @ Binc.T) % P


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
    Mx = np.zeros((3, 3), dtype=np.int64)
    for i in range(3):
        for j in range(3):
            s = 0
            for si in range(nm):
                c = int(vec[(i * 3 + j) * nm + si])
                if c and mv[si]:
                    s = (s + c * mv[si]) % P
            Mx[i, j] = s % P
    return Mx


SECTS = {'cross': (k3, k3p, False), 'same': (k3, k3, False), 'majorana': (k3, k3, True)}
MS = (2, 3, 4)
PTS = {'fix5cycle': V5FIX, 'fix3cycle': V3FIX, 'generic': GENV}
RES = {}
SPACE = {}
for name, (ra, rb, sym) in SECTS.items():
    chans = tuple(PROJ[name].keys())
    for m in MS:
        cons, mons, nm = build_constraint(m, ra, rb, sym)
        W = nullspace_mod(cons, 9 * nm)
        SPACE['%s/m%d' % (name, m)] = len(W)
        for pt, vec5 in PTS.items():
            v = [cv(x) for x in vec5]
            per = {}
            for r in chans:
                ops = [eval_vec(project_vec(w, PROJ[name][r], nm), mons, nm, v) for w in W]
                per[r] = rank_mod([list(Mx.reshape(-1)) for Mx in ops]) if ops else 0
            RES['%s/m%d/%s' % (name, m, pt)] = per
    lg('%s' % name, {m: {pt: RES['%s/m%d/%s' % (name, m, pt)] for pt in PTS} for m in MS})

OUT['per_channel'] = RES
OUT['space_dims'] = SPACE

ck('Y1 cross x 5-cycle: the 4-channel image is 0-dimensional and the 5-channel 1-dimensional at '
   'EVERY m = 2, 3, 4 (the C5 mechanism is degree independent)',
   all(RES['cross/m%d/fix5cycle' % m] == {'4': 0, '5': 1} for m in MS),
   {m: RES['cross/m%d/fix5cycle' % m] for m in MS})

NC = {'4': 1, '5': 2, '1': 1, '3': 0}
MULT = {('1', 5): 1, ('3', 5): 1, ('4', 5): 0, ('5', 5): 1,
        ('1', 3): 1, ('3', 3): 1, ('4', 3): 2, ('5', 3): 1}
viol = []
for name in SECTS:
    for m in MS:
        for kk, pt in ((5, 'fix5cycle'), (3, 'fix3cycle')):
            for r, d in RES['%s/m%d/%s' % (name, m, pt)].items():
                bound = min(NC[r], MULT[(r, kk)])
                if d > bound:
                    viol.append((name, m, pt, r, d, bound))
ck('Y2 the per-channel bound dim <= min(n_r, mult(trivial|C_k)) holds at m = 2, 3, 4 as well '
   '(all 36 cells)', not viol, viol)

same_split = {}
for name in SECTS:
    for pt in ('fix5cycle', 'fix3cycle'):
        base = RES['%s/m2/%s' % (name, pt)]
        same_split['%s/%s' % (name, pt)] = all(RES['%s/m%d/%s' % (name, m, pt)] == base for m in MS)
ck('Y3 ★★ at BOTH axes the per-channel split is IDENTICAL for m = 2, 3, 4 in all three sectors '
   '=> the degree independence extends to the channel decomposition on the axes',
   all(same_split.values()), same_split)

ok_tot = True
tot_detail = {}
for name in SECTS:
    for m in MS:
        for pt in ('fix5cycle', 'fix3cycle'):
            tot = sum(RES['%s/m%d/%s' % (name, m, pt)].values())
            expect = 1 if (name == 'cross' and pt == 'fix5cycle') else 2
            tot_detail['%s/m%d/%s' % (name, m, pt)] = (tot, expect)
            ok_tot = ok_tot and tot == expect
ck('Y4 the per-channel sums reproduce the R25/R31 image dims at every m (cross 1 @5-cycle, else 2)',
   ok_tot, {k: v for k, v in tot_detail.items() if v[0] != v[1]})

GEN = {name: {m: RES['%s/m%d/generic' % (name, m)] for m in MS} for name in SECTS}
TOTG = {name: {m: sum(GEN[name][m].values()) for m in MS} for name in SECTS}
lg('generic-point per-channel dims', GEN)
lg('generic-point TOTAL image dims', TOTG)
ck('Y5 ★ the generic-point image GROWS with m and the cross-rep sector reaches the full 9 '
   '(all of Mat3) already at m = 4: cross totals 3, 6, 9 => relations 6, 3, 0 '
   '(my run1 guess "generic 5-channel stays 2" was WRONG -- refuted by the data)',
   TOTG['cross'] == {2: 3, 3: 6, 4: 9}, TOTG)

ck('Y6 ★★ AXIS vs GENERIC: the axis per-channel dims are CONSTANT in m while the generic ones '
   'grow => the axis collapse is imposed by the C_k restriction alone, not by a shortage of '
   'invariants (this is the sharp statement R27 was pointing at)',
   all(same_split.values())
   and all(TOTG[name][4] > TOTG[name][2] for name in SECTS),
   {name: {'axis_const': same_split['%s/fix5cycle' % name], 'generic_2': TOTG[name][2],
           'generic_4': TOTG[name][4]} for name in SECTS})

OUT['rows'] = ROWS
OUT['summary'] = {'pass': NP, 'fail': NF}
print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
with open(os.path.join(DATA, '38_r33_channels_m34.json'), 'w', encoding='utf-8') as f:
    json.dump(OUT, f, indent=1, ensure_ascii=False)
if NF:
    raise SystemExit(1)
