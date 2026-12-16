#!/usr/bin/python3
# M52 R18 -- adjudicate the two inbound challenges:
#   (i) axis convention (M50 R59): are M50's vectors even in the same representation?
#   (ii) span dim (evaluation rank) vs matrix rank (number of nonzero masses) -- M57 C6/R9/R14.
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
A5, REPS, DIMS, CHI = G['A5'], G['REPS'], G['DIMS'], G['CHI']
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
INV = [A5.index(G['pinv'](A5[g])) for g in range(60)]


def tr(M):
    s = Z
    for i in range(len(M)):
        s = s + M[i][i]
    return s


g5i = A5.index(next(g for g in A5 if G['order'](g) == 5))
if tr(REPS[k3s[0]][g5i]).b <= 0:
    k3s = [k3s[1], k3s[0]]
k3, k3p = k3s[0], k3s[1]


def fix_basis(gi):
    rows = []
    for r in range(5):
        row = list(REPS[k5][gi][r])
        row[r] = row[r] - O
        rows.append(row)
    return nullspace(rows)


def fixed_vec(gi):
    return fix_basis(gi)[0]


V5FIX = fixed_vec(g5i)
g3i = A5.index(next(g for g in A5 if G['order'](g) == 3))
V3FIX = fixed_vec(g3i)

# ---------------------------------------------------------------- C1: no A5-invariant vector in the 5-dim irrep
cons = []
for gi in range(60):
    R = REPS[k5][gi]
    for i in range(5):
        row = [R[i][j] for j in range(5)]
        row[i] = row[i] - O
        cons.append(row)
FIXA5 = nullspace(cons)
lg('dim of the fully A5-invariant subspace of the 5-dim irrep', len(FIXA5))
ck('C1 the 5-dim irrep has NO fully A5-invariant vector (dim = 0) => the "democratic VEV (1,1,1,1,1)" '
   'does NOT live in the 5-dim irrep', len(FIXA5) == 0, len(FIXA5))
D5, D3 = len(fix_basis(g5i)), len(fix_basis(g3i))
lg('dim fix(5-cycle) / fix(3-cycle) in the 5-dim irrep', (D5, D3))
ck('C1b in the 5-dim irrep both a 5-cycle and a 3-cycle fix exactly a LINE (dim 1 each)',
   D5 == 1 and D3 == 1, (D5, D3))

# ---------------------------------------------------------------- C2: Hom(perm5, irrep5) = 0
def perm_chi(gi):
    return sum(1 for i in range(5) if A5[gi][i] == i)


hom = Z
for gi in range(60):
    hom = hom + Q5(perm_chi(gi)) * tr(REPS[k5][INV[gi]])
hom = hom / Q5(60)
lg('<chi_perm5, chi_irrep5> = dim Hom_A5(perm5, irrep5)', qstr(hom))
ck('C2 ★ Hom_A5(perm5, 5-irrep) = 0 => M50 vectors written in the PERMUTATION basis '
   '((1,0,1,1,0), (-1,1,-1,-1,1), (1,1,1,1,1)) CANNOT be transported into the 5-dim irrep. '
   'The "axis dispute" is a cross-representation label clash, not a duality issue.',
   hom.is_zero(), qstr(hom))

# ---------------------------------------------------------------- builders (degree 2)
mons = monomials(5, 2)
nm = len(mons)
A5M = monomial_rep(REPS[k5], 5, 2, mons)


def build_space(ra, rb, sym=False):
    Ra, Rb = REPS[ra], REPS[rb]
    constraints = []
    for gi in (1, 15):
        for i in range(3):
            for j in range(3):
                for s in range(nm):
                    row = [Z for _ in range(9 * nm)]
                    for i2 in range(3):
                        for j2 in range(3):
                            for s2 in range(nm):
                                cx = Ra[gi][i][i2] * Rb[gi][j][j2] * A5M[gi][s][s2]
                                if not cx.is_zero():
                                    row[(i2 * 3 + j2) * nm + s2] = row[(i2 * 3 + j2) * nm + s2] + cx
                    row[(i * 3 + j) * nm + s] = row[(i * 3 + j) * nm + s] - O
                    constraints.append(row)
    if sym:
        for i in range(3):
            for j in range(i + 1, 3):
                for s in range(nm):
                    row = [Z for _ in range(9 * nm)]
                    row[(i * 3 + j) * nm + s] = row[(i * 3 + j) * nm + s] + O
                    row[(j * 3 + i) * nm + s] = row[(j * 3 + i) * nm + s] - O
                    constraints.append(row)
    return nullspace(constraints)


def eval_space(basis, phi):
    mv = []
    for si in range(nm):
        mono = O
        for idx in range(5):
            for _ in range(mons[si][idx]):
                mono = mono * phi[idx]
        mv.append(mono)
    out = []
    for vec in basis:
        M = mzero(3, 3)
        for i in range(3):
            for j in range(3):
                s = Z
                for si in range(nm):
                    if mv[si].is_zero():
                        continue
                    s = s + vec[(i * 3 + j) * nm + si] * mv[si]
                M[i][j] = s
        out.append(M)
    return out


def flat(M):
    return [M[i][j] for i in range(3) for j in range(3)]


def mat_rank(M):
    """rank of the 3x3 matrix M itself (NOT the rank of one row vector)"""
    return rank([list(M[i]) for i in range(3)])


