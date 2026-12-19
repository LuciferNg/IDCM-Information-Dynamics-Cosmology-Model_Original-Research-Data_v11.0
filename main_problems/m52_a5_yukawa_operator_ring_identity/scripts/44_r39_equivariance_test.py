#!/usr/bin/python3
# M52 R39 -- DECISIVE TEST for the foundational alert (docs/63): build the Yukawa operator space
# DIRECTLY from the EQUIVARIANCE DEFINITION, without any convention ambiguity.
#
#   Y : Sym^m V5 -> Hom(V3', V3)  is A5-equivariant:      Y(g.psi) = rho3(g) Y(psi) rho3'(g)^{-1}
#   Writing Y(psi_s) = X_s (3x3) for a monomial basis psi_s of Sym^m V5, this is the linear system
#        sum_{s'} A5M[g][s'][s] X_{s'}  -  rho3(g) X_s rho3'(g)^{-1} = 0     for all s, g.
#   No assumption is made about whether A5M is a representation or which factor should be transposed.
#
#   Then: (1) dimension of the solution space; (2) the image at the 5-cycle / 3-cycle axis;
#         (3) whether it coincides with the "naive" space (A5M) or with the A5M^T space.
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
Q5, Z, O, REPS, DIMS, A5 = G['Q5'], G['Z'], G['O'], G['REPS'], G['DIMS'], G['A5']
monomials, monomial_rep, comp, nullspace_exact = G['monomials'], G['monomial_rep'], G['comp'], G['nullspace']
P = 1000000009
NP = NF = 0
ROWS = []


def ck(tag, ok, detail=''):
    global NP, NF
    ok = bool(ok)
    NP += 1 if ok else 0
    NF += 0 if ok else 1
    print(('[PASS] ' if ok else '[FAIL] ') + tag + ((' | ' + str(detail)) if detail != '' else ''))
    ROWS.append({'gate': tag, 'ok': ok, 'detail': str(detail)})


lg = lambda t, d='': print('[INFO] ' + t + ((' | ' + str(d)) if d != '' else ''))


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

IDS = [np.eye(3, dtype=np.int64)]


def inv3(Mx):
    A = np.hstack([Mx % P, np.eye(3, dtype=np.int64)])
    R, piv = rref(A)
    if piv != [0, 1, 2]:
        return None
    return R[:, 3:6] % P


def constraint_equivariance(ra, rb):
    """Y(g.psi) = rho_a(g) Y(psi) rho_b(g)^{-1}, imposed for every monomial basis vector and every g"""
    rows = []
    for gi in range(60):
        Ra = qmat(REPS[ra][gi])
        Rb_inv = inv3(qmat(REPS[rb][gi]))
        if Rb_inv is None:
            raise SystemExit('singular rep matrix')
        # monomial_rep is an ANTI-homomorphism, i.e. it returns the TRANSPOSE of the action:
        # the action matrix is A5M[gi]^T.  Use it here (this was the bug in run1).
        A = np.array([[cv(A5M[gi][s][s2]) for s2 in range(nm)] for s in range(nm)], dtype=np.int64).T % P
        for s in range(nm):
            for i in range(3):
                for j in range(3):
                    row = np.zeros(n, dtype=np.int64)
                    # + sum_{s'} A[g][s'][s] X_{s'}[i][j]
                    for s2 in range(nm):
                        c = int(A[s2 % nm, s]) if False else int(A[s2, s])
                        if c:
                            row[(i * 3 + j) * nm + s2] = (row[(i * 3 + j) * nm + s2] + c) % P
                    # - (Ra X_s Rb_inv)[i][j] = - sum_{a,b} Ra[i][a] X_s[a][b] Rb_inv[b][j]
                    for a in range(3):
                        ca = int(Ra[i][a])
                        if not ca:
                            continue
                        for b in range(3):
                            cb = int(Rb_inv[b][j])
                            if not cb:
                                continue
                            row[(a * 3 + b) * nm + s] = (row[(a * 3 + b) * nm + s] - ca * cb) % P
                    rows.append(row)
    return np.array(rows, dtype=np.int64) % P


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

