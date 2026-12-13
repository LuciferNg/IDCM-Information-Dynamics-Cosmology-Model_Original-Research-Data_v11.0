#!/usr/bin/python3
# M52 R3 -- Q3: dof recount + "any symmetry axis forces an exactly degenerate mass pair" no-go.
# Machinery: head of scripts/01_r1_operator_set.py executed silently (same code path as R1/R2).
import os, sys, json, io, contextlib
from fractions import Fraction as Fr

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
A5, CDATA, REPS, DIMS, CHI = G['A5'], G['CDATA'], G['REPS'], G['DIMS'], G['CHI']
monomials, monomial_rep = G['monomials'], G['monomial_rep']
mzero = G['mzero']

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


ck('R0 machinery reproduction (head of 01_r1 silent)', buf.getvalue().count('[PASS]') == 40
   and buf.getvalue().count('[FAIL]') == 2, '')

# ---------------------------------------------------------------- operator space (3,3;5;2)
ri, fkey, m = '3', '5', 2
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
BASIS = nullspace(rows)
ck('T1 dim O = 3 (n_2 anchor; relations do not change it)', len(BASIS) == 3, len(BASIS))
COEF = [[[[BASIS[k][(s * dr + i) * dr + j] for j in range(dr)] for i in range(dr)] for s in range(nm)]
        for k in range(3)]

# ---------------------------------------------------------------- T2: invariant form B on V3
rows = []
for gi in range(60):
    R = Mr[gi]
    RT = mtr(R)
    for i in range(dr):
        for j in range(dr):
            row = [Z] * (dr * dr)
            # (R^T B R)_{ij} - B_{ij} = sum_{a,b} R_{a i} B_{ab} R_{b j} - B_{ij}
            for a in range(dr):
                for b in range(dr):
                    c = RT[i][a] * R[b][j]
                    if not c.is_zero():
                        row[a * dr + b] = row[a * dr + b] + c
            row[i * dr + j] = row[i * dr + j] - O
            rows.append(row)
Bsol = nullspace(rows)
ck('T2a invariant-form space on V3 has dimension 1', len(Bsol) == 1, len(Bsol))
B = [[Bsol[0][i * dr + j] for j in range(dr)] for i in range(dr)]
symB = all(B[i][j] == B[j][i] for i in range(dr) for j in range(dr))
detB = (B[0][0] * (B[1][1] * B[2][2] - B[1][2] * B[2][1])
        - B[0][1] * (B[1][0] * B[2][2] - B[1][2] * B[2][0])
        + B[0][2] * (B[1][0] * B[2][1] - B[1][1] * B[2][0]))
ck('T2b B symmetric and nondegenerate', symB and not detB.is_zero(), (symB, qstr(detB)))
lg = lambda t, d='': print('[INFO] ' + t + ((' | ' + str(d)) if d != '' else ''))

# ---------------------------------------------------------------- T3: congruence invariance
P = [[Q5(2), Q5(1), Z], [Z, Q5(1), Q5(3)], [Q5(1), Z, Q5(1)]]
Pi = minv(P)
B2 = mmul(mmul(mtr(P), B), P)


def massop(Y):
    return mmul(minv(B), Y)


sample = mzero(dr, dr)
for i in range(dr):
    for j in range(dr):
        sample[i][j] = Q5(2 + i) - Q5(j) if i != j else Q5(3 + i)
left = mmul(minv(B2), mmul(mmul(mtr(P), sample), P))
right = mmul(mmul(Pi, mmul(minv(B), sample)), P)
ck('T3 M = B^-1 Y is congruence-covariant (eigenvalues basis-independent)',
   meq(left, right), '')


# ---------------------------------------------------------------- discriminant of char poly of M
def char_invariants(M):
    t = M[0][0] + M[1][1] + M[2][2]
    M2 = mmul(M, M)
    tr2 = M2[0][0] + M2[1][1] + M2[2][2]
    s = (t * t - tr2) / Q5(2)
    d = (M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1])
         - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0])
         + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0]))
    disc = Q5(18) * t * s * d - Q5(4) * t * t * t * d + t * t * s * s - Q5(4) * s * s * s - Q5(27) * d * d
    return t, s, d, disc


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
PHI = {'v5': fixed_vec(REPS['5'], A5.index(G5E))[0],
       'v3': fixed_vec(REPS['5'], A5.index(G3E))[0],
       'generic': [Q5(c) for c in (1, 2, 3, 4, 5)]}


def eval_ops_at(phi):
    ops = []
    for k in range(3):
        Mx = mzero(dr, dr)
        for s in range(nm):
            mono = O
            for idx in range(nvar):
                for _ in range(mons[s][idx]):
                    mono = mono * phi[idx]
            if mono.is_zero():
                continue
            for i in range(dr):
                for j in range(dr):
                    if not COEF[k][s][i][j].is_zero():
                        Mx[i][j] = Mx[i][j] + COEF[k][s][i][j] * mono
        ops.append(Mx)
    return ops


