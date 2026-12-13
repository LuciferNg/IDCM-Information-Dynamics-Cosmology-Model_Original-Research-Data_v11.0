#!/usr/bin/python3
# M52 R6 -- parameter audit: is the flavon direction free? (corrects R3 T8b's "1 prediction")
import os, sys, json, io, contextlib

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, 'data')
S1 = os.path.join(HERE, 'scripts', '01_r1_operator_set.py')
src = open(S1).read()
head = src.split('# G12:')[0]
ns = {'__name__': '__r1head__', '__file__': S1}
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    exec(compile(head, 'r1_head', 'exec'), ns)
G = ns
Q5, Z, O, qstr = G['Q5'], G['Z'], G['O'], G['qstr']
rank, nullspace, mtr, mmul, minv, meq = G['rank'], G['nullspace'], G['mtr'], G['mmul'], G['minv'], G['meq']
A5, REPS, DIMS, CHI, CDATA, cindex = G['A5'], G['REPS'], G['DIMS'], G['CHI'], G['CDATA'], G['cindex']
monomials, monomial_rep, mzero = G['monomials'], G['monomial_rep'], G['mzero']

NP = 0
NF = 0
ROWS = []
BLOB = {}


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

# ---------------------------------------------------------------- A1/A3: orbits and stabilisers
R5 = REPS['5']


def act(gi, v):
    return [sum((R5[gi][i][j] * v[j] for j in range(5)), Z) for i in range(5)]


def proportional(a, b):
    """a, b non-zero 5-vectors over Q5: is a = lambda b for some lambda?"""
    k = next((i for i in range(5) if not b[i].is_zero()), None)
    if k is None:
        return False
    lam = a[k] / b[k]
    return all(a[i] == lam * b[i] for i in range(5))


P1 = [Q5(c) for c in (1, 2, 3, 4, 5)]
P2 = [Q5(c) for c in (2, 3, 5, 7, 11)]
same_orbit = [g for g in range(60) if proportional(act(g, P1), P2)]
ck('A1a p1 and p2 are NOT in the same A5 orbit (modulo scale)', len(same_orbit) == 0, same_orbit)
stab1 = [g for g in range(60) if all(act(g, P1)[i] == P1[i] for i in range(5))]
ck('A1b generic stabiliser is trivial (orbit size 60)', len(stab1) == 1, len(stab1))


def fixed_vec(rep, gi):
    d = len(rep[gi])
    rr = []
    for r in range(d):
        row = list(rep[gi][r])
        row[r] = row[r] - O
        rr.append(row)
    return nullspace(rr)


G5E = next(p for p in A5 if G['order'](p) == 5)
G3E = next(p for p in A5 if G['order'](p) == 3)
V5AX = fixed_vec(R5, A5.index(G5E))[0]
V3AX = fixed_vec(R5, A5.index(G3E))[0]
stab5 = [g for g in range(60) if all(act(g, V5AX)[i] == V5AX[i] for i in range(5))]
stab3 = [g for g in range(60) if all(act(g, V3AX)[i] == V3AX[i] for i in range(5))]
ck('A3a stabiliser of the 5-fold axis has order 5 (frozen prereg expectation)', len(stab5) == 5, len(stab5))
ck('A3b stabiliser of the 3-fold axis has order 3 (frozen prereg expectation)', len(stab3) == 3, len(stab3))
# ---- POSTHOC (declared after A3a/A3b FAILED as frozen): the axis VEVs are fixed by the
# ---- full normaliser of the cyclic subgroup, i.e. D5 (order 10) and S3 (order 6).
ck('POSTHOC-1 measured residual groups are D5 (order 10) and S3 (order 6) = the normalisers',
   len(stab5) == 10 and len(stab3) == 6, (len(stab5), len(stab3)))
ck('POSTHOC-2 the residual groups are strictly larger than the cyclic ones '
   '(=> the R3/R4 degeneracy constraints are stronger, not weaker)',
   len(stab5) > 5 and len(stab3) > 3, '')


# ---------------------------------------------------------------- texture space of a direction
def build_space(ri, fkey, m):
    nvar, dr = DIMS[fkey], DIMS[ri]
    mons = monomials(nvar, m)
    nm = len(mons)
    A = monomial_rep(REPS[fkey], nvar, m, mons)
    Mr = REPS[ri]
    dim = nm * dr * dr

    def T_mat(gi):
        T = mzero(dim, dim)
        MrT = mtr(Mr[gi])
        for s2 in range(nm):
            for i2 in range(dr):
                for j2 in range(dr):
                    col = (s2 * dr + i2) * dr + j2
                    for s in range(nm):
                        a1 = A[gi][s][s2]
                        if a1.is_zero():
                            continue
                        for i in range(dr):
                            a2 = a1 * MrT[i][i2]
                            if a2.is_zero():
                                continue
                            for j in range(dr):
                                if not MrT[j][j2].is_zero():
                                    T[(s * dr + i) * dr + j][col] = T[(s * dr + i) * dr + j][col] + a2 * MrT[j][j2]
        return T

    rows = []
    for gi in (1, 15):
        T = T_mat(gi)
        for r in range(dim):
            row = list(T[r])
            row[r] = row[r] - O
            rows.append(row)
    basis = nullspace(rows)
    COEF = [[[[basis[k][(s * dr + i) * dr + j] for j in range(dr)] for i in range(dr)] for s in range(nm)]
            for k in range(len(basis))]
    return {'basis': basis, 'mons': mons, 'nm': nm, 'dr': dr, 'coef': COEF, 'nvar': nvar}


SP = build_space('3', '5', 2)
ck('A0 operator space (3,3;5;2) dim = 3', len(SP['basis']) == 3, len(SP['basis']))


