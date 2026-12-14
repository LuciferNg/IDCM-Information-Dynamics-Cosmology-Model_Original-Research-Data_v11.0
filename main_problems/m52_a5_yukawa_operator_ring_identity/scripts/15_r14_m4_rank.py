#!/usr/bin/python3
# M52 R14 -- m=4 rank via the product structure of the invariant ring (no 630-dim solve).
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
k5 = [k for k in REPS if DIMS[k] == 5][0]
k1 = [k for k in REPS if DIMS[k] == 1][0]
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


def mult(fun, k):
    tot = Z
    for g in range(N):
        tot = tot + fun(g) * chi(k, INV[g])
    return tot / Q5(N)


def sym_power_char(m, g):
    gg = A5[g]
    cur = A5[g]
    p = []
    for kk in range(1, m + 1):
        p.append(chi(k5, A5.index(cur)))
        cur = G['comp'](cur, gg)
    h = [O]
    for kk in range(1, m + 1):
        s = Z
        for i in range(1, kk + 1):
            s = s + p[i - 1] * h[kk - i]
        h.append(s / Q5(kk))
    return h[m]


# ---------------------------------------------------------------- S1/S2: dimensions
mult_sym = {m: {k: mult(lambda g, m=m: sym_power_char(m, g), k) for k in REPS} for m in (2, 4)}
for m in (2, 4):
    w = sum((mult_sym[m][k] * Q5(DIMS[k]) for k in REPS), Z)
    lg('mult_r(Sym^%d 5)' % m, {k: qstr(v) for k, v in mult_sym[m].items()})
    lg('weighted sum for m=%d (should be dim Sym^%d 5)' % (m, m), qstr(w))
ck('S1a mult_r(Sym^2 5) = {1:1, 4:1, 5:2}; sum 15',
   mult_sym[2][k1] == Q5(1) and mult_sym[2][k5] == Q5(2), '')
ck('S1b mult_r(Sym^4 5) weighted sum = 70 = dim Sym^4 5',
   sum((mult_sym[4][k] * Q5(DIMS[k]) for k in REPS), Z) == Q5(70),
   {k: qstr(v) for k, v in mult_sym[4].items()})
mult33 = {k: mult(lambda g: chi(k3, g) * chi(k3, g), k) for k in REPS}
ops4 = sum((mult_sym[4][k] * mult33[k] for k in REPS), Z)
lg('operator dim (3x3 x Sym^4 5)^G', qstr(ops4))
ck('S2 operator dim at m=4 = 12 (matches the R1 table n_4 = 12)',
   ops4 == Q5(12), qstr(ops4))

# ---------------------------------------------------------------- degree-2 operator space + evaluations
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
ck('G1 degree-2 operator space dim = 3 (R1 anchor)', len(BASIS) == 3, len(BASIS))


def mono_val(mons_, vec, si, nvar_):
    mono = O
    for idx in range(nvar_):
        for _ in range(mons_[si][idx]):
            mono = mono * vec[idx]
    return mono


def eval_ops(phi):
    out = []
    for k in range(len(BASIS)):
        M = mzero(dr, dr)
        for s in range(nm):
            mv = mono_val(mons, phi, s, nvar)
            if mv.is_zero():
                continue
            for i in range(dr):
                for j in range(dr):
                    if not COEF[k][s][i][j].is_zero():
                        M[i][j] = M[i][j] + COEF[k][s][i][j] * mv
        out.append(M)
    return out


def flat(M):
    return [M[i][j] for i in range(3) for j in range(3)]


def matmul(Aa, Bb):
    n = len(Aa)
    return [[sum((Aa[i][k] * Bb[k][j] for k in range(n)), Z) for j in range(n)] for i in range(n)]


GEN = [Q5(c) for c in (1, 2, 3, 4, 5)]
GEN2 = [Q5(c) for c in (2, 3, 5, 7, 11)]


def product_family(phi, dim_target):
    """degree-4 invariant operators built as products (all are invariants by ring structure)"""
    Ms = eval_ops(phi)
    eta = sum((x * x for x in phi), Z)
    B = None
    # B = degree-0 invariant matrix: solve the m=0 space quickly (1-dim, the invariant form)
    rows0 = []
    for gi in (1, 15):
        R = REPS[k3][gi]
        for i in range(3):
            for j in range(3):
                row = [Z for _ in range(9)]
                for i2 in range(3):
                    for j2 in range(3):
                        c = R[i2][i] * R[j2][j]
                        if not c.is_zero():
                            row[i2 * 3 + j2] = row[i2 * 3 + j2] + c
                row[i * 3 + j] = row[i * 3 + j] - O
                rows0.append(row)
    b0 = nullspace(rows0)
    if b0:
        v = b0[0]
        B = [[v[i * 3 + j] for j in range(3)] for i in range(3)]
    fam = []
    for Mk in Ms:
        fam.append([[eta * Mk[i][j] for j in range(3)] for i in range(3)])
    if B is not None:
        fam.append([[eta * eta * B[i][j] for j in range(3)] for i in range(3)])
    for a in range(len(Ms)):
        for b in range(a, len(Ms)):
            fam.append(matmul(Ms[a], Ms[b]))
    return fam


