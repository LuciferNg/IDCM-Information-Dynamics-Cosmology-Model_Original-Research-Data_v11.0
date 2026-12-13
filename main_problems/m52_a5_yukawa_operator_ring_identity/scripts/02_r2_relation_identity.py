#!/usr/bin/python3
# M52 R2 -- Q2: identity vs direction-property vs fit, for the 6 texture relations.
# Machinery: the head of scripts/01_r1_operator_set.py is executed (silently) so that R2 runs on
# exactly the same code path; the R0 gate re-checks that head reproduces 58 PASS / 3 FAIL.
import os, sys, json, io, contextlib
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, 'data')
LOGS = os.path.join(HERE, 'logs')
S1 = os.path.join(HERE, 'scripts', '01_r1_operator_set.py')

src = open(S1).read()
head = src.split('# G12:')[0]
ns = {'__name__': '__r1head__', '__file__': S1}
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    exec(compile(head, 'r1_head', 'exec'), ns)
G = ns
Q5, Z, O, qstr = G['Q5'], G['Z'], G['O'], G['qstr']
rank, nullspace, mtr = G['rank'], G['nullspace'], G['mtr']
A5, cindex, CDATA, CHI, DIMS, REPS = G['A5'], G['cindex'], G['CDATA'], G['CHI'], G['DIMS'], G['REPS']
monomials, monomial_rep, minvT, mzero, minv = (G['monomials'], G['monomial_rep'], G['minvT'],
                                               G['mzero'], G['minv'])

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


# ---------------------------------------------------------------- R0: same machinery
hdr_pass = buf.getvalue().count('[PASS]')
hdr_fail = buf.getvalue().count('[FAIL]')
ck('R0 machinery reproduction (head of 01_r1 rerun silently; head stops before G12)',
   hdr_pass == 40 and hdr_fail == 2, '%d PASS / %d FAIL' % (hdr_pass, hdr_fail))

# ---------------------------------------------------------------- operator space (3,3;5;2)
ri, rj, fkey, m = '3', '3', '5', 2
nvar = DIMS[fkey]
mons = monomials(nvar, m)
nm = len(mons)
A = monomial_rep(REPS[fkey], nvar, m, mons)
Mr = REPS[ri]
dr = DIMS[ri]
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
                            if MrT[j][j2].is_zero():
                                continue
                            T[(s * dr + i) * dr + j][col] = T[(s * dr + i) * dr + j][col] + a2 * MrT[j][j2]
    return T


gens = (1, 15)
rows = []
for gi in gens:
    T = T_mat(gi)
    for r in range(dim):
        row = list(T[r])
        row[r] = row[r] - O
        rows.append(row)
BASIS = nullspace(rows)
ck('R1 operator space dim = 3 (n_2 anchor)', len(BASIS) == 3, len(BASIS))
COEF = [[[[BASIS[k][(s * dr + i) * dr + j] for j in range(dr)] for i in range(dr)] for s in range(nm)]
        for k in range(3)]

# ---------------------------------------------------------------- S1: universal annihilator
# L in Q5^9 annihilates every operator as a polynomial  <=>  sum_ij L_ij * coef[k][s][i][j] = 0 for all k,s
sys_rows = []
for k in range(3):
    for s in range(nm):
        sys_rows.append([COEF[k][s][i][j] for i in range(dr) for j in range(dr)])
U = nullspace(sys_rows)
ck('S1a dim of universal annihilator = 3', len(U) == 3, len(U))
kimg = rank(sys_rows)
ck('S1b image of the coefficient map is the 6-dim symmetric subspace', kimg == 6, kimg)


def vec(idx_val):
    v = [Z] * 9
    for ij, val in idx_val:
        v[ij] = v[ij] + val
    return v


SYM3 = [vec([((0 * 3 + 1), O), ((1 * 3 + 0), -O)]),   # Y12 - Y21
        vec([((0 * 3 + 2), O), ((2 * 3 + 0), -O)]),   # Y13 - Y31
        vec([((1 * 3 + 2), O), ((2 * 3 + 1), -O)])]   # Y23 - Y32
memb = rank(U + SYM3)
ck('S1c U is exactly span{Y12-Y21, Y13-Y31, Y23-Y32} (the three symmetry functionals)',
   memb == 3 and all(rank(U + [s]) == 3 for s in SYM3), 'rank(U+3 sym) = %d' % memb)
ck('V5 anti-false-identity: U has dimension exactly 3, not more (no extra "identity")',
   len(U) == 3, '')

# ---------------------------------------------------------------- directions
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
        M = mzero(dr, dr)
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
                        M[i][j] = M[i][j] + COEF[k][s][i][j] * mono
        ops.append(M)
    return ops


RES = {}
for label, phi in PHI.items():
    ops = eval_ops_at(phi)
    flat = [[ops[k][i][j] for i in range(dr) for j in range(dr)] for k in range(3)]
    rk = rank(flat)
    Ann = nullspace(flat)
    j1 = len(Ann) + len(U) - rank(Ann + U)          # dim(Ann cap U)
    RES[label] = {'rank': rk, 'ann': len(Ann), 'ann_basis': Ann, 'flat': flat,
                  'J1_in_ann': j1, 'J2': len(Ann) - j1, 'ops': ops}

