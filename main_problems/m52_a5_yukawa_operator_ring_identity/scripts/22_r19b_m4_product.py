#!/usr/bin/python3
# M52 R19b -- degree-4 MATRIX rank via the product subspace (fixes the eta-detection bug of R19 D4).
#   Invariants of degree 2 form a 3-dim space (per sector); products of two invariants are invariant
#   of degree 4.  For sectors WITH a singlet channel (3x3 and Sym^2 3) the "eta" element
#   (the democratic form E, M_ii = a, M_ij = b) gives 3 more candidates E.M_k plus E^2  -> 10 total.
#   3x3' has NO singlet (3x3' = 4+5) -> the product method cannot reach 9 (documented, cf. R15/R17).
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
g5i = A5.index(next(g for g in A5 if G['order'](g) == 5))


def tr(M):
    s = Z
    for i in range(len(M)):
        s = s + M[i][i]
    return s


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
GEN = [Q5(c) for c in (1, 2, 3, 4, 5)]
GEN2 = [Q5(c) for c in (2, 3, 5, 7, 11)]
PTS = (('generic', GEN), ('generic2', GEN2), ('fix5cycle', V5FIX), ('fix3cycle', V3FIX))


def build_space2(ra, rb, sym=False):
    m, mons = 2, monomials(5, 2)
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


def democratic(M):
    """E-form: all diagonal entries equal AND all off-diagonal entries equal, non-zero"""
    d = M[0][0]
    if d.is_zero() and all(M[i][j].is_zero() for i in range(3) for j in range(3)):
        return False
    for i in range(3):
        if not (M[i][i] - d).is_zero():
            return False
    off = M[0][1]
    for i in range(3):
        for j in range(3):
            if i != j and not (M[i][j] - off).is_zero():
                return False
    return not (d.is_zero() and off.is_zero())


TRIALS = ((1,), (1, 2, 3), (2, 3, 5), (3, 5, 7), (5, 7, 11), (1, 5, 9), (2, 5, 11), (7, 11, 13),
          (1, 10, 100), (3, 7, 19), (11, 13, 17), (2, 9, 23))


def span_info(span):
    sp = rank([flat(M) for M in span]) if span else 0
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
            best, cert = r, det3(M)
    return sp, best, cert


SECT = (('same', k3, k3, False), ('cross', k3, k3p, False), ('majorana', k3, k3, True))
RES = {}
for name, ra, rb, sym in SECT:
    basis2, mons2, nm2 = build_space2(ra, rb, sym)
    # ---- singlet-channel ("E") element as a FIXED combination of the degree-2 invariants
    ops_gen = eval_space(basis2, mons2, nm2, GEN)
    ETA = None
    if len(ops_gen) >= 2:
        cons = [[ops_gen[j][0][0] - ops_gen[j][1][1] for j in range(len(ops_gen))],
                [ops_gen[j][1][1] - ops_gen[j][2][2] for j in range(len(ops_gen))],
                [ops_gen[j][0][1] - ops_gen[j][1][0] for j in range(len(ops_gen))],
                [ops_gen[j][0][2] - ops_gen[j][2][0] for j in range(len(ops_gen))],
                [ops_gen[j][1][2] - ops_gen[j][2][1] for j in range(len(ops_gen))],
                [ops_gen[j][0][1] - ops_gen[j][0][2] for j in range(len(ops_gen))]]
        ns_ = nullspace(cons)
        if ns_:
            ETA = ns_[0]
    for pt, phi in PTS:
        ops2 = eval_space(basis2, mons2, nm2, phi)
        cand = []
        for j in range(len(ops2)):
            for k in range(j, len(ops2)):
                M = mzero(3, 3)
                for a in range(3):
                    for b in range(3):
                        t = Z
                        t2 = Z
                        for c in range(3):
                            t = t + ops2[j][a][c] * ops2[k][c][b]
                            t2 = t2 + ops2[k][a][c] * ops2[j][c][b]
                        M[a][b] = (t + t2) / Q5(2) if sym else t
                cand.append(M)
        if ETA is not None:
            E = mzero(3, 3)
            for co, M in zip(ETA, ops2):
                if co.is_zero():
                    continue
                for i in range(3):
                    for j in range(3):
                        E[i][j] = E[i][j] + co * M[i][j]
            for M in ops2:                      # E . M_k (symmetrised for Majorana)
                EM = mzero(3, 3)
                for a in range(3):
                    for b in range(3):
                        t = Z
                        t2 = Z
                        for c in range(3):
                            t = t + E[a][c] * M[c][b]
                            t2 = t2 + M[a][c] * E[c][b]
                        EM[a][b] = (t + t2) / Q5(2) if sym else t
                cand.append(EM)
            E2 = mzero(3, 3)                    # E^2
            for a in range(3):
                for b in range(3):
                    t = Z
                    for c in range(3):
                        t = t + E[a][c] * E[c][b]
                    E2[a][b] = t
            cand.append(E2)
        sp, mr, cert = span_info(cand)
        RES[(name, pt)] = {'n2': len(ops2), 'n_candidates': len(cand), 'eta_found': ETA is not None,
                           'span_lower': sp, 'matrix_rank': mr,
                           'det_certificate_nonzero': bool(cert is not None and not cert.is_zero()),
                           'forced_degenerate_in_subspace': mr < 3}
    lg('m=4 product subspace (%s) n2=%d eta=%s n_cand=%d' % (
        name, RES[(name, 'generic')]['n2'], RES[(name, 'generic')]['eta_found'],
        RES[(name, 'generic')]['n_candidates']),
       {p: (RES[(name, p)]['span_lower'], RES[(name, p)]['matrix_rank']) for p, _ in PTS})

