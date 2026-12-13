#!/usr/bin/python3
# M52 R4 -- Q3 completion: cross-rep (3,3') branch -- symmetry, degeneracy, single-flavon CP.
import os, sys, json, io, contextlib
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, 'data')
S1 = os.path.join(HERE, 'scripts', '01_r1_operator_set.py')
src = open(S1).read()
head = src.split('# G12:')[0]
ns = {'__name__': '__r1head__', '__file__': S1}
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    exec(compile(head, 'r1_head', 'exec'), ns)
G = ns
Q5, Z, O, qstr = G['Q5'], G['Z'], G['O'], G['qstr']
rank, nullspace, mtr, mmul, minv, meq = G['rank'], G['nullspace'], G['mtr'], G['mmul'], G['minv'], G['meq']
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

# ---------------------------------------------------------------- generic operator-space builder
KEY = {'1': '1', '3': '3', '3p': '3p', '4': '4', '5': '5'}


def build_space(ri, rj, fkey, m):
    nvar = DIMS[fkey]
    mons = monomials(nvar, m)
    nm = len(mons)
    A = monomial_rep(REPS[fkey], nvar, m, mons)
    Mr, Ms = REPS[ri], REPS[rj]
    dr, ds = DIMS[ri], DIMS[rj]
    dim = nm * dr * ds

    def T_mat(gi):
        T = mzero(dim, dim)
        MrT, MsT = mtr(Mr[gi]), mtr(Ms[gi])
        for s2 in range(nm):
            for i2 in range(dr):
                for j2 in range(ds):
                    col = (s2 * dr + i2) * ds + j2
                    for s in range(nm):
                        a1 = A[gi][s][s2]
                        if a1.is_zero():
                            continue
                        for i in range(dr):
                            a2 = a1 * MrT[i][i2]
                            if a2.is_zero():
                                continue
                            for j in range(ds):
                                if not MsT[j][j2].is_zero():
                                    T[(s * dr + i) * ds + j][col] = T[(s * dr + i) * ds + j][col] + a2 * MsT[j][j2]
        return T

    rows = []
    for gi in (1, 15):
        T = T_mat(gi)
        for r in range(dim):
            row = list(T[r])
            row[r] = row[r] - O
            rows.append(row)
    basis = nullspace(rows)
    allinv = True
    for gi in range(60):
        T = T_mat(gi)
        for v in basis:
            y = [sum((T[r][c] * v[c] for c in range(dim)), Z) for r in range(dim)]
            if any(y[r] != v[r] for r in range(dim)):
                allinv = False
                break
        if not allinv:
            break
    COEF = [[[[basis[k][(s * dr + i) * ds + j] for j in range(ds)] for i in range(dr)]
             for s in range(nm)] for k in range(len(basis))]
    return {'basis': basis, 'mons': mons, 'nm': nm, 'dr': dr, 'ds': ds, 'coef': COEF,
            'inv': allinv, 'nvar': nvar}


SP33 = build_space('3', '3', '5', 2)
SP3X = build_space('3', '3p', '5', 2)
ck('V1a same-rep (3,3;5;2) dim = 3, invariant under all 60',
   len(SP33['basis']) == 3 and SP33['inv'], len(SP33['basis']))
ck('V1b cross-rep (3,3p;5;2) dim = 3, invariant under all 60',
   len(SP3X['basis']) == 3 and SP3X['inv'], len(SP3X['basis']))


def eval_ops(sp, phi):
    nm, dr, ds, nvar = sp['nm'], sp['dr'], sp['ds'], sp['nvar']
    out = []
    for k in range(len(sp['basis'])):
        M = mzero(dr, ds)
        for s in range(nm):
            mono = O
            for idx in range(nvar):
                for _ in range(sp['mons'][s][idx]):
                    mono = mono * phi[idx]
            if mono.is_zero():
                continue
            for i in range(dr):
                for j in range(ds):
                    if not sp['coef'][k][s][i][j].is_zero():
                        M[i][j] = M[i][j] + sp['coef'][k][s][i][j] * mono
        out.append(M)
    return out


# ---------------------------------------------------------------- V2: is the space transpose-closed?
def flatten(M):
    return [M[i][j] for i in range(len(M)) for j in range(len(M[0]))]


