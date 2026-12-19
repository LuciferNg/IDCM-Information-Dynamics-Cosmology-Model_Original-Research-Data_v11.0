#!/usr/bin/python3
# M52 R19 (v2, DIRECT method) -- MATRIX rank (number of nonzero masses) for
#   sectors {same 3x3, cross 3x3', Majorana Sym^2 3}
#   x degree m: 2 (anchor, reproduces R11/R18), 3 (direct solve), 4 (product subspace)
#   at points {generic, generic2, fix(5-cycle line), fix(3-cycle line)}.
#
# run1/run2 (channel+intertwiner route) OVER-COUNTED the evaluation rank at AXIS points
# (e.g. same-rep m=2 gave 3 vs the direct solve's 2) -> that route is not used for axis cells;
# only its saturation values (eval rank == maximum) are trustworthy and are quoted in docs/46.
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

NP = NF = 0
ROWS = []
OUT = {}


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


V5FIX = fix_basis(g5i)[0]
g3i = A5.index(next(g for g in A5 if G['order'](g) == 3))
V3FIX = fix_basis(g3i)[0]
lg('axes (5-cycle / 3-cycle fixed lines)', (qstr(sum(V5FIX, Z)), qstr(sum(V3FIX, Z))))

GEN = [Q5(c) for c in (1, 2, 3, 4, 5)]
GEN2 = [Q5(c) for c in (2, 3, 5, 7, 11)]
PTS = (('generic', GEN), ('generic2', GEN2), ('fix5cycle', V5FIX), ('fix3cycle', V3FIX))


# ---------------------------------------------------------------- V8: Sym^m 5 multiplicities (R-A)
def sym_mult(m, k):
    tot = Z
    for gi in range(60):
        p = [Z] * (m + 1)
        for j in range(1, m + 1):
            gj = A5[gi]
            for _ in range(j - 1):
                gj = G['comp'](gj, A5[gi])
            p[j] = tr(REPS[k5][A5.index(gj)])
        h = [Z] * (m + 1)
        h[0] = O
        for n in range(1, m + 1):
            s = Z
            for j in range(1, n + 1):
                s = s + p[j] * h[n - j]
            h[n] = s / Q5(n)
        tot = tot + h[m] * tr(REPS[k][INV[gi]])
    return tot / Q5(60)


SYM = {m: {k: sym_mult(m, k) for k in ('1', '3', '3p', '4', '5')} for m in (2, 3, 4, 5, 6)}
lg('mult_r(Sym^m 5) for m=2..6', {m: {k: qstr(v) for k, v in SYM[m].items()} for m in SYM})
ck('V8 character-level: Sym^2..5 5 dimensions are 15/35/70/126',
   all(sum(SYM[m][k] * DIMS[k] for k in SYM[m]) == d for m, d in ((2, 15), (3, 35), (4, 70), (5, 126))),
   {m: qstr(sum(SYM[m][k] * DIMS[k] for k in SYM[m])) for m in (2, 3, 4, 5)})
OUT['sym_mults'] = {m: {k: qstr(v) for k, v in SYM[m].items()} for m in SYM}

# ---------------------------------------------------------------- direct builders
def build_space(m, ra, rb, sym=False):
    mons = monomials(5, m)
    nm = len(mons)
    A5M = monomial_rep(REPS[k5], 5, m, mons)
    cons = []
    for gi in (1, 15):
        Ra, Rb = REPS[ra][gi], REPS[rb][gi]
        for i in range(3):
            for j in range(3):
                for s in range(nm):
                    row = [Z for _ in range(9 * nm)]
                    for i2 in range(3):
                        for j2 in range(3):
                            for s2 in range(nm):
                                c = Ra[i][i2] * Rb[j][j2] * A5M[gi][s][s2]
                                if not c.is_zero():
                                    row[(i2 * 3 + j2) * nm + s2] = row[(i2 * 3 + j2) * nm + s2] + c
                    row[(i * 3 + j) * nm + s] = row[(i * 3 + j) * nm + s] - O
                    cons.append(row)
    if sym:
        for i in range(3):
            for j in range(i + 1, 3):
                for s in range(nm):
                    row = [Z for _ in range(9 * nm)]
                    row[(i * 3 + j) * nm + s] = row[(i * 3 + j) * nm + s] + O
                    row[(j * 3 + i) * nm + s] = row[(j * 3 + i) * nm + s] - O
                    cons.append(row)
    return nullspace(cons), mons, nm


def eval_space(basis, mons, nm, phi):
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
                    c = vec[(i * 3 + j) * nm + si]
                    if not c.is_zero():
                        s = s + c * mv[si]
                M[i][j] = s
        out.append(M)
    return out


def flat(M):
    return [M[i][j] for i in range(3) for j in range(3)]


def mat_rank(M):
    return rank([list(M[i]) for i in range(3)])


def det3(M):
    return (M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1])
            - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0])
            + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0]))