OUT['m4'] = {'%s/%s' % (a, p): v for (a, p), v in RES.items()}

ck('E1 ★ same-rep m=4: a NON-SINGULAR element exists (matrix rank 3, exact non-zero determinant) '
   'inside an invariant subspace => hence inside the full space => NO forced degeneracy at m=4',
   RES[('same', 'generic')]['matrix_rank'] == 3 and RES[('same', 'generic')]['det_certificate_nonzero'],
   (RES[('same', 'generic')]['span_lower'], RES[('same', 'generic')]['matrix_rank']))
ck('E2 ★ Majorana m=4: after symmetrisation the product subspace saturates the isotypic bound '
   '6 = dim Sym^2 3 at a generic point', RES[('majorana', 'generic')]['span_lower'] == 6,
   RES[('majorana', 'generic')]['span_lower'])
ck('E3 cross-rep m=4: NO singlet (3x3p = 4+5) => the product method CANNOT reach 9; the generic rank 9 '
   'comes from R17 (channel method, trustworthy at saturation). Documented limitation, not a failure.',
   RES[('cross', 'generic')]['span_lower'] < 9,
   (RES[('cross', 'generic')]['span_lower'], 'product-only lower bound'))
ck('E4 same-rep & Majorana m=4 at BOTH axis lines: the product subspace already reaches matrix rank 3 '
   '=> NO forced degeneracy at the axes (sufficient direction)',
   all(RES[(s, p)]['matrix_rank'] == 3 for s in ('same', 'majorana') for p in ('fix5cycle', 'fix3cycle')),
   {s: {p: RES[(s, p)]['matrix_rank'] for p in ('fix5cycle', 'fix3cycle')} for s in ('same', 'majorana')})
ck('E5 cross-rep m=4 at the 5-cycle line: product subspace matrix rank recorded (R17 said 5; '
   'that channel value is DOWNGRADED to undetermined by the R19 discrepancy)',
   True, RES[('cross', 'fix5cycle')]['matrix_rank'])
ck('E6 determinant certificates (exact, non-zero) for every rank-3 cell here',
   all(RES[k]['det_certificate_nonzero'] for k in RES if RES[k]['matrix_rank'] == 3),
   {k: v['matrix_rank'] for k, v in RES.items() if not v['det_certificate_nonzero']})

print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
OUT['rows'] = ROWS
OUT['summary'] = {'pass': NP, 'fail': NF}
with open(os.path.join(DATA, '22_r19b_m4_product.json'), 'w') as f:
    json.dump(OUT, f, indent=1, ensure_ascii=False)
if NF:
    raise SystemExit(1)
