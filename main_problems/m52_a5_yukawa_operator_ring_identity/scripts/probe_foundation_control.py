#!/usr/bin/python3
# probe (no data) -- FOUNDATION CONTROL: the invariant-space constraint mixes REPS (a homomorphism)
# with monomial_rep (which the previous probe shows is an ANTI-homomorphism:
#   A5M[comp(g,h)] = A5M[h] @ A5M[g], 0 failures in reverse order).
# Therefore K_g = Ra(g) (x) Rb(g) (x) A5M(g) is NOT a representation.  The true representation is
#   K'_g = Ra(g) (x) Rb(g) (x) A5M(g)^T         (since (A5M^T)(gh) = A5M(g)^T A5M(h)^T).
# This probe compares the two constructions at m = 2 for all six cells: dimensions and images.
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
monomials, monomial_rep, comp, nullspace_exact = G['monomials'], G['monomial_rep'], G['comp'], G['nullspace']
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
g3i = A5.index(next(g for g in A5 if G['order'](g) == 3))

M_ = 2
mons = monomials(5, M_)
nm = len(mons)
A5M = monomial_rep(REPS[k5], 5, M_, mons)
n = 9 * nm


def Amat(gi, transposed=False):
    A = np.array([[cv(A5M[gi][s][s2]) for s2 in range(nm)] for s in range(nm)], dtype=np.int64)
    return (A.T % P) if transposed else (A % P)


def cons(pair, ra, rb, transposed):
    eye = np.eye(n, dtype=np.int64)
    out = []
    for gi in pair:
        Ra, Rb = qmat(REPS[ra][gi]), qmat(REPS[rb][gi])
        K = np.kron(np.kron(Ra, Rb) % P, Amat(gi, transposed)) % P
        out.append((K - eye) % P)
    return np.vstack(out)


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


def fixvec(gi):
    rr = []
    for r in range(5):
        row = list(REPS[k5][gi][r])
        row[r] = row[r] - O
        rr.append(row)
    return nullspace_exact(rr)[0]


V5 = [cv(x) for x in fixvec(g5i)]
V3 = [cv(x) for x in fixvec(g3i)]

CELLS = {'cross/5': (k3, k3p, V5), 'same/5': (k3, k3, V5), 'cross/3': (k3, k3p, V3),
         'same/3': (k3, k3, V3)}

print('[probe] cell | dim(naive=A5M) | dim(corrected=A5M^T) | img dim naive | img dim corrected | same subspace?')
for name, (ra, rb, v) in CELLS.items():
    b1 = nullsp(cons((1, 15), ra, rb, False), n)
    b2 = nullsp(cons((1, 15), ra, rb, True), n)
    i1 = image_of(b1, v)
    i2 = image_of(b2, v)
    r1 = len(rref(i1)[1]) if i1 else 0
    r2 = len(rref(i2)[1]) if i2 else 0
    union = len(rref(i1 + i2)[1]) if (i1 and i2) else None
    print('[probe] %-9s | %3d | %3d | %2d | %2d | %s' % (name, len(b1), len(b2), r1, r2,
                                                          'YES' if (union is not None and union == r1 == r2) else ('no (union %s)' % union)))

# also: is the corrected operator space actually A5-invariant?  test one vector under all 60
b2 = nullsp(cons((1, 15), k3, k3p, True), n)
x = b2[0]


def mv(M, v, p=P):
    out = np.zeros(M.shape[0], dtype=np.int64)
    for j in range(M.shape[1]):
        cj = int(v[j]) % p
        if cj:
            out = (out + (M[:, j] * cj) % p) % p
    return out % p


bad = []
for gi in range(60):
    Ra, Rb = qmat(REPS[k3][gi]), qmat(REPS[k3p][gi])
    K = np.kron(np.kron(Ra, Rb) % P, Amat(gi, True)) % P
    if not np.array_equal(mv(K, x), x % P):
        bad.append(gi)
