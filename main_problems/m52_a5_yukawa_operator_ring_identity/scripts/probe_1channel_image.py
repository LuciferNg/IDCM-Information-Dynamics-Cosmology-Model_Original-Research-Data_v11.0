#!/usr/bin/python3
# probe (no data): identify the same-rep 1-channel image.  Compare three objects:
#   (a) the singlet 9-vector of 3 x 3      (b) the invariant form sum_g R^T R      (c) the eval image
import os, io, contextlib
import numpy as np

S1 = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'scripts', '01_r1_operator_set.py')
src = open(S1).read()
ns = {'__name__': '__p__', '__file__': S1, '__package__': None}
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    exec(compile(src.split('# G12:')[0], 'h', 'exec'), ns)
G = ns
Q5, Z, O, REPS, DIMS, A5 = G['Q5'], G['Z'], G['O'], G['REPS'], G['DIMS'], G['A5']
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


def tr(Mx):
    s = Z
    for i in range(len(Mx)):
        s = s + Mx[i][i]
    return s


k3s = [k for k in REPS if DIMS[k] == 3]
g5i = A5.index(next(g for g in A5 if G['order'](g) == 5))
if tr(REPS[k3s[0]][g5i]).b <= 0:
    k3s = [k3s[1], k3s[0]]
k3 = k3s[0]

CHI = {'1': [tr(REPS['1'][gi]) for gi in range(60)]}
KRON = [np.kron(qmat(REPS[k3][gi]), qmat(REPS[k3][gi])) % P for gi in range(60)]
acc = np.zeros((9, 9), dtype=np.int64)
for gi in range(60):
    acc = (acc + KRON[gi]) % P
P1 = acc * pow(60, P - 2, P) % P

# rank-1 projector -> its range vector
nz = np.nonzero(P1[0])[0]
v = P1[0] * pow(int(P1[0, int(nz[0])]), P - 2, P) % P
sing = v.reshape(3, 3)
print('[probe] singlet 9-vector reshaped 3x3:')
print(sing)

B = np.zeros((3, 3), dtype=np.int64)
for gi in range(60):
    Rg = qmat(REPS[k3][gi])
    B = (B + Rg.T @ Rg) % P
print('[probe] invariant form sum R^T R:')
print(B)
Bp = np.zeros((3, 3), dtype=np.int64)
for gi in range(60):
    Rg = qmat(REPS[k3][gi])
    Bp = (Bp + Rg @ Rg.T) % P
print('[probe] sum R R^T:')
print(Bp)
# is B actually invariant?   R^T B R == B ?
bad = 0
for gi in range(60):
    Rg = qmat(REPS[k3][gi])
    if not np.array_equal((Rg.T @ B % P) @ Rg % P, B):
        bad += 1
print('[probe] invariance violations of B out of 60:', bad)
print('[probe] sing vs B proportional?',
      np.array_equal((sing * int(B[0, 0]) % P), (B * int(sing[0, 0]) % P)))
print('[probe] ratio test sing[0,0]/sing[0,1] vs B[0,0]/B[0,1]:')
print('   sing:', int(sing[0, 0]), int(sing[0, 1]), ' B:', int(B[0, 0]), int(B[0, 1]))
