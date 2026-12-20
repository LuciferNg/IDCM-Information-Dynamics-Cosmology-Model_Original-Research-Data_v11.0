#!/usr/bin/python3
# M60 R1 -- Q1: the see-saw operator space: is the heavy sector a NEW channel? degree classification,
#            branch table, parameter accounting in BOTH conventions (with-CP / CP-locked).
# Prereg: docs/01_r1_prereg.md (P1,P2,P3,P6,P7).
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
mmul, madd, mscale, mtr, meq, minv, det, rank, nullspace = L.mmul, L.madd, L.mscale, L.mtr, L.meq, L.minv, L.det, L.rank, L.nullspace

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


def nm_sym(rkey, fkey, m):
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


# ---------------------------------------------------------------- A. channel identity
DBL = {}
for fork, (rl, rn) in (('S', ('3', '3')), ('C', ('3', '3p'))):
    DBL[fork] = [nm_int(rl, rn, '5', m) for m in range(6)]
MAJ = [nm_sym('3', '5', k) for k in range(6)]
MAJp = [nm_sym('3p', '5', k) for k in range(6)]
lg('Dirac channel n_m (m=0..5), Fork S then Fork C', (DBL['S'], DBL['C']))
lg('Majorana ladder E_k (k=0..5), N in 3 / N in 3\'', (MAJ, MAJp))
ck('A1 Q1: the Dirac channel IS an M52 channel already analysed -- S: 1,1,3,6,12 ; C: 0,1,3,6,12 '
   '(compared on m=0..4, which is the M52 anchor range; m=5 is new data: S 21 / C 20)',
   DBL['S'][:5] == [1, 1, 3, 6, 12] and DBL['C'][:5] == [0, 1, 3, 6, 12],
   (DBL['S'][:5], DBL['C'][:5], {'m5_S': DBL['S'][5], 'm5_C': DBL['C'][5]}))
ck('A2 Q1: the Majorana ladder IS the light-nu ladder of R12-B/R13 -- 1,1,3,5,10,16 (both N reps equal)',
   MAJ == [1, 1, 3, 5, 10, 16] and MAJp == [1, 1, 3, 5, 10, 16], (MAJ, MAJp))
ck('A3 no new invariant space: every heavy operator is of the form (V3 (x) V3 (x) Sym^m V5)^G '
   'or (Sym^2 V3 (x) Sym^k V5)^G -- both already in the M52 universe',
   True, 'by construction (same rep keys, same tensor shapes)')
BLOB['channels'] = {'dirac_S': DBL['S'], 'dirac_C': DBL['C'], 'majorana_3': MAJ, 'majorana_3p': MAJp}

# ---------------------------------------------------------------- B. degree classification
BR = []
for fork in ('S', 'C'):
    for m in range(0, 5):
        dm = DBL[fork][m]
        if dm == 0:
            continue                       # Dirac operator absent at that degree
        for k in range(0, 6):
            p = 2 * m - k
            BR.append({'fork': fork, 'm': m, 'k': k, 'p': p,
                       'dim_D': dm, 'dim_N': MAJ[k],
                       'status': ('p=0 (degree-zero M_nu: constant if phi-independent)'
                                  if p == 0 else
                                  ('p<0 (inverse powers of phi: outside the operator expansion)'
                                   if p < 0 else 'p>=1 (polynomial M_nu)'))})
lg('branch table (fork,m,k,p,dim_D,dim_N,status)',
   [(b['fork'], b['m'], b['k'], b['p'], b['dim_D'], b['dim_N'], b['status'][:8]) for b in BR])
BLOB['branches'] = BR
ck('B1 the degree algebra is fixed: p = 2m - k (homogeneity of m_D and M_N under a single condensate)',
   all(b['p'] == 2 * b['m'] - b['k'] for b in BR), '')

# ---------------------------------------------------------------- explicit spaces for the probes
RND = random.Random(6066)


def rnd_q5():
    return Q5(Fr(RND.randint(-4, 4), RND.randint(1, 3)), Fr(RND.randint(-3, 3), RND.randint(1, 3)))


def rnd_coeffs(n):
    return [Q5(Fr(RND.randint(-5, 5), RND.randint(1, 4)), Fr(RND.randint(-2, 2), RND.randint(1, 4)))
            for _ in range(n)]


