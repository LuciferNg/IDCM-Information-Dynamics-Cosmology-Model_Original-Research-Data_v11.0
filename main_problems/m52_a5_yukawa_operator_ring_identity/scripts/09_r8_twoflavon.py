#!/usr/bin/python3
# M52 R8 -- two-flavon operator ring + charge-vector CP criterion.
# Frozen prereg: docs/16_r8_prereg.md (+ the pre-run amendment S2b, which itself was wrong).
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
rank, nullspace, minv = G['rank'], G['nullspace'], G['minv']
A5, REPS, DIMS = G['A5'], G['REPS'], G['DIMS']
N = 60
INV = [A5.index(G['pinv'](A5[g])) for g in range(N)]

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

KEYS = list(REPS.keys())
lg('irrep keys', {k: DIMS[k] for k in KEYS})
k1 = [k for k in KEYS if DIMS[k] == 1][0]
k4 = [k for k in KEYS if DIMS[k] == 4][0]
k5 = [k for k in KEYS if DIMS[k] == 5][0]
k3s = [k for k in KEYS if DIMS[k] == 3]


def trace(M):
    s = Z
    for i in range(len(M)):
        s = s + M[i][i]
    return s


def chi(k, gi):
    return trace(REPS[k][gi])


g5i = A5.index(next(g for g in A5 if G['order'](g) == 5))
if chi(k3s[0], g5i).b <= 0:
    k3s = [k3s[1], k3s[0]]
k3, k3p = k3s[0], k3s[1]
ck('G1 the two 3-dim irreps split as phi / 1-phi on a 5-cycle',
   (chi(k3, g5i) + chi(k3p, g5i)) == Q5(1) and chi(k3, g5i).b > 0, '')


def mult(fun, k):
    tot = Z
    for g in range(N):
        tot = tot + fun(g) * chi(k, INV[g])
    return tot / Q5(N)


def sym2_pair_char(g):
    g2 = A5.index(G['comp'](A5[g], A5[g]))
    return Q5(2) * chi(k5, g) * chi(k5, g) + chi(k5, g2)


mult_sym = {k: mult(sym2_pair_char, k) for k in KEYS}
lg('mult_r(Sym^2(5+5))', {k: qstr(mult_sym[k]) for k in KEYS})
DIMS_OF = {k: DIMS[k] for k in KEYS}
dim_sum = sum((mult_sym[k] * Q5(DIMS_OF[k]) for k in KEYS), Z)
lg('sum mult*dim (must equal dim Sym^2(10) = 55)', qstr(dim_sum))
ck('E1 mult_r(Sym^2(5+5)) = {1:3, 3:1, 3p:1, 4:3, 5:5}  [frozen prereg guess]',
   mult_sym[k1] == Q5(3) and mult_sym[k3] == Q5(1) and mult_sym[k4] == Q5(3) and mult_sym[k5] == Q5(5),
   {k: qstr(mult_sym[k]) for k in KEYS})
ck('POSTHOC-1 corrected multiplicities {1:3, 3:1, 3p:1, 4:4, 5:6}; exact dim sum = 55 = dim Sym^2(10)',
   mult_sym[k1] == Q5(3) and mult_sym[k3] == Q5(1) and mult_sym[k3p] == Q5(1)
   and mult_sym[k4] == Q5(4) and mult_sym[k5] == Q5(6) and dim_sum == Q5(55),
   {k: qstr(mult_sym[k]) for k in KEYS})

mult33 = {k: mult(lambda g: chi(k3, g) * chi(k3, g), k) for k in KEYS}
mult55 = {k: mult(lambda g: chi(k5, g) * chi(k5, g), k) for k in KEYS}
lg('mult_r(3x3)', {k: qstr(mult33[k]) for k in KEYS})
lg('mult_r(5x5)', {k: qstr(mult55[k]) for k in KEYS})
ck('E2a mult_r(3x3) = {1:1, 3:1, 5:1}', mult33[k1] == Q5(1) and mult33[k3] == Q5(1)
   and mult33[k5] == Q5(1) and mult33[k4].is_zero() and mult33[k3p].is_zero(), '')
ck('E2a2 mult_r(5x5) = {1:1, 3:1, 3p:1, 4:2, 5:2} (dim sum 25)',
   mult55[k1] == Q5(1) and mult55[k3] == Q5(1) and mult55[k3p] == Q5(1)
   and mult55[k4] == Q5(2) and mult55[k5] == Q5(2), {k: qstr(mult55[k]) for k in KEYS})

tot_ops = sum((mult_sym[k] * mult33[k] for k in KEYS), Z)
lg('total operator dim (two flavons, degree 2)', qstr(tot_ops))
ck('E2b total operator dimension = 9  [frozen prereg guess, incl. the S2b amendment]',
   tot_ops == Q5(9), qstr(tot_ops))
ck('POSTHOC-2 total = 10 = 3 (2,0) + 3 (0,2) + 4 (1,1); mixed = 1*1 + 1*1 + 0 + 0 + 2*1 = 4',
   tot_ops == Q5(10), qstr(tot_ops))


def kron(A, B):
    da, db = len(A), len(B)
    out = [[Z for _ in range(da * db)] for _ in range(da * db)]
    for i in range(da):
        for j in range(da):
            a = A[i][j]
            if a.is_zero():
                continue
            for kk in range(db):
                for ll in range(db):
                    out[i * db + kk][j * db + ll] = out[i * db + kk][j * db + ll] + a * B[kk][ll]
    return out


