#!/usr/bin/python3
# M60 R1 -- Q2 (does the single-condensate reality theorem survive the see-saw heavy sector?)
#             Q3 (leptogenesis CP source: existence and value)
# Prereg: docs/01_r1_prereg.md (P0..P10 frozen before this run).
# Exact arithmetic: Q(sqrt5) and Q(sqrt5)[i]; zero floats in every decision.
import os
import json
import random
import importlib.util
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, 'data')

_spec = importlib.util.spec_from_file_location('a5lib', os.path.join(HERE, 'scripts', '00_a5lib.py'))
L = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(L)

Q5, C5, Z, O, qstr = L.Q5, L.C5, L.Z, L.O, L.qstr
A5, comp, A5IDX, CL, CDATA, NC, CHI, REPS = L.A5, L.comp, L.A5IDX, L.CL, L.CDATA, L.NC, L.CHI, L.REPS
nm_int, symchar, yukawa_space, eval_matrix, combine = L.nm_int, L.symchar, L.yukawa_space, L.eval_matrix, L.combine
mzero, mmul, madd, mscale, mtr, meq, minv, det = L.mzero, L.mmul, L.madd, L.mscale, L.mtr, L.meq, L.minv, L.det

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


def lg(tag, detail=''):
    print('[INFO] ' + tag + ((' | ' + str(detail)) if detail != '' else ''))


# ============================================================ R0 machinery + anchors
ck('R0 self-built machinery: every build_irreps gate passes (%d gates)' % len(L.REP_INFO),
   all(v for _, v in L.REP_INFO), [t for t, v in L.REP_INFO if not v])
ck('R0 ANCHOR P0a: n_m(3,3;5) = 1,1,3,6,12 (m=0..4), recomputed',
   [nm_int('3', '3', '5', m) for m in range(5)] == [1, 1, 3, 6, 12],
   [nm_int('3', '3', '5', m) for m in range(5)])
ck('R0 ANCHOR P0b: n_m(3,3\';5) = 0,1,3,6,12 (m=0..4), recomputed',
   [nm_int('3', '3p', '5', m) for m in range(5)] == [0, 1, 3, 6, 12],
   [nm_int('3', '3p', '5', m) for m in range(5)])


def nm_sym(rkey, fkey, m):
    """dim (Sym^2 V_rkey (x) Sym^m V_fkey)^G  (the Majorana channel, exact)."""
    sc = symchar(fkey, m)
    s = Z
    for ci in range(NC):
        g = CL[ci][2]
        gi = A5IDX[g]
        lam2 = (CHI[rkey][gi] * CHI[rkey][gi] + CHI[rkey][A5IDX[comp(g, g)]]) / Q5(2)
        s = s + Q5(CDATA[ci][0]) * sc[ci] * lam2
    v = s / Q5(60)
    assert v.b == 0 and v.a.denominator == 1
    return int(v.a)


MAJ = [nm_sym('3', '5', k) for k in range(6)]
ck('R0 ANCHOR P0c: Majorana E_k = 1,1,3,5,10,16 (k=0..5), recomputed',
   MAJ == [1, 1, 3, 5, 10, 16], MAJ)

# ============================================================ P1: N's representation is forced
row3p = {r: nm_int('3p', r, '5', 0) for r in ('1', '3', '3p', '4', '5')}
row3 = {r: nm_int('3', r, '5', 0) for r in ('1', '3', '3p', '4', '5')}
lg('singlets in 3\'(= conj 3) (x) R   [the Dirac condition with L in 3]', row3p)
lg('singlets in 3 (x) R                [same-rep convention]', row3)
ck('P1 singlets exist only for a 3-dim irrep: {R : 1 in 3(x)R} = {3}, {R : 1 in 3\'(x)R} = {3\'}',
   [r for r in row3 if row3[r] == 1] == ['3'] and [r for r in row3p if row3p[r] == 1] == ['3p'],
   (row3, row3p))
ck('P1 consequence: the "usual 5-plet N" is structurally impossible -- 1 is not in 3(x)5 nor 3\'(x)5',
   row3['5'] == 0 and row3p['5'] == 0, (row3['5'], row3p['5']))
ck('P1 dim-4 Dirac (m=0) exists only in the same-rep pairing: n_0(3,3;5)=1 vs n_0(3,3\';5)=0',
   row3['3'] == 1 and row3['3p'] == 0, (row3['3'], row3['3p']))