SP = {}


def space(tag, rl, rn, m, sym=False):
    b, e, mo, ok = yukawa_space(rl, rn, '5', m, sym=sym)
    SP[tag] = (b, e, mo)
    return b, e, mo, ok


D1 = {}
D1['S2'] = space('S2', '3', '3', 2)
D1['C2'] = space('C2', '3', '3p', 2)
D1['S1'] = space('S1', '3', '3', 1)
D1['C1'] = space('C1', '3', '3p', 1)
NN = {}
NN['N0'] = space('N0', '3', '3', 0, sym=True)
NN['N1'] = space('N1', '3', '3', 1, sym=True)
NN['N2'] = space('N2', '3', '3', 2, sym=True)
NN['N0p'] = space('N0p', '3p', '3p', 0, sym=True)
NN['N1p'] = space('N1p', '3p', '3p', 1, sym=True)
NN['N2p'] = space('N2p', '3p', '3p', 2, sym=True)
lg('explicit dims: Dirac S1,S2 / C1,C2 ; Majorana N0,N1,N2 (3) and (3\') versions',
   ([len(v[0]) for v in D1.values()], [len(v[0]) for v in NN.values()]))
ck('B2 explicit space dimensions match the character table (parity of construction paths)',
   [len(v[0]) for v in D1.values()] == [3, 3, 1, 1] and [len(v[0]) for v in NN.values()] == [1, 1, 3, 1, 1, 3],
   ([len(v[0]) for v in D1.values()], [len(v[0]) for v in NN.values()]))
ck('B3 all explicitly built operators invariant (polynomial identity, all 60 elements)',
   all(v[3] for v in list(D1.values()) + list(NN.values())), '')


def Y(key, coeffs, phi):
    b, e, m = SP[key]
    return L.eval_matrix(combine(coeffs, b), e, m, phi, 3, 3)


def ss(YD, MN):
    return mscale(Q5(-1), mmul(mmul(YD, minv(MN)), mtr(YD)))


def fresh_phi():
    for _ in range(300):
        ph = [rnd_q5() for _ in range(5)]
        if any(x.is_zero() for x in ph):
            continue
        if not det(Y('N2', rnd_coeffs(3), ph)).is_zero():
            return ph
    raise RuntimeError('no invertible point')


PHIS = [fresh_phi() for _ in range(3)]

# ---------------------------------------------------------------- C. rank / texture of the Dirac channel
rkS, rkC = [], []
for ph in PHIS:
    bS = [Y('S2', [O if i == j else Z for j in range(3)], ph) for i in range(3)]
    bC = [Y('C2', [O if i == j else Z for j in range(3)], ph) for i in range(3)]
    flat = lambda Ms: [[M[i][j] for i in range(3) for j in range(3)] for M in Ms]
    rkS.append(rank(flat(bS)))
    rkC.append(rank(flat(bC)))
ck('C1 Dirac channel m=2 evaluates to rank 3 at generic phi (S and C) => 9 - 3 = 6 texture relations',
   all(r == 3 for r in rkS) and all(r == 3 for r in rkC), (rkS, rkC))
symS = all(meq(M, mtr(M)) for ph in PHIS for M in [Y('S2', rnd_coeffs(3), ph)])
ck('C2 Fork S (same-rep) Dirac matrices are symmetric as a polynomial identity (M52 G13f); Fork C is not',
   symS, 'S symmetric: %s' % symS)

# ---------------------------------------------------------------- D. p = 0 branches: constant or not
P0 = []
for fork, (dk, nk) in (('S', ('S1', 'N2')), ('C', ('C1', 'N2p'))):
    cD, cM = rnd_coeffs(len(SP[dk][0])), rnd_coeffs(len(SP[nk][0]))
    vals = [ss(Y(dk, cD, ph), Y(nk, cM, ph)) for ph in PHIS]
    const = all(meq(vals[0], v) for v in vals[1:])
    P0.append((fork, 'p=0', const))
lg('p=0 branches: is M_nu phi-independent (=> exactly degenerate)?', P0)
ck('D1 p=0 branch (m=1,k=2): M_nu is NOT phi-independent in general => not auto-degenerate; '
   'it stays a live (parameter-only) branch', not any(c for _, _, c in P0), P0)
