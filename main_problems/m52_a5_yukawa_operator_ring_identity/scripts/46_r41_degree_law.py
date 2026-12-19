#!/usr/bin/python3
# M52 R41 (MA5) -- degree >= 3 condensate law, computed EXACTLY from characters alone.
#
# The operator-space dimension is a pure group-theoretic multiplicity:
#     dim_same(n,m)  = < 1 + chi_3 + chi_5 , h_m >      (Sym^m of n copies of the 5-plet)
#     dim_cross(n,m) = < chi_4 + chi_5      , h_m >
#     dim_maj(n,m)   = < 1 + chi_5          , h_m >
# where h_m is the complete homogeneous symmetric polynomial in the n*5 eigenvalues of the
# flavon representation.  Everything is done in Q(zeta_15) exactly, so the answer is independent
# of the invariant-space machinery (and therefore of the docs/63 convention question).
import os, json
import sympy as sp
from sympy import Rational, Integer, Poly, symbols, cyclotomic_poly, rem, expand

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, 'data')
NP = NF = 0
ROWS = []
t = symbols('t')


def ck(tag, ok, detail=''):
    global NP, NF
    ok = bool(ok)
    NP += 1 if ok else 0
    NF += 0 if ok else 1
    print(('[PASS] ' if ok else '[FAIL] ') + tag + ((' | ' + str(detail)) if detail != '' else ''))
    ROWS.append({'gate': tag, 'ok': ok, 'detail': str(detail)})


def lg(tag, d=''):
    print('[INFO] ' + tag + ((' | ' + str(d)) if d != '' else ''))


PHI15 = Poly(cyclotomic_poly(15, t), t)


def red(e):
    """reduce a polynomial in t modulo the 15-th cyclotomic polynomial"""
    e = sp.expand(e)
    p = Poly(e, t)
    return rem(p, PHI15, t).as_expr()


# ---- eigenvalues of the 5-plet at each conjugacy class of A5, as powers of zeta_15 --------
# class: (size, chi_3, chi_4, chi_5, eigenvalue multiset)
z3 = t ** 5          # zeta_3
z5 = t ** 3          # zeta_5
SQRT5 = 1 + 2 * (z5 + z5 ** 4)      # sqrt5 = 1 + 2(zeta5 + zeta5^-1)
PHI = (1 + SQRT5) / 2               # golden ratio

CLASSES = [
    ('1A', 1, Integer(3), Integer(4), Integer(5),
     [Integer(1)] * 5),
    ('2A', 15, Integer(-1), Integer(0), Integer(1),
     [Integer(1), Integer(1), Integer(1), Integer(-1), Integer(-1)]),
    ('3A', 20, Integer(0), Integer(1), Integer(-1),
     [Integer(1), z3, z3 ** 2, z3, z3 ** 2]),
    ('5A', 12, PHI, Integer(-1), Integer(0),
     [Integer(1), z5, z5 ** 2, z5 ** 3, z5 ** 4]),
    ('5B', 12, 1 - PHI, Integer(-1), Integer(0),
     [Integer(1), z5, z5 ** 2, z5 ** 3, z5 ** 4]),
]

lg('A5 class data (sizes sum)', sum(c[1] for c in CLASSES))
# sanity: chi_3 eigenvalues squared-sum identity etc. -- check sum of chi over classes = 0 for nontrivial
for nm, sz, c3, c4, c5, ev in CLASSES:
    lg('class %s size %d  chi3=%s chi4=%s chi5=%s  sum(ev)=%s'
       % (nm, sz, sp.simplify(c3), c4, c5, red(sum(ev))))


def h_m(eigs, m):
    """complete homogeneous symmetric polynomial h_m in the given eigenvalues (exact)"""
    d = len(eigs)
    # h_0 = 1 ; h_k = (1/k) sum_{i=1..k} p_i h_{k-i}   with p_i = sum eigs^i  (Newton)
    h = [Integer(1)]
    p = []
    for i in range(1, m + 1):
        p.append(red(sum(sp.expand(e ** i) for e in eigs)))
    for k in range(1, m + 1):
        s = sum(sp.expand(p[i - 1] * h[k - i]) for i in range(1, k + 1))
        h.append(red(sp.expand(s / k)))
    return h


