#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M54 scripts/m54lib.py —— 精確工具庫（ℚ(√5)、2I、晶格原生軸、sign kernel、CHSH）

全部自建：唔 import 任何 v10/v11 記錄之腳本（避免寄生與路徑污染）。
數體：x = a + b√5，a,b ∈ ℚ（Fraction）。零浮點於群／kernel／CHSH 層。
浮點只用於 mpmath 50 dps 之獨立核對，以及報告顯示。
"""

from fractions import Fraction as F

# ------------------------------------------------------------------ ℚ(√5)
class Q5(object):
    __slots__ = ("a", "b")

    def __init__(self, a, b=0):
        self.a = a if isinstance(a, F) else F(a)
        self.b = b if isinstance(b, F) else F(b)

    def __add__(self, o):
        o = asq5(o)
        return Q5(self.a + o.a, self.b + o.b)

    def __sub__(self, o):
        o = asq5(o)
        return Q5(self.a - o.a, self.b - o.b)

    def __mul__(self, o):
        o = asq5(o)
        return Q5(self.a * o.a + 5 * self.b * o.b, self.a * o.b + self.b * o.a)

    def __neg__(self):
        return Q5(-self.a, -self.b)

    def __eq__(self, o):
        o = asq5(o)
        return self.a == o.a and self.b == o.b

    def __hash__(self):
        return hash((self.a, self.b))

    def is_zero(self):
        return self.a == 0 and self.b == 0

    def inv(self):
        n = self.a * self.a - 5 * self.b * self.b      # norm in ℚ
        assert n != 0, "0 唔可逆"
        return Q5(self.a / n, -self.b / n)

    def __truediv__(self, o):
        return self * asq5(o).inv()

    def sign(self):
        """EXACT sign of a + b√5, zero floats."""
        if self.b == 0:
            return (self.a > 0) - (self.a < 0)
        if self.a == 0:
            return (self.b > 0) - (self.b < 0)
        if (self.a > 0) == (self.b > 0):
            return 1 if self.a > 0 else -1
        # opposite signs: compare a² vs 5b² (相等不可能，除 a=b=0)
        lhs, rhs = self.a * self.a, 5 * self.b * self.b
        if lhs > rhs:
            return (self.a > 0) - (self.a < 0)
        return (self.b > 0) - (self.b < 0)

    def key(self):
        return (self.a, self.b)

    def __repr__(self):
        return "%s+%s√5" % (self.a, self.b)


def asq5(x):
    return x if isinstance(x, Q5) else Q5(x)


ZERO = Q5(0)
ONE = Q5(1)
PHI = Q5(F(1, 2), F(1, 2))        # φ = (1+√5)/2
PSI = Q5(F(-1, 2), F(1, 2))       # ψ = 1/φ = (√5−1)/2


# ------------------------------------------------------------------ quaternions over ℚ(√5)
def qmul(p, q):
    a1, b1, c1, d1 = p
    a2, b2, c2, d2 = q
    return (a1 * a2 - b1 * b2 - c1 * c2 - d1 * d2,
            a1 * b2 + b1 * a2 + c1 * d2 - d1 * c2,
            a1 * c2 - b1 * d2 + c1 * a2 + d1 * b2,
            a1 * d2 + b1 * c2 - c1 * b2 + d1 * a2)


def qconj(p):
    return (p[0], -p[1], -p[2], -p[3])


def qnorm2(p):
    return p[0] * p[0] + p[1] * p[1] + p[2] * p[2] + p[3] * p[3]


QID = (ONE, ZERO, ZERO, ZERO)


def qkey(p):
    return tuple(c.key() for c in p)


def qkey_from(k):
    return tuple(Q5(a, b) for (a, b) in k)


def qpow(p, n):
    r = QID
    for _ in range(n):
        r = qmul(r, p)
    return r


# ------------------------------------------------------------------ 2I = ⟨2T, (φ,1,ψ,0)/2⟩
def build_2I():
    two_t = set()
    two_t.add(qkey(QID))
    two_t.add(qkey((-ONE, ZERO, ZERO, ZERO)))
    for ax in range(4):
        for sg in (1, -1):
            v = [ZERO] * 4
            v[ax] = Q5(sg)
            if ax > 0:                      # ±i, ±j, ±k
                two_t.add(qkey(tuple(v)))
    for s0 in (1, -1):
        for s1 in (1, -1):
            for s2 in (1, -1):
                for s3 in (1, -1):
                    two_t.add(qkey((Q5(F(s0, 2)), Q5(F(s1, 2)), Q5(F(s2, 2)), Q5(F(s3, 2)))))
    s = (PHI / Q5(2), Q5(F(1, 2)), PSI / Q5(2), ZERO)
    two_t_k = set(two_t)
    gens = [qkey_from(k) for k in two_t_k] + [s]
    G = set(two_t_k)
    G.add(qkey(s))
    frontier = [qkey_from(k) for k in list(G)]
    while frontier:
        new = []
        for x in frontier:
            for g in gens:
                y = qmul(x, g)
                k = qkey(y)
                if k not in G:
                    G.add(k)
                    new.append(qkey_from(k))
        frontier = new
        if len(G) > 500:
            raise RuntimeError("closure 爆走 |G| > 500")
    return sorted(G), two_t_k


# ------------------------------------------------------------------ orders / axes
def element_orders(G):
    orders = {}
    for k in G:
        p = qkey_from(k)
        n = 1
        cur = p
        while qkey(cur) != qkey(QID):
            cur = qmul(cur, p)
            n += 1
            assert n <= 120
        orders[k] = n
    return orders


def axis_of(p):
    """vector part (x,y,z) as line-canonical tuple of Q5 keys."""
    v = (p[1], p[2], p[3])
    if all(c.is_zero() for c in v):
        return None
    # first nonzero component -> scale to 1
    for c in v:
        if not c.is_zero():
            s = c.inv()
            break
    v = tuple(c * s for c in v)
    k = tuple(c.key() for c in v)
    nk = tuple((-c).key() for c in v)
    return min(k, nk)


def rotate(p, v):
    """rotate pure vector v (Q5 triple) by quaternion p: p v p̄"""
    q = (ZERO, v[0], v[1], v[2])
    r = qmul(qmul(p, q), qconj(p))
    return (r[1], r[2], r[3])


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