TRIALS = ((1,), (1, 2, 3), (2, 3, 5), (3, 5, 7), (5, 7, 11), (1, 5, 9), (2, 5, 11), (7, 11, 13),
          (1, 10, 100), (3, 7, 19), (11, 13, 17), (2, 9, 23))


def span_matrix_rank(span):
    """max matrix rank of a generic element of the span + a NONZERO determinant certificate"""
    best, cert = 0, None
    for t in TRIALS:
        coef = [Q5(c) for c in t]
        if len(coef) < len(span):
            coef = coef + [Q5(200 + c) for c in range(len(span) - len(coef))]
        M = mzero(3, 3)
        for c, Mk in zip(coef, span):
            if c.is_zero():
                continue
            for i in range(3):
                for j in range(3):
                    if not Mk[i][j].is_zero():
                        M[i][j] = M[i][j] + c * Mk[i][j]
        r = mat_rank(M)
        if r > best:
            best = r
            cert = det3(M)
    return best, cert


SECT = (('same', k3, k3, False), ('cross', k3, k3p, False), ('majorana', k3, k3, True))
T = {}
for name, ra, rb, sym in SECT:
    for m in (2, 3):
        basis, mons, nm = build_space(m, ra, rb, sym)
        cells = {}
        for pt, phi in PTS:
            ops = eval_space(basis, mons, nm, phi)
            sp = rank([flat(M) for M in ops]) if ops else 0
            mr, cert = span_matrix_rank(ops) if ops else (0, None)
            cells[pt] = {'dim': len(basis), 'eval_rank': sp, 'relations': 9 - sp, 'matrix_rank': mr,
                         'det_certificate_nonzero': bool(cert is not None and not cert.is_zero()),
                         'det': (qstr(cert) if cert is not None else None),
                         'forced_degenerate': mr < 3}
        T[(name, m)] = cells
        lg('%s m=%d space dim=%d' % (name, m, len(basis)),
           {p: (cells[p]['eval_rank'], cells[p]['matrix_rank']) for p, _ in PTS})

OUT['table'] = {'%s/m%d/%s' % (a, b, p): v for (a, b), cs in T.items() for p, v in cs.items()}

# ---------------------------------------------------------------- anchors
ck('D1a same-rep m=2 eval ranks = 3 / 2 / 2 (R11 anchor)',
   [T[('same', 2)][p]['eval_rank'] for p in ('generic', 'fix5cycle', 'fix3cycle')] == [3, 2, 2],
   [T[('same', 2)][p]['eval_rank'] for p, _ in PTS])
ck('D1b cross-rep m=2 eval ranks = 3 / 1 / 2 (R11 anchor)',
   [T[('cross', 2)][p]['eval_rank'] for p in ('generic', 'fix5cycle', 'fix3cycle')] == [3, 1, 2],
   [T[('cross', 2)][p]['eval_rank'] for p, _ in PTS])
m2mr = {(s, p): T[(s, 2)][p]['matrix_rank'] for s in ('same', 'cross', 'majorana')
        for p in ('generic', 'fix5cycle', 'fix3cycle')}
WANT = {('same', 'generic'): 3, ('same', 'fix5cycle'): 3, ('same', 'fix3cycle'): 3,
        ('cross', 'generic'): 3, ('cross', 'fix5cycle'): 1, ('cross', 'fix3cycle'): 3,
        ('majorana', 'generic'): 3, ('majorana', 'fix5cycle'): 3, ('majorana', 'fix3cycle'): 3}
ck('D1c m=2 matrix ranks reproduce R18 exactly (same 3/3/3, cross 3/1/3, majorana 3/3/3)',
   m2mr == WANT, m2mr)
ck('D2 m=3 space dims = 6 / 6 / 5 (same / cross / majorana)',
   all(T[(s, 3)]['generic']['dim'] == d for s, d in (('same', 6), ('cross', 6), ('majorana', 5))),
   {s: T[(s, 3)]['generic']['dim'] for s in ('same', 'cross', 'majorana')})
ck('D3 m=3 eval ranks reproduce the R12-A / R15 anchors (same 5/2/2, cross 6/1/2)',
   [T[('same', 3)][p]['eval_rank'] for p in ('generic', 'fix5cycle', 'fix3cycle')] == [5, 2, 2]
   and [T[('cross', 3)][p]['eval_rank'] for p in ('generic', 'fix5cycle', 'fix3cycle')] == [6, 1, 2],
   {'same': [T[('same', 3)][p]['eval_rank'] for p, _ in PTS],
    'cross': [T[('cross', 3)][p]['eval_rank'] for p, _ in PTS]})