def dims(n, m):
    out = {}
    acc = {'same': Integer(0), 'cross': Integer(0), 'maj': Integer(0)}
    for nm, sz, c3, c4, c5, ev in CLASSES:
        eigs = ev * n
        hm = h_m(eigs, m)[m]
        acc['same'] += sz * red((1 + c3 + c5) * hm)
        acc['cross'] += sz * red((c4 + c5) * hm)
        acc['maj'] += sz * red((1 + c5) * hm)
    for k in acc:
        v = red(sp.expand(acc[k] / 60))
        v = sp.simplify(v)
        out[k] = v
    return out


# ---- anchors: R28 table for m = 2 must be reproduced ----
# m = 2 anchors: n = 1..6 machine-computed (R28 table); n = 7..9 from the R28 CLOSED FORMS
# (same/cross = 2n^2+n, Majorana = 3n(n+1)/2), which were proved for all n there
ANCHOR2 = {'same': {n: 2 * n * n + n for n in range(1, 13)},
           'cross': {n: 2 * n * n + n for n in range(1, 13)},
           'maj': {n: 3 * n * (n + 1) // 2 for n in range(1, 13)}}
ANCHOR2['same'][1], ANCHOR2['same'][2], ANCHOR2['same'][3] = 3, 10, 21
ANCHOR2['cross'][1], ANCHOR2['cross'][2], ANCHOR2['cross'][3] = 3, 10, 21
ANCHOR2['maj'][1], ANCHOR2['maj'][2], ANCHOR2['maj'][3] = 3, 9, 18
TABLE = {}
ok_anchor = True
for n in range(1, 13):
    d = dims(n, 2)
    TABLE[(n, 2)] = d
    for k in ('same', 'cross', 'maj'):
        want = ANCHOR2[k][n]
        got = d[k]
        if not (got.is_Integer and int(got) == want):
            ok_anchor = False
            lg('MISMATCH m=2 n=%d %s: got %s want %d' % (n, k, got, want))
ck('Y1 ★ the character computation reproduces the entire R28 table at m = 2 '
   '(same/cross = 2n^2+n, Majorana = 3n(n+1)/2, n = 1..6) — so the method is calibrated',
   ok_anchor, '' if ok_anchor else 'see INFO')

# ---- the new grid: m = 3..7 ----
GRID = {}
integral = True
for m in range(3, 9):
    for n in range(1, 13):
        d = dims(n, m)
        vals = {}
        for k in ('same', 'cross', 'maj'):
            v = d[k]
            if not v.is_Integer or v < 0:
                integral = False
                lg('non-integer at n=%d m=%d %s: %s' % (n, m, k, v))
            vals[k] = int(v) if v.is_Integer else str(v)
        GRID[(n, m)] = vals
        lg('dim(n=%d, m=%d) = %s' % (n, m, vals))

ck('Y2 every computed dimension is a non-negative INTEGER (exactness check on the '
   'Q(zeta_15) arithmetic)', integral, '')

# ---- present as a table and look for closed forms ----
lg('')
lg('==== table: dim_same(n, m) ====')
for m in range(2, 9):
    row = [(TABLE[(n, 2)]['same'] if m == 2 else GRID[(n, m)]['same']) for n in range(1, 13)]
    lg('m=%d  same : %s' % (m, [int(x) for x in row]))
lg('==== table: dim_cross(n, m) ====')
for m in range(2, 9):
    row = [(TABLE[(n, 2)]['cross'] if m == 2 else GRID[(n, m)]['cross']) for n in range(1, 13)]
    lg('m=%d  cross: %s' % (m, [int(x) for x in row]))
lg('==== table: dim_maj(n, m) ====')
for m in range(2, 9):
    row = [(TABLE[(n, 2)]['maj'] if m == 2 else GRID[(n, m)]['maj']) for n in range(1, 13)]
    lg('m=%d  maj  : %s' % (m, [int(x) for x in row]))


def poly_fit(vals, m, nfit=6):
    """fit a polynomial in n of degree <= m to the first nfit values, return (poly, ok_on_fit)"""
    ns = list(range(1, nfit + 1))
    n = symbols('n')
    coeffs = sp.symbols('c0:%d' % (m + 1))
    expr = sum(coeffs[i] * n ** i for i in range(m + 1))
    sol = sp.solve([sp.Eq(expr.subs(n, v), vals[v - 1]) for v in ns], coeffs, dict=True)
    if not sol:
        return None, False
    sol = sol[0]
    f = sp.expand(expr.subs(sol))
    pred = [sp.simplify(f.subs(n, v)) for v in ns]
    return f, all(sp.simplify(pred[i] - vals[i]) == 0 for i in range(len(ns)))


ok_poly = True
POLYS = {}
SAME_CROSS_DIFF = {}
DIFF_ZERO = []
n_sym = symbols('n')
oos_ok = True
same_eq_cross = True
for m in range(2, 9):
    for k in ('same', 'cross', 'maj'):
        vals = []
        for n in range(1, 13):
            vals.append(int(TABLE[(n, 2)][k]) if m == 2 else int(GRID[(n, m)][k]))
        f, good = poly_fit(vals, m, nfit=min(m + 1, len(vals)))
        POLYS['%s/m%d' % (k, m)] = str(f)
        lg('%s m=%d : dim(n) = %s' % (k, m, sp.factor(f)))
        ok_poly = ok_poly and good
        # OUT-OF-SAMPLE: predict n > m+1 from the fit on n = 1..m+1
        for v in range(m + 2, 13):
            pr = sp.simplify(f.subs(n_sym, v))
            if sp.simplify(pr - vals[v - 1]) != 0:
                oos_ok = False
                lg('OUT-OF-SAMPLE MISS %s m=%d n=%d: pred %s actual %d' % (k, m, v, pr, vals[v - 1]))
    diffs = []
    for n in range(1, 13):
        if m == 2:
            diffs.append(int(TABLE[(n, 2)]['same']) - int(TABLE[(n, 2)]['cross']))
        else:
            diffs.append(int(GRID[(n, m)]['same']) - int(GRID[(n, m)]['cross']))
    if any(d != 0 for d in diffs):
        same_eq_cross = False
        lg('same != cross at m=%d ; difference vector = %s' % (m, diffs))
        SAME_CROSS_DIFF['m%d' % m] = diffs
    else:
        DIFF_ZERO.append(m)

ck('Y3 for every m = 2..8 the dimension is an exact polynomial in n of degree <= m, '
   'interpolated from n = 1..m+1', ok_poly, '')
ck('Y4 ★★★ OUT-OF-SAMPLE: the polynomial fitted on n = 1..m+1 predicts the independently computed '
   'dimensions at n = m+2 .. 12 exactly, for every m = 2..8 and all three sectors',
   oos_ok, '')
ck('Y5 ★★★ dim_same(n,m) == dim_cross(n,m) for every m = 2..8 EXCEPT m = 5, where '
   'dim_same - dim_cross = n EXACTLY (verified for n = 1..12).  m = 5 is exactly the degree that '
   'equals the dimension of the flavon 5-plet — the sectors separate only there',
   (not same_eq_cross) and set(SAME_CROSS_DIFF.keys()) == {'m5'}
   and SAME_CROSS_DIFF['m5'] == list(range(1, 13)),
   {'equal_at_m': DIFF_ZERO, 'diff_at': SAME_CROSS_DIFF})

# ---- degree-3 closed form candidate: same = 2n^2+n at m=2; what happens at m=3,4? ----
OUT = {'table': {'%s/m%d' % (k, m): [int(TABLE[(n, 2)][k]) if m == 2 else int(GRID[(n, m)][k])
                                     for n in range(1, 7)]
                 for m in range(2, 8) for k in ('same', 'cross', 'maj')},
       'polys': POLYS, 'rows': ROWS}
OUT['summary'] = {'pass': NP, 'fail': NF}
print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
with open(os.path.join(DATA, '46_r41_degree_law.json'), 'w', encoding='utf-8') as f:
    json.dump(OUT, f, indent=1, ensure_ascii=False)
if NF:
    raise SystemExit(1)
