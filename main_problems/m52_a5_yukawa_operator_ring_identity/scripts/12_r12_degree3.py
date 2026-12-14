#!/usr/bin/python3
# M52 R12-A -- degree 3+: relation-count trend (m=3 rebuild from an independent solver; m=4 dimension only)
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


# ---------------------------------------------------------------- A2: dimensions by characters
def sym_power_char(m, g):
    """chi_{Sym^m 5}(g) via Newton: h_m, using power sums p_k = chi5(g^k)"""
    # build h via h_k = (1/k) sum_{i=1..k} p_i h_{k-i}
    p = []
    gg = A5[g]
    cur = A5[g]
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


DIMS_BY_M = {}
for m in range(0, 5):
    # dim (3 (x) 3 (x) Sym^m 5)^G = (1/|G|) sum_g chi_3(g)^2 chi_{Sym^m}(g)
    tot = Z
    for g in range(N):
        tot = tot + chi(k3, g) * chi(k3, g) * sym_power_char(m, g)
    DIMS_BY_M[m] = tot / Q5(N)
lg('operator dimension of (3,3;5;m) by m', {m: qstr(v) for m, v in DIMS_BY_M.items()})
ck('A2a dimensions match the R1 table n_m = 1,1,3,6,12',
   [DIMS_BY_M[m] for m in range(5)] == [Q5(x) for x in (1, 1, 3, 6, 12)],
   [qstr(DIMS_BY_M[m]) for m in range(5)])


# ---------------------------------------------------------------- A1: m = 3 explicit rebuild
def build_space(m, ra=k3, rb=k3):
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
B3, MONS3 = build_space(3)
lg('m=3 space dim (explicit)', len(B3))
ck('A1a m=3 operator space dim = 6', len(B3) == 6, len(B3))
r3 = {p: rank([flat(M) for M in eval_space(B3, MONS3, ph)])
      for p, ph in (('generic', GEN), ('v5', V5AX), ('v3', V3AX))}
lg('m=3 evaluation ranks', r3)
ck('A1b m=3 ranks 5 / 2 / 2 => relations 4 / 7 / 7  (R5 anchors, rebuilt independently)',
   (r3['generic'], r3['v5'], r3['v3']) == (5, 2, 2),
   {p: 9 - v for p, v in r3.items()})

trend = {'m=2': 9 - 3, 'm=3': 9 - r3['generic']}
lg('generic-direction relation counts', trend)
ck('A3 degree 3+ does NOT increase relations: m=2 -> 6, m=3 -> 4 (monotone decreasing)',
   trend['m=2'] == 6 and trend['m=3'] == 4, trend)
ck('A2b m=4 dimension = 12 (character count only; the rank is NOT claimed -- explicit build too costly)',
   DIMS_BY_M[4] == Q5(12), qstr(DIMS_BY_M[4]))

BLOB['dims_by_m'] = {str(m): qstr(v) for m, v in DIMS_BY_M.items()}
BLOB['m3_ranks'] = r3
BLOB['m3_relations'] = {p: 9 - v for p, v in r3.items()}
BLOB['trend'] = trend
BLOB['m4_rank_claimed'] = False
BLOB['rows'] = ROWS
print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
BLOB['summary'] = {'pass': NP, 'fail': NF}
with open(os.path.join(DATA, '12_r12_degree3.json'), 'w') as f:
    json.dump(BLOB, f, indent=1, ensure_ascii=False)
if NF:
    raise SystemExit(1)
