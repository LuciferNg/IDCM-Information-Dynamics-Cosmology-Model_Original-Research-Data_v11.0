#!/usr/bin/python3
# probe (no data): why does rank{A1, A2} come out 1 mod p?
from fractions import Fraction as H
import numpy as np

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
A1 = [[(H(1), H(0)), (H(0), H(0)), (H(-3, 2), H(-1, 2))],
      [(H(0), H(0)), (H(3, 2), H(1, 2)), (H(0), H(0))],
      [(H(-3, 2), H(-1, 2)), (H(0), H(0)), (H(1), H(0))]]
A2 = [[(H(0), H(0)), (H(1), H(0)), (H(-5), H(-2))],
      [(H(1), H(0)), (H(2), H(2)), (H(1), H(0))],
      [(H(-5), H(-2)), (H(1), H(0)), (H(0), H(0))]]
r1 = [(fr(a) + fr(b) * S5) % P for row in A1 for (a, b) in row]
r2 = [(fr(a) + fr(b) * S5) % P for row in A2 for (a, b) in row]
print('[probe] A1 flattened:', r1)
print('[probe] A2 flattened:', r2)


def rank(rows):
    A = np.array(rows, dtype=np.int64) % P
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
    return r, A


rk, A = rank([r1, r2])
print('[probe] rank =', rk)
print('[probe] rref rows:')
print(A)
# direct proportionality test on the first two entries
print('[probe] r1[0], r2[0] =', r1[0], r2[0])
lam = r2[0] * pow(r1[0], P - 2, P) % P if r1[0] else None
print('[probe] lambda = r2[0]/r1[0] =', lam)
if lam is not None:
    print('[probe] r1*lam == r2 ?', [(x * lam) % P for x in r1] == list(r2))
