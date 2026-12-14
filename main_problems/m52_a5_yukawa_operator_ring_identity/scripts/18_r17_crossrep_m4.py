#!/usr/bin/python3
# M52 R17 -- cross-rep m=4 rank via channel decomposition + intertwiners (no 630-dim solve).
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
rank, nullspace = G['rank'], G['nullspace']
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
k3, k3p = k3s


def chi(k, gi):
    return trace(REPS[k][gi])


def fixed_vec(gi):
    rows = []
    for r in range(5):
        row = list(REPS[k5][gi][r])
        row[r] = row[r] - O
        rows.append(row)
    return nullspace(rows)[0]


V5AX = fixed_vec(g5i)
V3AX = fixed_vec(A5.index(next(g for g in A5 if G['order'](g) == 3)))

# ---------------------------------------------------------------- Y1: channels of 3 (x) 3'
def act_33p(gi, M):
    """rho3(g) M rho3'(g)^T on 3x3 matrices"""
    R3, R3p = REPS[k3][gi], REPS[k3p][gi]
    M2 = [[sum(R3[i][a] * M[a][b] for a in range(3)) for b in range(3)] for i in range(3)]
    M3 = [[sum(M2[i][b] * R3p[j][b] for b in range(3)) for j in range(3)] for i in range(3)]
    return M3


def channel_basis_9(gi_list, kr, dr):
    """isotypic basis of the r-channel inside the 9-dim space of 3x3 matrices"""
    acc = mzero(9, 9)
    for gi in range(N):
        for i in range(3):
            for j in range(3):
                e = mzero(3, 3)
                e[i][j] = O
                im = act_33p(gi, e)
                c = chi(kr, INV[gi])
                for a in range(3):
                    for b in range(3):
                        acc[a * 3 + b][i * 3 + j] = acc[a * 3 + b][i * 3 + j] + c * im[a][b]
    for a in range(9):
        for b in range(9):
            acc[a][b] = acc[a][b] * Q5(dr) / Q5(N)
    return nullspace([[acc[a][b] - (O if a == b else Z) for b in range(9)] for a in range(9)])


BA4 = channel_basis_9(None, k4, 4)
BA5 = channel_basis_9(None, k5, 5)
lg('3x3p channel dims (r=4, r=5)', (len(BA4), len(BA5)))
ck('Y1 3x3p = 4 (+) 5: the 4-channel is 4-dim and the 5-channel is 5-dim',
   len(BA4) == 4 and len(BA5) == 5, (len(BA4), len(BA5)))

# ---------------------------------------------------------------- Y2: Sym^4 5 isotypic dims
M4 = 4
mons4 = monomials(5, M4)
nmon4 = len(mons4)
A5M4 = monomial_rep(REPS[k5], 5, M4, mons4)
lg('monomials of degree 4', nmon4)


def chan_basis_70(kr, dr):
    acc = mzero(nmon4, nmon4)
    for gi in range(N):
        Km = A5M4[gi]
        c = chi(kr, INV[gi])
        for a in range(nmon4):
            for b in range(nmon4):
                if not Km[a][b].is_zero():
                    acc[a][b] = acc[a][b] + c * Km[a][b]
    for a in range(nmon4):
        for b in range(nmon4):
            acc[a][b] = acc[a][b] * Q5(dr) / Q5(N)
    return nullspace([[acc[a][b] - (O if a == b else Z) for b in range(nmon4)] for a in range(nmon4)])


BC4 = chan_basis_70(k4, 4)
BC5 = chan_basis_70(k5, 5)
lg('Sym^4 5 isotypic dims (r=4, r=5)', (len(BC4), len(BC5)))
ck('Y2 Sym^4 5 isotypic: r=4 -> 16 (=4 copies x 4), r=5 -> 40 (=8 copies x 5)',
   len(BC4) == 16 and len(BC5) == 40, (len(BC4), len(BC5)))


# ---------------------------------------------------------------- action matrices in the channel bases
def express(basis, vec):
    """coordinates of vec in basis (exact, least squares via Gram)"""
    n = len(basis)
    Gr = [[sum((basis[a][i] * basis[b][i] for i in range(len(vec))), Z) for b in range(n)] for a in range(n)]
    rhs = [sum((basis[a][i] * vec[i] for i in range(len(vec))), Z) for a in range(n)]
    # solve Gr x = rhs by Gaussian elimination
    aug = [list(Gr[i]) + [rhs[i]] for i in range(n)]
    for c in range(n):
        p = next(r for r in range(c, n) if not aug[r][c].is_zero())
        aug[c], aug[p] = aug[p], aug[c]
        pv = aug[c][c]
        aug[c] = [x / pv for x in aug[c]]
        for r in range(n):
            if r != c and not aug[r][c].is_zero():
                f = aug[r][c]
                aug[r] = [aug[r][k] - f * aug[c][k] for k in range(n + 1)]
    return [aug[i][n] for i in range(n)]