TRIALS = ((1,), (1, 2, 3), (2, 3, 5), (3, 5, 7), (5, 7, 11), (1, 5, 9), (2, 5, 11), (7, 11, 13), (1, 10, 100))


def max_matrix_rank(span):
    best = 0
    for t in TRIALS:
        coef = [Q5(c) for c in t]
        if len(coef) < len(span):
            coef = coef + [Q5(100 + c) for c in range(len(span) - len(coef))]
        M = mzero(3, 3)
        for c, Mk in zip(coef, span):
            if c.is_zero():
                continue
            for i in range(3):
                for j in range(3):
                    if not Mk[i][j].is_zero():
                        M[i][j] = M[i][j] + c * Mk[i][j]
        best = max(best, mat_rank(M))
    return best


GEN = [Q5(c) for c in (1, 2, 3, 4, 5)]
GEN2 = [Q5(c) for c in (2, 3, 5, 7, 11)]
PTS = (('generic', GEN), ('generic2', GEN2), ('fix5cycle', V5FIX), ('fix3cycle', V3FIX))

TAB = {}
for name, ra, rb, sym in (('3x3', k3, k3, False), ('3x3p', k3, k3p, False), ('majorana', k3, k3, True)):
    basis = build_space(ra, rb, sym)
    lg('space dim (%s)' % name, len(basis))
    for pt, phi in PTS:
        sp = eval_space(basis, phi)
        span = rank([flat(M) for M in sp])
        mrank = max_matrix_rank(sp)
        TAB[(name, pt)] = {'dim': len(basis), 'eval_rank': span, 'relations': 9 - span,
                           'matrix_rank': mrank, 'forced_degenerate': mrank < 3}
    lg('%s: eval_rank / matrix_rank' % name,
       {p: (TAB[(name, p)]['eval_rank'], TAB[(name, p)]['matrix_rank']) for p, _ in PTS})

BLOB['table'] = {'%s/%s' % k: v for k, v in TAB.items()}

# ---------------------------------------------------------------- C3: reproduce R11 span numbers
ck('C3 evaluation ranks reproduce R11 (same points, same machinery): same-rep 3/2/2, cross-rep 3/1/2',
   (TAB[('3x3', 'generic')]['eval_rank'], TAB[('3x3', 'fix5cycle')]['eval_rank'],
    TAB[('3x3', 'fix3cycle')]['eval_rank']) == (3, 2, 2)
   and (TAB[('3x3p', 'generic')]['eval_rank'], TAB[('3x3p', 'fix5cycle')]['eval_rank'],
        TAB[('3x3p', 'fix3cycle')]['eval_rank']) == (3, 1, 2),
   {p: TAB[('3x3', p)]['eval_rank'] for p, _ in PTS})

# ---------------------------------------------------------------- C4: span dim != matrix rank
ck('C4 ★ same-rep at the 5-cycle fixed line: evaluation rank 2 BUT a generic element of the span has '
   'matrix rank 3 => NO forced mass degeneracy. My R11 reading "rank 2 => degeneracy" is WRONG '
   '(M57 C6/R9 is right: the identity operator sits in the space)',
   TAB[('3x3', 'fix5cycle')]['eval_rank'] == 2 and TAB[('3x3', 'fix5cycle')]['matrix_rank'] == 3,
   (TAB[('3x3', 'fix5cycle')]['eval_rank'], TAB[('3x3', 'fix5cycle')]['matrix_rank']))

# ---------------------------------------------------------------- C5: cross-rep at the 5-cycle line
ck('C5 ★ cross-rep at the 5-cycle fixed line: span dim 1 and matrix rank 1 => exactly ONE nonzero mass '
   '=> two quarks massless (R11 (3) STANDS; independently reproduced by M57 R14)',
   TAB[('3x3p', 'fix5cycle')]['eval_rank'] == 1 and TAB[('3x3p', 'fix5cycle')]['matrix_rank'] == 1,
   (TAB[('3x3p', 'fix5cycle')]['eval_rank'], TAB[('3x3p', 'fix5cycle')]['matrix_rank']))

# ---------------------------------------------------------------- C6: correct criterion
FORCED = {k: v for k, v in TAB.items() if v['forced_degenerate']}
lg('cells with FORCED degeneracy (max matrix rank < 3)', sorted('%s/%s' % k for k in FORCED))
ck('C6 the correct "forced degeneracy" criterion is max matrix rank over the span < 3; '
   'the forced cells are a proper SUBSET of the low-evaluation-rank cells',
   all(v['eval_rank'] < 3 for v in FORCED.values()), sorted('%s/%s' % k for k in FORCED))

# ---------------------------------------------------------------- C7: Majorana
ck('C7 Majorana m=2 at a generic point: matrix rank 3 (three distinct neutrino masses achievable)',
   TAB[('majorana', 'generic')]['matrix_rank'] == 3,
   {p: (TAB[('majorana', p)]['eval_rank'], TAB[('majorana', p)]['matrix_rank']) for p, _ in PTS})

print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
BLOB['rows'] = ROWS
BLOB['summary'] = {'pass': NP, 'fail': NF}
with open(os.path.join(DATA, '19_r18_rank_semantics.json'), 'w') as f:
    json.dump(BLOB, f, indent=1, ensure_ascii=False)
if NF:
    raise SystemExit(1)