FORKS = {'S (same-rep, N in 3)': ('3', '3'), 'C (cross-rep, N in 3\')': ('3', '3p')}
BLOB['N_rep'] = {'single_arg_L3': row3, 'single_arg_L3p': row3p, 'forks': {k: list(v) for k, v in FORKS.items()}}

# ============================================================ P2/P3: channel identity (no new space)
DM = {f: [nm_int(rl, rn, '5', m) for m in range(5)] for f, (rl, rn) in FORKS.items()}
lg('Dirac (heavy) channel n_m, both forks', DM)
ck('P2 Q1: m_D lands in an ALREADY-EXISTING M52 channel (same-rep 1,1,3,6,12 / cross-rep 0,1,3,6,12)',
   DM['S (same-rep, N in 3)'] == [1, 1, 3, 6, 12] and DM['C (cross-rep, N in 3\')'] == [0, 1, 3, 6, 12], DM)
ck('P3 Q1: M_N channel = the SAME Majorana ladder as the light nu (R12-B/R13): 1,1,3,5,10,16',
   MAJ == [1, 1, 3, 5, 10, 16], MAJ)
BLOB['channels'] = {'dirac_S': DM['S (same-rep, N in 3)'], 'dirac_C': DM['C (cross-rep, N in 3\')'],
                    'majorana': MAJ}

# ============================================================ explicit spaces
SP = {}


def space(tag, rl, rn, fkey, m, sym=False):
    basis, entries, mons, okall = yukawa_space(rl, rn, fkey, m, sym=sym)
    SP[tag] = (basis, entries, mons)
    return basis, entries, mons, okall


bD_S1, eD_S1, mD_S1, okS1 = space('DS1', '3', '3', '5', 1)
bD_C1, eD_C1, mD_C1, okC1 = space('DC1', '3', '3p', '5', 1)
bD_S2, eD_S2, mD_S2, okS2 = space('DS2', '3', '3', '5', 2)
bD_C2, eD_C2, mD_C2, okC2 = space('DC2', '3', '3p', '5', 2)
bN0, eN0, mN0, okN0 = space('N0', '3', '3', '5', 0, sym=True)
bN2, eN2, mN2, okN2 = space('N2', '3', '3', '5', 2, sym=True)
# Fork C has N in 3', so its Majorana matrix lives in the Sym^2(3') space (same dims, different space)
bN0p, eN0p, mN0p, okN0p = space('N0p', '3p', '3p', '5', 0, sym=True)
bN2p, eN2p, mN2p, okN2p = space('N2p', '3p', '3p', '5', 2, sym=True)
ck('P2b explicit Dirac spaces: (3,3;1)=1, (3,3\';1)=1, (3,3;2)=3, (3,3\';2)=3',
   (len(bD_S1), len(bD_C1), len(bD_S2), len(bD_C2)) == (1, 1, 3, 3),
   (len(bD_S1), len(bD_C1), len(bD_S2), len(bD_C2)))
ck('P3b explicit Majorana spaces: k=0 -> 1 (the invariant form B), k=2 -> 3, for BOTH N reps',
   (len(bN0), len(bN2), len(bN0p), len(bN2p)) == (1, 3, 1, 3),
   (len(bN0), len(bN2), len(bN0p), len(bN2p)))
ck('P2c every explicitly built operator is invariant under all 60 elements (polynomial identity)',
   all([okS1, okC1, okS2, okC2, okN0, okN2, okN0p, okN2p]),
   [okS1, okC1, okS2, okC2, okN0, okN2, okN0p, okN2p])

# ============================================================ exact CP machinery
RND = random.Random(60060)


def rnd_q5():
    return Q5(Fr(RND.randint(-4, 4), RND.randint(1, 3)), Fr(RND.randint(-3, 3), RND.randint(1, 3)))


def rnd_coeffs(n):
    return [Q5(Fr(RND.randint(-5, 5), RND.randint(1, 4)), Fr(RND.randint(-2, 2), RND.randint(1, 4)))
            for _ in range(n)]


ZSET = {
    'i': C5(0, 1),
    '2+3i': C5(2, 3),
    '(3+4i)/5': C5(Fr(3, 5), Fr(4, 5)),
    'phi+i': C5(Q5(Fr(1, 2), Fr(1, 2)), 1),
    '-(sqrt5/2)i': C5(0, Q5(Fr(0), Fr(-1, 2))),
}


