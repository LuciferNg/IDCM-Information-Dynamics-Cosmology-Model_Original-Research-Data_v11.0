#!/usr/bin/env python3
"""M67 — 精確 ℚ(i) 線性代數小庫（01／02／03 共用；唔做浮點判零）"""
import sys
sys.dont_write_bytecode = True
from fractions import Fraction as Fr


class Qi:
    """a + b·i，a,b ∈ ℚ"""
    __slots__ = ("a", "b")

    def __init__(self, a=0, b=0):
        self.a = a if isinstance(a, Fr) else Fr(a)
        self.b = b if isinstance(b, Fr) else Fr(b)

    def __add__(self, o):
        if not isinstance(o, Qi):
            o = Qi(o)
        return Qi(self.a + o.a, self.b + o.b)

    def __sub__(self, o):
        if not isinstance(o, Qi):
            o = Qi(o)
        return Qi(self.a - o.a, self.b - o.b)

    def __neg__(self):
        return Qi(-self.a, -self.b)

    def __mul__(self, o):
        if not isinstance(o, Qi):
            o = Qi(o)
        return Qi(self.a * o.a - self.b * o.b, self.a * o.b + self.b * o.a)

    def conj(self):
        return Qi(self.a, -self.b)

    def __truediv__(self, o):
        if not isinstance(o, Qi):
            o = Qi(o)
        n = o.a * o.a + o.b * o.b
        if n == 0:
            raise ZeroDivisionError("Qi division by zero")
        return Qi((self.a * o.a + self.b * o.b) / n,
                  (self.b * o.a - self.a * o.b) / n)

    def is_zero(self):
        return self.a == 0 and self.b == 0

    def __eq__(self, o):
        if not isinstance(o, Qi):
            o = Qi(o)
        return self.a == o.a and self.b == o.b

    def __repr__(self):
        return f"({self.a}+{self.b}i)"

    def to_str(self):
        if self.b == 0:
            return str(self.a)
        return f"({self.a}+{self.b}i)"


def zeros(n, m):
    return [[Qi(0) for _ in range(m)] for _ in range(n)]


def rank_qi(M, n):
    """精確高斯消去（ℚ(i)）之秩；M 為 n×n list-of-list Qi（就地改其中一個複本）"""
    A = [row[:] for row in M]
    r = 0
    for c in range(n):
        piv = None
        for i in range(r, n):
            if not A[i][c].is_zero():
                piv = i
                break
        if piv is None:
            continue
        if piv != r:
            A[r], A[piv] = A[piv], A[r]
        pv = A[r][c]
        rowr = A[r]
        for i in range(r + 1, n):
            if not A[i][c].is_zero():
                f = A[i][c] / pv
                rowi = A[i]
                for j in range(c, n):
                    if not rowr[j].is_zero():
                        rowi[j] = rowi[j] - f * rowr[j]
        r += 1
    return r


def adjoint(M, n):
    """D†：conj-transpose"""
    return [[M[j][i].conj() for j in range(n)] for i in range(n)]


def det_qi(M, n):
    """精確 det（高斯消去；遇到零主元回 Qi(0)）"""
    A = [row[:] for row in M]
    det = Qi(1)
    for c in range(n):
        piv = None
        for i in range(c, n):
            if not A[i][c].is_zero():
                piv = i
                break
        if piv is None:
            return Qi(0)
        if piv != c:
            A[c], A[piv] = A[piv], A[c]
            det = -det
        pv = A[c][c]
        det = det * pv
        rowc = A[c]
        for i in range(c + 1, n):
            if not A[i][c].is_zero():
                f = A[i][c] / pv
                rowi = A[i]
                for j in range(c, n):
                    if not rowc[j].is_zero():
                        rowi[j] = rowi[j] - f * rowc[j]
    return det