def action_matrix_9(basis, kr_str, gi):
    R3, R3p = REPS[k3][gi], REPS[k3p][gi]
    n = len(basis)
    R = [[Z for _ in range(n)] for _ in range(n)]
    for c, v in enumerate(basis):
        Mv = [[v[i * 3 + j] for j in range(3)] for i in range(3)]
        im = act_33p(gi, Mv)
        w = [im[i][j] for i in range(3) for j in range(3)]
        co = express(basis, w)
        for a in range(n):
            R[a][c] = co[a]
    return R


def action_matrix_70(basis, gi):
    Km = A5M4[gi]
    n = len(basis)
    R = [[Z for _ in range(n)] for _ in range(n)]
    for c, v in enumerate(basis):
        w = [sum((Km[i][j] * v[j] for j in range(nmon4)), Z) for i in range(nmon4)]
        co = express(basis, w)
        for a in range(n):
            R[a][c] = co[a]
    return R


def intertwiners(basisA, basisC, dA, dC, gens=(1, 15)):
    """solve M = R_A(g)^T M R_C(g) for both generators; unknowns dA*dC"""
    nu = dA * dC
    cons = []
    for gi in gens:
        RA = action_matrix_9(basisA, None, gi)
        RC = action_matrix_70(basisC, gi)
        for ap in range(dA):
            for cp in range(dC):
                row = [Z for _ in range(nu)]
                for a in range(dA):
                    for c in range(dC):
                        co = RA[a][ap] * RC[c][cp]
                        if not co.is_zero():
                            row[a * dC + c] = row[a * dC + c] + co
                row[ap * dC + cp] = row[ap * dC + cp] - O
                cons.append(row)
    return nullspace(cons)


SOL4 = intertwiners(BA4, BC4, 4, 16)
SOL5 = intertwiners(BA5, BC5, 5, 40)
lg('intertwiner space dims (r=4, r=5)', (len(SOL4), len(SOL5)))
ck('Y3 intertwiner dims = 4 and 8 => total 12 invariants (matches the R15 dimension 12)',
   len(SOL4) == 4 and len(SOL5) == 8, (len(SOL4), len(SOL5)))


# ---------------------------------------------------------------- evaluation
def mono_val(mons, vec, si):
    v = O
    for idx in range(5):
        for _ in range(mons[si][idx]):
            v = v * vec[idx]
    return v


def eval_ops(phi):
    vals4 = [sum((BC4[c][si] * mono_val(mons4, phi, si) for si in range(nmon4)), Z) for c in range(len(BC4))]
    vals5 = [sum((BC5[c][si] * mono_val(mons4, phi, si) for si in range(nmon4)), Z) for c in range(len(BC5))]
    out = []
    for sol, basisA, vals, dA, dC in ((SOL4, BA4, vals4, 4, 16), (SOL5, BA5, vals5, 5, 40)):
        for v in sol:
            M = mzero(3, 3)
            for a in range(dA):
                for c in range(dC):
                    co = v[a * dC + c]
                    if co.is_zero():
                        continue
                    contrib = co * vals[c]
                    if contrib.is_zero():
                        continue
                    for idx in range(9):
                        if not basisA[a][idx].is_zero():
                            M[idx // 3][idx % 3] = M[idx // 3][idx % 3] + basisA[a][idx] * contrib
            out.append(M)
    return out


def flat(M):
    return [M[i][j] for i in range(3) for j in range(3)]


GEN = [Q5(c) for c in (1, 2, 3, 4, 5)]
GEN2 = [Q5(c) for c in (2, 3, 5, 7, 11)]
res = {}
for tag, phi in (('generic', GEN), ('generic2', GEN2), ('v5', V5AX), ('v3', V3AX)):
    ops = eval_ops(phi)
    r = rank([flat(M) for M in ops])
    res[tag] = {'n_ops': len(ops), 'rank': r, 'relations': 9 - r}
    lg('cross-rep m=4 at %s' % tag, (len(ops), r, 9 - r))

ck('Y4 the 12 operators evaluated at a generic phi span 9 dimensions => rank(cross-rep m=4) = 9 '
   '=> ZERO relations', res['generic']['rank'] == 9 and res['generic2']['rank'] == 9,
   (res['generic']['rank'], res['generic2']['rank']))
ck('Y5 v5 / v3 ranks recorded (v5 must be the degenerate low-rank point)',
   res['v5']['rank'] < res['generic']['rank'], (res['v5']['rank'], res['v3']['rank']))
ck('Y6 cross-rep trend: 6 (m=2) -> 3 (m=3) -> 0 (m=4)',
   res['generic']['relations'] == 0, {m: v for m, v in (('m2', 6), ('m3', 3), ('m4', res['generic']['relations']))})

BLOB['channel_dims'] = {'33p': [len(BA4), len(BA5)], 'sym4_5': [len(BC4), len(BC5)],
                        'intertwiners': [len(SOL4), len(SOL5)]}
BLOB['eval'] = res
BLOB['rows'] = ROWS
print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
BLOB['summary'] = {'pass': NP, 'fail': NF}
with open(os.path.join(DATA, '18_r17_crossrep_m4.json'), 'w') as f:
    json.dump(BLOB, f, indent=1, ensure_ascii=False)
if NF:
    raise SystemExit(1)
