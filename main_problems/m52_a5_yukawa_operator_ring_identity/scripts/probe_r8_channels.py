#!/usr/bin/python3
# probe: why do the 5x5 channel dims come out as (0,1,10)?
import os, io, contextlib
HERE = os.path.dirname(os.path.abspath(__file__))
S1 = os.path.join(HERE, '01_r1_operator_set.py')
src = open(S1).read()
ns = {'__name__': '__r1head__', '__file__': S1, '__package__': None}
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    exec(compile(src.split('# G12:')[0], 'r1_head', 'exec'), ns)
G = ns
Q5, Z, O, qstr = G['Q5'], G['Z'], G['O'], G['qstr']
rank, nullspace = G['rank'], G['nullspace']
A5, REPS, DIMS = G['A5'], G['REPS'], G['DIMS']
N = 60
INV = [A5.index(G['pinv'](A5[g])) for g in range(N)]
k5 = '5'
k1, k3 = '1', '3'


def trace(M):
    s = Z
    for i in range(len(M)):
        s = s + M[i][i]
    return s


def kron(A, B):
    da, db = len(A), len(B)
    out = [[Z for _ in range(da * db)] for _ in range(da * db)]
    for i in range(da):
        for j in range(da):
            a = A[i][j]
            if a.is_zero():
                continue
            for kk in range(db):
                for ll in range(db):
                    out[i * db + kk][j * db + ll] = out[i * db + kk][j * db + ll] + a * B[kk][ll]
    return out


def proj(kr, d, dagger=False):
    D = d * d
    acc = [[Z for _ in range(D)] for _ in range(D)]
    for g in range(N):
        Kg = kron(REPS[k5][g], REPS[k5][g])
        c = trace(REPS[kr][INV[g] if dagger else g])
        for a in range(D):
            for b in range(D):
                if not Kg[a][b].is_zero():
                    acc[a][b] = acc[a][b] + c * Kg[a][b]
    dr = Q5(DIMS[kr])
    for a in range(D):
        for b in range(D):
            acc[a][b] = acc[a][b] * dr / Q5(N)
    return acc


def matmul(A, B):
    n = len(A)
    return [[sum((A[i][k] * B[k][j] for k in range(n)), Z) for j in range(n)] for i in range(n)]


for name, kr in (('trivial', k1), ('3', k3), ('5', k5)):
    P = proj(kr, 5)
    P2 = matmul(P, P)
    idem = all(P2[i][j] == P[i][j] for i in range(25) for j in range(25))
    rP = rank(P)
    rPI = rank([[P[i][j] - (O if i == j else Z) for j in range(25)] for i in range(25)])
    ns_P = len(nullspace([[P[i][j] for j in range(25)] for i in range(25)]))
    ns_PI = len(nullspace([[P[i][j] - (O if i == j else Z) for j in range(25)] for i in range(25)]))
    print('%-8s rank(P)=%d  rank(P-1)=%d  idempotent=%s  nullity(P)=%d  nullity(P-1)=%d'
          % (name, rP, rPI, idem, ns_P, ns_PI))
    P = proj(kr, 5, dagger=True)
    rP = rank(P)
    ns_PI = len(nullspace([[P[i][j] - (O if i == j else Z) for j in range(25)] for i in range(25)]))
    print('   dagger-chi: rank(P)=%d  nullity(P-1)=%d' % (rP, ns_PI))