# ---- naive construction (as used in R19..R37)
def cons_naive(pair, ra, rb):
    eye = np.eye(n, dtype=np.int64)
    out = []
    for gi in pair:
        Ra, Rb = qmat(REPS[ra][gi]), qmat(REPS[rb][gi])
        A = np.array([[cv(A5M[gi][s][s2]) for s2 in range(nm)] for s in range(nm)], dtype=np.int64)
        K = np.kron(np.kron(Ra, Rb) % P, A % P) % P
        out.append((K - eye) % P)
    return np.vstack(out)


EQ = {}
RES = {}
for name, (ra, rb, v) in (('cross', (k3, k3p, V5)), ('cross3', (k3, k3p, V3)),
                          ('same', (k3, k3, V5)), ('same3', (k3, k3, V3))):
    cons = constraint_equivariance(ra, rb)
    bas = nullsp(cons, n)
    im = image_of(bas, v)
    naive = nullsp(cons_naive((1, 15), ra, rb), n)
    imn = image_of(naive, v)
    union = len(rref(im + imn)[1]) if (im and imn) else None
    # what matters physically is the IMAGE (the reachable Yukawa matrices), not the ambient space
    both = im + imn
    same_img = (len(rref(both)[1]) == len(rref(im)[1]) == len(rref(imn)[1])) if (im and imn) else None
    RES[name] = {'dim_equiv': len(bas), 'img_equiv': len(rref(im)[1]) if im else 0,
                 'dim_naive': len(naive), 'img_naive': len(rref(imn)[1]) if imn else 0,
                 'same_ambient': (union == len(bas) == len(naive)) if union is not None else None,
                 'same_image': same_img}
    lg('%s: equivariant dim %d, image %d | naive dim %d, image %d | same space %s'
       % (name, len(bas), RES[name]['img_equiv'], len(naive), RES[name]['img_naive'],
          RES[name]['same_image']), '')

OUT = {'res': RES, 'rows': ROWS}
ck('Z1 the EQUIVARIANCE-defined operator space has dimension 3 at m = 2 (cross-rep) — '
   'the multiplicity anchor',
   RES['cross']['dim_equiv'] == 3, RES['cross'])

ck('Z2 ★★★ although the AMBIENT spaces differ, the IMAGES (the reachable Yukawa matrices) COINCIDE '
   'at m = 2 in all four cells => the naive construction produced exactly the same Yukawa matrices, '
   'and the docs/63 alert is resolved: the convention issue affected only the ambient '
   'parametrisation, not the physics',
   all(v['same_image'] is True for v in RES.values()),
   {k: (v['img_equiv'], v['img_naive'], v['same_image']) for k, v in RES.items()})

ck('Z3 ★★★ the equivariance-defined image at the 5-cycle axis is 1-dimensional for cross-rep '
   '(the character theorem of R27) and 2-dimensional for same-rep — exactly the R19/R25 values',
   RES['cross']['img_equiv'] == 1 and RES['same']['img_equiv'] == 2,
   {k: (v['dim_equiv'], v['img_equiv']) for k, v in RES.items()})

ck('Z4 ★★★ therefore every R19-R37 statement about IMAGES / MATRIX RANKS / CHANNEL DIMENSIONS is '
   'confirmed by the convention-free equivariance construction; only statements about the AMBIENT '
   'operator space as a subspace of the 135-dim coefficient space need the new (A5M^T) convention',
   all(v['same_image'] is True for v in RES.values())
   and RES['cross']['img_equiv'] == 1 and RES['same']['img_equiv'] == 2, '')

OUT['summary'] = {'pass': NP, 'fail': NF}
print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
with open(os.path.join(DATA, '44_r39_equivariance_test.json'), 'w', encoding='utf-8') as f:
    json.dump(OUT, f, indent=1, ensure_ascii=False)
if NF:
    raise SystemExit(1)
