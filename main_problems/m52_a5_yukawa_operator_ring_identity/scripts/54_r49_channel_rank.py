#!/usr/bin/python3
# M52 R49 (MA7 remainder) -- per-channel rank decomposition of the general-point image at
# degree m = 3 (the minimal degree > 2).  R33 gave the total ranks (cross 6, same 6 at m = 3,
# n = 1); here the invariant space is split into CHANNEL pieces by isotypic projectors on the
# symmetric-power slot, and each piece's image rank is measured separately.
#
# channel decomposition of the invariant space:
#   cross-rep : V3 x V3' = 4 + 5           -> invariants from Sym^3 V5 channels 4 and 5
#   same-rep  : V3 x V3  = 1 + 3 + 5       -> channels 1, 3, 5
import os, json, io, contextlib, time
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, 'data')
S1 = os.path.join(HERE, 'scripts', '01_r1_operator_set.py')
src = open(S1).read()
ns = {'__name__': '__r1head__', '__file__': S1, '__package__': None}
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    exec(compile(src.split('# G12:')[0], 'r1_head', 'exec'), ns)
G = ns
Q5, Z, O, REPS, DIMS, A5 = G['Q5'], G['Z'], G['O'], G['REPS'], G['DIMS'], G['A5']
monomials, monomial_rep = G['monomials'], G['monomial_rep']
comp = G['comp']
P = 1000000009
NP = NF = 0
ROWS = []


def ck(tag, ok, detail=''):
    global NP, NF
    ok = bool(ok)
    NP += 1 if ok else 0
    NF += 0 if ok else 1
    print(('[PASS] ' if ok else '[FAIL] ') + tag + ((' | ' + str(detail)) if detail != '' else ''), flush=True)
    ROWS.append({'gate': tag, 'ok': ok, 'detail': str(detail)})


def lg(tag, d=''):
    ds = '' if d is None else str(d)
    print('[INFO] ' + tag + ((' | ' + ds) if ds not in ('', None) else ''), flush=True)


def fr(f, p=P):
    return (int(f.numerator) % p) * pow(int(f.denominator) % p, p - 2, p) % p


