#!/usr/bin/python3
# M52 R47 (MA7①) -- CLOSE the m = 5 split: a derivation, not just a numerical identity.
#
# Claim (R41/R42): mu_1 + mu_3 - mu_4 = n * [m = 5]  for m = 2..8.
# Proof sketch (all steps machine-checked here):
#   (i)  the class function  chi = chi_1 + chi_3 - chi_4  VANISHES on 1A, 2A, 3A and equals
#        (2+phi) on 5A, (3-phi) on 5B, with (2+phi)+(3-phi) = 5;
#   (ii) therefore  mu_1+mu_3-mu_4 = <chi, h_m> = (12/60)*5*h_m(5-roots^{n}) = h_m(5A);
#   (iii) the 5-plet restricted to a 5-cycle is the REGULAR rep of C5, so the generating
#        function of h_m for n copies is prod_{k=0}^{4}(1 - t zeta^k)^{-n} = (1 - t^5)^{-n};
#   (iv) [t^m](1-t^5)^{-n} = C(n + m/5 - 1, m/5) if 5 | m, else 0.
#        m = 5 : n  (the R42 observation);   m = 10 : C(n+1, 2)  <-- NEW, testable prediction.
import os, json
import sympy as sp
from sympy import Integer, Poly, symbols, cyclotomic_poly, rem, Rational, binomial, factorial

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, 'data')
NP = NF = 0
ROWS = []
t = symbols('t')

sys_path_note = 'sympy only'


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
    return rem(Poly(sp.expand(e), t), PHI15, t).as_expr()


z3, z5 = t ** 5, t ** 3
SQRT5 = 1 + 2 * (z5 + z5 ** 4)
PHI = (1 + SQRT5) / 2

# (name, size, chi_3, chi_4, chi_5, eigenvalues)
CLASSES = [
    ('1A', 1, Integer(3), Integer(4), Integer(5), [Integer(1)] * 5),
    ('2A', 15, Integer(-1), Integer(0), Integer(1), [Integer(1)] * 3 + [Integer(-1)] * 2),
    ('3A', 20, Integer(0), Integer(1), Integer(-1), [Integer(1), z3, z3 ** 2, z3, z3 ** 2]),
    ('5A', 12, PHI, Integer(-1), Integer(0), [Integer(1), z5, z5 ** 2, z5 ** 3, z5 ** 4]),
    ('5B', 12, 1 - PHI, Integer(-1), Integer(0), [Integer(1), z5, z5 ** 2, z5 ** 3, z5 ** 4]),
]

# ---------- (i) the class-function identity ----------
chi_vals = {}
chi_j = {}
for nm, sz, c3, c4, c5, ev in CLASSES:
    v = red(sp.expand(1 + c3 - c4))
    chi_vals[nm] = v
    chi_j[nm] = v
    lg('chi_1 + chi_3 - chi_4 at %s = %s' % (nm, sp.simplify(v)))

# exact zero tests are done by reducing modulo Phi_15 (sp.simplify does not always cancel these)
d5A = red(sp.expand(chi_j['5A'] - (2 + PHI)))
d5B = red(sp.expand(chi_j['5B'] - (3 - PHI)))
ds = red(sp.expand(chi_j['5A'] + chi_j['5B'] - 5))
ck('D1 ★ chi = chi_1 + chi_3 - chi_4 vanishes on 1A, 2A, 3A and equals 2+phi (5A), 3-phi (5B); '
   'the two 5-class values sum to 5',
   sp.simplify(chi_j['1A']) == 0 and sp.simplify(chi_j['2A']) == 0 and sp.simplify(chi_j['3A']) == 0
   and sp.simplify(d5A) == 0 and sp.simplify(d5B) == 0 and sp.simplify(ds) == 0,
   {'1A': str(sp.simplify(chi_j['1A'])), '2A': str(sp.simplify(chi_j['2A'])),
    '3A': str(sp.simplify(chi_j['3A'])), 'd5A': str(sp.simplify(d5A)),
    'd5B': str(sp.simplify(d5B)), 'sum_residual': str(sp.simplify(ds))})