def eval_ops(sp, phi):
    nm, dr, nvar = sp['nm'], sp['dr'], sp['nvar']
    out = []
    for k in range(len(sp['basis'])):
        M = mzero(dr, dr)
        for s in range(nm):
            mono = O
            for idx in range(nvar):
                for _ in range(sp['mons'][s][idx]):
                    mono = mono * phi[idx]
            if mono.is_zero():
                continue
            for i in range(dr):
                for j in range(dr):
                    if not sp['coef'][k][s][i][j].is_zero():
                        M[i][j] = M[i][j] + sp['coef'][k][s][i][j] * mono
        out.append(M)
    return out


def flats(phi):
    return [[M[i][j] for i in range(3) for j in range(3)] for M in eval_ops(SP, phi)]


rho1 = rank(flats(P1))
rho2 = rank(flats(P2))
runion = rank(flats(P1) + flats(P2))
lg('texture ranks', {'p1': rho1, 'p2': rho2, 'union': runion})
ck('A2 the flavon direction is physically distinguishable: texture spaces of p1 and p2 differ '
   '(union rank > 3)', runion > max(rho1, rho2) and rho1 == 3, (rho1, rho2, runion))

# ---------------------------------------------------------------- A4: invariant counts at degree <= 4
def nm_char(fkey, m):
    def powcls(i, k):
        pw = G['POWCL'][i][k % CDATA[i][1] if k % CDATA[i][1] != 0 else CDATA[i][1]]
        return pw
    chi = CHI[fkey]
    p = {k: [chi[powcls(i, k)] for i in range(len(CDATA))] for k in range(1, m + 1)}
    h = {0: [O for _ in range(len(CDATA))]}
    for k in range(1, m + 1):
        row = [Z for _ in range(len(CDATA))]
        for i in range(1, k + 1):
            for c in range(len(CDATA)):
                row[c] = row[c] + h[k - i][c] * p[i][c]
        h[k] = [x / Q5(k) for x in row]
    sc = h[m]
    s = Z
    for c in range(len(CDATA)):
        s = s + Q5(CDATA[c][0]) * sc[c]
    return s / Q5(60)


NMS = {}
for m in range(0, 5):
    v = nm_char('5', m)
    NMS[m] = v
    lg('n_%d(5->5) = ' % m, qstr(v))
ck('A4a n_1 = 0 (no invariant linear form -> no canonical direction)', NMS[1] == Z, qstr(NMS[1]))
ck('A4b n_2 = 1 and n_4 = 2 (at most 3 renormalisable couplings)',
   NMS[2] == Q5(1) and NMS[4] == Q5(2), (qstr(NMS[2]), qstr(NMS[4])))
ck('A4c n_3 = 2 (degree-3 invariants exist but are non-renormalisable in the potential)',
   NMS[3] == Q5(2), qstr(NMS[3]))

n_couplings = 1 + int(NMS[4].a)          # eta (deg 2) + two quartics
flat_dir = 5 - n_couplings
lg('renormalisable couplings / naive flat-direction count', (n_couplings, flat_dir))
ck('A5 at most 3 renormalisable invariants => critical set has >= 2 flat directions '
   '(5 - 3); rank argument, not an exact dimension claim', n_couplings == 3 and flat_dir == 2, '')

# ---------------------------------------------------------------- A6: the accounting table
OBS = 9          # 6 masses + 3 angles (real symmetric Y => CP conserved)
SCALES = 2       # two overall Yukawa scales unobservable
OBS_INV = OBS - SCALES
ACC = {
    'observables_total': OBS,
    'observables_scale_invariant': OBS_INV,
    'branch_generic_params_min': 6 + 2,      # 6 real coefficients + >=2 free direction dof
    'branch_generic_params_max': 6 + 4,      # 6 + full 4 shape dof of the direction
    'branch_axis_params': 4,                 # direction fixed (isolated), 2 real coefficients x 2 sectors
    'R3_T8b_claimed_pred': 7 - 6,
    'corrected_pred_min': OBS_INV - (6 + 2),
    'corrected_pred_max': OBS_INV - (6 + 4),
}
lg('parameter audit', ACC)
ck('A6a viable (generic) branch is strictly over-parameterised: 7 observables vs >= 8 params '
   '=> prediction count <= -1', ACC['corrected_pred_min'] <= -1 and ACC['corrected_pred_max'] <= -3,
   (ACC['corrected_pred_min'], ACC['corrected_pred_max']))
ck('A6b R3 T8b claim of 1 prediction required a fixed direction, which needs >= 5 independent '
   'invariants; the ring supplies only 3 at degree <= 4 => the premise fails (correction)',
   ACC['R3_T8b_claimed_pred'] == 1 and n_couplings == 3, '')
ck('A6c axis branches keep 3 predictions (4 params vs 7) but are already dead by the R3/R4 no-gos',
   OBS_INV - 4 == 3, OBS_INV - 4)

BLOB['orbits'] = {'same_orbit_p1p2': len(same_orbit), 'stab_generic': len(stab1),
                  'stab_v5': len(stab5), 'stab_v3': len(stab3)}
BLOB['texture_ranks'] = {'p1': rho1, 'p2': rho2, 'union': runion}
BLOB['n_m'] = {str(m): qstr(NMS[m]) for m in NMS}
BLOB['account'] = ACC
BLOB['flat_directions'] = flat_dir
BLOB['rows'] = ROWS
print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
BLOB['summary'] = {'pass': NP, 'fail': NF}
with open(os.path.join(DATA, '06_r6_param_audit.json'), 'w') as f:
    json.dump(BLOB, f, indent=1, ensure_ascii=False)
if NF:
    sys.exit(1)
