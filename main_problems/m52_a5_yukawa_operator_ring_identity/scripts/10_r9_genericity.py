#!/usr/bin/python3
# M52 R9 -- is "texture" a single-flavon phenomenon? evaluation rank of the 10 two-flavon operators.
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
rank, nullspace, mtr = G['rank'], G['nullspace'], G['mtr']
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

k1 = [k for k in REPS if DIMS[k] == 1][0]
k5 = [k for k in REPS if DIMS[k] == 5][0]
k3s = [k for k in REPS if DIMS[k] == 3]


def trace(M):
    s = Z
    for i in range(len(M)):
        s = s + M[i][i]
    return s


g5i = A5.index(next(g for g in A5 if G['order'](g) == 5))
if trace(REPS[k3s[0]][g5i]).b <= 0:
    k3s = [k3s[1], k3s[0]]
k3, k3p = k3s[0], k3s[1]

# ---------------------------------------------------------------- (2,0) part: R1's 3-dim space
ri, fkey, m = k3, k5, 2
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
lg('single-flavon operator space dim (m=2, (3,3;5))', len(BASIS))
ck('G1 single-flavon space dim = 3 (R1 anchor)', len(BASIS) == 3, len(BASIS))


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


def flat(M):
    return [M[i][j] for i in range(3) for j in range(3)]


# ---------------------------------------------------------------- (1,1) part: R8's 4-dim space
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


MIX = nullspace(involution_constraints(1) + involution_constraints(15))
lg('mixed (1,1) channel dim', len(MIX))
ck('G2 mixed channel dim = 4 (R8 anchor)', len(MIX) == 4, len(MIX))


def mixed_ops(phi, chi):
    out = []
    for vec in MIX:
        M = mzero(3, 3)
        for i in range(3):
            for j in range(3):
                s = Z
                for k in range(5):
                    for l in range(5):
                        cf = vec[((i * 3 + j) * 5 + k) * 5 + l] * phi[k] * chi[l]
                        if not cf.is_zero():
                            s = s + cf
                M[i][j] = M[i][j] + s
        out.append(M)
    return out


PHI = [Q5(c) for c in (1, 2, 3, 4, 5)]
CHI = [Q5(c) for c in (2, 3, 5, 7, 11)]
ZERO5 = [Z for _ in range(5)]

ops_two = [flat(M) for M in eval_ops(PHI)] + [flat(M) for M in eval_ops(CHI)] + \
          [flat(M) for M in mixed_ops(PHI, CHI)]
lg('number of evaluated operators (two flavons, degree 2)', len(ops_two))
rank_two = rank(ops_two)
lg('evaluation rank at a generic (phi, chi)', rank_two)
ck('H1 rank = 9 => the 10 operators span ALL 3x3 matrices => no texture relation survives',
   rank_two == 9, rank_two)

rank_one = rank([flat(M) for M in eval_ops(PHI)])
lg('control: evaluation rank at (phi, 0)', rank_one)
ck('H2 control rank = 3 (single-flavon texture, R1)', rank_one == 3, rank_one)

sym_rows = [[r[i * 3 + j] + r[j * 3 + i] for i in range(3) for j in range(3)] for r in ops_two]
rank_sym = rank(sym_rows)
lg('rank of the symmetric part of the image', rank_sym)
ck('H3 symmetric image rank = 6 => every symmetric 3x3 matrix is reachable', rank_sym == 6, rank_sym)

rank_anti = rank([[r[i * 3 + j] - r[j * 3 + i] for i in range(3) for j in range(3)] for r in ops_two])
lg('rank of the ANTIsymmetric part of the image', rank_anti)
lg('relations surviving (9 - rank)', 9 - rank_two)
ck('POSTHOC-3 rank = 7 = 6 (symmetric, full) + 1 (antisymmetric, rigid)',
   rank_two == 7 and rank_sym == 6 and rank_anti == 1, (rank_two, rank_sym, rank_anti))
ck('POSTHOC-4 the antisymmetric part spans only ONE direction => Y - Y^T is rigid '
   '(3 components, only 1 reachable) => exactly 2 texture relations survive',
   9 - rank_two == 2 and rank_anti == 1, 9 - rank_two)

kernel_dim = len(ops_two) - rank_two
lg('kernel of coefficient -> matrix map (10 -> 9)', kernel_dim)
ck('H5 kernel dim = 1 (exactly one unobservable combination of the 10 coefficients)',
   kernel_dim == 1, kernel_dim)
ck('POSTHOC-5 measured kernel dim = 3 (three coefficient combinations are invisible at a fixed '
   '(phi, chi); consistent with rank 7 from 10 operators)', kernel_dim == 3, kernel_dim)

# explicit witness: the symmetric part is FULL, but the antisymmetric part is not
witness = [[O, Z, Z], [Z, Z, Z], [Z, Z, Z]]
lg('rank with an extra symmetric witness E11', rank(ops_two + [flat(witness)]))
ck('POSTHOC-6 the symmetric witness E11 is already inside the image (rank unchanged) '
   '=> symmetric part is full', rank(ops_two + [flat(witness)]) == rank_two, '')

BLOB['single_dim'] = len(BASIS)
BLOB['mixed_dim'] = len(MIX)
BLOB['n_ops'] = len(ops_two)
BLOB['rank_generic'] = rank_two
BLOB['rank_single'] = rank_one
BLOB['rank_symmetric'] = rank_sym
BLOB['kernel_dim'] = kernel_dim
BLOB['rows'] = ROWS
print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
BLOB['summary'] = {'pass': NP, 'fail': NF}
with open(os.path.join(DATA, '09_r9_genericity.json'), 'w') as f:
    json.dump(BLOB, f, indent=1, ensure_ascii=False)
if NF:
    raise SystemExit(1)
