# -*- coding: utf-8 -*-
"""
M41 lib_x88 — 88-chain 精確場算術（ℚ(u) ⊗ ℚ(φ)）＋ 譜工具。

u = 2cos(2π/88)，m_u = minimal polynomial（次數 20 = φ(88)/2，monic、不可約、偶）。
φ = (1+√5)/2，φ² = φ + 1。

元素表示：FE(A, B) ≙ A(u) + φ·B(u)，A,B ∈ ℚ[u]/(m_u)（各 20 個 Fraction）。
所有運算（加、減、乘）皆精確；浮點只出現在 mpmath 譜求解（dps=60）與顯示。
"""
from fractions import Fraction as F

# ---------------- minimal polynomial of u ----------------
# x^20 - 20x^18 + 169x^16 - 784x^14 + 2172x^12 - 3664x^10 + 3683x^8 - 2072x^6 + 575x^4 - 60x^2 + 1
M_U = [F(1), F(0), F(-60), F(0), F(575), F(0), F(-2072), F(0), F(3683), F(0),
       F(-3664), F(0), F(2172), F(0), F(-784), F(0), F(169), F(0), F(-20), F(0), F(1)]
DEG = 20
assert len(M_U) == DEG + 1 and M_U[-1] == 1


def prem(p):
    """reduce polynomial (list of Fraction, low->high, any length) mod m_u (monic)."""
    p = list(p) + [F(0)] * (DEG + 1 - len(p)) if len(p) < DEG + 1 else list(p)
    for k in range(len(p) - 1, DEG - 1, -1):
        c = p[k]
        if c:
            p[k] = F(0)
            for j in range(DEG):
                p[k - DEG + j] -= c * M_U[j]
    return p[:DEG]


def pmul(a, b):
    out = [F(0)] * (len(a) + len(b) - 1)
    for i, ai in enumerate(a):
        if ai:
            for j, bj in enumerate(b):
                if bj:
                    out[i + j] += ai * bj
    return prem(out)


def padd(a, b):
    n = max(len(a), len(b))
    return [ (a[i] if i < len(a) else F(0)) + (b[i] if i < len(b) else F(0)) for i in range(n) ]


def psub(a, b):
    n = max(len(a), len(b))
    return [ (a[i] if i < len(a) else F(0)) - (b[i] if i < len(b) else F(0)) for i in range(n) ]


Z20 = [F(0)] * DEG


class FE:
    __slots__ = ("A", "B")

    def __init__(self, A, B=None):
        self.A = prem(A) if len(A) != DEG else list(A)
        self.B = prem(B) if (B is not None and len(B) != DEG) else (list(B) if B is not None else [F(0)] * DEG)

    def __add__(self, o): return FE(padd(self.A, o.A), padd(self.B, o.B))
    def __sub__(self, o): return FE(psub(self.A, o.A), psub(self.B, o.B))
    def __neg__(self):    return FE([-c for c in self.A], [-c for c in self.B])

    def __mul__(self, o):
        if isinstance(o, (int, F)):
            return FE([c * o for c in self.A], [c * o for c in self.B])
        a1, b1, a2, b2 = self.A, self.B, o.A, o.B
        A = padd(pmul(a1, a2), pmul(b1, b2))
        B = padd(padd(pmul(a1, b2), pmul(b1, a2)), pmul(b1, b2))
        return FE(A, B)

    __rmul__ = __mul__

    def vec40(self):
        return list(self.A) + list(self.B)

    def is_zero(self):
        return all(c == 0 for c in self.A) and all(c == 0 for c in self.B)

    def key(self):
        """ℚ-比例類 canonical key：40-vector 除以首個非零座標。零元素回 None。"""
        v = self.vec40()
        lead = None
        for c in v:
            if c:
                lead = c
                break
        if lead is None:
            return None, None
        return tuple(c / lead for c in v), lead

    def __repr__(self):
        return "FE(%s | φ%s)" % (self.A[:3], self.B[:3])


def const(c):
    return FE([F(c)] + [F(0)] * (DEG - 1))


def phi_pow(k):
    """φ^k 精確（φ = (1+√5)/2）：φ^k = F_k φ + F_{k-1}（k≥0）；用 φ^{-1} = φ−1 處理負冪。"""
    a, b = F(0), F(1)   # a + bφ ; 起點 φ^0 = 1
    A, B = F(1), F(0)
    if k >= 0:
        a, b = F(1), F(0)
        for _ in range(k):
            # multiply by φ: (a + bφ)φ = aφ + b(φ+1) = b + (a+b)φ
            a, b = b, a + b
        A, B = a, b
    else:
        # φ^{-1} = φ - 1  ⟹ 乘 m 次
        for _ in range(-k):
            # multiply by (φ−1): (a+bφ)(φ−1) = aφ − a + b(φ+1) − bφ = −a + b + aφ
            a, b = b - a, a
        A, B = a, b
    out = [F(0)] * DEG
    out[0] = A
    out2 = [F(0)] * DEG
    out2[0] = B
    return FE(out, out2)


# ---------------- γ_n ----------------
def gamma(n):
    """γ_n = 4sin²(πn/88) = 2 − 2cos(2πn/88) ∈ ℚ(u)，精確。"""
    n %= 88
    # A_k = 2cos(2πk/88) = 2T_k(u/2); A_0 = 2, A_1 = u, A_{k+1} = u A_k − A_{k−1}
    A0 = [F(2)] + [F(0)] * (DEG - 1)
    A1 = [F(0), F(1)] + [F(0)] * (DEG - 2)
    if n == 0:
        return FE(psub([F(2)] + [F(0)] * (DEG - 1), A0))
    if n == 1:
        return FE(psub([F(2)] + [F(0)] * (DEG - 1), A1))
    u_poly = A1
    pk, pn = A1, A0
    for _ in range(2, n + 1):
        cur = prem(psub(pmul(u_poly, pk), pn))
        pn, pk = pk, cur
    return FE(psub([F(2)] + [F(0)] * (DEG - 1), pk))


GAMMA = {n: gamma(n) for n in range(1, 45)}