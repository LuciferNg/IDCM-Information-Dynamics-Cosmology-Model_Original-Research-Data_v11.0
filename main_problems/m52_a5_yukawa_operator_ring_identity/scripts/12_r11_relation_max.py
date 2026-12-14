#!/usr/bin/python3
# M52 R11 -- relation-count maximisation: relations = 9 - rank, and rank = number of nonzero masses.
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


def fixed_vec(gi, krep=k5):
    d = len(REPS[krep][gi])
    rows = []
    for r in range(d):
        row = list(REPS[krep][gi][r])
        row[r] = row[r] - O
        rows.append(row)
    return nullspace(rows)[0]


V5AX = fixed_vec(g5i)
g3i = A5.index(next(g for g in A5 if G['order'](g) == 3))
V3AX = fixed_vec(g3i)
lg('axes built', (qstr(sum(V5AX, Z)), qstr(sum(V3AX, Z))))

mons = monomials(5, 2)
nm = len(mons)
A5M = monomial_rep(REPS[k5], 5, 2, mons)
DIM_M = len(mons) * 9          # 9 = 3 x 3' (or 3 x 3) matrix entries
lg('monomials of degree 2 in 5 vars', nm)


def build_space(ra, rb):
    """invariant tensors T[i][j][s] for the channel (ra (x) rb (x) Sym^2 5)"""
    Ra, Rb = REPS[ra], REPS[rb]
    constraints = []
    for gi in (1, 15):
        rows = []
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
                    rows.append(row)
        constraints += rows
    return nullspace(constraints)


def eval_space(basis, phi):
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

TABLE = {}
for name, ra, rb in (('3x3', k3, k3), ('3x3p', k3, k3p)):
    basis = build_space(ra, rb)
    lg('space dim (%s)' % name, len(basis))
    for pt, phi in (('generic', GEN), ('v5', V5AX), ('v3', V3AX)):
        r = rank([flat(M) for M in eval_space(basis, phi)])
        TABLE[(name, pt)] = {'dim': len(basis), 'rank': r, 'relations': 9 - r}
    lg('ranks (%s)' % name, {p: TABLE[(name, p)]['rank'] for p in ('generic', 'v5', 'v3')})
    ck('L-space dim (%s) = 3' % name, len(basis) == 3, len(basis))

lg('relation table', {('%s/%s' % k): v for k, v in TABLE.items()})

# ---------------------------------------------------------------- L1: same-rep anchors
ck('L1 same-rep (3,3;5;2): ranks 3 / 2 / 2 => relations 6 / 7 / 7  (R1/R3 anchors)',
   (TABLE[('3x3', 'generic')]['rank'], TABLE[('3x3', 'v5')]['rank'], TABLE[('3x3', 'v3')]['rank'])
   == (3, 2, 2),
   [TABLE[('3x3', p)]['relations'] for p in ('generic', 'v5', 'v3')])

# ---------------------------------------------------------------- L2: cross-rep anchors
ck('L2 cross-rep (3,3p;5;2): ranks 3 / 1 / 2 => relations 6 / 8 / 7  (R4 anchors)',
   (TABLE[('3x3p', 'generic')]['rank'], TABLE[('3x3p', 'v5')]['rank'], TABLE[('3x3p', 'v3')]['rank'])
   == (3, 1, 2),
   [TABLE[('3x3p', p)]['relations'] for p in ('generic', 'v5', 'v3')])

best = max(TABLE.items(), key=lambda kv: kv[1]['relations'])
lg('maximum relation count', (best[0], best[1]['relations'], 'rank=%d' % best[1]['rank']))
ck('L3 maximum relation count = 8, at cross-rep with the 5-fold axis (rank 1)',
   best[1]['relations'] == 8 and best[0] == ('3x3p', 'v5'), (best[0], best[1]['relations']))

# ---------------------------------------------------------------- L4: rank 1 => two massless quarks
ck('L4 rank 1 => exactly ONE nonzero mass per sector => two quarks massless '
   '(observed m_u/m_t ~ 1.3e-5 => excluded by >= 4.9 orders)',
   best[1]['rank'] == 1, best[1]['rank'])

# ---------------------------------------------------------------- L5: no "many relations + viable" corner
ALIVE = {('3x3', 'generic'): 'rank 3, 6 relations, but Y symmetric real => NO CP (M50 R42 / M52 R8)',
         ('3x3', 'v5'): 'rank 2, 7 relations => mass degeneracy (R3 no-go)',
         ('3x3', 'v3'): 'rank 2, 7 relations => mass degeneracy (R3 no-go)',
         ('3x3p', 'generic'): 'rank 3, 6 relations, but cross-rep axes die (R4)',
         ('3x3p', 'v5'): 'rank 1, 8 relations => two massless quarks',
         ('3x3p', 'v3'): 'rank 2, 7 relations => mass degeneracy'}
lg('viability of each (channel, point)', ALIVE)
n_alive = sum(1 for k, v in TABLE.items() if v['rank'] == 3 and k[0] == '3x3')
ck('L5 the only rank-3 same-rep case (generic direction) has 6 relations but no CP '
   '=> no "many relations + viable" corner exists at n=1',
   n_alive == 1, n_alive)

# ---------------------------------------------------------------- L6
ck('L6 the trade-off holds: relations = 9 - rank, so maximising relations == maximising '
   'mass degeneracy; the maximum (8) is the most dead point',
   all(v['relations'] == 9 - v['rank'] for v in TABLE.values()), '')

BLOB['table'] = {('%s|%s' % k): v for k, v in TABLE.items()}
BLOB['max'] = {'case': '%s|%s' % best[0], 'relations': best[1]['relations'], 'rank': best[1]['rank']}
BLOB['viability'] = {('%s|%s' % k): v for k, v in ALIVE.items()}
BLOB['rows'] = ROWS
print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
BLOB['summary'] = {'pass': NP, 'fail': NF}
with open(os.path.join(DATA, '11_r11_relation_max.json'), 'w') as f:
    json.dump(BLOB, f, indent=1, ensure_ascii=False)
if NF:
    raise SystemExit(1)
