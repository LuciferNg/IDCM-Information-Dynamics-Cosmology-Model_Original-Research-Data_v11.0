#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
m53lib — M53 精確機具
① ℚ(√5) 有序域算術 ＋ 符號判定
② 多項式（升冪）Euclid gcd（自控，不靠 sympy 之 EX 域）
③ ℚ(√5) 上 Sturm distinct 實根計數（精確，不經浮點）
★ 存在理由：sympy 對 `domain=EX`（含 √5）之 `real_roots` 直接 NotImplementedError，
  且 `sp.gcd` 於 EX 域會產生有理函數係數；故自建。
記號：元素 = a + b√5（a,b ∈ ℚ，Fraction）；共軛 1/(a+b√5) = (a−b√5)/(a²−5b²)。
"""
from fractions import Fraction

import sympy as sp

S5 = sp.sqrt(5)


# ══ ℚ(√5) 算術 ═══════════════════════════════════════════════
class Q5(object):
    __slots__ = ("a", "b")

    def __init__(self, a=0, b=0):
        self.a, self.b = Fraction(a), Fraction(b)

    def __add__(self, o):
        o = o if isinstance(o, Q5) else Q5(o)
        return Q5(self.a + o.a, self.b + o.b)

    def __sub__(self, o):
        o = o if isinstance(o, Q5) else Q5(o)
        return Q5(self.a - o.a, self.b - o.b)

    def __mul__(self, o):
        o = o if isinstance(o, Q5) else Q5(o)
        return Q5(self.a * o.a + 5 * self.b * o.b, self.a * o.b + self.b * o.a)

    def __neg__(self):
        return Q5(-self.a, -self.b)

    def inv(self):
        d = self.a * self.a - 5 * self.b * self.b
        if d == 0:
            raise ZeroDivisionError("0 in Q5")
        return Q5(self.a / d, -self.b / d)

    def __truediv__(self, o):
        o = o if isinstance(o, Q5) else Q5(o)
        return self * o.inv()

    def is_zero(self):
        return self.a == 0 and self.b == 0

    def __eq__(self, o):
        o = o if isinstance(o, Q5) else Q5(o)
        return self.a == o.a and self.b == o.b

    def __hash__(self):
        return hash((self.a, self.b))

    def sign(self):
        """有序域 ℚ(√5)（√5 = +2.236…）之精確符號"""
        a, b = self.a, self.b
        if b == 0:
            return (a > 0) - (a < 0)
        if a == 0:
            return (b > 0) - (b < 0)
        if (a > 0) == (b > 0):
            return (a > 0) - (a < 0)
        return ((a > 0) - (a < 0)) if a * a > 5 * b * b else ((b > 0) - (b < 0))

    def __repr__(self):
        return "Q5(%s,%s)" % (self.a, self.b)

    def tex(self):
        return "%s%s%s√5" % (self.a, "+" if self.b >= 0 else "−", abs(self.b))


ZERO = Q5(0, 0)
ONE = Q5(1, 0)


def to_q5(expr):
    """sympy 表達式（a + b√5，a,b ∈ ℚ）→ Q5
    ★ 以符號 s 代表 √5（sympy 對 sqrt(5) 唔可以 diff）"""
    s = sp.Symbol("s")
    e = sp.expand(sp.together(sp.sympify(expr)))
    num, den = sp.fraction(e)
    e = sp.expand(num) / sp.expand(den)
    num = sp.expand(num).subs(sp.sqrt(5), s)
    den = sp.expand(den).subs(sp.sqrt(5), s)
    Pn = sp.Poly(num, s)
    Pd = sp.Poly(den, s)
    if Pn.degree() > 1 or Pd.degree() > 1:
        raise ValueError("not in Q(sqrt5): degrees %s/%s" % (Pn.degree(), Pd.degree()))
    an = sp.Rational(Pn.coeff_monomial(1))
    bn = sp.Rational(Pn.coeff_monomial(s)) if Pn.degree() == 1 else sp.Rational(0)
    ad = sp.Rational(Pd.coeff_monomial(1))
    bd = sp.Rational(Pd.coeff_monomial(s)) if Pd.degree() == 1 else sp.Rational(0)
    return Q5(Fraction(str(an)), Fraction(str(bn))) / Q5(Fraction(str(ad)), Fraction(str(bd)))


def poly_from_expr(expr, var):
    """sympy 多項式（係數 ∈ ℚ(√5)）→ Q5 係數列表（升冪）"""
    P = sp.Poly(sp.expand(sp.together(expr)), var)
    coeffs = [ZERO] * (P.degree() + 1)
    for (k,), c in P.terms():
        coeffs[k] = to_q5(c)
    return coeffs


def expr_from_poly(coeffs, var):
    """Q5 係數列表 → sympy 表達式（a + b√5 形式）"""
    out = sp.Integer(0)
    for k, c in enumerate(coeffs):
        out += (sp.Rational(c.a.numerator, c.a.denominator)
                + sp.Rational(c.b.numerator, c.b.denominator) * sp.sqrt(5)) * var ** k
    return sp.expand(out)


# ══ 多項式（升冪係數列表）════════════════════════════════════
def ptrim(p):
    q = list(p)
    while len(q) > 1 and q[-1].is_zero():
        q.pop()
    return q


def pderiv(p):
    d = [Q5(i) * p[i] for i in range(1, len(p))]
    return ptrim(d if d else [ZERO])


def pdivmod(A, B):
    A, B = ptrim(A), ptrim(B)
    if len(B) == 1 and B[0].is_zero():
        raise ZeroDivisionError("poly")
    quot = [ZERO] * max(1, len(A) - len(B) + 1)
    R = list(A)
    while len(R) >= len(B) and not (len(R) == 1 and R[0].is_zero()):
        k = len(R) - len(B)
        c = R[-1] / B[-1]
        quot[k] = c
        for i in range(len(B)):
            R[i + k] = R[i + k] - c * B[i]
        R = ptrim(R)
        if len(R) < len(B):
            break
    return ptrim(quot), ptrim(R)


def pgcd(A, B):
    """Euclid gcd（單項化 = monic），ℚ(√5) 上精確"""
    A, B = ptrim(A), ptrim(B)
    while not (len(B) == 1 and B[0].is_zero()):
        _, R = pdivmod(A, B)
        A, B = B, R
    if len(A) == 1 and A[0].is_zero():
        return [ZERO]
    lc = A[-1]
    return [c / lc for c in A]


def sturm_count_real(coeffs):
    """ℚ(√5) 上多項式之 distinct 實根數（Sturm 定理，精確）"""
    p = ptrim(coeffs)
    if len(p) <= 1:
        return 0
    seq = [p, pderiv(p)]
    while True:
        _, R = pdivmod(seq[-2], seq[-1])
        if len(R) == 1 and R[0].is_zero():
            break
        seq.append([-c for c in R])

    def var_at(sign):
        prev, cnt = None, 0
        for q in seq:
            s = q[-1].sign()
            if sign < 0 and (len(q) - 1) % 2 == 1:
                s = -s
            if s != 0:
                if prev is not None and s != prev:
                    cnt += 1
                prev = s
        return cnt

    return var_at(-1) - var_at(1)      # V(−∞) − V(+∞) = distinct 實根數


def real_roots_verified(coeffs, var, dps=80):
    """ℚ(√5) 多項式之實根：【Sturm 計數】＋【高精度定位】＋【逐值精確代入 = 0】
    回傳 (n_sturm, [(數值, 精確形, 代入值)], [未通過者])"""
    import mpmath as mp
    mp.mp.dps = dps
    n = sturm_count_real(coeffs)
    expr = expr_from_poly(coeffs, var)
    desc = []
    for c in reversed(ptrim(coeffs)):
        desc.append(mp.mpf(c.a.numerator) / mp.mpf(c.a.denominator)
                    + mp.sqrt(5) * (mp.mpf(c.b.numerator) / mp.mpf(c.b.denominator)))
    roots = []
    if len(desc) > 1:
        for z in mp.polyroots(desc, maxsteps=600, extraprec=400):
            if abs(mp.im(z)) < mp.mpf(10) ** (-dps // 2):
                roots.append(mp.re(z))
    verified, failed = [], []
    for rr in roots:
        cand = sp.nsimplify(rr, [sp.sqrt(5)], rational=False,
                            tolerance=mp.mpf(10) ** (-dps // 3))
        val = sp.simplify(sp.expand(expr.subs(var, cand)))
        if val == 0:
            verified.append((mp.nstr(rr, 30), str(cand), str(val)))
        else:
            failed.append((mp.nstr(rr, 30), str(cand), str(val)))
    return n, verified, failed