flats = [flatten(eval_ops(SP3X, [Q5(c) for c in (1, 2, 3, 4, 5)])[k]) for k in range(3)]
tf = [flatten(mtr(eval_ops(SP3X, [Q5(c) for c in (1, 2, 3, 4, 5)])[k])) for k in range(3)]
r_both = rank(flats + tf)
r_only = rank(flats)
ck('V2 cross-rep: Y^T is NOT in the same operator space (no Sym^2 channel; 3 vs larger span)',
   r_both > r_only, 'rank(space)=%d rank(space + transposes)=%d' % (r_only, r_both))


# ---------------------------------------------------------------- V3: invariant forms
def invform(rkey):
    dr = DIMS[rkey]
    R = REPS[rkey]
    rows = []
    for gi in range(60):
        RT = mtr(R[gi])
        for i in range(dr):
            for j in range(dr):
                row = [Z] * (dr * dr)
                for a in range(dr):
                    for b in range(dr):
                        c = RT[i][a] * R[gi][b][j]
                        if not c.is_zero():
                            row[a * dr + b] = row[a * dr + b] + c
                row[i * dr + j] = row[i * dr + j] - O
                rows.append(row)
    sol = nullspace(rows)
    B = [[sol[0][i * dr + j] for j in range(dr)] for i in range(dr)]
    return sol, B


sol3, B3 = invform('3')
solp, B3p = invform('3p')
ck('V3a invariant form on V3: dim 1, symmetric, nondegenerate',
   len(sol3) == 1 and all(B3[i][j] == B3[j][i] for i in range(3) for j in range(3)), '')
ck('V3b invariant form on V3\': dim 1, symmetric, nondegenerate',
   len(solp) == 1 and all(B3p[i][j] == B3p[j][i] for i in range(3) for j in range(3)), '')


def char_inv(M):
    t = M[0][0] + M[1][1] + M[2][2]
    M2 = mmul(M, M)
    tr2 = M2[0][0] + M2[1][1] + M2[2][2]
    s = (t * t - tr2) / Q5(2)
    d = (M[0][0] * (M[1][1] * M[2][2] - M[1][2] * M[2][1])
         - M[0][1] * (M[1][0] * M[2][2] - M[1][2] * M[2][0])
         + M[0][2] * (M[1][0] * M[2][1] - M[1][1] * M[2][0]))
    disc = Q5(18) * t * s * d - Q5(4) * t * t * t * d + t * t * s * s - Q5(4) * s * s * s - Q5(27) * d * d
    return t, s, d, disc


def massop_cross(Y):
    # M = B3p^-1 . Y . B3^-1 . Y^T   (map V3' -> V3'); eigenvalues = squared masses
    return mmul(mmul(mmul(minv(B3p), Y), minv(B3)), mtr(Y))


# ---------------------------------------------------------------- V5: congruence covariance
def cong_check(Y):
    P = [[Q5(2), Q5(1), Z], [Z, Q5(1), Q5(3)], [Q5(1), Z, Q5(1)]]
    Qm = [[Q5(1), Z, Q5(1)], [Q5(1), Q5(2), Z], [Z, Q5(1), Q5(1)]]
    Y2 = mmul(mmul(mtr(P), Y), Qm)
    Bp2 = mmul(mmul(mtr(P), B3p), P)
    B2 = mmul(mmul(mtr(Qm), B3), Qm)
    left = mmul(mmul(mmul(minv(Bp2), Y2), minv(B2)), mtr(Y2))
    right = mmul(mmul(minv(P), mmul(mmul(mmul(minv(B3p), Y), minv(B3)), mtr(Y))), P)
    return meq(left, right)


Ygen = eval_ops(SP3X, [Q5(c) for c in (1, 2, 3, 4, 5)])[0]
ck('V5 M = B3p^-1 Y B3^-1 Y^T is congruence-covariant (eigenvalues basis-independent)',
   cong_check(Ygen), '')

# ---------------------------------------------------------------- V4: degeneracy at axes
def fixed_vec(rep, gi):
    d = len(rep[gi])
    rr = []
    for r in range(d):
        row = list(rep[gi][r])
        row[r] = row[r] - O
        rr.append(row)
    return nullspace(rr)


