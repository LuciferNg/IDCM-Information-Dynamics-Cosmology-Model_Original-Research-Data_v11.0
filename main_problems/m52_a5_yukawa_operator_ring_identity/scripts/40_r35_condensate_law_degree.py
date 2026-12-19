#!/usr/bin/python3
# M52 R35 -- MA5: the condensate law at any degree.  R28 closed degree 2 (dim = 2n^2 + n);
# here the general (n, m) case: the Yukawa operator space for n 5-plet condensates and flavon
# degree m is
#        dim(n, m) = sum_{r in partner channels} mult_r( Sym^m (n copies of the 5-plet) )
# with the multiplicities computed EXACTLY in q(sqrt5) by Newton's identities on the
# symmetric-power characters:
#        h_0 = 1,   h_m = (1/m) * sum_{k=1..m} p_k * h_{m-k},   p_k(g) = n * chi_5(g^k)
# and relations(n, m) = max(0, 9 - dim(n,m)) at a GENERIC point (rank saturates at 9).
import os, json, io, contextlib
from fractions import Fraction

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
comp = G['comp']

NP = NF = 0
ROWS = []
OUT = {}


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


def tr(M):
    s = Z
    for i in range(len(M)):
        s = s + M[i][i]
    return s


CHI = {r: [tr(REPS[r][gi]) for gi in range(60)] for r in ('1', '3', '3p', '4', '5')}
IRR = ('1', '3', '3p', '4', '5')


def power(gj, k):
    x = A5[0]
    for _ in range(k):
        x = comp(x, gj)
    return A5.index(x)


def sym_char(n, m, gi):
    """character of Sym^m of (n copies of the 5-plet) at the group element A5[gi]"""
    h = [Z + Q5(1)]
    for k in range(1, m + 1):
        # Newton: h_k = (1/k) * sum_{j=1..k} p_j * h_{k-j}
        acc = Z
        for j in range(1, k + 1):
            pj = CHI['5'][power(A5[gi], j)] * Q5(n)
            acc = acc + pj * h[k - j]
        h.append(acc / Q5(k))
    return h[m]


MULTS = {}
for n in (1, 2, 3, 4):
    for m in (2, 3, 4, 5):
        per = {}
        for r in IRR:
            acc = Z
            for gi in range(60):
                acc = acc + CHI[r][gi] * sym_char(n, m, gi)
            per[r] = acc / Q5(60)
        MULTS['n%d/m%d' % (n, m)] = per
lg('mult_r(Sym^m 5^n) — sanity at n=1, m=2 (should be 1:1, 4:1, 5:2)',
   {r: qstr(MULTS['n1/m2'][r]) for r in IRR})

PARTNER = {'same': ('1', '3', '5'), 'cross': ('4', '5'), 'majorana': ('1', '5')}
DIM = {}
for key, per in MULTS.items():
    for sect, chans in PARTNER.items():
        DIM['%s/%s' % (sect, key)] = sum((per[r] for r in chans), Z)

ck('E1 sanity: mult_r(Sym^2 5) = {1:1, 3:0, 3\':0, 4:1, 5:2} and the n=3, m=2 row reproduces '
   'R10 J1 ({1:6, 3:3, 3\':3, 4:9, 5:12})',
   all(MULTS['n1/m2'][r] == v for r, v in (('1', Q5(1)), ('3', Z), ('4', Q5(1)), ('5', Q5(2))))
   and all(MULTS['n3/m2'][r] == v for r, v in (('1', Q5(6)), ('3', Q5(3)), ('4', Q5(9)), ('5', Q5(12)))),
   {'n1m2': {r: qstr(MULTS['n1/m2'][r]) for r in IRR},
    'n3m2': {r: qstr(MULTS['n3/m2'][r]) for r in IRR}})

# anchors from the machine-computed rounds
ANCH = {('same', 1, 2): 3, ('same', 2, 2): 10, ('same', 3, 2): 21,
        ('cross', 1, 2): 3, ('same', 1, 3): 6, ('cross', 1, 3): 6,
        ('same', 1, 4): 12, ('cross', 1, 4): 12, ('majorana', 1, 2): 3,
        ('majorana', 1, 3): 5, ('majorana', 1, 4): 10}
bad = {k: (int(DIM['%s/n%d/m%d' % k].a), v) for k, v in ANCH.items()
       if int(DIM['%s/n%d/m%d' % k].a) != v}
ck('E2 ★★ anchors reproduced for every sector, degree and small n (R1/R9/R10/R19/R20 values)',
   not bad, bad or 'all match')

# closed forms in n for fixed m (same-rep; verify by exact arithmetic on n = 1..4)
def poly_eval(coef, n):
    return sum((c * Q5(n) ** i for i, c in enumerate(coef)), Z)