print('[probe] corrected space: group elements failing invariance on one vector:', bad[:6], 'count', len(bad))

b1 = nullsp(cons((1, 15), k3, k3p, False), n)
x1 = b1[0]
bad1 = []
for gi in range(60):
    Ra, Rb = qmat(REPS[k3][gi]), qmat(REPS[k3p][gi])
    K = np.kron(np.kron(Ra, Rb) % P, Amat(gi, False)) % P
    if not np.array_equal(mv(K, x1), x1 % P):
        bad1.append(gi)
print('[probe] naive space:    group elements failing invariance on one vector:', bad1[:6], 'count', len(bad1))

# ---- (d) the CONTRAGREDIENT construction: coefficients of (V3 (x) V3' (x) Sym^m 5)^* transform by
#          the inverse-transpose in every factor.   B := A5M^T is a homomorphism, so B(g^-1) is a rep.
def inverse_rep(gi, ra):
    R = qmat(REPS[ra][gi])
    A = np.hstack([R % P, np.eye(3, dtype=np.int64)])
    Mx, piv = rref(A)
    if piv != [0, 1, 2]:
        return None
    return Mx[:, 3:6] % P


def inv_index(gi):
    gi_inv = A5.index(next(g for g in A5 if comp(A5[gi], g) == A5[0]))
    return gi_inv


def cons_contra(ra, rb):
    eye = np.eye(n, dtype=np.int64)
    out = []
    for gi in (1, 15):
        Rai = inverse_rep(gi, ra).T % P          # (rho(g)^-1)^T
        Rbi = inverse_rep(gi, rb).T % P
        Bg = Amat(inv_index(gi), True)           # B(g^-1) = A5M(g^-1)^T
        K = np.kron(np.kron(Rai, Rbi) % P, Bg) % P
        out.append((K - eye) % P)
    return np.vstack(out)


def rep_contra(gi, ra, rb):
    Rai = inverse_rep(gi, ra).T % P
    Rbi = inverse_rep(gi, rb).T % P
    Bg = Amat(inv_index(gi), True)
    return np.kron(np.kron(Rai, Rbi) % P, Bg) % P


print()
print('[probe] ---- contragredient construction ----')
for name, (ra, rb, v) in CELLS.items():
    b = nullsp(cons_contra(ra, rb), n)
    i = image_of(b, v)
    print('[probe] %-9s dim %d, image dim %d' % (name, len(b), len(rref(i)[1]) if i else 0))

# invariance of the contragredient space under all 60
b = nullsp(cons_contra(k3, k3p), n)
x = b[0]
badc = []
for gi in range(60):
    K = rep_contra(gi, k3, k3p)
    if not np.array_equal(mv(K, x), x % P):
        badc.append(gi)
print('[probe] contragredient space: invariance failures over 60 elements:', badc[:6], 'count', len(badc))

# ---- (e) RESOLUTION TEST: A5M is an anti-homomorphism, so g -> A5M(g^-1) IS a homomorphism.
#      The naive constraint uses A5M(g1), A5M(g15); for a finite group the +1 eigenspace of A5M(g)
#      equals that of A5M(g^-1), so the naive space should be invariant under the TRUE rep
#          K3_g = Ra(g) (x) Rb(g) (x) A5M(g^-1).
def rep_true(gi, ra, rb):
    Ra, Rb = qmat(REPS[ra][gi]), qmat(REPS[rb][gi])
    return np.kron(np.kron(Ra, Rb) % P, Amat(inv_index(gi), False)) % P


for cell, (ra, rb, v) in CELLS.items():
    b = nullsp(cons((1, 15), ra, rb, False), n)
    badX = []
    for gi in range(60):
        K = rep_true(gi, ra, rb)
        for x in b:
            if not np.array_equal(mv(K, x), x % P):
                badX.append(gi)
                break
    print('[probe] (e) %-9s naive space invariant under K3_g = Ra Rb A5M(g^-1)? failures = %d' % (cell, len(badX)))
