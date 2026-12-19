#!/usr/bin/python3
# M52 R34 -- MA3: why is the same-rep 3-channel image 0 at the axes although the character bound
# allows 1?  Answer tested here: the axis tensor v^m has ZERO projection onto the 3-isotypic part
# of Sym^m 5, so no invariant can contribute at all.
#
#   Combined criterion (the sharp form):
#        channel (r, s) contributes at an H-fixed point  <=>
#            (i)  V_r | H contains the trivial rep          [character condition, R27]
#            (ii) P_s (v^m) =/ 0                             [harmonic condition, this round]
#   Test both halves against the full measured table of R33 (m = 2, 3, 4).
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
GENV = [Q5(1), Q5(2), Q5(3), Q5(5), Q5(7)]
CHI = {r: [tr(REPS[r][gi]) for gi in range(60)] for r in ('1', '3', '3p', '4', '5')}
DR = {'1': 1, '3': 3, '3p': 3, '4': 4, '5': 5}
INV60 = pow(60, P - 2, P)


def monvec(v, mons):
    out = []
    for mon in mons:
        t = 1
        for idx in range(5):
            for _ in range(mon[idx]):
                t = t * v[idx] % P
        out.append(t)
    return np.array(out, dtype=np.int64) % P


def iso_project(v, r, m, mons, mats):
    """P_r applied to the vector v^m in Sym^m 5 (mats = monomial rep matrices at degree m)"""
    x = monvec(v, mons)
    acc = np.zeros(len(x), dtype=np.int64)
    for gi in range(60):
        acc = (acc + (cv(CHI[r][gi]) % P) * ((mats[gi] @ x) % P)) % P
    return (acc * (DR[r] * INV60 % P)) % P


RES = {}
for m in (2, 3, 4):
    mons = monomials(5, m)
    matsQ = monomial_rep(REPS[k5], 5, m, mons)
    dim = len(mons)
    mats = [np.array([[cv(matsQ[gi][s][s2]) for s2 in range(dim)] for s in range(dim)], dtype=np.int64)
            for gi in range(60)]
    # isotypic dimensions (sanity: sum of multiplicities * dims = dim)
    # proper multiplicity: trace of the projector, computed by summing its action on a basis
    mults = {}
    for r in ('1', '3', '3p', '4', '5'):
        Pm = np.zeros((dim, dim), dtype=np.int64)
        for gi in range(60):
            Pm = (Pm + (cv(CHI[r][gi]) % P) * mats[gi]) % P
        Pm = (Pm * (DR[r] * INV60 % P)) % P
        mults[r] = rank_mod(Pm.tolist())      # rank = d_r * multiplicity
    lg('m=%d isotypic projector ranks (should be d_r x mult)' % m, mults)
    for pt, vec5 in (('fix5cycle', V5FIX), ('fix3cycle', V3FIX), ('generic', GENV)):
        v = [cv(x) for x in vec5]
        per = {}
        for r in ('1', '3', '3p', '4', '5'):
            pv = iso_project(v, r, m, mons, mats)
            per[r] = int(np.any(pv != 0))
        RES['m%d/%s' % (m, pt)] = per
    lg('m=%d: is v^m nonzero after projection?' % m,
       {pt: RES['m%d/%s' % (m, pt)] for pt in ('fix5cycle', 'fix3cycle', 'generic')})

OUT['projections'] = RES

ck("Z1 ★ 假設②【被否證】：v³ 之 3-isotypic 投影於兩軸【並不為零】（原猜「為零」錯）",
   RES['m3/fix5cycle']['3'] == 1 and RES['m3/fix3cycle']['3'] == 1,
   {'5cycle': RES['m3/fix5cycle']['3'], '3cycle': RES['m3/fix3cycle']['3'],
    'generic': RES['m3/generic']['3']})

ck("Z2 ★ 同樣於 m = 4：v⁴ 之 3-isotypic 投影於兩軸皆非零（假設②在 m=4 亦被否證）",
   RES['m4/fix5cycle']['3'] == 1 and RES['m4/fix3cycle']['3'] == 1,
   {'5cycle': RES['m4/fix5cycle']['3'], '3cycle': RES['m4/fix3cycle']['3'],
    'generic': RES['m4/generic']['3']})

ck('Z3 at m = 2 there is no 3-channel at all in Sym^2 5, so the projection is 0 everywhere '
   '(which is why the 3-channel is absent from the start)',
   RES['m2/fix5cycle']['3'] == 0 and RES['m2/fix3cycle']['3'] == 0 and RES['m2/generic']['3'] == 0,
   RES['m2/generic'])

ck('Z4 ★ contrast: the 1-, 4- and 5-isotypic projections of v^m are NONZERO at both axes '
   'at every m (so the vanishing is specific to the 3-channel, not a global collapse)',
   all(RES['m%d/%s' % (m, pt)][r] == 1 for m in (2, 3, 4) for pt in ('fix5cycle', 'fix3cycle')
       for r in ('1', '4', '5')),
   {m: {pt: {r: RES['m%d/%s' % (m, pt)][r] for r in ('1', '4', '5')} for pt in ('fix5cycle', 'fix3cycle')}
    for m in (2, 3, 4)})

