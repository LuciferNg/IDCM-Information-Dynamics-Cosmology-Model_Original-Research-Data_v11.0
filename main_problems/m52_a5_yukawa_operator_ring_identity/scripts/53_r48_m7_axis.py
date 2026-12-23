#!/usr/bin/python3
# M52 R48 (MA4) -- MA4: does the AXIS image subspace stay degree-independent at m = 7?
#
# R43 established m = 2..6 (canonical rref identical across all five degrees).
# Here: m = 7 (space dim 52 for n = 1 in both sectors; nm = 330 monomials, 2970 unknowns).
# Convention: equivariance form Y(g.psi_s) = rho_a(g) Y(psi_s) rho_b(g)^{-1} for the two
# generators (1, 15), transposed monomial action (docs/63).  Compared with the m = 2 subspace
# rebuilt in the same run (canonical rref, identical coordinate ordering).
import os, json, io, contextlib, sys, time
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
monomials, monomial_rep, nullspace_exact = G['monomials'], G['monomial_rep'], G['nullspace']
P = 1000000009
NP = NF = 0
ROWS = []


def ck(tag, ok, detail=''):
    global NP, NF
    ok = bool(ok)
    NP += 1 if ok else 0
    NF += 0 if ok else 1
    print(('[PASS] ' if ok else '[FAIL] ') + tag + ((' | ' + str(detail)) if detail != '' else ''), flush=True)
    ROWS.append({'gate': tag, 'ok': ok, 'detail': str(detail)})


def lg(tag, d=''):
    print('[INFO] ' + tag + ((' | ' + str(d)) if d != '' else ''), flush=True)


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


def fixvec(gi):
    rr = []
    for r in range(5):
        row = list(REPS[k5][gi][r])
        row[r] = row[r] - O
        rr.append(row)
    return nullspace_exact(rr)[0]


V5 = [cv(x) for x in fixvec(g5i)]


def inv3(Mx):
    A = np.hstack([Mx % P, np.eye(3, dtype=np.int64)])
    R, piv = rref(A)
    if piv != [0, 1, 2]:
        return None
    return R[:, 3:6] % P


def build(ra, rb, mm):
    mons = monomials(5, mm)
    nm = len(mons)
    A5M = monomial_rep(REPS[k5], 5, mm, mons)
    n = 9 * nm
    rows = []
    for gi in (1, 15):
        Ra = qmat(REPS[ra][gi])
        Rb_inv = inv3(qmat(REPS[rb][gi]))
        A = np.array([[cv(A5M[gi][s][s2]) for s2 in range(nm)] for s in range(nm)],
                     dtype=np.int64).T % P
        for s in range(nm):
            for i in range(3):
                for j in range(3):
                    row = np.zeros(n, dtype=np.int64)
                    col = (i * 3 + j) * nm
                    for s2 in range(nm):
                        c = int(A[s2, s])
                        if c:
                            row[col + s2] = (row[col + s2] + c) % P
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
    return rows, mons, nm, n


def eval_at(bas, v, mons, nm):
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
                base = (i * 3 + j) * nm
                for si in range(nm):
                    c = int(vec[base + si])
                    if c and mv[si]:
                        s = (s + c * mv[si]) % P
                Mx[i * 3 + j] = s % P
        ops.append([int(x) for x in Mx])
    return ops


def run(mm, ra, rb):
    t0 = time.time()
    rows, mons, nm, n = build(ra, rb, mm)
    cons = np.array(rows, dtype=np.int64) % P
    del rows
    lg('m=%d : built %dx%d constraint' % (mm, cons.shape[0], cons.shape[1]))
    bas = nullsp(cons, n)
    del cons
    lg('m=%d : space dim %d' % (mm, len(bas)))
    im = eval_at(bas, V5, mons, nm)
    R, piv = rref([list(x) for x in im])
    dim = len(piv)
    lg('m=%d : axis image dim %d' % (mm, dim))
    return {'space': len(bas), 'image_dim': dim,
            'basis': [list(map(int, r)) for r in R[:dim]]}


RES = {}
for name, (ra, rb) in {'cross/5': (k3, k3p), 'same/5': (k3, k3)}.items():
    lg('=' * 20, name)
    base = run(2, ra, rb)
    big = run(7, ra, rb)
    RES[name] = {'m2': base, 'm7': big}
    ck('Z1 %s : space dimension at m = 7 is %d (R41 closed form for n=1, m=7 gives %d)'
       % (name, big['space'], 52), big['space'] == 52, big['space'])
    ck('Z2 ★★ %s : the axis image subspace at m = 7 is EXACTLY the m = 2 subspace '
       '(canonical rref identical), dim %d' % (name, big['image_dim']),
       big['basis'] == base['basis'], {'dim_m2': base['image_dim'], 'dim_m7': big['image_dim']})
    ck('Z3 %s : image dimension is degree-independent (m=2 vs m=7): %d vs %d'
       % (name, base['image_dim'], big['image_dim']),
       base['image_dim'] == big['image_dim'], base['image_dim'])

OUT = {'results': {k: {'space_m7': v['m7']['space'], 'image_dim_m2': v['m2']['image_dim'],
                       'image_dim_m7': v['m7']['image_dim'],
                       'same_subspace': v['m7']['basis'] == v['m2']['basis']} for k, v in RES.items()},
       'rows': ROWS}
OUT['summary'] = {'pass': NP, 'fail': NF}
print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
with open(os.path.join(DATA, '53_r48_m7_axis.json'), 'w', encoding='utf-8') as f:
    json.dump(OUT, f, indent=1, ensure_ascii=False)
if NF:
    raise SystemExit(1)
