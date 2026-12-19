#!/usr/bin/python3
# M52 R23b -- the canonical matrix M0 at the 5-cycle axis: closed form + DEGREE INDEPENDENCE.
#   Claim (machine checked here):
#     for the cross-rep sector, every invariant Y in (3 x 3' x Sym^m 5)^{A5}, evaluated at the
#     5-cycle-fixed line v, equals a multiple of ONE rank-1 matrix
#         M0 = (1, -phi^{-2}, 1)^T (1, -phi^{2}, 1),     phi = (1+sqrt5)/2
#     and M0 is IDENTICAL for m = 2, 3, 4 (i.e. degree independent).
#   Checks: image dim = 1; M0 bit-identical across m; t = -phi^{+-2} satisfies t^2 + 3t + 1 = 0;
#           the two factors multiply to 1; rank(M0) = 1; tr(M0) = 3.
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
Q5, Z, O, qstr = G['Q5'], G['Z'], G['O'], G['qstr']
A5, REPS, DIMS = G['A5'], G['REPS'], G['DIMS']
monomials, monomial_rep, nullspace_exact = G['monomials'], G['monomial_rep'], G['nullspace']

NP = NF = 0
ROWS = []
OUT = {}
P = 1000000009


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


def fr(f, p=P):
    return (int(f.numerator) % p) * pow(int(f.denominator) % p, p - 2, p) % p


