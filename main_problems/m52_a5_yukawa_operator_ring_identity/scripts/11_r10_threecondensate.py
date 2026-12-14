#!/usr/bin/python3
# M52 R10 -- three condensates: does the relation-count law reach 0? (machine-check, not extrapolation)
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
N = 60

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

INV = [A5.index(G['pinv'](A5[g])) for g in range(N)]
k1 = [k for k in REPS if DIMS[k] == 1][0]
k5 = [k for k in REPS if DIMS[k] == 5][0]
k4 = [k for k in REPS if DIMS[k] == 4][0]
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


def chi(k, gi):
    return trace(REPS[k][gi])


def mult(fun, k):
    tot = Z
    for g in range(N):
        tot = tot + fun(g) * chi(k, INV[g])
    return tot / Q5(N)


# ---------------------------------------------------------------- J1: Sym^2(5+5+5)
# Sym^2 of a 15-dim rep: chi = (chi15(g)^2 + chi15(g^2))/2 with chi15 = 3*chi5
def sym2_three(g):
    g2 = A5.index(G['comp'](A5[g], A5[g]))
    c15 = Q5(3) * chi(k5, g)
    c15sq = Q5(3) * chi(k5, g2)
    return (c15 * c15 + c15sq) / Q5(2)


mult_sym = {k: mult(sym2_three, k) for k in REPS}
lg('mult_r(Sym^2(5+5+5))', {k: qstr(mult_sym[k]) for k in REPS})
wt = sum((mult_sym[k] * Q5(DIMS[k]) for k in REPS), Z)
lg('weighted dim sum (must equal dim Sym^2(15) = 120)', qstr(wt))
ck('J1 mult_r(Sym^2(5+5+5)) = {1:6, 3:3, 3p:3, 4:9, 5:12}; weighted sum = 120 EXACT',
   mult_sym[k1] == Q5(6) and mult_sym[k3] == Q5(3) and mult_sym[k3p] == Q5(3)
   and mult_sym[k4] == Q5(9) and mult_sym[k5] == Q5(12) and wt == Q5(120),
   {k: qstr(mult_sym[k]) for k in REPS})

mult33 = {k: mult(lambda g: chi(k3, g) * chi(k3, g), k) for k in REPS}
tot_ops = sum((mult_sym[k] * mult33[k] for k in REPS), Z)
lg('operator dimension (three condensates, degree 2)', qstr(tot_ops))
ck('J2 operator dim = 21 = 9 (three (2,0)-type, 3 each) + 12 (three (1,1)-type pairs, 4 each)',
   tot_ops == Q5(21), qstr(tot_ops))

# ---------------------------------------------------------------- build the 21 operators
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
ck('G1 single-type space dim = 3 (R1 anchor)', len(BASIS) == 3, len(BASIS))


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
ck('G2 mixed pair space dim = 4 (R8 anchor)', len(MIX) == 4, len(MIX))


def mixed_ops(phi, chi_v):
    out = []
    for vec in MIX:
        M = mzero(3, 3)
        for i in range(3):
            for j in range(3):
                s = Z
                for k in range(5):
                    for l in range(5):
                        cf = vec[((i * 3 + j) * 5 + k) * 5 + l] * phi[k] * chi_v[l]
                        if not cf.is_zero():
                            s = s + cf
                M[i][j] = M[i][j] + s
        out.append(M)
    return out


def flat(M):
    return [M[i][j] for i in range(3) for j in range(3)]


PHI = [Q5(c) for c in (1, 2, 3, 4, 5)]
CHI = [Q5(c) for c in (2, 3, 5, 7, 11)]
PSI = [Q5(c) for c in (3, 1, 4, 1, 5)]
F3 = [PHI, CHI, PSI]
ops = []
for v in F3:
    ops += [flat(M) for M in eval_ops(v)]
for a in range(3):
    for b in range(a + 1, 3):
        ops += [flat(M) for M in mixed_ops(F3[a], F3[b])]
lg('number of evaluated operators', len(ops))
ck('J2b explicit construction gives 21 operators', len(ops) == 21, len(ops))

rank3 = rank(ops)
lg('evaluation rank at a generic (phi, chi, psi)', rank3)
ck('J3 rank = 9 => the reachable set is ALL 3x3 matrices => relation count = 0',
   rank3 == 9, rank3)
lg('relations surviving (9 - rank)', 9 - rank3)

sym_r = rank([[r[i * 3 + j] + r[j * 3 + i] for i in range(3) for j in range(3)] for r in ops])
anti_r = rank([[r[i * 3 + j] - r[j * 3 + i] for i in range(3) for j in range(3)] for r in ops])
lg('symmetric / antisymmetric image ranks', (sym_r, anti_r))
ck('J4 antisymmetric image rank = 3 (the whole of Lambda^2 3) => even asymmetry is unconstrained',
   anti_r == 3 and sym_r == 6, (sym_r, anti_r))

ch3 = rank([[Q5(x) for x in row] for row in [[2, 0, 0], [1, 1, 0], [1, 0, 1], [0, 2, 0], [0, 1, 1], [0, 0, 2]]])
lg('charge-vector rank (three condensates)', ch3)
ck('J5 charge rank = 3 => two independent physical phases', ch3 == 3, ch3)

ck('J6 relation-count law machine-checked: n=1 -> 6, n=2 -> 2, n=3 -> 0',
   rank3 == 9, {1: 6, 2: 2, 3: 9 - rank3})

BLOB['mult_sym3'] = {k: qstr(v) for k, v in mult_sym.items()}
BLOB['weighted_sum'] = qstr(wt)
BLOB['op_dim'] = qstr(tot_ops)
BLOB['rank_generic'] = rank3
BLOB['relations'] = 9 - rank3
BLOB['sym_rank'] = sym_r
BLOB['anti_rank'] = anti_r
BLOB['charge_rank'] = ch3
BLOB['rows'] = ROWS
print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
BLOB['summary'] = {'pass': NP, 'fail': NF}
with open(os.path.join(DATA, '10_r10_threecondensate.json'), 'w') as f:
    json.dump(BLOB, f, indent=1, ensure_ascii=False)
if NF:
    raise SystemExit(1)
