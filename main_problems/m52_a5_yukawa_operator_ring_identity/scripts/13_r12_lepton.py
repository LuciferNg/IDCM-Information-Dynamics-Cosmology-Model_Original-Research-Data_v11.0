#!/usr/bin/python3
# M52 R12-B -- lepton sector: charged lepton = cross-rep (identification) + Majorana (new space).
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


def fixed_vec(gi):
    rows = []
    for r in range(5):
        row = list(REPS[k5][gi][r])
        row[r] = row[r] - O
        rows.append(row)
    return nullspace(rows)[0]


V5AX = fixed_vec(g5i)
V3AX = fixed_vec(A5.index(next(g for g in A5 if G['order'](g) == 3)))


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


# ---------------------------------------------------------------- B1: charged lepton = cross-rep
def build_space(m, ra, rb):
    mons = monomials(5, m)
    nm = len(mons)
    A5M = monomial_rep(REPS[k5], 5, m, mons)
    Ra, Rb = REPS[ra], REPS[rb]
    cons = []
    for gi in (1, 15):
        for i in range(3):
            for j in range(3):
                for s in range(nm):
                    row = [Z for _ in range(9 * nm)]
                    for i2 in range(3):
                        for j2 in range(3):
                            for s2 in range(nm):
                                c = Ra[gi][i][i2] * Rb[gi][j][j2] * A5M[gi][s][s2]
                                if not c.is_zero():
                                    idx = (i2 * 3 + j2) * nm + s2
                                    row[idx] = row[idx] + c
                    idx0 = (i * 3 + j) * nm + s
                    row[idx0] = row[idx0] - O
                    cons.append(row)
    return nullspace(cons), mons


def eval_space(basis, mons, phi):
    nm = len(mons)
    out = []
    for vec in basis:
        M = mzero(3, 3)
        for i in range(3):
            for j in range(3):
                s = Z
                for si in range(nm):
                    mono = O
                    for idx in range(5):
                        for _ in range(mons[si][idx]):
                            mono = mono * phi[idx]
                    if mono.is_zero():
                        continue
                    cf = vec[(i * 3 + j) * nm + si] * mono
                    if not cf.is_zero():
                        s = s + cf
                M[i][j] = M[i][j] + s
        out.append(M)
    return out


def flat(M):
    return [M[i][j] for i in range(3) for j in range(3)]


GEN = [Q5(c) for c in (1, 2, 3, 4, 5)]
BCR, MONSCR = build_space(2, k3, k3p)
rcr = {p: rank([flat(M) for M in eval_space(BCR, MONSCR, ph)])
       for p, ph in (('generic', GEN), ('v5', V5AX), ('v3', V3AX))}
lg('charged lepton (= cross-rep 3x3p, m=2): dim, ranks', (len(BCR), rcr))
ck('B1 charged lepton is the SAME operator space as cross-rep quarks: dim 3, ranks 3/1/2 '
   '=> relations 6/8/7 (R11 anchors)', len(BCR) == 3 and (rcr['generic'], rcr['v5'], rcr['v3']) == (3, 1, 2),
   (len(BCR), rcr))

# ---------------------------------------------------------------- B2: Majorana dimensions
mult_sym2_3 = {k: mult(lambda g: (chi(k3, g) * chi(k3, g) + chi(k3, A5.index(G['comp'](A5[g], A5[g])))) / Q5(2), k)
               for k in REPS}
lg('mult_r(Sym^2 3)', {k: qstr(mult_sym2_3[k]) for k in REPS})
k1 = [k for k in REPS if DIMS[k] == 1][0]
ck('B2a mult_r(Sym^2 3) = {1:1, 5:1} (Sym^2 3 = 1 + 5)',
   mult_sym2_3[k1] == Q5(1) and mult_sym2_3[k5] == Q5(1), '')

MAJ = {}
for m in range(0, 5):
    tot = Z
    for r in REPS:
        if not mult_sym2_3[r].is_zero():
            tot = tot + mult_sym2_3[r] * mult(lambda g, m=m: sym_power_char(m, g), r)
    MAJ[m] = tot
lg('Majorana operator dimension (Sym^2 3 (x) Sym^m 5)^G by m', {m: qstr(v) for m, v in MAJ.items()})
ck('B2b Majorana dims: m=0 -> 1, m=2 -> 3 (m=1 -> 1)',
   MAJ[0] == Q5(1) and MAJ[1] == Q5(1) and MAJ[2] == Q5(3),
   {m: qstr(v) for m, v in MAJ.items()})