def mat_c5(M):
    return [[C5(x) for x in row] for row in M]


def build_M(basis, entries, mons, coeffs, phi):
    return mat_c5(eval_matrix(combine(coeffs, basis), entries, mons, phi, 3, 3))


def zphi(phi, z):
    return [C5(x) * z for x in phi]


def zpow(z, p):
    r = C5(1)
    b = z if p >= 0 else C5(1) / z
    for _ in range(abs(p)):
        r = r * b
    return r


def seesaw(YD, MN):
    return mscale(C5(-1), mmul(mmul(YD, minv(MN)), mtr(YD)))


def fresh_phi():
    for _ in range(400):
        phi = [rnd_q5() for _ in range(5)]
        if any(x.is_zero() for x in phi):
            continue
        if not det(build_M(bN2, eN2, mN2, rnd_coeffs(3), phi)).is_zero():
            return phi
    raise RuntimeError('no invertible point found')


PHI = fresh_phi()
lg('random exact flavour point phi (5-plet direction)', [qstr(x) for x in PHI])

# ---------------------------------------------------------- P4a: each basis operator is homogeneous
homres = {}
for tag, basis, entries, mons, deg in (('DS1', bD_S1, eD_S1, mD_S1, 1), ('DC1', bD_C1, eD_C1, mD_C1, 1),
                                       ('DS2', bD_S2, eD_S2, mD_S2, 2), ('DC2', bD_C2, eD_C2, mD_C2, 2),
                                       ('N0', bN0, eN0, mN0, 0), ('N2', bN2, eN2, mN2, 2),
                                       ('N0p', bN0p, eN0p, mN0p, 0), ('N2p', bN2p, eN2p, mN2p, 2)):
    ok = True
    for z in ZSET.values():
        zz = zpow(z, deg)
        for v in basis:
            A = mat_c5(eval_matrix(v, entries, mons, PHI, 3, 3))
            B = mat_c5(eval_matrix(v, entries, mons, zphi(PHI, z), 3, 3))
            for i in range(3):
                for j in range(3):
                    if B[i][j] != A[i][j] * zz:
                        ok = False
    homres[tag] = ok
ck('P4a every Dirac/Majorana basis operator is homogeneous of its own degree (m resp. k), '
   'all basis vectors x 5 complex z (linearity => every coefficient set)', all(homres.values()), homres)

# ---------------------------------------------------------- P4b/c: the see-saw phase exponent
CASES = [('S', 1, 0, bD_S1, eD_S1, mD_S1, bN0, eN0, mN0, 1, 0),
         ('S', 2, 0, bD_S2, eD_S2, mD_S2, bN0, eN0, mN0, 2, 0),
         ('S', 2, 2, bD_S2, eD_S2, mD_S2, bN2, eN2, mN2, 2, 2),
         ('C', 1, 0, bD_C1, eD_C1, mD_C1, bN0p, eN0p, mN0p, 1, 0),
         ('C', 2, 0, bD_C2, eD_C2, mD_C2, bN0p, eN0p, mN0p, 2, 0),
         ('C', 2, 2, bD_C2, eD_C2, mD_C2, bN2p, eN2p, mN2p, 2, 2)]
BLOBCASES = {}
allsame = allreal = allsharp = True
for (fork, m, k, bD, eD, mM, bN, eN, mN, degm, degk) in CASES:
    p = 2 * degm - degk
    cD, cM = rnd_coeffs(len(bD)), rnd_coeffs(len(bN))
    YD = build_M(bD, eD, mM, cD, PHI)
    MN = build_M(bN, eN, mN, cM, PHI)
    MV = seesaw(YD, MN)
    okfac = okreal = oksharp = True
    for z in ZSET.values():
        MVz = seesaw(build_M(bD, eD, mM, cD, zphi(PHI, z)), build_M(bN, eN, mN, cM, zphi(PHI, z)))
        zz = zpow(z, p)
        zinv = C5(1) / zz
        for i in range(3):
            for j in range(3):
                if MVz[i][j] != MV[i][j] * zz:
                    okfac = False
                if not (MVz[i][j] * zinv).is_real():
                    okreal = False
        for palt in (p - 1, p + 1):
            za = zpow(z, palt)
            if all(MVz[i][j] == MV[i][j] * za for i in range(3) for j in range(3)):
                oksharp = False
    BLOBCASES['%s_m%d_k%d' % (fork, m, k)] = {'p': p, 'factorization': okfac, 'residual_real': okreal,
                                              'exponent_sharp': oksharp}
    allsame &= okfac
    allreal &= okreal
    allsharp &= oksharp