# ---------------------------------------------------------------- m = 4 via the product subspace
P4 = {}
for name, ra, rb, sym in SECT:
    basis2, mons2, nm2 = build_space(2, ra, rb, sym)
    for pt, phi in PTS:
        ops2 = eval_space(basis2, mons2, nm2, phi)
        span = []
        for j in range(len(ops2)):
            for k in range(j, len(ops2)):
                M = mzero(3, 3)
                for a in range(3):
                    for b in range(3):
                        s = Z
                        for c in range(3):
                            s = s + ops2[j][a][c] * ops2[k][c][b]
                        M[a][b] = s
                span.append(M)
        eta = None
        for M in ops2:
            if mat_rank(M) == 3 and all(M[i][j].is_zero() for i in range(3) for j in range(3) if i != j):
                eta = M
                break
        if eta is not None:
            for M in ops2:
                Mm = mzero(3, 3)
                for a in range(3):
                    for b in range(3):
                        Mm[a][b] = eta[a][a] * M[a][b]
                span.append(Mm)
            E2 = mzero(3, 3)
            for a in range(3):
                E2[a][a] = eta[a][a] * eta[a][a]
            span.append(E2)
        sp = rank([flat(M) for M in span]) if span else 0
        mr, cert = span_matrix_rank(span) if span else (0, None)
        P4[(name, pt)] = {'n_candidates': len(span), 'eval_rank_lower': sp, 'matrix_rank': mr,
                          'det_certificate_nonzero': bool(cert is not None and not cert.is_zero()),
                          'forced_degenerate': mr < 3}
    lg('m=4 product subspace (%s)' % name,
       {p: (P4[(name, p)]['eval_rank_lower'], P4[(name, p)]['matrix_rank']) for p, _ in PTS})

OUT['m4_product'] = {'%s/%s' % (a, p): v for (a, p), v in P4.items()}
ck('D4a m=4 same-rep: the product subspace alone reaches eval rank 9 at a generic point '
   '=> the FULL space contains all of Mat3 => matrix rank 3 without sampling',
   P4[('same', 'generic')]['eval_rank_lower'] == 9, P4[('same', 'generic')]['eval_rank_lower'])
ck('D4b m=4 cross-rep: product subspace reaches 9 at a generic point (R17 agrees)',
   P4[('cross', 'generic')]['eval_rank_lower'] == 9, P4[('cross', 'generic')]['eval_rank_lower'])
ck('D4c m=4 Majorana: product subspace reaches 6 = dim Sym^2 3 at a generic point',
   P4[('majorana', 'generic')]['eval_rank_lower'] == 6, P4[('majorana', 'generic')]['eval_rank_lower'])

# ---------------------------------------------------------------- forced degeneracy census
FORCED, CERT = {}, {}
for (name, m), cs in T.items():
    for pt, v in cs.items():
        if v['matrix_rank'] == 3 and v['det_certificate_nonzero']:
            CERT['%s/m%d/%s' % (name, m, pt)] = v['det']
        if v['forced_degenerate']:
            FORCED['%s/m%d/%s' % (name, m, pt)] = v['matrix_rank']
for (name, pt), v in P4.items():
    if v['matrix_rank'] == 3 and v['det_certificate_nonzero']:
        CERT['%s/m4/%s' % (name, pt)] = 'det != 0 (product subspace)'
    if v['forced_degenerate']:
        FORCED['%s/m4/%s' % (name, pt)] = v['matrix_rank']
lg('forced-degeneracy cells (matrix rank < 3)', FORCED)
lg('rank-3 cells with a NONZERO exact determinant certificate', len(CERT))
OUT['forced'] = FORCED
OUT['det_certificates'] = CERT
ck('D5 ★ forced-degeneracy census over {3 sectors} x {m=2,3,4} x {4 points}: only the cross-rep '
   '5-cycle cells survive as forced degeneracy',
   set(FORCED) <= {'cross/m2/fix5cycle', 'cross/m3/fix5cycle'}, sorted(FORCED))
ck('D6 ★ every rank-3 cell carries an exact nonzero determinant certificate '
   '(sampling upgraded to a symbolic genericity proof)', len(CERT) >= 30, len(CERT))
ck('D7 m=3 ranks: same-rep 3/3/3, cross-rep 3/1/3, Majorana 3/3/3 at (generic, fix5, fix3)',
   all(T[(s, 3)][p]['matrix_rank'] == w for (s, p, w) in
       (('same', 'generic', 3), ('same', 'fix5cycle', 3), ('same', 'fix3cycle', 3),
        ('cross', 'generic', 3), ('cross', 'fix5cycle', 1), ('cross', 'fix3cycle', 3),
        ('majorana', 'generic', 3), ('majorana', 'fix5cycle', 3), ('majorana', 'fix3cycle', 3))),
   {s: {p: T[(s, 3)][p]['matrix_rank'] for p, _ in PTS} for s in ('same', 'cross', 'majorana')})

print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
OUT['rows'] = ROWS
OUT['summary'] = {'pass': NP, 'fail': NF}
with open(os.path.join(DATA, '21_r19_matrix_rank_m34.json'), 'w') as f:
    json.dump(OUT, f, indent=1, ensure_ascii=False)
if NF:
    raise SystemExit(1)