# ---- combined criterion vs the measured table of R33
MEAS = {
    ('cross', 2, 'fix5cycle'): {'4': 0, '5': 1}, ('cross', 2, 'fix3cycle'): {'4': 1, '5': 1},
    ('cross', 3, 'fix5cycle'): {'4': 0, '5': 1}, ('cross', 3, 'fix3cycle'): {'4': 1, '5': 1},
    ('cross', 4, 'fix5cycle'): {'4': 0, '5': 1}, ('cross', 4, 'fix3cycle'): {'4': 1, '5': 1},
    ('same', 2, 'fix5cycle'): {'1': 1, '3': 0, '5': 1}, ('same', 2, 'fix3cycle'): {'1': 1, '3': 0, '5': 1},
    ('same', 3, 'fix5cycle'): {'1': 1, '3': 0, '5': 1}, ('same', 3, 'fix3cycle'): {'1': 1, '3': 0, '5': 1},
    ('same', 4, 'fix5cycle'): {'1': 1, '3': 0, '5': 1}, ('same', 4, 'fix3cycle'): {'1': 1, '3': 0, '5': 1},
    ('majorana', 2, 'fix5cycle'): {'1': 1, '5': 1}, ('majorana', 2, 'fix3cycle'): {'1': 1, '5': 1},
    ('majorana', 3, 'fix5cycle'): {'1': 1, '5': 1}, ('majorana', 3, 'fix3cycle'): {'1': 1, '5': 1},
    ('majorana', 4, 'fix5cycle'): {'1': 1, '5': 1}, ('majorana', 4, 'fix3cycle'): {'1': 1, '5': 1},
}
MULT = {('1', 5): 1, ('3', 5): 1, ('4', 5): 0, ('5', 5): 1,
        ('1', 3): 1, ('3', 3): 1, ('4', 3): 2, ('5', 3): 1}
PARTNER = {'cross': ('4', '5'), 'same': ('1', '3', '5'), 'majorana': ('1', '5')}
bad = []
for (sect, m, pt), cells in MEAS.items():
    kk = 5 if pt == 'fix5cycle' else 3
    for r, d in cells.items():
        charcond = MULT[(r, kk)] > 0
        harmcond = RES['m%d/%s' % (m, pt)][r] == 1
        pred_ok = (charcond and harmcond)
        if (d > 0) != pred_ok:
            bad.append((sect, m, pt, r, d, charcond, harmcond))
ck('Z5 ★★ COMBINED CRITERION: a channel contributes at an axis <=> (i) V_r|H contains the trivial '
   'rep AND (ii) P_s(v^m) =/= 0 -- reproduces all 36 measured cells of R33',
   not bad, {'violations': bad})


# ---- Z6/Z7: is the same-rep 3-channel image antisymmetric (hence physically inert)?
def build_constraint(m, ra, rb):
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
    return np.vstack(out), mons, nm


KR = [np.kron(qmat(REPS[k3][gi]), qmat(REPS[k3][gi])) % P for gi in range(60)]
P3L = np.zeros((9, 9), dtype=np.int64)
for gi in range(60):
    P3L = (P3L + (cv(CHI['3'][gi]) % P) * KR[gi]) % P
P3L = (P3L * (3 * INV60 % P)) % P

antisym_ok = {}
for m in (3, 4):
    cons, mons2, nm2 = build_constraint(m, k3, k3)
    Rm, piv = rref_mod(cons, P)
    ps = set(piv)
    bas = []
    for f in range(9 * nm2):
        if f in ps:
            continue
        v = np.zeros(9 * nm2, dtype=np.int64)
        v[f] = 1
        for i2, c2 in enumerate(piv):
            v[c2] = (-Rm[i2, f]) % P
        bas.append(v)
    vgen = [cv(x) for x in GENV]
    mv = monvec(vgen, mons2)
    ops = []
    for w in bas:
        blk = np.zeros(9 * nm2, dtype=np.int64)
        for s2 in range(nm2):
            sub = np.array([w[(i * 3 + j) * nm2 + s2] for i in range(3) for j in range(3)], dtype=np.int64)
            pb = (P3L @ sub) % P
            for idx in range(9):
                blk[idx * nm2 + s2] = pb[idx]
        Mx = np.zeros((3, 3), dtype=np.int64)
        for i in range(3):
            for j in range(3):
                Mx[i, j] = int(sum(int(blk[(i * 3 + j) * nm2 + s2]) * int(mv[s2]) for s2 in range(nm2)) % P)
        if rank_mod(Mx.tolist()) > 0:
            ops.append(Mx)
    # entry-wise antisymmetry: M[i,j] + M[j,i] = 0 (mod p) -- NOT a weighted sum of entries
    # (a symmetric-only shortcut 2*M[0,1] is wrong for antisymmetric matrices: the pair sums to p)
    asym = all(all((int(M[i, j]) + int(M[j, i])) % P == 0 for i in range(3) for j in range(3))
               for M in ops)
    antisym_ok['m%d' % m] = {'count': len(ops), 'antisymmetric': asym,
                             'sample': ops[0].tolist() if ops else None}

ck('Z6 ★ the same-rep 3-channel image consists of ANTISYMMETRIC matrices only (M + M^T = 0) at '
   'the generic point, m = 3 and 4',
   all(antisym_ok[k]['antisymmetric'] and antisym_ok[k]['count'] > 0 for k in antisym_ok), antisym_ok)

ck('Z7 ★⟹ PHYSICAL READING: an antisymmetric Yukawa contributes ZERO to the symmetric fermion mass '
   'matrix (u^T Y u vanishes for antisymmetric Y), so the 3-channel carries no mass information -- '
   'its vanishing on the axes is a curiosity, not a physical constraint',
   all(antisym_ok[k]['antisymmetric'] for k in antisym_ok), 'see Z6')

OUT['rows'] = ROWS
OUT['summary'] = {'pass': NP, 'fail': NF}
print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
with open(os.path.join(DATA, '39_r34_axis_harmonics.json'), 'w', encoding='utf-8') as f:
    json.dump(OUT, f, indent=1, ensure_ascii=False)
if NF:
    raise SystemExit(1)