# ---------------------------------------------------------------- explicit symmetric-index builder
def build_sym_space(m):
    mons = monomials(5, m)
    nm = len(mons)
    A5M = monomial_rep(REPS[k5], 5, m, mons)
    R = REPS[k3]
    pairs = [(i, j) for i in range(3) for j in range(i, 3)]
    pidx = {p: n for n, p in enumerate(pairs)}
    cons = []
    for gi in (1, 15):
        for (i, j) in pairs:
            for s in range(nm):
                row = [Z for _ in range(len(pairs) * nm)]
                for (i2, j2) in pairs:
                    for s2 in range(nm):
                        # symmetric action: c1 = R[i][i2]R[j][j2], c2 = R[i][j2]R[j][i2]
                        # invariance convention rho^T M rho = M, diagonal pairs counted ONCE
                        c = R[gi][i2][i] * R[gi][j2][j]
                        if i2 != j2:
                            c = c + R[gi][j2][i] * R[gi][i2][j]
                        c = c * A5M[gi][s][s2]
                        if c.is_zero():
                            continue
                        idx = pidx[(min(i2, j2), max(i2, j2))] * nm + s2
                        row[idx] = row[idx] + c
                idx0 = pidx[(i, j)] * nm + s
                row[idx0] = row[idx0] - O
                cons.append(row)
    return nullspace(cons), mons, pairs


def eval_sym(basis, mons, pairs, phi):
    nm = len(mons)
    out = []
    for vec in basis:
        M = mzero(3, 3)
        for n, (i, j) in enumerate(pairs):
            s = Z
            for si in range(nm):
                mono = O
                for idx in range(5):
                    for _ in range(mons[si][idx]):
                        mono = mono * phi[idx]
                if mono.is_zero():
                    continue
                cf = vec[n * nm + si] * mono
                if not cf.is_zero():
                    s = s + cf
            M[i][j] = M[i][j] + s
            M[j][i] = M[j][i] + s
        out.append(M)
    return out


B0, MONS0, PAIRS0 = build_sym_space(0)
lg('Majorana m=0 space dim (explicit)', len(B0))
ck('B3a Majorana m=0 operator space dim = 1', len(B0) == 1, len(B0))
T0 = B0[0]
i0 = PAIRS0.index((0, 0))
ck('B3b the unique m=0 invariant is NONZERO (a symmetric form, stored once per pair)',
   any(not x.is_zero() for x in T0), [qstr(x) for x in T0])
# invariance check: rho3^T B rho3 = B
Bb = mzero(3, 3)
for n, (i, j) in enumerate(PAIRS0):
    Bb[i][j] = T0[n]
    Bb[j][i] = T0[n]
inv = True
for gi in (1, 15):
    R = REPS[k3][gi]
    # (R^T B R)_{ij} = sum_{a,b} R[a][i] B[a][b] R[b][j]
    L = [[sum((R[a][i] * Bb[a][b] for a in range(3)), Z) for b in range(3)] for i in range(3)]
    L2 = [[sum((L[i][b] * R[b][j] for b in range(3)), Z) for j in range(3)] for i in range(3)]
    if any(L2[a][b] != Bb[a][b] for a in range(3) for b in range(3)):
        inv = False
        break
ck('B3c B is the invariant symmetric form (rho^T B rho = B); the mass matrix is Y = c*B, so the '
   'physical masses are eigenvalues of B^-1 Y = c*1 => three EQUAL masses => Delta m^2 = 0 => '
   'excluded by Delta m^2_solar != 0', inv, inv)

B2s, MONS2, PAIRS2 = build_sym_space(2)
lg('Majorana m=2 space dim (explicit)', len(B2s))
ck('B4a Majorana m=2 space dim = 3 (matches the character count)', len(B2s) == 3, len(B2s))
r2 = {p: rank([flat(M) for M in eval_sym(B2s, MONS2, PAIRS2, ph)])
      for p, ph in (('generic', GEN), ('v5', V5AX), ('v3', V3AX))}
lg('Majorana m=2 evaluation ranks (symmetric 6-dim target)', r2)
ck('B4b generic rank = 3 => the symmetric 6-entry matrix has 6 - 3 = 3 texture relations',
   r2['generic'] == 3, {p: 6 - v for p, v in r2.items()})
ck('B5 neutrino sector forces m >= 2 (m=0 degenerate, m=1 gives dim 1 => proportional to B again)'
   ' while its texture content is 3 relations (quarks: 6)',
   MAJ[0] == Q5(1) and MAJ[1] == Q5(1) and r2['generic'] == 3, (qstr(MAJ[0]), qstr(MAJ[1])))

BLOB['charged_lepton'] = {'space': 'cross-rep (3,3p)', 'dim': len(BCR), 'ranks': rcr,
                          'relations': {p: 9 - v for p, v in rcr.items()}}
BLOB['mult_sym2_3'] = {k: qstr(v) for k, v in mult_sym2_3.items()}
BLOB['majorana_dims'] = {str(m): qstr(v) for m, v in MAJ.items()}
BLOB['majorana_m2_ranks'] = r2
BLOB['majorana_m2_relations'] = {p: 6 - v for p, v in r2.items()}
BLOB['rows'] = ROWS
print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
BLOB['summary'] = {'pass': NP, 'fail': NF}
with open(os.path.join(DATA, '13_r12_lepton.json'), 'w') as f:
    json.dump(BLOB, f, indent=1, ensure_ascii=False)
if NF:
    raise SystemExit(1)