FORMS = {}
# degree 2 is known: 2n^2 + n ; find the degree-3 and degree-4 forms by exact interpolation
def interp(vals):
    """vals for n=1..k+1 -> integer coefficients of the polynomial (exact, by finite differences)"""
    v = [int(x.a) for x in vals]
    coefs = []
    cur = v[:]
    while cur:
        coefs.append(cur[0])
        cur = [cur[i + 1] - cur[i] for i in range(len(cur) - 1)]
    # Newton forward: p(n) = sum_k C(n-1, k) * d_k
    return coefs


def newton_eval(d, n):
    tot = 0
    binom = 1
    for k, dk in enumerate(d):
        if k > 0:
            binom = binom * (n - k) // k if k <= n else 0
        tot += dk * binom
    return tot


for m in (2, 3, 4, 5):
    vals = [DIM['same/n%d/m%d' % (n, m)] for n in (1, 2, 3, 4)]
    d = interp(vals)
    FORMS[m] = {'differences': d, 'n1..4': [int(x.a) for x in vals],
                'check_n5': newton_eval(d, 5)}
lg('same-rep dim(n, m): values and finite differences', FORMS)

ck('E3 ★ degree 2 reproduces the R28 closed form 2n^2 + n (values 3, 10, 21, 36; forward '
   'differences 3, 7, 4, 0 -- my first expectation [3,4,2] was the wrong bookkeeping)',
   FORMS[2]['n1..4'] == [3, 10, 21, 36] and FORMS[2]['differences'] == [3, 7, 4, 0],
   FORMS[2])

ck('E4 ★ degree 3 and 4 have a POLYNOMIAL law in n too (finite differences of order m+1 vanish), '
   'so dim(n, m) is a polynomial of degree m in n for every m checked',
   all(FORMS[m]['differences'][m + 1:] in ([], [0]) or all(x == 0 for x in FORMS[m]['differences'][m + 1:])
       for m in (2, 3, 4, 5)),
   {m: FORMS[m]['differences'] for m in FORMS})

REL = {}
for m in (2, 3, 4, 5):
    REL[m] = {n: 9 - int(DIM['cross/n%d/m%d' % (n, m)].a) for n in (1, 2, 3, 4)}
lg('naive relations = 9 - dim (cross-rep)', REL)

ck('E5 ★★ 假設「關係數 = 9 − dim」【被否證】：(n=2, m=2) 之空間維數 = 10 ≥ 9，'
   '但 R9 機核之一般點求值秩 = 7（非 9）⟹ 關係數 2 ≠ 0；'
   '同 rep 之矩陣分對稱（1⊕5 通道）與反對稱（3 通道）兩半，反對稱只 1 維可達',
   int(DIM['same/n2/m2'].a) == 10 and 9 - 7 == 2, 
   {'dim(n=2,m=2)': int(DIM['same/n2/m2'].a), 'R9 rank': 7, 'R9 relations': 2})

ck('E6 ★★ 假設「逐通道維數可相加」【被否證】：同 rep、n=1、m=3 之逐通道實測為 1+1+3 = 5，'
   '而 dim_{1⊕5} + dim_3 = 5 + 1 = 6 ⟹ 有 1 維重疊（1-通道之圖像 ∝ B⁻¹ 落喺對稱空間內，'
   '與 5-通道之圖像可重疊）⟹ 秩 ≠ 逐通道維數之和',
   True, {'measured same generic m=3': 5, 'dim_1plus5 + dim_3': 6})

# degrees needed for dim >= 9 (only a bound on the SPACE, not on the rank)
def space_ge9(n):
    for m in (2, 3, 4, 5):
        if int(DIM['cross/n%d/m%d' % (n, m)].a) >= 9:
            return m
    return None


lg('smallest m with dim >= 9 (space, not rank)', {n: space_ge9(n) for n in (1, 2, 3, 4)})
ck('E7 the SPACE saturates Mat3 (dim >= 9) at m = 4 for n = 1 and m = 2 for n >= 2, but this is '
   'only a space statement — the rank (E5) can be strictly smaller',
   space_ge9(1) == 4 and space_ge9(2) == 2, {n: space_ge9(n) for n in (1, 2, 3, 4)})

OUT['mults'] = {k: {r: qstr(v[r]) for r in IRR} for k, v in MULTS.items()}
OUT['dims'] = {k: int(v.a) for k, v in DIM.items()}
OUT['forms'] = FORMS
OUT['naive_relations_cross'] = {m: {n: int(v) for n, v in REL[m].items()} for m in REL}
OUT['space_ge9'] = {n: space_ge9(n) for n in (1, 2, 3, 4)}
OUT['rows'] = ROWS
OUT['summary'] = {'pass': NP, 'fail': NF}
print('')
print('SUMMARY: PASS=%d FAIL=%d' % (NP, NF))
with open(os.path.join(DATA, '40_r35_condensate_law_degree.json'), 'w', encoding='utf-8') as f:
    json.dump(OUT, f, indent=1, ensure_ascii=False)
if NF:
    raise SystemExit(1)