def sqrt_mod(a, p=P):
    a %= p
    if a == 0:
        return 0
    if pow(a, (p - 1) // 2, p) != 1:
        return None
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
INV2 = pow(2, P - 2, P)


def cv(x, p=P):
    return (fr(x.a, p) + fr(x.b, p) * S5) % p


def qmat(M):
    return np.array([[cv(M[i][j]) for j in range(len(M))] for i in range(len(M))], dtype=np.int64)


def rref_mod(M, p=P):
    M = np.array(M, dtype=np.int64) % p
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
            M[msk] = (M[msk] - np.outer(fac[msk], M[r])) % p
        piv.append(c)
        r += 1
    return M, piv


def nullspace_mod(M, ncols, p=P):
    R, piv = rref_mod(M, p)
    ps = set(piv)
    out = []
    for f in range(ncols):
        if f in ps:
            continue
        v = np.zeros(ncols, dtype=np.int64)
        v[f] = 1
        for i, c in enumerate(piv):
            v[c] = (-R[i, f]) % p
        out.append(v)
    return out


def rank_mod(rows, p=P):
    if len(rows) == 0:
        return 0
    M = np.array(rows, dtype=np.int64) % p
    if M.ndim == 1:
        M = M.reshape(1, -1)
    return len(rref_mod(M, p)[1])


def tr(M):
    s = Z
    for i in range(len(M)):
        s = s + M[i][i]
    return s


k5 = [k for k in REPS if DIMS[k] == 5][0]
k3s = [k for k in REPS if DIMS[k] == 3]
g5i = A5.index(next(g for g in A5 if G['order'](g) == 5))
if tr(REPS[k3s[0]][g5i]).b <= 0:
    k3s = [k3s[1], k3s[0]]
k3, k3p = k3s[0], k3s[1]


def fix_basis_5(gi):
    rr = []
    for r in range(5):
        row = list(REPS[k5][gi][r])
        row[r] = row[r] - O
        rr.append(row)
    return nullspace_exact(rr)


V5FIX = fix_basis_5(g5i)[0]
# phi and its inverse are elements of q(sqrt5): phi = 1/2 + (1/2)sqrt5
PHI = (1 * pow(2, P - 2, P) + 1 * pow(2, P - 2, P) * S5) % P      # (1+sqrt5)/2
I2 = pow(PHI, 2, P)                                              # phi^2
X = (-I2) % P                                                    # -phi^2
Y = (-pow(I2, P - 2, P)) % P                                     # -phi^{-2}
ck('C1 closed form: -phi^2 and -phi^{-2} are the two roots of t^2 + 3t + 1 = 0 and multiply to 1',
   (X * X + 3 * X + 1) % P == 0 and (Y * Y + 3 * Y + 1) % P == 0 and (X * Y) % P == 1,
   ('X=-phi^2', X, 'Y=-phi^-2', Y))


def build_constraint(m, ra, rb):
    mons = monomials(5, m)
    nm = len(mons)
    A5M = monomial_rep(REPS[k5], 5, m, mons)
    n = 9 * nm
    eye = np.eye(n, dtype=np.int64)
    out = []
    for gi in (1, 15):
        A = np.array([[cv(A5M[gi][s][s2]) for s2 in range(nm)] for s in range(nm)], dtype=np.int64)
        Ra, Rb = qmat(REPS[ra][gi]), qmat(REPS[rb][gi])
        K = np.kron(np.kron(Ra, Rb) % P, A) % P
        out.append((K - eye) % P)
    return np.vstack(out), mons, nm


def image_basis_at(basis, mons, nm, v):
    mv = []
    for si in range(nm):
        t = 1
        for idx in range(5):
            for _ in range(mons[si][idx]):
                t = t * v[idx] % P
        mv.append(t)
    ops = []
    for vec in basis:
        M = np.zeros((3, 3), dtype=np.int64)
        for i in range(3):
            for j in range(3):
                s = 0
                for si in range(nm):
                    c = int(vec[(i * 3 + j) * nm + si])
                    if c and mv[si]:
                        s = (s + c * mv[si]) % P
                M[i, j] = s % P
        ops.append(M)
    R, piv = rref_mod([list(M.reshape(-1)) for M in ops])
    img = []
    for i in range(len(piv)):
        M = np.zeros((3, 3), dtype=np.int64)
        for idx in range(9):
            M[idx // 3, idx % 3] = int(R[i][idx]) % P
        img.append(M)
    return img


v = [cv(x) for x in V5FIX]
M0s = {}
DIMS_ = {}
for m in (2, 3, 4):
    cons, mons, nm = build_constraint(m, k3, k3p)
    basis = nullspace_mod(cons, 9 * nm)
    img = image_basis_at(basis, mons, nm, v)
    DIMS_[m] = len(img)
    M = img[0].copy()
    if int(M[0][0]) % P:
        M = (M * pow(int(M[0][0]), P - 2, P)) % P
    M0s[m] = M.tolist()
    lg('m=%d: space dim=%d, image dim=%d' % (m, len(basis), len(img)),
       'M0 = %s' % M.tolist())

ck('C2 image dim = 1 at the 5-cycle line for m = 2, 3, 4',
   all(DIMS_[m] == 1 for m in (2, 3, 4)), DIMS_)

ck('C3 ★ M0 is bit-identical for m = 2, 3, 4 => the collapse is DEGREE INDEPENDENT',
   M0s[2] == M0s[3] == M0s[4], {m: M0s[m][0] for m in M0s})

M0 = np.array(M0s[2], dtype=np.int64)
ck('C4 rank(M0) = 1 and tr(M0) = 3',
   rank_mod(M0.tolist()) == 1 and int(np.trace(M0)) % P == 3,
   (rank_mod(M0.tolist()), int(np.trace(M0)) % P))

# closed-form test: M0 = a b^T with a = (1, Y, 1), b = (1, X, 1)
a = [1, Y, 1]
b = [1, X, 1]
Mcf = np.array([[int(a[i]) * int(b[j]) % P for j in range(3)] for i in range(3)], dtype=np.int64)
ck('C5 ★ M0 equals the CLOSED FORM (1, -phi^-2, 1)^T (1, -phi^2, 1) bit for bit',
   np.array_equal(Mcf, M0), Mcf.tolist())
OUT['M0'] = M0s
OUT['closed_form'] = {'X=-phi^2': int(X), 'Y=-phi^-2': int(Y), 'phi': int(PHI)}
OUT['dims'] = DIMS_

print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
OUT['rows'] = ROWS
OUT['summary'] = {'pass': NP, 'fail': NF}
with open(os.path.join(DATA, '28_r23b_m0_identity.json'), 'w') as f:
    json.dump(OUT, f, indent=1, ensure_ascii=False)
if NF:
    raise SystemExit(1)