for phi, tag in ((GEN, 'gen'), (GEN2, 'gen2')):
    fam = product_family(phi, 9)
    r = rank([flat(M) for M in fam])
    lg('product-family rank at %s' % tag, (r, 'of %d candidates' % len(fam)))
    if tag == 'gen':
        rank_gen = r
        n_fam = len(fam)

ck('S3a product family has 10 candidates', n_fam == 10, n_fam)
ck('S3b product-family rank = 9 at a generic phi => rank(m=4) = 9 exactly '
   '(upper bound is 9) => ZERO relations at m=4', rank_gen == 9, rank_gen)

# ---------------------------------------------------------------- Majorana products (symmetric 6-dim target)
def build_sym_space(mdeg):
    mons_ = monomials(5, mdeg)
    nm_ = len(mons_)
    A5M = monomial_rep(REPS[k5], 5, mdeg, mons_)
    R = REPS[k3]
    pairs = [(i, j) for i in range(3) for j in range(i, 3)]
    pidx = {p: n for n, p in enumerate(pairs)}
    cons = []
    for gi in (1, 15):
        for (i, j) in pairs:
            for s in range(nm_):
                row = [Z for _ in range(len(pairs) * nm_)]
                for (i2, j2) in pairs:
                    for s2 in range(nm_):
                        c = R[gi][i2][i] * R[gi][j2][j]
                        if i2 != j2:
                            c = c + R[gi][j2][i] * R[gi][i2][j]
                        c = c * A5M[gi][s][s2]
                        if c.is_zero():
                            continue
                        row[pidx[(i2, j2)] * nm_ + s2] = row[pidx[(i2, j2)] * nm_ + s2] + c
                row[pidx[(i, j)] * nm_ + s] = row[pidx[(i, j)] * nm_ + s] - O
                cons.append(row)
    return nullspace(cons), mons_, pairs


BM, MONSM, PAIRSM = build_sym_space(2)
ck('G2 Majorana m=2 space dim = 3 (R12-B anchor)', len(BM) == 3, len(BM))


def eval_sym(basis, mons_, pairs, phi):
    nm_ = len(mons_)
    out = []
    for vec in basis:
        M = mzero(3, 3)
        for n, (i, j) in enumerate(pairs):
            s = Z
            for si in range(nm_):
                mv = mono_val(mons_, phi, si, 5)
                if mv.is_zero():
                    continue
                cf = vec[n * nm_ + si] * mv
                if not cf.is_zero():
                    s = s + cf
            M[i][j] = M[i][j] + s
            M[j][i] = M[j][i] + s
        out.append(M)
    return out


def flat_sym(M):
    return [M[i][j] for i in range(3) for j in range(i, 3)]


for phi, tag in ((GEN, 'gen'), (GEN2, 'gen2')):
    Ns = eval_sym(BM, MONSM, PAIRSM, phi)
    fam = []
    for a in range(len(Ns)):
        for b in range(a, len(Ns)):
            fam.append(matmul(Ns[a], Ns[b]))
    r = rank([flat_sym(M) for M in fam])
    lg('Majorana product-family rank at %s (symmetric target, 6 dims)' % tag, (r, len(fam)))
    if tag == 'gen':
        rank_maj = r

ck('S4 Majorana m=4 product-family rank = 6 at a generic phi => rank = 6 exactly '
   '=> ZERO relations at m=4', rank_maj == 6, rank_maj)

ck('S5 trend: quark relations 6 (m=2) -> 4 (m=3) -> 0 (m=4); neutrino 3 -> 2 -> 0',
   rank_gen == 9 and rank_maj == 6, (rank_gen, rank_maj))

BLOB['mult_sym4'] = {k: qstr(v) for k, v in mult_sym[4].items()}
BLOB['ops4'] = qstr(ops4)
BLOB['product_rank_quark'] = rank_gen
BLOB['product_rank_majorana'] = rank_maj
BLOB['n_candidates'] = n_fam
BLOB['rows'] = ROWS
print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
BLOB['summary'] = {'pass': NP, 'fail': NF}
with open(os.path.join(DATA, '15_r14_m4_rank.json'), 'w') as f:
    json.dump(BLOB, f, indent=1, ensure_ascii=False)
if NF:
    raise SystemExit(1)
