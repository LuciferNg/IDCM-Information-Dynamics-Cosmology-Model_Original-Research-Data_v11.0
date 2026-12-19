#!/usr/bin/python3
# M52 R24 -- closed forms of ALL axis images (sectors x axes), m = 2,3:
#   the mod-p image bases are reconstructed as exact elements of q(sqrt5) with small height.
#   Purpose: expose the structural pattern behind the 5-cycle collapse (M0 = -phi^{+-2} pairs)
#            instead of guessing an ansatz.
import os, json, io, contextlib
from fractions import Fraction as F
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
Q5, Z, O, qstr = G['Q5'], G['Z'], G['O'], G['qstr']
A5, REPS, DIMS = G['A5'], G['REPS'], G['DIMS']
monomials, monomial_rep, nullspace_exact = G['monomials'], G['monomial_rep'], G['nullspace']

NP = NF = 0
ROWS = []
OUT = {}
P = 1000000009


def ck(tag, ok, detail=''):
    global NP, NF
    ok = bool(ok)
    NP += 1 if ok else 0
    NF += 0 if ok else 1
    print(('[PASS] ' if ok else '[FAIL] ') + tag + ((' | ' + str(detail)) if detail != '' else ''))
    ROWS.append({'gate': tag, 'ok': ok, 'detail': str(detail)})


lg = lambda t, d='': print('[INFO] ' + t + ((' | ' + str(d)) if d != '' else ''))
ck('R0 machinery reproduction (head of 01_r1 silent)',
   buf.getvalue().count('[PASS]') == 40 and buf.getvalue().count('[FAIL]') == 2, '')


def fr(f, p=P):
    return (int(f.numerator) % p) * pow(int(f.denominator) % p, p - 2, p) % p


