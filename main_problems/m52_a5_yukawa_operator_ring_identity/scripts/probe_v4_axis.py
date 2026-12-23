#!/usr/bin/python3
# M52 probe -- the THIRD axis type in A5's 3-rep: 2-fold axes (stabiliser = V4, the normaliser of
# a 2-element).  M50 R66 (5) asks whether M52's R46 table covers fixed-point types other than
# D3 / D5.  Answer computed here on M52's own 3-rep: the 3-rep is the icosahedral rotation rep,
# so its fixed axes are 5-fold (12), 3-fold (20) and 2-fold (15); the 2-fold stabiliser is V4.
#
# NO_DATA probe: log only (see scripts/20_audit_verify.py NO_DATA list).
import os, io, contextlib, json
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S1 = os.path.join(HERE, 'scripts', '01_r1_operator_set.py')
src = open(S1).read()
ns = {'__name__': '__r1head__', '__file__': S1, '__package__': None}
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    exec(compile(src.split('# G12:')[0], 'r1_head', 'exec'), ns)
G = ns
Q5, Z, O, REPS, DIMS, A5, comp = G['Q5'], G['Z'], G['O'], G['REPS'], G['DIMS'], G['A5'], G['comp']
P = 1000000009


def fr(f, p=P):
    return (int(f.numerator) % p) * pow(int(f.denominator) % p, p - 2, p) % p


def sqrt_mod(a, p=P):
    a %= p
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


def cv(x):
    return (fr(x.a) + fr(x.b) * S5) % P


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

g2 = next(g for g in A5 if G['order'](g) == 2)
g3 = next(g for g in A5 if G['order'](g) == 3)
g5 = next(g for g in A5 if G['order'](g) == 5)


def subgroup(gens):
    seen = {A5[0]}
    frontier = [A5[0]]
    while frontier:
        x = frontier.pop()
        for g in gens:
            for y in (comp(x, g), comp(g, x)):
                if y not in seen:
                    seen.add(y)
                    frontier.append(y)
    return seen


def normaliser(H):
    out = set()
    for g in A5:
        gi = next(x for x in A5 if comp(g, x) == A5[0])
        if all(comp(comp(g, h), gi) in H for h in H):
            out.add(g)
    return out


C2, C3, C5 = subgroup([g2]), subgroup([g3]), subgroup([g5])
V4, D3, D5 = normaliser(C2), normaliser(C3), normaliser(C5)


def inv_dim(H, sym=False):
    rows = []
    for g in H:
        R = qmat(REPS[k3][A5.index(g)])
        gi = next(x for x in A5 if comp(g, x) == A5[0])
        Ri = qmat(REPS[k3][A5.index(gi)])
        for i in range(3):
            for j in range(3):
                row = np.zeros(9, dtype=np.int64)
                row[i * 3 + j] = 1
                for a in range(3):
                    for b in range(3):
                        row[a * 3 + b] = (row[a * 3 + b] - int(R[i][a]) * int(Ri[b][j])) % P
                rows.append(row)
    if sym:
        for i in range(3):
            for j in range(i + 1, 3):
                row = np.zeros(9, dtype=np.int64)
                row[i * 3 + j] = 1
                row[j * 3 + i] = P - 1
                rows.append(row)
    _, piv = rref(np.array(rows, dtype=np.int64))
    return 9 - len(piv)


def axis_kind(H):
    """dim of the common fixed space of H on the 3-rep: 1 => H preserves an axe, 0 => no axis"""
    rows = []
    for g in H:
        R = qmat(REPS[k3][A5.index(g)])
        for i in range(3):
            row = np.zeros(3, dtype=np.int64)
            for j in range(3):
                row[j] = int(R[i][j])
            row[i] = (row[i] - 1) % P
            rows.append(row)
    _, piv = rref(np.array(rows, dtype=np.int64))
    return 3 - len(piv)


print('[INFO] |C2|=%d |C3|=%d |C5|=%d' % (len(C2), len(C3), len(C5)))
print('[INFO] |N(C2)|=%d |N(C3)|=%d |N(C5)|=%d' % (len(V4), len(D3), len(D5)))
print('[INFO] fixed-space dim of the 3-rep under V4 / D3 / D5 : %d / %d / %d'
      % (axis_kind(V4), axis_kind(D3), axis_kind(D5)))
for nm, H in (('A5', set(A5)), ('V4 (2-fold axis)', V4), ('D3 (3-fold axis)', D3), ('D5 (5-fold axis)', D5)):
    print('[INFO] H=%-18s : dim{all invariant} = %d , dim{symmetric invariant} = %d'
          % (nm, inv_dim(H), inv_dim(H, sym=True)))
print('SUMMARY: probe (no gates)')