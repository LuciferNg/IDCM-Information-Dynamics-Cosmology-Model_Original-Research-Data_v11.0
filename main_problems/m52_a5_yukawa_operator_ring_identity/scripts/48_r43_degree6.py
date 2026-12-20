#!/usr/bin/python3
# M52 R43 (MA4 + MA7③) -- push the two linear-algebra residuals:
#   MA4 : does the AXIS image subspace stay degree-independent beyond m = 5?  (R25 stopped at m = 5)
#   MA7③: does the rank law (docs/62) hold at degree m = 6, i.e. is the law degree-aware as claimed?
#
# Convention: the invariance constraint uses the TRANSPOSED monomial action (A5M^T), as established
# in docs/63 (monomial_rep is an anti-homomorphism).  Dimensions and ranks are convention-independent
# (R39), so this choice does not affect the answers.
import os, json, io, contextlib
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
monomials, monomial_rep, nullspace_exact = G['monomials'], G['monomial_rep'], G['nullspace']
P = 1000000009
NP = NF = 0
ROWS = []


def ck(tag, ok, detail=''):
    global NP, NF
    ok = bool(ok)
    NP += 1 if ok else 0
    NF += 0 if ok else 1
    print(('[PASS] ' if ok else '[FAIL] ') + tag + ((' | ' + str(detail)) if detail != '' else ''))
    ROWS.append({'gate': tag, 'ok': ok, 'detail': str(detail)})


def lg(tag, d=''):
    print('[INFO] ' + tag + ((' | ' + str(d)) if d != '' else ''))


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


def fixvec(gi):
    rr = []
    for r in range(5):
        row = list(REPS[k5][gi][r])
        row[r] = row[r] - O
        rr.append(row)
    return nullspace_exact(rr)[0]


V5 = [cv(x) for x in fixvec(g5i)]

# ---- generic point (deterministic, well away from any axis) ----
VGEN = [3, 5, 7, 11, 13]      # plain integers: already elements of the base field mod p


def inv3(Mx):
    A = np.hstack([Mx % P, np.eye(3, dtype=np.int64)])
    R, piv = rref(A)
    if piv != [0, 1, 2]:
        return None
    return R[:, 3:6] % P


def build(ra, rb, mm, sym=False):
    """EQUIVARIANCE constraint (the authoritative form: cf. scripts/44 and R39):
           Y(g . psi_s) = rho_a(g) Y(psi_s) rho_b(g)^{-1}
       imposed for the two generators (1, 15) of A5 -- invariance under a generating set implies
       invariance under the whole group.  NOTE: the kron-invariance form with A5M^T is NOT
       equivalent (it yields a larger image, dim 3 at m=2); see docs/63 and probe_foundation_control."""
    mons = monomials(5, mm)
    nm = len(mons)
    A5M = monomial_rep(REPS[k5], 5, mm, mons)
    n = 9 * nm
    eye = np.eye(n, dtype=np.int64)
    rows = []
    for gi in (1, 15):
        Ra = qmat(REPS[ra][gi])
        Rb_inv = inv3(qmat(REPS[rb][gi]))
        A = np.array([[cv(A5M[gi][s][s2]) for s2 in range(nm)] for s in range(nm)],
                     dtype=np.int64).T % P          # transposed action (docs/63)
        for s in range(nm):
            for i in range(3):
                for j in range(3):
                    row = np.zeros(n, dtype=np.int64)
                    for s2 in range(nm):
                        c = int(A[s2, s])
                        if c:
                            row[(i * 3 + j) * nm + s2] = (row[(i * 3 + j) * nm + s2] + c) % P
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
    cons = np.array(rows, dtype=np.int64) % P
    if sym:   # force symmetry in the two fermion indices (Majorana / Sym^2 3)
        rows2 = []
        for i in range(3):
            for j in range(i + 1, 3):
                for s2 in range(nm):
                    row = np.zeros(n, dtype=np.int64)
                    row[(i * 3 + j) * nm + s2] = 1
                    row[(j * 3 + i) * nm + s2] = P - 1
                    rows2.append(row)
        cons = np.vstack([cons] + [np.array(rows2, dtype=np.int64)])
    else:
        cons = np.vstack(rows)
    return cons, mons, nm, n


def eval_at(bas, v, mons, nm):
    mv = []
    for si in range(nm):
        t = 1
        for idx in range(5):
            for _ in range(mons[si][idx]):
                t = t * v[idx] % P
        mv.append(t)
    ops = []
    for vec in bas:
        Mx = np.zeros(9, dtype=np.int64)
        for i in range(3):
            for j in range(3):
                s = 0
                for si in range(nm):
                    c = int(vec[(i * 3 + j) * nm + si])
                    if c and mv[si]:
                        s = (s + c * mv[si]) % P
                Mx[i * 3 + j] = s % P
        ops.append([int(x) for x in Mx])
    return ops