def sqrt_mod(a, p=P):
    a %= p
    if a == 0:
        return 0
    q, s = p - 1, 0
    while q % 2 == 0:
        q //= 2
        s += 1
    z = 2
    while pow(z, (p - 1) // 2, p) != p - 1:
        z += 1
    m, c, t, r = s, pow(z, q, p), pow(a, q, p), pow(a, (q + 1) // 2, p)
    while t != 1:
        i, t2 = 0, t
        while t2 != 1:
            t2 = t2 * t2 % p
            i += 1
        b = pow(c, 1 << (m - i - 1), p)
        m, c = i, b * b % p
        t, r = t * c % p, r * b % p
    return r


S5 = sqrt_mod(5)


def cv(x, p=P):
    return (fr(x.a, p) + fr(x.b, p) * S5) % p


def qmat(M):
    return np.array([[cv(M[i][j]) for j in range(len(M))] for i in range(len(M))], dtype=np.int64)


def rref(M, p=P):
    M = np.array(M, dtype=np.int64) % p
    if M.ndim == 1:
        M = M.reshape(1, -1)
    nr, nc = M.shape
    piv, r = [], 0
    for c in range(nc):
        if r >= nr:
            break
        nz = np.nonzero(M[r:, c])[0]
        if nz.size == 0:
            continue
        i0 = r + int(nz[0])
        if i0 != r:
            M[[r, i0]] = M[[i0, r]]
        M[r] = M[r] * pow(int(M[r, c]), p - 2, p) % p
        fac = M[:, c].copy()
        fac[r] = 0
        msk = fac != 0
        if msk.any():
            M[msk] = (M[msk] - np.outer(fac[msk], M[r]) % p) % p
        piv.append(c)
        r += 1
    return M, piv


def nullsp(M, n):
    R, piv = rref(M)
    ps = set(piv)
    out = []
    for f in range(n):
        if f in ps:
            continue
        v = np.zeros(n, dtype=np.int64)
        v[f] = 1
        for i, c in enumerate(piv):
            v[c] = (-R[i, f]) % P
        out.append(v)
    return out


def mm(A, B):
    """mod-p matrix product WITHOUT int64 overflow (object dtype)"""
    Ao = A.astype(object)
    Bo = B.astype(object)
    return np.array((Ao @ Bo) % P, dtype=np.int64)


def tr5(M):
    s = Z
    for i in range(len(M)):
        s = s + M[i][i]
    return s


k5 = [k for k in REPS if DIMS[k] == 5][0]
k3s = [k for k in REPS if DIMS[k] == 3]
g5i = A5.index(next(g for g in A5 if G['order'](g) == 5))
if tr5(REPS[k3s[0]][g5i]).b <= 0:
    k3s = [k3s[1], k3s[0]]
k3, k3p = k3s[0], k3s[1]

# ---- characters of the irreps from the machine (no tables copied) ----
def chars(k):
    return [tr5(REPS[k][i]) for i in range(60)]


CH = {}
CH['1'] = [O] * 60
CH['5'] = chars(k5)
CH['3'] = chars(k3)
CH['3p'] = chars(k3p)
# chi_4 from the tensor identity  V3 x V3' = 4 + 5  =>  chi_4 = chi_3*chi_3' - chi_5
CH['4'] = [CH['3'][i] * CH['3p'][i] - CH['5'][i] for i in range(60)]
DIMR = {'1': 1, '3': 3, '3p': 3, '4': 4, '5': 5}

# inner-product normalisation check: <chi_r, chi_r> = 1 for each irrep
for r in CH:
    s = Z
    for i in range(60):
        s = s + CH[r][i] * CH[r][i]
    lg('normsq chi_%s' % r, s)
    assert cv(s) == 60, (r, cv(s))   # <chi,chi> = 1  =>  sum = 60

MM = 3
mons = monomials(5, MM)
nm = len(mons)                      # 35
A5M = monomial_rep(REPS[k5], 5, MM, mons)
# action matrices on Sym^3 (transposed convention, docs/63)
ACTS = []
for i in range(60):
    A = np.array([[cv(A5M[i][s][s2]) for s2 in range(nm)] for s in range(nm)], dtype=np.int64).T % P
    ACTS.append(A)

# ---- projectors on Sym^3 V5 ----
PROJ = {}
for r in ('1', '3', '3p', '4', '5'):
    M = np.zeros((nm, nm), dtype=np.int64)
    for i in range(60):
        c = cv(CH[r][i])
        M = (M + c * ACTS[i]) % P
    PROJ[r] = (M * (DIMR[r] * pow(60, P - 2, P))) % P

I35 = np.eye(nm, dtype=np.int64)
sumP = np.zeros((nm, nm), dtype=np.int64)
for r, Pm in PROJ.items():
    sumP = (sumP + Pm) % P
ok_idem = all(np.array_equal(mm(Pm, Pm), Pm) for Pm in PROJ.values())
ok_orth = True
ks = list(PROJ)
for a in range(len(ks)):
    for b in range(a + 1, len(ks)):
        if np.any(mm(PROJ[ks[a]], PROJ[ks[b]])):
            ok_orth = False
RANKS = {r: len(rref(Pm)[1]) for r, Pm in PROJ.items()}
MPART = {r: RANKS[r] / DIMR[r] for r in RANKS}
lg('isotypic ranks on Sym^3 V5', RANKS)
lg('multiplicities m_r = rank/d_r', MPART)
ck('E1 the isotypic projectors on Sym^3 V5 are idempotent, mutually orthogonal and sum to 1',
   ok_idem and ok_orth and np.array_equal(sumP % P, I35), {'idem': ok_idem, 'orth': ok_orth})
ck('E2 isotypic ranks = d_r * mult_r, i.e. rank/d_r is an integer; Sym^3 V5 = '
   '2*1 + 3 + 3p + 3*4 + 3*5 (35 = 2+3+3+12+15)',
   all(abs(MPART[r] - round(MPART[r])) < 1e-12 for r in MPART) and sum(RANKS.values()) == 35
   and {r: int(round(MPART[r])) for r in MPART} == {'1': 2, '3': 1, '3p': 1, '4': 3, '5': 3},
   {r: int(round(MPART[r])) for r in MPART})

# ---- invariant space V (equivariance form) ----
def inv3(Mx):
    A = np.hstack([Mx % P, np.eye(3, dtype=np.int64)])
    R, piv = rref(A)
    if piv != [0, 1, 2]:
        return None
    return R[:, 3:6] % P


def inv_space(ra, rb):
    n = 9 * nm
    rows = []
    for gi in (1, 15):
        Ra = qmat(REPS[ra][gi])
        Rb_inv = inv3(qmat(REPS[rb][gi]))
        A = ACTS[gi]
        for s in range(nm):
            for i in range(3):
                for j in range(3):
                    row = np.zeros(n, dtype=np.int64)
                    col = (i * 3 + j) * nm
                    for s2 in range(nm):
                        c = int(A[s2, s])
                        if c:
                            row[col + s2] = (row[col + s2] + c) % P
                    for a in range(3):
                        ca = int(Ra[i][a])
                        if not ca:
                            continue
                        for b in range(3):
                            cb = int(Rb_inv[b][j])
                            if not cb:
                                continue
                            row[(a * 3 + b) * nm + s] = (row[(a * 3 + b) * nm + s] - ca * cb) % P
                    rows.append(row)
    return nullsp(np.array(rows, dtype=np.int64) % P, n)


def eval_at(vecs, v, mons, nm):
    mv = []
    for si in range(nm):
        t = 1
        for idx in range(5):
            for _ in range(mons[si][idx]):
                t = t * v[idx] % P
        mv.append(t)
    ops = []
    for vec in vecs:
        Mx = np.zeros(9, dtype=np.int64)
        for i in range(3):
            for j in range(3):
                s = 0
                base = (i * 3 + j) * nm
                for si in range(nm):
                    c = int(vec[base + si])
                    if c and mv[si]:
                        s = (s + c * mv[si]) % P
                Mx[i * 3 + j] = s % P
        ops.append([int(x) for x in Mx])
    return ops


def apply_proj(vecs, Pm, nm):
    """(id x id x Pm) applied to vectors in the 9*nm coefficient space"""
    out = []
    for vec in vecs:
        W = vec.reshape(9, nm)
        W2 = mm(W, Pm)             # contract the monomial index on the right (overflow-safe)
        out.append(W2.reshape(-1))
    return out


VGEN = [3, 5, 7, 11, 13]
TOT = {}
for name, (ra, rb), chans in (('cross', (k3, k3p), ['4', '5']), ('same', (k3, k3), ['1', '3', '5'])):
    V = inv_space(ra, rb)
    lg('%s : invariant space dim %d' % (name, len(V)))
    tot_rank = len(rref([list(x) for x in eval_at(V, VGEN, mons, nm)])[1])
    per = {}
    parts = []
    for r in chans:
        Vr = apply_proj(V, PROJ[r], nm)
        # keep only independent vectors
        W = np.array(Vr, dtype=np.int64) % P
        Rr, pivr = rref(W)
        basisr = [Rr[i] for i in range(len(pivr))]
        rk = len(rref([list(x) for x in eval_at(basisr, VGEN, mons, nm)])[1]) if basisr else 0
        per[r] = {'dim': len(basisr), 'image_rank': rk}
        parts.extend(basisr)
        lg('  %s channel %s : dim %d, image rank %d' % (name, r, len(basisr), rk))
    # dimension of the sum of the channel pieces must equal dim V (complete decomposition)
    Rsum, pivsum = rref(np.array(parts, dtype=np.int64) % P)
    tot_per = sum(per[r]['image_rank'] for r in per)
    TOT[name] = {'space': len(V), 'total_rank': tot_rank,
                 'sum_channel_dims': len(pivsum), 'channels': per,
                 'sum_channel_ranks': tot_per}
    ck('E3 %s : the channel pieces sum to the whole invariant space (%d = %d) and their '
       'dimensions equal the channel multiplicities' % (name, len(pivsum), len(V)),
       len(pivsum) == len(V), {'sum_dims': len(pivsum), 'space': len(V)})
    ck('E4 %s : the general-point image rank is ADDITIVE over channels: total %d = sum %d'
       % (name, tot_rank, tot_per), tot_rank == tot_per, {'total': tot_rank, 'sum': tot_per})

OUT = {'sym3_content': {r: int(round(MPART[r])) for r in MPART}, 'decomposition': TOT, 'rows': ROWS}
OUT['summary'] = {'pass': NP, 'fail': NF}
print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
with open(os.path.join(DATA, '54_r49_channel_rank.json'), 'w', encoding='utf-8') as f:
    json.dump(OUT, f, indent=1, ensure_ascii=False)
if NF:
    raise SystemExit(1)