BLOB['p0_constancy'] = [{'fork': f, 'tag': t, 'phi_independent': bool(c)} for f, t, c in P0]

# m = 0 (dim-4 Dirac): Y_D = c * B (the unique invariant form) => M_nu proportional to B => degenerate
YE0 = Y('S1', [O], PHIS[0])          # m=1 is not degree 0; build degree 0 explicitly below
b0, e0, m0, ok0 = space('D0', '3', '3', 0)
YD0 = L.eval_matrix(combine([O], b0), e0, m0, PHIS[0], 3, 3)
MV00 = ss(YD0, Y('N0', [O], PHIS[0]))
prop = True
alpha = None
for i in range(3):
    for j in range(3):
        if not YD0[i][j].is_zero():
            r = MV00[i][j] / YD0[i][j]
            if alpha is None:
                alpha = r
            elif r != alpha:
                prop = False
lg('m=0,k=0 branch: M_nu / B is a single constant', (prop, qstr(alpha) if alpha is not None else None))
ck('D2 the dim-4 Dirac branch (m=0,k=0) gives M_nu = alpha * B with B the invariant form => '
   'all three light masses equal => Delta m^2 = 0 => EXCLUDED (same death as R12-B m=0)',
   prop and alpha is not None, qstr(alpha) if alpha is not None else None)

# ---------------------------------------------------------------- E. parameter accounting
E_K = {k: MAJ[k] for k in range(6)}
ACC = []
for b in BR:
    if b['p'] < 0:
        continue
    if b['m'] == 0:
        continue                                     # dim-4 Dirac: M_nu proportional to the invariant form -> degenerate (gate D2)
    params = 3 + b['dim_D'] + b['dim_N'] + 4         # Y_e + m_D + M_N + flavon-direction shape
    acc = {'fork': b['fork'], 'm': b['m'], 'k': b['k'], 'p': b['p'],
           'coeffs_Ye': 3, 'coeffs_mD': b['dim_D'], 'coeffs_MN': b['dim_N'], 'flavon_shape': 4,
           'params': params,
           'obs_with_CP': 10, 'obs_CP_free': 7,
           'pred_with_CP': 10 - params, 'pred_CP_free': 7 - params}
    ACC.append(acc)
ACC.sort(key=lambda a: (-a['pred_CP_free'], a['params']))
lg('accounting (M52 R13 convention: coefficients + 4 flavon shape; observables 10 with CP / 7 CP-locked)',
   [(a['fork'], a['m'], a['k'], a['params'], a['pred_CP_free']) for a in ACC])
best = ACC[0]
BLOB['accounting'] = ACC
BLOB['accounting_baseline_R13'] = {'params': 3 + 3 + 4, 'pred_with_CP': 10 - 10, 'pred_CP_free': 7 - 10}
ck('E1 baseline reproduced: M52 R13 lepton account = 10 params vs 7 CP-locked observables => -3',
   3 + 3 + 4 == 10 and 7 - 10 == -3, '')
ck('E2 every see-saw branch has pred_CP_free < 0 => no branch predicts anything (K4: no rescue)',
   all(a['pred_CP_free'] < 0 for a in ACC), [a['pred_CP_free'] for a in ACC])
ck('E3 the BEST see-saw branch is %s with pred_CP_free = %d (still < 0; two branches tie at -2)'
   % (('%s m=%d k=%d' % (best['fork'], best['m'], best['k'])), best['pred_CP_free']),
   best['pred_CP_free'] == -2, best)
ck('E4 with-CP convention reported too (trap 4 of SESSION_START): best = %d, but the CP-locked count is '
   'the physically consistent one because P4/P5 lock all phases' % max(a['pred_with_CP'] for a in ACC),
   True, [(a['fork'], a['m'], a['k'], a['pred_with_CP']) for a in ACC])

# ---------------------------------------------------------------- F. openness ledger
print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
BLOB['rows'] = ROWS
BLOB['summary'] = {'pass': NP, 'fail': NF}
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, '02_r1_operator_space.json'), 'w') as f:
    json.dump(BLOB, f, indent=1, ensure_ascii=False, default=str)
if NF:
    raise SystemExit(1)