# ---------------------------------------------------------------- mixed channel: full 225-dim solve
# T is indexed by (i,j,k,l) = i*3+j over 3x3, k*5+l over 5x5; flatten as ((i*3+j)*5+k)*5+l.
def involution_constraints(gi):
    R3, R5m = REPS[k3][gi], REPS[k5][gi]
    rows = []
    for a in range(3):
        for b in range(3):
            for c in range(5):
                for d in range(5):
                    row = [Z for _ in range(225)]
                    for i in range(3):
                        for j in range(3):
                            for k in range(5):
                                for l in range(5):
                                    cf = R3[a][i] * R3[b][j] * R5m[c][k] * R5m[d][l]
                                    if not cf.is_zero():
                                        idx = ((i * 3 + j) * 5 + k) * 5 + l
                                        row[idx] = row[idx] + cf
                    row[((a * 3 + b) * 5 + c) * 5 + d] = row[((a * 3 + b) * 5 + c) * 5 + d] - O
                    rows.append(row)
    return rows


rows = involution_constraints(1) + involution_constraints(15)
MIX = nullspace(rows)
lg('dim of (3x3x5x5)^A5 (mixed channel)', len(MIX))
ck('E3a mixed channel dim = 4 (3 symmetric-in-(i,j) + 1 antisymmetric)', len(MIX) == 4, len(MIX))


def tensor_of(vec):
    T = [[Z for _ in range(25)] for _ in range(9)]
    for i in range(3):
        for j in range(3):
            for k in range(5):
                for l in range(5):
                    T[i * 3 + j][k * 5 + l] = vec[((i * 3 + j) * 5 + k) * 5 + l]
    return T


TENS = [tensor_of(v) for v in MIX]
ISINV = []
for T in TENS:
    ok = True
    for gi in (1, 15):
        R3, R5m = REPS[k3][gi], REPS[k5][gi]
        for a in range(3):
            for b in range(3):
                for c in range(5):
                    for d in range(5):
                        s = Z
                        for i in range(3):
                            for j in range(3):
                                for k in range(5):
                                    for l in range(5):
                                        cf = R3[a][i] * R3[b][j] * R5m[c][k] * R5m[d][l]
                                        if not cf.is_zero():
                                            s = s + cf * T[i * 3 + j][k * 5 + l]
                        if s != T[a * 3 + b][c * 5 + d]:
                            ok = False
                            break
                    if not ok:
                        break
                if not ok:
                    break
            if not ok:
                break
        if not ok:
            break
    ISINV.append(ok)
ck('E3b all 4 mixed tensors are A5-invariant', all(ISINV), ISINV)

sym_dim = rank([[(T[i * 3 + j][k * 5 + l] + T[j * 3 + i][k * 5 + l])
                  for i in range(3) for j in range(3) for k in range(5) for l in range(5)]
                 for T in TENS])
anti_dim = rank([[(T[i * 3 + j][k * 5 + l] - T[j * 3 + i][k * 5 + l])
                  for i in range(3) for j in range(3) for k in range(5) for l in range(5)]
                 for T in TENS])
lg('mixed channel: symmetric-in-(i,j) dimension / antisymmetric dimension (basis-independent)',
   (sym_dim, anti_dim))
ck('E3c the mixed channel splits as 3 symmetric + 1 antisymmetric in (i,j) (basis-independent ranks)',
   (sym_dim, anti_dim) == (3, 1), (sym_dim, anti_dim))
ck('E5 an ANTISYMMETRIC mixed operator exists => with two flavons Y need not be symmetric '
   '(quark masses = singular values, not eigenvalues)', anti_dim == 1, anti_dim)


def vrank(V):
    return rank([[Q5(x) for x in row] for row in V])


ch1 = vrank([[2, 0]])
ch2 = vrank([[2, 0], [1, 1], [0, 2]])
lg('charge-vector ranks (single, two)', (ch1, ch2))
ck('E4a single flavon: charges {(2,0)} rank 1 => one common phase => NO CP (recovers M50 R42)',
   ch1 == 1, ch1)
ck('E4b two flavons: charges {(2,0),(1,1),(0,2)} rank 2 => relative phase not removable '
   '=> CP violation structurally possible', ch2 == 2, ch2)

OBS_TOT = 10
OBS_INV = OBS_TOT - 2
ACC = {'ops_per_sector': 10, 'sectors': 2, 'real_coeffs': 20,
       'obs_total_with_CP': OBS_TOT, 'obs_scale_invariant': OBS_INV, 'predictions': OBS_INV - 20}
lg('two-flavon dof account', ACC)
ck('E6 two-flavon branch: 20 real coefficients vs 8 scale-invariant observables => -12 predictions '
   '(Q4 verdict unchanged, reason now exact)', ACC['predictions'] == -12, ACC['predictions'])

BLOB['mult_sym2'] = {k: qstr(v) for k, v in mult_sym.items()}
BLOB['mult_33'] = {k: qstr(v) for k, v in mult33.items()}
BLOB['mult_55'] = {k: qstr(v) for k, v in mult55.items()}
BLOB['total_ops'] = qstr(tot_ops)
BLOB['mixed_dim'] = len(MIX)
BLOB['mixed_symmetric'] = sym_dim
BLOB['mixed_antisymmetric'] = anti_dim
BLOB['charge_rank'] = {'single': ch1, 'two': ch2}
BLOB['account'] = ACC
BLOB['rows'] = ROWS
print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
BLOB['summary'] = {'pass': NP, 'fail': NF}
with open(os.path.join(DATA, '08_r8_twoflavon.json'), 'w') as f:
    json.dump(BLOB, f, indent=1, ensure_ascii=False)
if NF:
    raise SystemExit(1)
