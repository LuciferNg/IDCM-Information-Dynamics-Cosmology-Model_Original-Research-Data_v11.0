#!/usr/bin/python3
# probe (no data): do two different GENERATING pairs of A5 give the same invariant space?
import os, io, contextlib
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S1 = os.path.join(HERE, 'scripts', '01_r1_operator_set.py')
src = open(S1).read()
ns = {'__name__': '__p__', '__file__': S1, '__package__': None}
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    exec(compile(src.split('# G12:')[0], 'h', 'exec'), ns)
G = ns
Q5, Z, O, REPS, DIMS, A5 = G['Q5'], G['Z'], G['O'], G['REPS'], G['DIMS'], G['A5']
monomials, monomial_rep, comp = G['monomials'], G['monomial_rep'], G['comp']
P = 1000000009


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
            M[msk] = (M[msk] - np.outer(fac[msk], M[r])) % p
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

mons = monomials(5, 2)
nm = len(mons)
A5M = monomial_rep(REPS[k5], 5, 2, mons)
n = 9 * nm
eye = np.eye(n, dtype=np.int64)


def cons_for(pair):
    out = []
    for gi in pair:
        A = np.array([[cv(A5M[gi][s][s2]) for s2 in range(nm)] for s in range(nm)], dtype=np.int64)
        Ra, Rb = qmat(REPS[k3][gi]), qmat(REPS[k3p][gi])
        K = np.kron(np.kron(Ra, Rb) % P, A) % P
        out.append((K - eye) % P)
    return np.vstack(out)


def closure(gs):
    seen = {A5[0]}
    fr_ = [A5[0]]
    while fr_:
        x = fr_.pop()
        for g in gs:
            y = comp(x, g)
            if y not in seen:
                seen.add(y)
                fr_.append(y)
    return len(seen)


for pair in [(1, 15), (1, 16), (2, 16), (3, 7)]:
    c = cons_for(pair)
    bas = nullsp(c, n)
    print('[probe] pair', pair, 'closure', closure([A5[pair[0]], A5[pair[1]]]),
          'rows', c.shape[0], 'nullspace dim', len(bas))

# ---- compare the IMAGES at the 5-cycle axis for the two generating pairs
def image_of(bas, v):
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


vl = []
for r in range(5):
    row = list(REPS[k5][g5i][r])
    row[r] = row[r] - O
    vl.append(row)
V5 = G['nullspace'](vl)[0]
v = [cv(x) for x in V5]
A15 = image_of(nullsp(cons_for((1, 15)), n), v)
A16 = image_of(nullsp(cons_for((1, 16)), n), v)
print('[probe] image dims', len(rref(A15)[1]), len(rref(A16)[1]))
print('[probe] union dim', len(rref(A15 + A16)[1]))
print('[probe] same span?', len(rref(A15 + A16)[1]) == len(rref(A15)[1]))

# ---- is the space from pair (1,15) ACTUALLY A5-invariant?  test random g on a basis vector
def full_rep(gi):
    A = [[cv(A5M[gi][s][s2]) for s2 in range(nm)] for s in range(nm)]
    Ra, Rb = qmat(REPS[k3][gi]), qmat(REPS[k3p][gi])
    return np.kron(np.kron(Ra, Rb) % P, np.array(A, dtype=np.int64) % P) % P


W15 = nullsp(cons_for((1, 15)), n)
x0 = W15[0]
bad = []
for gi in range(60):
    y = (full_rep(gi) @ x0) % P
    if not np.array_equal(y, x0 % P):
        bad.append(gi)
print('[probe] (1,15) basis vector NOT invariant under these g:', bad[:10], 'count', len(bad))
W16 = nullsp(cons_for((1, 16)), n)
x1 = W16[0]
bad2 = [gi for gi in range(60) if not np.array_equal((full_rep(gi) @ x1) % P, x1 % P)]
print('[probe] (1,16) basis vector NOT invariant under these g:', bad2[:10], 'count', len(bad2))
print('[probe] W15 subset W16 ?', len(rref(list(W15) + list(W16))[1]) == len(rref(list(W16))[1]) if len(W16) >= len(W15) else 'sizes')
print('[probe] union dim of spaces', len(rref(list(W15) + list(W16))[1]))