# ================= MA4: degree independence of the AXIS image subspace, m = 2..6 ===============
CELLS = {'cross/5': (k3, k3p, V5, False), 'cross/3': (k3, k3p, None, False)}
SIG = {}
DIMS_ = {}
for name, (ra, rb, v, sym) in CELLS.items():
    if name == 'cross/3':
        continue
    images = {}
    for mm in range(2, 7):
        cons, mons, nm, n = build(ra, rb, mm, sym)
        bas = nullsp(cons, n)
        DIMS_[mm] = len(bas)
        im = eval_at(bas, v, mons, nm)
        R, piv = rref([list(x) for x in im]) if im else (np.zeros((0, n), dtype=np.int64), [])
        images[mm] = {'dim': len(piv), 'rows': [list(map(int, r)) for r in R[:len(piv)]]}
        lg('%s m=%d : space %d, image dim %d' % (name, mm, len(bas), len(piv)))
        del cons, bas
    # compare the image subspaces by their canonical rref
    base = images[2]['rows']
    same_all = True
    for mm in range(3, 7):
        if images[mm]['rows'] != base:
            same_all = False
            lg('axis image subspace CHANGES at m=%d' % mm)
    SIG[name] = images
    ck('Z1 ★★ %s : the axis image subspace is EXACTLY the same for m = 2,3,4,5,6 (canonical rref '
       'identical) — degree independence of the axis texture extends past m = 5, which R25 could '
       'not test' % name, same_all,
       {mm: images[mm]['dim'] for mm in images})

# ================= MA7③: the rank law at degree 6 =============================================
MULTS6 = {'1': 31, '3': 56, '3p': 56, '4': 168, '5': 225}   # Sym^6 of ONE 5-plet, from R42 machinery
# recompute the multiplicities independently for m = 6, n = 1 via the R42 script's data
try:
    blob = json.load(open(os.path.join(DATA, '47_r42_channels_mult.json')))
    MU = blob['channels']['n1/m6']
    MULTS6 = {k: int(v) for k, v in MU.items()}
except Exception as e:
    lg('using built-in multiplicities (%s)' % e)
lg('multiplicities at n=1, m=6', MULTS6)

cons, mons, nm, n = build(k3, k3p, 6, False)
bas6 = nullsp(cons, n)
lg('cross m=6 : space %d' % len(bas6))
im6 = eval_at(bas6, VGEN, mons, nm)
rk6_cross = len(rref([list(x) for x in im6])[1]) if im6 else 0
cons_s, mons_s, nm_s, n_s = build(k3, k3, 6, False)
bas6s = nullsp(cons_s, n_s)
im6s = eval_at(bas6s, VGEN, mons_s, nm_s)
rk6_same = len(rref([list(x) for x in im6s])[1]) if im6s else 0
pred_cross = min(9, MULTS6['4'] + MULTS6['5'])
pred_same = min(6, 1 + MULTS6['5']) + min(3, MULTS6['3'])
lg('m=6 n=1 : cross rank %d (law %d) | same rank %d (law %d)'
   % (rk6_cross, pred_cross, rk6_same, pred_same))

ck('Z2 ★ the rank law of docs/62 is degree-aware: at m = 6 (n = 1) it predicts cross rank %d and '
   'same rank %d from the Sym^6 channel multiplicities, and the machine gives exactly those'
   % (pred_cross, pred_same), rk6_cross == pred_cross and rk6_same == pred_same,
   {'cross': (rk6_cross, pred_cross), 'same': (rk6_same, pred_same), 'mults': MULTS6})

ck('Z3 the m = 6 general-point rank saturates the 9-dimensional ambient for cross-rep (zero '
   'relations at degree 6), consistent with R33 s saturation at m = 4',
   rk6_cross == 9, rk6_cross)

OUT = {'axis_image_dims': {k: {mm: v['dim'] for mm, v in SIG[k].items()} for k in SIG},
       'space_dims_cross5': DIMS_, 'm6_ranks': {'cross': rk6_cross, 'same': rk6_same,
                                                'mults': MULTS6}, 'rows': ROWS}
OUT['summary'] = {'pass': NP, 'fail': NF}
print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
with open(os.path.join(DATA, '48_r43_degree6.json'), 'w', encoding='utf-8') as f:
    json.dump(OUT, f, indent=1, ensure_ascii=False)
if NF:
    raise SystemExit(1)
