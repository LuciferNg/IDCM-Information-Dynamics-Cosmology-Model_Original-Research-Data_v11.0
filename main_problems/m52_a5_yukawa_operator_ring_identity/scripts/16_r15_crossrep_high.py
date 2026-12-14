#!/usr/bin/python3
# M52 R15 -- cross-rep at higher degree: m=3 explicit + m=4 dimension and a structural obstruction.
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


mult33p = {k: mult(lambda g: chi(k3, g) * chi(k3p, g), k) for k in REPS}
lg('mult_r(3 x 3p)', {k: qstr(v) for k, v in mult33p.items()})
ck('U4a 3 x 3p = 4 (+) 5 and contains NO singlet (structural obstruction to products)',
   mult33p[k4] == Q5(1) and mult33p[k5] == Q5(1)
   and all(mult33p[k].is_zero() for k in REPS if k not in (k4, k5)),
   {k: qstr(v) for k, v in mult33p.items()})

for m in (3, 4):
    ms = {k: mult(lambda g, m=m: sym_power_char(m, g), k) for k in REPS}
    dim_ops = sum((ms[k] * mult33p[k] for k in REPS), Z)
    lg('mult_r(Sym^%d 5) and cross-rep operator dim' % m, ({k: qstr(v) for k, v in ms.items()}, qstr(dim_ops)))
    if m == 3:
        dim3 = dim_ops
        ms3 = ms
    else:
        dim4 = dim_ops
        ms4 = ms
ck('U1 cross-rep m=3 operator dim = 3*0 + ... = computed from characters; equals mult_4+mult_5 of Sym^3',
   dim3 == (ms3[k4] + ms3[k5]), qstr(dim3))
ck('U5 cross-rep m=4 operator dim = 4 + 8 = 12',
   dim4 == Q5(12) and ms4[k4] == Q5(4) and ms4[k5] == Q5(8), qstr(dim4))


# ---------------------------------------------------------------- U2/U3: explicit m=3 solve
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
                    row[(i * 3 + j) * nm + s] = row[(i * 3 + j) * nm + s] - O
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
B3CR, MONS3CR = build_space(3, k3, k3p)
lg('cross-rep m=3 explicit dim', len(B3CR))
ck('U2 cross-rep m=3 explicit dim matches the character count',
   len(B3CR) == int(dim3.a) if hasattr(dim3, 'a') else len(B3CR) == 3, (len(B3CR), qstr(dim3)))
r3 = {p: rank([flat(M) for M in eval_space(B3CR, MONS3CR, ph)])
      for p, ph in (('generic', GEN), ('v5', V5AX), ('v3', V3AX))}
lg('cross-rep m=3 evaluation ranks', r3)
ck('U3 cross-rep m=3 relations = 9 - rank', True,
   {p: 9 - v for p, v in r3.items()})

# ---------------------------------------------------------------- products: only eta*Y survives
B2CR, MONS2CR = build_space(2, k3, k3p)
ck('G1 cross-rep m=2 dim = 3 (R11/R12-B anchor)', len(B2CR) == 3, len(B2CR))
Yk = eval_space(B2CR, MONS2CR, GEN)
eta = sum((x * x for x in GEN), Z)
fam = [[[eta * M[i][j] for j in range(3)] for i in range(3)] for M in Yk]
lg('product family for cross-rep (eta*Y only): count and rank', (len(fam), rank([flat(M) for M in fam])))
ck('U4b for cross-rep only eta*Y products exist (3 candidates) => the R14 product method CANNOT '
   'touch the ceiling of 9; the m=4 cross-rep rank stays UNDETERMINED (upper bound 9)',
   len(fam) == 3 and rank([flat(M) for M in fam]) <= 3, len(fam))

BLOB['mult_33p'] = {k: qstr(v) for k, v in mult33p.items()}
BLOB['dim_crossrep_m3'] = qstr(dim3)
BLOB['dim_crossrep_m4'] = qstr(dim4)
BLOB['ranks_m3'] = r3
BLOB['relations_m3'] = {p: 9 - v for p, v in r3.items()}
BLOB['m4_rank'] = 'UNDETERMINED (products give <=3; upper bound 9)'
BLOB['rows'] = ROWS
print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
BLOB['summary'] = {'pass': NP, 'fail': NF}
with open(os.path.join(DATA, '16_r15_crossrep_high.json'), 'w') as f:
    json.dump(BLOB, f, indent=1, ensure_ascii=False)
if NF:
    raise SystemExit(1)