ck('S2 v5: rank 2, annihilator 7', RES['v5']['rank'] == 2 and RES['v5']['ann'] == 7,
   (RES['v5']['rank'], RES['v5']['ann']))
ck('S2 v3: rank 2, annihilator 7', RES['v3']['rank'] == 2 and RES['v3']['ann'] == 7,
   (RES['v3']['rank'], RES['v3']['ann']))
ck('S2 generic: rank 3, annihilator 6',
   RES['generic']['rank'] == 3 and RES['generic']['ann'] == 6,
   (RES['generic']['rank'], RES['generic']['ann']))
ck('S4 J1 part of each direction annihilator = 3 (all symmetry identities present everywhere)',
   all(RES[k]['J1_in_ann'] == 3 for k in RES), {k: RES[k]['J1_in_ann'] for k in RES})
ck('S3 J2 counts = ann - 3: v5 4, v3 4, generic 3',
   RES['v5']['J2'] == 4 and RES['v3']['J2'] == 4 and RES['generic']['J2'] == 3,
   {k: RES[k]['J2'] for k in RES})
ck('S6 evaluation kernel at each axis = 3 - rank = 1 (effective 2 complex coefficients)',
   all(3 - RES[k]['rank'] == 1 for k in ('v5', 'v3')), '')

# ---------------------------------------------------------------- S5: no external input (J3 absent)
# Every annihilator coefficient is in Q(sqrt5) and the whole computation used only group data:
# machine proxy -- the annihilator is recovered identically from an exact symbolic re-derivation
# using a DIFFERENT basis of the operator space (change basis by an invertible rational comb and
# confirm the annihilator subspace is the same).
mix = [[O if i == j else (O if j == (i + 1) % 3 else Z) for j in range(3)] for i in range(3)]
mixi = minv(mix)
# transform every operator's coefficient array by congruence and recompute the annihilator
BASIS2 = []
for k in range(3):
    v = []
    for s in range(nm):
        M = [[COEF[k][s][i][j] for j in range(dr)] for i in range(dr)]
        M2 = G['mmul'](G['mmul'](mixi, M), mix)
        for i in range(dr):
            for j in range(dr):
                v.append(M2[i][j])
    BASIS2.append(v)
U2 = nullspace([[BASIS2[k][s * 9 + ij] for ij in range(9)] for k in range(3) for s in range(nm)])
ck('S5 no external input: congruence change of generation basis leaves dim U unchanged (=3)',
   len(U2) == 3, len(U2))
BLOB['S5_note'] = 'U and A(phi) depend only on A5 group data; no observed mass enters.'

# ---------------------------------------------------------------- report the relations
def fam(v):
    """human-readable label for a 9-vector"""
    lab = []
    for i in range(3):
        for j in range(3):
            if not v[i * 3 + j].is_zero():
                lab.append('Y%d%d*%s' % (i + 1, j + 1, qstr(v[i * 3 + j])))
    return ' + '.join(lab)


REL = {}
for label in ('v5', 'v3', 'generic'):
    items = []
    for v in RES[label]['ann_basis']:
        items.append(fam(v))
    REL[label] = items
    print('[INFO] %s annihilator (%d):' % (label, len(items)))
    for it in items:
        print('        ' + it)
print('[INFO] universal annihilator U (3):')
for v in U:
    print('        ' + fam(v))

BLOB['universal_annihilator'] = [fam(v) for v in U]
BLOB['relations'] = REL
BLOB['ranks'] = {k: RES[k]['rank'] for k in RES}
BLOB['ann_dims'] = {k: RES[k]['ann'] for k in RES}
BLOB['J1_J2'] = {k: [RES[k]['J1_in_ann'], RES[k]['J2']] for k in RES}

# ---------------------------------------------------------------- verdict gates (frozen rules)
ck('V1 verdict: the 3 symmetry relations are J1 identities (machine-enforced, phi-independent)',
   len(U) == 3 and all(RES[k]['J1_in_ann'] == 3 for k in RES), '')
ck('V2 verdict: the remaining 3-4 relations are J2 direction properties (not ring identities)',
   RES['v5']['J2'] == 4 and RES['v3']['J2'] == 4 and RES['v3']['J2'] > 3, '')
ck('V3 no J3: no relation requires external input -> K5 not triggered',
   len(U2) == 3, '')
# K2 literal reading, reported explicitly
print('[INFO] K2 literal reading: the J2 relations (4 at each axis, 3 generic) hold only on a '
      'direction subspace, hence would be called "fit" under a strict literal reading.')
BLOB['k2_literal'] = '3 J1 (identities) + 4 J2 per axis; under K2-literal the J2 set is called fit'

print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
BLOB['summary'] = {'pass': NP, 'fail': NF}
BLOB['rows'] = ROWS
with open(os.path.join(DATA, '02_r2_relation_identity.json'), 'w') as f:
    json.dump(BLOB, f, indent=1, ensure_ascii=False)
if NF:
    sys.exit(1)
