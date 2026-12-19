#!/usr/bin/python3
# probe (no data): is the 3-isotypic projector of 3 (x) 3 the antisymmetriser?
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


def qmat(M):
    return np.array([[cv(M[i][j]) for j in range(len(M))] for i in range(len(M))], dtype=np.int64)


def tr(M):
    s = Z
    for i in range(len(M)):
        s = s + M[i][i]
    return s


k3s = [k for k in REPS if DIMS[k] == 3]
g5i = A5.index(next(g for g in A5 if G['order'](g) == 5))
if tr(REPS[k3s[0]][g5i]).b <= 0:
    k3s = [k3s[1], k3s[0]]
k3 = k3s[0]
CHI3 = [tr(REPS[k3][gi]) for gi in range(60)]
KR = [np.kron(qmat(REPS[k3][gi]), qmat(REPS[k3][gi])) % P for gi in range(60)]
P3 = np.zeros((9, 9), dtype=np.int64)
for gi in range(60):
    P3 = (P3 + (cv(CHI3[gi]) % P) * KR[gi]) % P
P3 = (P3 * (3 * pow(60, P - 2, P) % P)) % P

INV2 = pow(2, P - 2, P)
SW = np.zeros((9, 9), dtype=np.int64)
for i in range(3):
    for j in range(3):
        SW[i * 3 + j, j * 3 + i] = 1
ANTI = (np.eye(9, dtype=np.int64) - SW) * INV2 % P
SYM = (np.eye(9, dtype=np.int64) + SW) * INV2 % P
print('[probe] P3 == antisymmetriser ?', np.array_equal(P3 % P, ANTI))
print('[probe] P3 == symmetriser ?', np.array_equal(P3 % P, SYM))
print('[probe] ||P3 - ANTI|| entries nonzero:', int(np.count_nonzero((P3 - ANTI) % P)))
print('[probe] ||P3 - SYM|| entries nonzero:', int(np.count_nonzero((P3 - SYM) % P)))
print('[probe] P3 @ SYM == 0 ?', not np.any((P3 @ SYM) % P))
print('[probe] P3 @ ANTI == ANTI ?', np.array_equal((P3 @ ANTI) % P, ANTI % P))
print('[probe] first row of P3:', P3[0][:9])
print('[probe] first row of ANTI:', ANTI[0][:9])
