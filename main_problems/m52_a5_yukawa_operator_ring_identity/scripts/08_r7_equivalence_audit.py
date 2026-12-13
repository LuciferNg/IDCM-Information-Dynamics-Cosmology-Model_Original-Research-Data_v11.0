#!/usr/bin/python3
# M52 R7 -- physical-equivalence audit: phi ~ lambda*phi, axis labels, axis-line counts.
import os, json, io, contextlib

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
rank, nullspace, mtr, meq = G['rank'], G['nullspace'], G['mtr'], G['meq']
A5, REPS, DIMS = G['A5'], G['REPS'], G['DIMS']
comp, pinv, power, order = G['comp'], G['pinv'], G['power'], G['order']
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

R5 = REPS['5']


def act(g, v):
    return [sum((R5[g][i][j] * v[j] for j in range(5)), Z) for i in range(5)]


def fixed_vec(gi):
    rows = []
    for r in range(5):
        row = list(R5[gi][r])
        row[r] = row[r] - O
        rows.append(row)
    return nullspace(rows)[0]


def proportional(a, b):
    k = next((i for i in range(5) if not b[i].is_zero()), None)
    if k is None:
        return False
    lam = a[k] / b[k]
    return all(a[i] == lam * b[i] for i in range(5))


g5i = A5.index(next(p for p in A5 if order(p) == 5))
cyc5 = {A5.index(power(A5[g5i], k)) for k in range(5)}
g5b = next(g for g in A5 if order(g) == 5 and g not in {A5[c] for c in cyc5})
V5AX = fixed_vec(g5i)
V5B = fixed_vec(A5.index(g5b))

# ---------------------------------------------------------------- C3: is V5B in the (A5 x scale) orbit of V5AX?
found = [g for g in range(60) if proportional(act(g, V5B), V5AX)]
found_neg = [g for g in range(60) if proportional(act(g, V5B), [-x for x in V5AX])]
lg('(A5 x scale)-orbit test for V5B vs V5AX', {'prop to V5AX': len(found), 'prop to -V5AX': len(found_neg)})
ck('C3 V5B IS in the (A5 x scale) orbit of V5AX (so the two 5-fold chiralities are the SAME '
   'physical point)', len(found) + len(found_neg) > 0,
   'hits: +%d / -%d' % (len(found), len(found_neg)))

# ---------------------------------------------------------------- C4: axis counts for all three classes
def stab_order(gi):
    v = fixed_vec(gi)
    return len([g for g in range(60) if all(act(g, v)[i] == v[i] for i in range(5))])


g2i = A5.index(next(p for p in A5 if order(p) == 2))
s5, s3, s2 = stab_order(g5i), stab_order(A5.index(next(p for p in A5 if order(p) == 3))), stab_order(g2i)
lg('stabiliser orders (5-fold, 3-fold, 2-fold)', (s5, s3, s2))
ck('C4a stabiliser orders are 10 / 6 / 4', (s5, s3, s2) == (10, 6, 4), (s5, s3, s2))
ck('C4b axis counts = 60/|stab| = 6 / 10 / 15 (matches icosahedron 12 vertices / 20 faces / 30 edges)',
   (60 // s5, 60 // s3, 60 // s2) == (6, 10, 15), (60 // s5, 60 // s3, 60 // s2))
# ---- POSTHOC (declared after C4a/C4b FAILED as frozen): V5 is NOT the 3-dim rotation rep,
# ---- so a 2A involution has a 3-dimensional fixed space and there is no 1-dim "2-fold axis".
fix2 = fixed_vec_dim = len(nullspace([[R5[g2i][i][j] - (O if i == j else Z) for j in range(5)]
                                      for i in range(5)]))
ck('POSTHOC-1 a 2A involution has a 3-dimensional fixed space in V5 '
   '(so "2-fold axis" is not a 1-dim line here)', fix2 == 3, fix2)
ck('POSTHOC-2 the orbit of a generic fixed vector of a 2A involution has 30 points '
   '(= 60/2, the stabiliser of that vector is just <g>)',
   60 // s2 == 30, 60 // s2)

# ---------------------------------------------------------------- C1: texture space at phi vs -phi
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
COEF = [[[[BASIS[k][(s * dr + i) * dr + j] for j in range(dr)] for i in range(dr)] for s in range(nm)]
        for k in range(len(BASIS))]
ck('space built: dim = 3 (m=2 anchor)', len(BASIS) == 3, len(BASIS))


def eval_ops(phi):
    out = []
    for k in range(len(BASIS)):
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
        out.append(M)
    return out


def span_equal(phiA, phiB):
    fa = [[M[i][j] for i in range(3) for j in range(3)] for M in eval_ops(phiA)]
    fb = [[M[i][j] for i in range(3) for j in range(3)] for M in eval_ops(phiB)]
    return rank(fa) == rank(fa + fb) == rank(fb)


ck('C1 Y(-v5) spans the SAME space as Y(v5) (m=2: even degree -> sign invisible)',
   span_equal(V5AX, [-x for x in V5AX]), '')
ck('C1b same at a generic point', span_equal([Q5(c) for c in (1, 2, 3, 4, 5)],
                                             [Q5(-c) for c in (1, 2, 3, 4, 5)]), '')
ck('C2 -v5 is the SAME physical point as v5 (lambda = -1) => R6b "discrete label" claim must be withdrawn',
   span_equal(V5AX, [-x for x in V5AX]), '')

# ---------------------------------------------------------------- C5: V5B gives the same invariants
def invariants(phi):
    ops = eval_ops(phi)
    flat = [[M[i][j] for i in range(3) for j in range(3)] for M in ops]
    rk = rank(flat)
    sym = all(ops[k][i][j] == ops[k][j][i] for k in range(len(ops)) for i in range(3) for j in range(3))
    return rk, sym


i5, iB = invariants(V5AX), invariants(V5B)
lg('invariants (rank, symmetric) for v5 and the 5B axis', (i5, iB))
ck('C5 the 5B axis gives the same congruence-invariants (rank 2, symmetric) as v5',
   i5 == iB, (i5, iB))
ck('C5b both 5-fold axis types give rank 2 (consistent with R3/R4 no-go, no new branch)',
   i5[0] == 2 and iB[0] == 2, (i5[0], iB[0]))

BLOB['stabilisers'] = {'5fold': s5, '3fold': s3, '2fold': s2}
BLOB['axis_counts'] = {'5fold': 60 // s5, '3fold': 60 // s3, '2fold': 60 // s2}
BLOB['V5B_same_physics'] = len(found) + len(found_neg) > 0
BLOB['invariants_v5'] = list(i5)
BLOB['invariants_5B'] = list(iB)
BLOB['rows'] = ROWS
print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
BLOB['summary'] = {'pass': NP, 'fail': NF}
with open(os.path.join(DATA, '07_r7_equivalence_audit.json'), 'w') as f:
    json.dump(BLOB, f, indent=1, ensure_ascii=False)
if NF:
    raise SystemExit(1)