lg('see-saw cases (fork, m_D deg m, M_N deg k, exponent p = 2m-k, factorizes, residual real, sharp)',
   {k: (v['p'], v['factorization'], v['residual_real'], v['exponent_sharp']) for k, v in BLOBCASES.items()})
ck('P4b single condensate => M_nu(z phi) = z^(2m-k) M_nu(phi), elementwise exact '
   '(6 (fork,m,k) cases x 5 complex z)', allsame, BLOBCASES)
ck('P4b2 the exponent 2m-k is SHARP: exponent +-1 fails on the same data (the gate has teeth)', allsharp,
   {k: v['exponent_sharp'] for k, v in BLOBCASES.items()})
ck('P4c after removing z^(2m-k) the residual M_nu is REAL (every imaginary part 0)', allreal,
   {k: v['residual_real'] for k, v in BLOBCASES.items()})
BLOB['see_saw_cases'] = BLOBCASES


# ---------------------------------------------------------- P4d: the CP invariant J
def herm(M):
    return [[M[j][i].conj() for j in range(3)] for i in range(3)]


def comm(A, B):
    return madd(mmul(A, B), mscale(C5(-1), mmul(B, A)))


JK = {}
Jfail = []
for (fork, m, k, bD, eD, mM, bN, eN, mN, degm, degk) in CASES:
    p = 2 * degm - degk
    cD, cM = rnd_coeffs(len(bD)), rnd_coeffs(len(bN))
    YE = build_M(bD_S2, eD_S2, mD_S2, rnd_coeffs(3), PHI)      # charged lepton: real, own coefficients
    Hd = mmul(herm(YE), YE)
    for zname, z in ZSET.items():
        MVz = seesaw(build_M(bD, eD, mM, cD, zphi(PHI, z)), build_M(bN, eN, mN, cM, zphi(PHI, z)))
        Hnu = mmul(herm(MVz), MVz)
        J = det(comm(Hd, Hnu))
        key = '%s_m%d_k%d_%s' % (fork, m, k, zname)
        JK[key] = qstr(J.re) if J.im.is_zero() else repr(J)
        if not J.is_zero():
            Jfail.append(key)
ck('P4d CP invariant det[H_e, H_nu] = 0 EXACTLY in the single-condensate heavy sector '
   '(all (fork,m,k) x all complex z)', not Jfail, Jfail)
BLOB['CP_invariant_J'] = JK

# ---------------------------------------------------------- control: the same gate must fire
ctl = {'J_nonzero': False, 'eps_nonzero': False, 'detail': []}
for zname in ('i', '2+3i', '(3+4i)/5'):
    z = ZSET[zname]
    A = build_M(bD_S2, eD_S2, mD_S2, rnd_coeffs(3), PHI)
    B = build_M(bD_S2, eD_S2, mD_S2, rnd_coeffs(3), fresh_phi())
    YD2 = madd(A, mscale(z, B))                      # mock two-condensate Yukawa
    MV2 = seesaw(YD2, build_M(bN2, eN2, mN2, rnd_coeffs(3), PHI))
    YE = build_M(bD_S2, eD_S2, mD_S2, rnd_coeffs(3), PHI)
    J = det(comm(mmul(herm(YE), YE), mmul(herm(MV2), MV2)))
    if not J.is_zero():
        ctl['J_nonzero'] = True
        ctl['detail'].append(('J', zname, 'nonzero'))
    YpY = mmul(herm(YD2), YD2)
    eps = [sum(((YpY[i][j] * YpY[i][j]).im for j in range(3)), Z) for i in range(3)]
    if any(not e.is_zero() for e in eps):
        ctl['eps_nonzero'] = True
        ctl['detail'].append(('eps', zname, 'nonzero'))
ck('CONTROL (the gate has teeth): a relative phase between two condensates makes det[H_e,H_nu] != 0',
   ctl['J_nonzero'], ctl['detail'])
ck('CONTROL (the gate has teeth): the same two-condensate mock makes eps != 0', ctl['eps_nonzero'], '')
BLOB['control_two_flavon'] = {'J_nonzero': ctl['J_nonzero'], 'eps_nonzero': ctl['eps_nonzero'],
                             'detail': [[x[0], x[1], x[2]] for x in ctl['detail']]}