# ---------- (iii) generating function ----------
# h_m for n copies of the 5th roots: prod_{k=0..4} (1 - t z5^k)^(-n) = (1 - t^5)^(-n)
u = symbols('u')
mmax = 15
ser = sp.series((1 - u) ** (-3), u, 0, 4).removeO()   # for n = 3, coefficients at u = t^5
lg('series (1-u)^(-n) at n=3', sp.expand(ser))
ck('D2 ★ prod_{k=0..4} (1 - t zeta^k) = 1 - t^5  (so the n-copy generating function is '
   '(1 - t^5)^(-n)), verified as a polynomial identity in Q(zeta_15)',
   sp.simplify(red(sp.expand(__import__('sympy').prod([(1 - t * z5 ** k) for k in range(5)])
                              )) - (1 - t ** 5)) == 0, '')

# ---------- (ii)+(iv) numeric verification with the exact character machinery ----------
def h_m_all(eigs, M):
    h = [Integer(1)]
    p = [red(sum(sp.expand(e ** i) for e in eigs)) for i in range(1, M + 1)]
    for k in range(1, M + 1):
        h.append(red(sp.expand(sum(p[i - 1] * h[k - i] for i in range(1, k + 1)) / k)))
    return h


def mults(nn, m):
    acc = {'1': Integer(0), '3': Integer(0), '4': Integer(0), '5': Integer(0)}
    for nm, sz, c3, c4, c5, ev in CLASSES:
        hm = h_m_all(ev * nn, m)[m]
        acc['1'] += sz * red(hm)
        acc['3'] += sz * red(c3 * hm)
        acc['4'] += sz * red(c4 * hm)
        acc['5'] += sz * red(c5 * hm)
    return {k: sp.simplify(red(sp.expand(v / 60))) for k, v in acc.items()}


def pred(nn, m):
    if m % 5:
        return Integer(0)
    return binomial(nn + m // 5 - 1, m // 5)


ok = True
TAB = {}
for m in range(2, 13):
    row = []
    for nn in (1, 2, 3):
        mu = mults(nn, m)
        lhs = sp.simplify(mu['1'] + mu['3'] - mu['4'])
        rhs = pred(nn, m)
        row.append((int(lhs), int(rhs)))
        if sp.simplify(lhs - rhs) != 0:
            ok = False
            lg('MISMATCH n=%d m=%d: lhs %s rhs %s' % (nn, m, lhs, rhs))
    TAB['m%d' % m] = row
    lg('m=%2d : (lhs, pred) at n=1,2,3 = %s' % (m, row))

ck('D3 ★★★ THEOREM (derived): mu_1 + mu_3 - mu_4 = [t^m](1 - t^5)^(-n) '
   '= C(n + m/5 - 1, m/5) if 5|m else 0 — verified exactly for m = 2..12, n = 1..3',
   ok, TAB)

# ---------- the new prediction at m = 10 ----------
ck('D4 ★★★ NEW PREDICTION: at m = 10 the split is C(n+1, 2) (i.e. 1, 3, 6 for n = 1, 2, 3), '
   'not n — the m = 10 degree is the SECOND multiple of dim V5 = 5',
   TAB['m10'] == [(1, 1), (3, 3), (6, 6)], TAB['m10'])

# ---------- sanity: m = 5 recovers n ----------
ck('D5 the derivation reproduces the R41/R42 observation at m = 5: value n = 1, 2, 3',
   TAB['m5'] == [(1, 1), (2, 2), (3, 3)], TAB['m5'])

OUT = {'chi_vals': {k: str(sp.simplify(v)) for k, v in chi_vals.items()},
       'table_lhs_pred': TAB, 'rows': ROWS}
OUT['summary'] = {'pass': NP, 'fail': NF}
print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
with open(os.path.join(DATA, '52_r47_split_derivation.json'), 'w', encoding='utf-8') as f:
    json.dump(OUT, f, indent=1, ensure_ascii=False)
if NF:
    raise SystemExit(1)
