#!/usr/bin/python3
# M52 R5 -- Q1 step extension: explicit m=3 operators at (3,3;5), incl. the first antisymmetric invariant.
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
A5, REPS, DIMS = G['A5'], G['REPS'], G['DIMS']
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

ri, rj, fkey, m = '3', '3', '5', 3
nvar, dr, ds = DIMS[fkey], DIMS[ri], DIMS[rj]
mons = monomials(nvar, m)
nm = len(mons)
A = monomial_rep(REPS[fkey], nvar, m, mons)
Mr, Ms = REPS[ri], REPS[rj]
dim = nm * dr * ds
lg('m=3 ambient dimension', dim)


def T_mat(gi):
    T = mzero(dim, dim)
    MrT, MsT = mtr(Mr[gi]), mtr(Ms[gi])
    for s2 in range(nm):
        for i2 in range(dr):
            for j2 in range(ds):
                col = (s2 * dr + i2) * ds + j2
                for s in range(nm):
                    a1 = A[gi][s][s2]
                    if a1.is_zero():
                        continue
                    for i in range(dr):
                        a2 = a1 * MrT[i][i2]
                        if a2.is_zero():
                            continue
                        for j in range(ds):
                            if not MsT[j][j2].is_zero():
                                T[(s * dr + i) * ds + j][col] = T[(s * dr + i) * ds + j][col] + a2 * MsT[j][j2]
    return T


def apply_T(gi, v):
    """(A_g (x) rho^T (x) rho^T) v without building the matrix (contraction in three steps)."""
    u = [Z] * dim
    w = [Z] * dim
    y = [Z] * dim
    Ag = A[gi]
    MrT, MsT = mtr(Mr[gi]), mtr(Ms[gi])
    for s2 in range(nm):
        for i in range(dr):
            for j in range(ds):
                val = v[(s2 * dr + i) * ds + j]
                if val.is_zero():
                    continue
                for s in range(nm):
                    a = Ag[s][s2]
                    if not a.is_zero():
                        u[(s * dr + i) * ds + j] = u[(s * dr + i) * ds + j] + a * val
    for s in range(nm):
        for i2 in range(dr):
            for j in range(ds):
                val = u[(s * dr + i2) * ds + j]
                if val.is_zero():
                    continue
                for i in range(dr):
                    a = MrT[i][i2]
                    if not a.is_zero():
                        w[(s * dr + i) * ds + j] = w[(s * dr + i) * ds + j] + a * val
    for s in range(nm):
        for i in range(dr):
            for j2 in range(ds):
                val = w[(s * dr + i) * ds + j2]
                if val.is_zero():
                    continue
                for j in range(ds):
                    a = MsT[j][j2]
                    if not a.is_zero():
                        y[(s * dr + i) * ds + j] = y[(s * dr + i) * ds + j] + a * val
    return y


rows = []
for gi in (1, 15):
    T = T_mat(gi)
    print('[INFO] built T for g index %d' % gi)
    for r in range(dim):
        row = list(T[r])
        row[r] = row[r] - O
        rows.append(row)
BASIS = nullspace(rows)
ck('X1a explicit dim (3,3;5;3) = 6 = n_3 (character value)', len(BASIS) == 6, len(BASIS))
allinv = True
for gi in range(60):
    for v in BASIS:
        y = apply_T(gi, v)
        if any(y[r] != v[r] for r in range(dim)):
            allinv = False
            break
    if not allinv:
        break
ck('X1b explicit basis invariant under all 60 elements', allinv, '')
COEF = [[[[BASIS[k][(s * dr + i) * ds + j] for j in range(ds)] for i in range(dr)]
         for s in range(nm)] for k in range(len(BASIS))]

# ---------------------------------------------------------------- X2/X3: symmetric vs antisymmetric channel
SYMP = [(0, 0), (1, 1), (2, 2), (0, 1), (0, 2), (1, 2)]


def sym_vec(M):
    return [M[i][j] if i == j else (M[i][j] + M[j][i]) for (i, j) in SYMP]


