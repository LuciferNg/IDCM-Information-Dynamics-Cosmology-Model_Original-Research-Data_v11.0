#!/usr/bin/python3
# probe (no data): is the 6x6 Sym^2 3 representation built by "read off (c,d) of R E R^T" a
# homomorphism, and are the resulting channel projectors idempotent with ranks 1 and 5?
import os, io, contextlib, random
import numpy as np

S1 = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'scripts', '01_r1_operator_set.py')
src = open(S1).read()
ns = {'__name__': '__p__', '__file__': S1, '__package__': None}
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    exec(compile(src.split('# G12:')[0], 'h', 'exec'), ns)
G = ns
Q5, Z, O, REPS, DIMS, A5 = G['Q5'], G['Z'], G['O'], G['REPS'], G['DIMS'], G['A5']
comp = G['comp']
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


def qmat(Mx):
    return np.array([[cv(Mx[i][j]) for j in range(len(Mx))] for i in range(len(Mx))], dtype=np.int64)


k3 = [k for k in REPS if DIMS[k] == 3][0]
SB = [(0, 0), (1, 1), (2, 2), (0, 1), (0, 2), (1, 2)]


def sym2_mat(R):
    Mx = np.zeros((6, 6), dtype=np.int64)
    for s, (a, b) in enumerate(SB):
        E = np.zeros((3, 3), dtype=np.int64)
        E[a, b] = 1
        if a != b:
            E[b, a] = 1
        T = (R @ E % P) @ R.T % P
        for t, (c, d) in enumerate(SB):
            Mx[t, s] = int(T[c, d]) % P
    return Mx


R6 = [sym2_mat(qmat(REPS[k3][gi])) for gi in range(60)]
random.seed(7)
bad = 0
for _ in range(200):
    i, j = random.randrange(60), random.randrange(60)
    k = A5.index(comp(A5[i], A5[j]))
    if not np.array_equal((R6[i] @ R6[j]) % P, R6[k]):
        bad += 1
print('[probe] homomorphism violations out of 200:', bad)


def tr(Mx):
    s = Z
    for i in range(len(Mx)):
        s = s + Mx[i][i]
    return s


CHI = {r: [tr(REPS[r][gi]) for gi in range(60)] for r in ('1', '3', '3p', '4', '5')}
DR = {'1': 1, '3': 3, '3p': 3, '4': 4, '5': 5}


def proj(r):
    acc = np.zeros((6, 6), dtype=np.int64)
    for gi in range(60):
        acc = (acc + (cv(CHI[r][gi]) % P) * R6[gi]) % P
    return acc * (DR[r] * pow(60, P - 2, P) % P) % P


def rank(Mx):
    A = np.array(Mx, dtype=np.int64) % P
    nr, nc = A.shape
    r = 0
    for c in range(nc):
        if r >= nr:
            break
        nz = np.nonzero(A[r:, c])[0]
        if nz.size == 0:
            continue
        i0 = r + int(nz[0])
        if i0 != r:
            A[[r, i0]] = A[[i0, r]]
        A[r] = A[r] * pow(int(A[r, c]), P - 2, P) % P
        fac = A[:, c].copy()
        fac[r] = 0
        msk = fac != 0
        if msk.any():
            A[msk] = (A[msk] - np.outer(fac[msk], A[r])) % P
        r += 1
    return r


P1, P5 = proj('1'), proj('5')
print('[probe] rank P1/P5:', rank(P1), rank(P5))
print('[probe] idempotent P1/P5:', np.array_equal((P1 @ P1) % P, P1), np.array_equal((P5 @ P5) % P, P5))
print('[probe] P1+P5 == I:', np.array_equal((P1 + P5) % P, np.eye(6, dtype=np.int64)))
print('[probe] P1@P5 == 0:', np.array_equal((P1 @ P5) % P, np.zeros((6, 6), dtype=np.int64)))