def sqrt_mod(a, p=P):
    a %= p
    if a == 0:
        return 0
    if pow(a, (p - 1) // 2, p) != 1:
        return None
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


def rref_mod(M, p=P):
    M = np.array(M, dtype=np.int64) % p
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
            M[msk] = (M[msk] - np.outer(fac[msk], M[r])) % p
        piv.append(c)
        r += 1
    return M, piv


def nullspace_mod(M, ncols, p=P):
    R, piv = rref_mod(M, p)
    ps = set(piv)
    out = []
    for f in range(ncols):
        if f in ps:
            continue
        v = np.zeros(ncols, dtype=np.int64)
        v[f] = 1
        for i, c in enumerate(piv):
            v[c] = (-R[i, f]) % p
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


def fix_basis_5(gi):
    rr = []
    for r in range(5):
        row = list(REPS[k5][gi][r])
        row[r] = row[r] - O
        rr.append(row)
    return nullspace_exact(rr)


V5FIX = fix_basis_5(g5i)[0]
V3FIX = fix_basis_5(g3i)[0]

# ---------------------------------------------------------------- reconstruction in q(sqrt5)
DENS = (1, 2, 3, 4, 5, 6, 8, 10, 12, 24)
LIM = 240


RECON = {}
for den in DENS:
    inv = pow(den, P - 2, P)
    for kb in range(-LIM, LIM + 1):
        bb = kb * inv % P
        base = bb * S5 % P
        for ka in range(-LIM, LIM + 1):
            val = (ka * inv + base) % P
            if val not in RECON:
                RECON[val] = (F(ka, den), F(kb, den))


def recon(val):
    """find a + b*sqrt5 = val (mod P) with a,b rationals of small height (table lookup)"""
    return RECON.get(int(val) % P, (None, None))


def fmt(ab):
    a, b = ab
    if a is None:
        return '?'
    parts = []
    if a != 0:
        parts.append(str(a))
    if b != 0:
        parts.append(('%s*sqrt5' % b) if abs(b) != 1 else ('sqrt5' if b > 0 else '-sqrt5'))
    if not parts:
        return '0'
    return ' + '.join(parts).replace('+ -', '- ')


def build_constraint(m, ra, rb, sym):
    mons = monomials(5, m)
    nm = len(mons)
    A5M = monomial_rep(REPS[k5], 5, m, mons)
    n = 9 * nm
    eye = np.eye(n, dtype=np.int64)
    out = []
    for gi in (1, 15):
        A = np.array([[cv(A5M[gi][s][s2]) for s2 in range(nm)] for s in range(nm)], dtype=np.int64)
        Ra, Rb = qmat(REPS[ra][gi]), qmat(REPS[rb][gi])
        K = np.kron(np.kron(Ra, Rb) % P, A) % P
        out.append((K - eye) % P)
    cons = np.vstack(out)
    if sym:
        extra = []
        for i in range(3):
            for j in range(i + 1, 3):
                for s in range(nm):
                    row = np.zeros(n, dtype=np.int64)
                    row[(i * 3 + j) * nm + s] = 1
                    row[(j * 3 + i) * nm + s] = P - 1
                    extra.append(row)
        cons = np.vstack([cons, np.array(extra, dtype=np.int64)])
    return cons, mons, nm


def eval_ops(basis, mons, nm, v):
    mv = []
    for si in range(nm):
        t = 1
        for idx in range(5):
            for _ in range(mons[si][idx]):
                t = t * v[idx] % P
        mv.append(t)
    ops = []
    for vec in basis:
        M = np.zeros((3, 3), dtype=np.int64)
        for i in range(3):
            for j in range(3):
                s = 0
                for si in range(nm):
                    c = int(vec[(i * 3 + j) * nm + si])
                    if c and mv[si]:
                        s = (s + c * mv[si]) % P
                M[i, j] = s % P
        ops.append(M)
    return ops


def image_basis(ops):
    R, piv = rref_mod([list(M.reshape(-1)) for M in ops])
    img = []
    for i in range(len(piv)):
        M = np.zeros((3, 3), dtype=np.int64)
        for idx in range(9):
            M[idx // 3, idx % 3] = int(R[i][idx]) % P
        img.append(M)
    return img


SECTS = (('cross', k3, k3p, False), ('same', k3, k3, False), ('majorana', k3, k3, True))
RES = {}
ALL_RECON = True
for name, ra, rb, sym in SECTS:
    for m in (2, 3):
        cons, mons, nm = build_constraint(m, ra, rb, sym)
        basis = nullspace_mod(cons, 9 * nm)
        for pt, vec5 in (('fix5cycle', V5FIX), ('fix3cycle', V3FIX)):
            img = image_basis(eval_ops(basis, mons, nm, [cv(x) for x in vec5]))
            mats = []
            for M in img:
                MM = []
                for i in range(3):
                    row = []
                    for j in range(3):
                        a, b = recon(int(M[i][j]) % P)
                        if a is None:
                            ALL_RECON = False
                        row.append(fmt((a, b)))
                    MM.append(row)
                mats.append(MM)
            RES['%s/m%d/%s' % (name, m, pt)] = {'dim': len(img), 'matrices': mats}
        lg('%s m=%d' % (name, m),
           {pt: RES['%s/m%d/%s' % (name, m, pt)]['dim'] for pt in ('fix5cycle', 'fix3cycle')})

OUT['closed_forms'] = RES

# print the reconstructed matrices (compact)
for k in sorted(RES):
    lg(k, 'dim=%d' % RES[k]['dim'])
    for MM in RES[k]['matrices']:
        print('      ' + ' | '.join('[%s, %s, %s]' % tuple(r) for r in MM))

ck('G1 every entry of every axis image reconstructs in q(sqrt5) with denominator in {1,2,3,4,5,6,8,10,12,24} '
   'and |numerator| <= 240 => the axis images are GOLDEN-RATIONAL', ALL_RECON, '')

M0_5 = RES['cross/m2/fix5cycle']['matrices'][0]
ck('G2 cross x 5-cycle at m=2 reproduces M0 = (1, -1/phi^2, 1)^T (1, -phi^2, 1) '
   '(phi^2 = 3/2 + 1/2 sqrt5, so -phi^2 = -3/2 - 1/2 sqrt5)',
   M0_5[0] == ['1', '-3/2 + -1/2*sqrt5', '1'] or M0_5[0] == ['1', '-3/2 - 1/2*sqrt5', '1'],
   M0_5)

ck('G3 same-rep and Majorana axis images are 2-dimensional at BOTH axes (m=2,3)',
   all(RES['%s/m%d/%s' % (s, m, pt)]['dim'] == 2 for s in ('same', 'majorana')
       for m in (2, 3) for pt in ('fix5cycle', 'fix3cycle')),
   {s: {m: {pt: RES['%s/m%d/%s' % (s, m, pt)]['dim'] for pt in ('fix5cycle', 'fix3cycle')}
          for m in (2, 3)} for s in ('same', 'majorana')})

ck('G4 cross-rep at the 3-cycle line is 2-dimensional (the collapse is 5-cycle specific)',
   all(RES['cross/m%d/fix3cycle' % m]['dim'] == 2 for m in (2, 3)),
   {m: RES['cross/m%d/fix3cycle' % m]['dim'] for m in (2, 3)})

print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
OUT['rows'] = ROWS
OUT['summary'] = {'pass': NP, 'fail': NF}
with open(os.path.join(DATA, '29_r24_closed_forms.json'), 'w') as f:
    json.dump(OUT, f, indent=1, ensure_ascii=False)
if NF:
    raise SystemExit(1)