rows_sym = []
for s in range(nm):
    for ai in range(len(SYMP)):
        row = []
        for k in range(len(BASIS)):
            row.append(sym_vec([[COEF[k][s][i][j] for j in range(ds)] for i in range(dr)])[ai])
        rows_sym.append(row)
anti_kernel = nullspace(rows_sym)
ck('X2a antisymmetric channel dimension at m=3 is 1 (kills the m=2 symmetry identity)',
   len(anti_kernel) == 1, len(anti_kernel))
ck('X2b symmetric channel dimension = 6 - 1 = 5', len(BASIS) - len(anti_kernel) == 5, '')

c_anti = anti_kernel[0]
ANTI = [[[sum((c_anti[k] * COEF[k][s][i][j] for k in range(len(BASIS))), Z)
          for j in range(ds)] for i in range(dr)] for s in range(nm)]
anti_nonzero = any(not ANTI[s][i][j].is_zero() for s in range(nm) for i in range(dr) for j in range(ds))
anti_antisym = all(ANTI[s][i][j] == -ANTI[s][j][i] for s in range(nm) for i in range(dr) for j in range(ds))
ck('X3 the unique antisymmetric invariant is nonzero and antisymmetric for all monomials',
   anti_nonzero and anti_antisym, '')


def flat_q(M):
    return [M[i][j] for i in range(len(M)) for j in range(len(M[0]))]


def antisym_poly_parts():
    out = []
    for s in range(nm):
        labs = []
        for i in range(dr):
            for j in range(ds):
                if not ANTI[s][i][j].is_zero():
                    labs.append('Y%d%d*%s' % (i + 1, j + 1, qstr(ANTI[s][i][j])))
        if labs:
            mon = '*'.join('phi%d^%d' % (idx + 1, e) for idx, e in enumerate(mons[s]) if e)
            out.append(mon + ' : ' + ' + '.join(labs))
    return out


lg('unique antisymmetric invariant (by monomial)', antisym_poly_parts())

# ---------------------------------------------------------------- invariant form on V3
rows_b = []
for gi in range(60):
    RT = mtr(Mr[gi])
    for i in range(dr):
        for j in range(dr):
            row = [Z] * (dr * dr)
            for a in range(dr):
                for b in range(dr):
                    c = RT[i][a] * Mr[gi][b][j]
                    if not c.is_zero():
                        row[a * dr + b] = row[a * dr + b] + c
            row[i * dr + j] = row[i * dr + j] - O
            rows_b.append(row)
Bsol = nullspace(rows_b)
B = [[Bsol[0][i * dr + j] for j in range(dr)] for i in range(dr)]
ck('B invariant form on V3: dim 1 (necessary for the mass operator)', len(Bsol) == 1, len(Bsol))


def char_inv(M):
    t = M[0][0] + M[1][1] + M[2][2]
    M2 = mmul(M, M)
    s = (t * t - (M2[0][0] + M2[1][1] + M2[2][2])) / Q5(2)
    d = (M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1])
         - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0])
         + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0]))
    disc = Q5(18) * t * s * d - Q5(4) * t * t * t * d + t * t * s * s - Q5(4) * s * s * s - Q5(27) * d * d
    return disc


def eval_ops(phi):
    ops = []
    for k in range(len(BASIS)):
        M = mzero(dr, ds)
        for s in range(nm):
            mono = O
            for idx in range(nvar):
                for _ in range(mons[s][idx]):
                    mono = mono * phi[idx]
            if mono.is_zero():
                continue
            for i in range(dr):
                for j in range(ds):
                    if not COEF[k][s][i][j].is_zero():
                        M[i][j] = M[i][j] + COEF[k][s][i][j] * mono
        ops.append(M)
    return ops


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
Bi = minv(B)


def span_lincomb(ops, c):
    M = mzero(dr, ds)
    for k in range(len(ops)):
        if c[k].is_zero():
            continue
        for i in range(dr):
            for j in range(ds):
                M[i][j] = M[i][j] + c[k] * ops[k][i][j]
    return M