# ---------------------------------------------------------- P5: leptogenesis CP source
EPS = {}
eps_zero = True
eps_real = True
for (fork, m, k, bD, eD, mM, bN, eN, mN, degm, degk) in CASES:
    for zname, z in ZSET.items():
        YD = build_M(bD, eD, mM, rnd_coeffs(len(bD)), zphi(PHI, z))
        YpY = mmul(herm(YD), YD)
        if not all(YpY[i][j].is_real() for i in range(3) for j in range(3)):
            eps_real = False
        e1 = [sum(((YpY[i][jj] * YpY[i][jj]).im for jj in range(3)), Z) for i in range(3)]
        EPS['%s_m%d_%s' % (fork, m, zname)] = [qstr(x) for x in e1]
        if any(not x.is_zero() for x in e1):
            eps_zero = False
ck('P5a m_D^dag m_D is REAL in every single-condensate branch (Y_D = z^m A, A real)', eps_real, '')
ck('P5b leptogenesis source eps_i = sum_j Im[(m_D^dag m_D)_ij^2] = 0 EXACTLY (all branches, all complex z)',
   eps_zero, '(all zero)' if eps_zero else 'see data')
BLOB['eps'] = EPS

# ---------------------------------------------------------- P4e: A5-covariance of M_nu
cov_ok = True
covdeg = 0
for (fork, m, k, bD, eD, mM, bN, eN, mN, degm, degk) in CASES:
    cD, cM = rnd_coeffs(len(bD)), rnd_coeffs(len(bN))
    MV = seesaw(build_M(bD, eD, mM, cD, PHI), build_M(bN, eN, mN, cM, PHI))
    for gi in range(60):
        D3, D5 = mat_c5(REPS['3'][gi]), mat_c5(REPS['5'][gi])
        phig5 = [sum((D5[k][l] * PHI[l] for l in range(5)), C5(0)) for k in range(5)]
        MVg = seesaw(build_M(bD, eD, mM, cD, phig5), build_M(bN, eN, mN, cM, phig5))
        if not meq(mmul(mmul(mtr(D3), MVg), D3), MV):
            cov_ok = False
            covdeg = gi
            break
    if not cov_ok:
        break
ck('P4e M_nu is A5-covariant: D3^T M_nu(D_g phi) D3 = M_nu(phi), all 60 g, all cases (exact)', cov_ok, covdeg)

# ---------------------------------------------------------- P4f: cheapest branch is not degenerate
YD1 = build_M(bD_S1, eD_S1, mD_S1, [Q5(1)], PHI)
MV1 = seesaw(YD1, build_M(bN0, eN0, mN0, [Q5(1)], PHI))
NUM = [[x.re for x in row] for row in MV1]
A2 = mmul(NUM, NUM)
A3 = mmul(A2, NUM)
p1 = NUM[0][0] + NUM[1][1] + NUM[2][2]
p2 = A2[0][0] + A2[1][1] + A2[2][2]
p3 = A3[0][0] + A3[1][1] + A3[2][2]
e1 = p1
e2 = (p1 * p1 - p2) / Q5(2)
e3 = (p1 * p1 * p1 - Q5(3) * p1 * p2 + Q5(2) * p3) / Q5(6)
disc3 = Q5(18) * e1 * e2 * e3 - Q5(4) * (e1 ** 3) * e3 + (e1 ** 2) * (e2 ** 2) - Q5(4) * (e2 ** 3) - Q5(27) * (e3 ** 2)
lg('cheapest branch (m=1,k=0): power sums e1,e2,e3 / cubic discriminant',
   (qstr(e1), qstr(e2), qstr(e3), qstr(disc3)))
ck('P4f cheapest branch m=1,k=0 is NON-degenerate (cubic discriminant != 0) => see-saw is not '
   'auto-killed by Delta m^2 = 0', not disc3.is_zero(), qstr(disc3))
BLOB['cheapest_branch_m1k0'] = {'e1': qstr(e1), 'e2': qstr(e2), 'e3': qstr(e3), 'disc3': qstr(disc3)}

# ============================================================ summary + self-count
print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
BLOB['rows'] = ROWS
BLOB['summary'] = {'pass': NP, 'fail': NF}
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, '01_r1_cp_heavy.json'), 'w') as f:
    json.dump(BLOB, f, indent=1, ensure_ascii=False, default=str)
if NF:
    raise SystemExit(1)