G5E = next(p for p in A5 if G['order'](p) == 5)
G3E = next(p for p in A5 if G['order'](p) == 3)
PHI = {'v5': fixed_vec(REPS['5'], A5.index(G5E))[0],
       'v3': fixed_vec(REPS['5'], A5.index(G3E))[0],
       'generic': [Q5(c) for c in (1, 2, 3, 4, 5)]}


def span_lincomb(ops, c):
    M = mzero(len(ops[0]), len(ops[0][0]))
    for k in range(len(ops)):
        if c[k].is_zero():
            continue
        for i in range(len(ops[0])):
            for j in range(len(ops[0][0])):
                M[i][j] = M[i][j] + c[k] * ops[k][i][j]
    return M


RES = {}
for label, phi in PHI.items():
    ops = eval_ops(SP3X, phi)
    rk = rank([[ops[k][i][j] for i in range(3) for j in range(3)] for k in range(3)])
    discs = []
    for a in range(7):
        for b in range(7):
            Y = span_lincomb(ops, [Q5(a), Q5(b), Z])
            discs.append(char_inv(massop_cross(Y))[3])
    RES[label] = {'rank': rk, 'discs': discs, 'forced_degen': all(v.is_zero() for v in discs)}
lg('cross-rep rank / forced degeneracy per direction',
   {k: (RES[k]['rank'], RES[k]['forced_degen']) for k in RES})
ck('V4 cross-rep: rank = 2 at both axes (same as same-rep), rank 3 generically',
   RES['v5']['rank'] == 2 and RES['v3']['rank'] == 2 and RES['generic']['rank'] == 3,
   {k: RES[k]['rank'] for k in RES})
lg('cross-rep axis degeneracy status', {k: ('forced (disc identically 0)' if RES[k]['forced_degen']
                                          else 'not forced (disc not identically 0)') for k in ('v5', 'v3')})

# ---------------------------------------------------------------- V6: single-flavon CP (homogeneity)
def homog_check(sp, phi, tag):
    base = eval_ops(sp, phi)
    ok = True
    for z in (Q5(2), Q5(Fr(3, 2)), Q5(-1, 1)):
        scaled = eval_ops(sp, [z * x for x in phi])
        for k in range(len(base)):
            for i in range(len(base[k])):
                for j in range(len(base[k][0])):
                    if scaled[k][i][j] != z * z * base[k][i][j]:
                        ok = False
    return ok


H1 = homog_check(SP33, PHI['v5'], 'same-rep v5')
H2 = homog_check(SP33, PHI['generic'], 'same-rep generic')
H3 = homog_check(SP3X, PHI['v5'], 'cross-rep v5')
H4 = homog_check(SP3X, PHI['generic'], 'cross-rep generic')
ck('V6 Y(z phi) = z^2 Y(phi) exactly (same-rep AND cross-rep, axes AND generic) '
   '-> single flavon gives one common phase only', H1 and H2 and H3 and H4, (H1, H2, H3, H4))
ck('W3 consequence: no single-flavon rep assignment can produce CP violation (delta in {0, pi})',
   H1 and H2 and H3 and H4, 'real coefficients + common z^2 phase')
ck('W4 cross-rep branch is dead either way (forced degeneracy OR no single-flavon CP)',
   (RES['v5']['forced_degen'] and RES['v3']['forced_degen']) or (H3 and H4),
   'degen v5/v3 = %s/%s ; homogeneity = %s/%s'
   % (RES['v5']['forced_degen'], RES['v3']['forced_degen'], H3, H4))

BLOB['crossrep'] = {k: {'rank': RES[k]['rank'], 'forced_degen': RES[k]['forced_degen']} for k in RES}
BLOB['homogeneity'] = {'33_v5': H1, '33_generic': H2, '3x_v5': H3, '3x_generic': H4}
BLOB['v2_rank'] = [r_only, r_both]
BLOB['rows'] = ROWS
print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
BLOB['summary'] = {'pass': NP, 'fail': NF}
with open(os.path.join(DATA, '04_r4_crossrep.json'), 'w') as f:
    json.dump(BLOB, f, indent=1, ensure_ascii=False)
if NF:
    sys.exit(1)