RES = {}
GRID = 3   # 3x3 grid over (c1,c2) with the rest zero; plus axis-aligned combos
for label, phi in PHI.items():
    ops = eval_ops(phi)
    rk = rank([[ops[k][i][j] for i in range(dr) for j in range(ds)] for k in range(len(ops))])
    discs = []
    for a in range(GRID + 1):
        for b in range(GRID + 1):
            c = [Z] * len(ops)
            c[0] = Q5(a)
            c[1] = Q5(b)
            Y = span_lincomb(ops, c)
            M = mmul(mmul(Bi, Y), mmul(Bi, mtr(Y)))
            discs.append(char_inv(M))
    # also single-coordinate combos over all six operators
    for k in range(len(ops)):
        c = [Z] * len(ops)
        c[k] = O
        Y = span_lincomb(ops, c)
        M = mmul(mmul(Bi, Y), mmul(Bi, mtr(Y)))
        discs.append(char_inv(M))
    forced = all(v.is_zero() for v in discs)
    RES[label] = {'rank': rk, 'forced_degen': forced}
lg('m=3 rank / forced degeneracy per direction',
   {k: (RES[k]['rank'], RES[k]['forced_degen']) for k in RES})
ck('X4a m=3 texture rank recorded (axes vs generic)',
   all(RES[k]['rank'] >= 1 for k in RES), {k: RES[k]['rank'] for k in RES})
c_anti_test = list(c_anti)
Y_anti = span_lincomb(eval_ops(PHI['generic']), c_anti_test)
d_left = mmul(mmul(Bi, Y_anti), mmul(Bi, Y_anti))
d_right = mmul(mmul(Bi, Y_anti), mmul(Bi, mtr(Y_anti)))
ck('X4b antisymmetric operator: (B^-1 Y)^2 != B^-1 Y B^-1 Y^T '
   '(the non-symmetric case requires the Y^T form used in X4)',
   not meq(d_left, d_right), '')

# ---------------------------------------------------------------- X5: universal annihilator at m=3
rows_u = []
for k in range(len(BASIS)):
    for s in range(nm):
        rows_u.append([COEF[k][s][i][j] for i in range(dr) for j in range(ds)])
U = nullspace(rows_u)
ck('X5 universal annihilator at m=3 has dimension 0 (no phi-independent identity; '
   'the m=2 three identities do NOT extrapolate)', len(U) == 0, len(U))

# ---------------------------------------------------------------- X6: homogeneity z^3
homog = True
for label in ('v5', 'generic'):
    phi = PHI[label]
    base = eval_ops(phi)
    for z in (Q5(2), Q5(Fr(3, 2)), Q5(-1, 1)):
        sc = eval_ops([z * x for x in phi])
        for k in range(len(base)):
            for i in range(dr):
                for j in range(ds):
                    if sc[k][i][j] != z * z * z * base[k][i][j]:
                        homog = False
ck('X6 Y(z phi) = z^3 Y(phi) exactly (single flavon still gives one common phase at m=3)',
   homog, '')
ck('X7 dof at m=3 = 6 complex per sector (worse than 3 at m=2); no prediction gain',
   len(BASIS) == 6, len(BASIS))

BLOB['n_ops'] = len(BASIS)
BLOB['anti_dim'] = len(anti_kernel)
BLOB['anti_operator'] = antisym_poly_parts()
BLOB['ranks'] = {k: RES[k]['rank'] for k in RES}
BLOB['forced_degen'] = {k: RES[k]['forced_degen'] for k in RES}
BLOB['universal_ann_dim'] = len(U)
BLOB['homogeneity_m3'] = homog
BLOB['rows'] = ROWS
print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
BLOB['summary'] = {'pass': NP, 'fail': NF}
with open(os.path.join(DATA, '05_r5_m3_operators.json'), 'w') as f:
    json.dump(BLOB, f, indent=1, ensure_ascii=False)
if NF:
    sys.exit(1)