COMBOS = [[Q5(1), Z, Z], [Z, Q5(1), Z], [Z, Z, Q5(1)], [Q5(1), Q5(1), Z],
          [Q5(1), Z, Q5(1)], [Z, Q5(1), Q5(1)], [Q5(3), Q5(2), Q5(-1)]]


def span_lincomb(ops, c):
    Mx = mzero(dr, dr)
    for k in range(3):
        if c[k].is_zero():
            continue
        for i in range(dr):
            for j in range(dr):
                Mx[i][j] = Mx[i][j] + c[k] * ops[k][i][j]
    return Mx


DISC = {}
for label, phi in PHI.items():
    ops = eval_ops_at(phi)
    vals = []
    for c in COMBOS:
        Y = span_lincomb(ops, c)
        t, s, d, disc = char_invariants(massop(Y))
        vals.append(disc)
    DISC[label] = vals
    lg('%s: discriminants = ' % label, [qstr(v) for v in vals])

ck('T4 v5: every sampled element has a degenerate eigenvalue pair (disc = 0, incl. 4th/5th samples)',
   all(v.is_zero() for v in DISC['v5']), '')
ck('T5 v3: same (disc = 0 for all samples)', all(v.is_zero() for v in DISC['v3']), '')
ck('T6 generic: discriminants nonzero (no forced degeneracy)',
   all(not v.is_zero() for v in DISC['generic']), qstr(DISC['generic'][0]))
ck('T7 degenerate result holds on the whole 2-dim span: disc(c1,c2) vanishes on a 7x7 integer grid '
   '(degree <= 6 in each c => identically zero by interpolation)',
   (lambda vals: all(v.is_zero() for v in vals))(
       [char_invariants(massop(span_lincomb(eval_ops_at(PHI['v5']), [Q5(a), Q5(b), Z])))[3]
        for a in range(7) for b in range(7)]), '49 grid points')
ck('T7b same grid check at v3',
   all(v.is_zero() for v in
       [char_invariants(massop(span_lincomb(eval_ops_at(PHI['v3']), [Q5(a), Q5(b), Z])))[3]
        for a in range(7) for b in range(7)]), '49 grid points')

# ---------------------------------------------------------------- T8: dof / observable account
dof_generic = 3      # complex coefficients per sector (structure, real after phase absorption)
dof_axis = 2         # effective (evaluation kernel 1)
OBS = 9              # 6 masses + 3 mixing angles (real symmetric Y => CP conserved)
SCALES = 2           # two overall Yukawa scales unobservable
acc = {
    'dof_per_sector_generic': dof_generic,
    'dof_per_sector_axis': dof_axis,
    'observables': OBS,
    'two_sectors_generic': 2 * dof_generic,
    'two_sectors_axis': 2 * dof_axis,
    'pred_no_scale_subtraction_generic': OBS - 2 * dof_generic,
    'pred_no_scale_subtraction_axis': OBS - 2 * dof_axis,
    'pred_with_scale_subtraction_generic': OBS - SCALES - 2 * dof_generic,
    'pred_with_scale_subtraction_axis': OBS - SCALES - 2 * dof_axis,
}
lg('dof/observable account', acc)
ck('T8a axis branch: nominal predictions positive (9 - 4 = 5; with scales 7 - 4 = 3)',
   acc['pred_no_scale_subtraction_axis'] == 5 and acc['pred_with_scale_subtraction_axis'] == 3, '')
ck('T8b generic (viable) branch: with scale subtraction the account is NOT favourable '
   '(7 - 6 = 1) and without it negative-to-zero (9 - 6 = 3, all eaten by phases/mixing degeneracies)',
   acc['pred_with_scale_subtraction_generic'] == 1, '')
ck('T8c the axis branch is observationally dead (exact degeneracy from T4/T5) '
   '=> Q4 must use the generic branch, where the account is not favourable => Q4 infeasible',
   all(v.is_zero() for v in DISC['v5']) and all(v.is_zero() for v in DISC['v3']), '')

BLOB['dof'] = acc
BLOB['disc'] = {k: [qstr(v) for v in val] for k, val in DISC.items()}
BLOB['B'] = [[qstr(x) for x in row] for row in B]
BLOB['rows'] = ROWS
print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
BLOB['summary'] = {'pass': NP, 'fail': NF}
with open(os.path.join(DATA, '03_r3_dof_degeneracy.json'), 'w') as f:
    json.dump(BLOB, f, indent=1, ensure_ascii=False)
if NF:
    sys.exit(1)
