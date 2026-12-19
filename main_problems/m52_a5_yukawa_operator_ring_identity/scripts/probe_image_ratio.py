#!/usr/bin/python3
# probe (no data): what exactly is the same-rep 1-channel image matrix?  Express it as a*I + b*J,
# compute b/a mod p, and compare against candidate invariants (B, B^-1, and the singlet state).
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
IMG = np.array([[487299092, 878175236, 878175236],
                [878175236, 487299092, 878175236],
                [878175236, 878175236, 487299092]], dtype=np.int64) % P
a = (int(IMG[0, 0]) - int(IMG[0, 1])) % P     # I coefficient
b = int(IMG[0, 1])                            # J coefficient
print('[probe] image = a*I + b*J with a =', a, ' b =', b)
ratio = b * pow(a, P - 2, P) % P
print('[probe] b/a mod p =', ratio)
cands = {'1/3': 1 * pow(3, P - 2, P) % P, '-1/3': (P - pow(3, P - 2, P)) % P,
         '1': 1, '-1': P - 1, '2': 2, '3': 3}
for k, v in cands.items():
    print('   %-6s = %d  match=%s' % (k, v, v == ratio))
B = np.zeros((3, 3), dtype=np.int64)
for gi in range(60):
    Rg = qmat(REPS[k3][gi])
    B = (B + Rg.T @ Rg) % P
aB = (int(B[0, 0]) - int(B[0, 1])) % P
bB = int(B[0, 1])
print('[probe] B = %d*I + %d*J ; b/a = %d' % (aB, bB, bB * pow(aB, P - 2, P) % P))
print('[probe] image proportional to B ?', ratio == bB * pow(aB, P - 2, P) % P)
# trace of the image and of B
print('[probe] tr(image) =', int(np.trace(IMG)) % P, ' tr(B) =', int(np.trace(B)) % P)
