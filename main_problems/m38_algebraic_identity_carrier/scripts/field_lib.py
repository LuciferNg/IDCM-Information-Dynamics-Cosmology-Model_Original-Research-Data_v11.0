#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M38 scripts/field_lib.py — 𝔽 = ℚ(ζ₈₈)⊗ℚ(ζ₅) 之精確整數算術（scripts/02 已凍結之同一核心）

元素表示：element = (c0, c1, c2, c3)，cj ∈ ℤ[x]/(Φ₈₈) 為 y^j 扇區係數（y ≡ ζ₅, y⁴ = −(1+y+y²+y³)）。
γ_n = 2 − x^n − x^(88−n)；φ = 1 + y + y^(−1) = −(y²+y³)。
判據：α/β ∈ ℚ ⟺ primitive 整數方向向量相等（精確）。
"""
import math
from fractions import Fraction

import sympy as sp
from mpmath import mp, mpc, expj, pi

mp.dps = 80
x = sp.symbols("x")


def cyc_poly(N):
    p = sp.cyclotomic_poly(N, x)
    c = [int(sp.Poly(p, x).nth(i)) for i in range(sp.degree(p) + 1)]
    assert c[-1] == 1
    return c[:-1]


def mulmod(a, b, red):
    d = len(red)
    tmp = [0] * (2 * d - 1)
    for i, ai in enumerate(a):
        if ai:
            for j, bj in enumerate(b):
                if bj:
                    tmp[i + j] += ai * bj
    for k in range(len(tmp) - 1, d - 1, -1):
        c = tmp[k]
        if c:
            base = k - d
            for i in range(d):
                tmp[base + i] -= c * red[i]
    return tmp[:d]


R88 = cyc_poly(88)
D88 = len(R88)


def f4(c0, c1=None, c2=None, c3=None):
    z = [0] * D88
    return (tuple(c0), tuple(c1 if c1 is not None else z),
            tuple(c2 if c2 is not None else z), tuple(c3 if c3 is not None else z))


def f_add(A, B):
    return tuple(tuple(a + b for a, b in zip(A[j], B[j])) for j in range(4))


def f_sub(A, B):
    return tuple(tuple(a - b for a, b in zip(A[j], B[j])) for j in range(4))


def f_neg(A):
    return tuple(tuple(-a for a in A[j]) for j in range(4))


def f_scal(A, q):
    return tuple(tuple(a * q for a in A[j]) for j in range(4))


def f_mul(A, B):
    prod = [[0] * D88 for _ in range(7)]
    for j in range(4):
        if not any(A[j]):
            continue
        for k in range(4):
            if not any(B[k]):
                continue
            c = mulmod(list(A[j]), list(B[k]), R88)
            for i in range(D88):
                prod[j + k][i] += c[i]
    for j in range(6, 3, -1):
        t = prod[j]
        if any(t):
            for i in range(D88):
                if t[i]:
                    for k in range(4):
                        prod[j - 4 + k][i] -= t[i]
            prod[j] = [0] * D88
    return tuple(tuple(prod[j]) for j in range(4))


def monom88(n):
    n %= 88
    v = [0] * D88
    if n < D88:
        v[n] = 1
        return v
    return mulmod(monom88(n - 1), monom88(1), R88)


E0 = [1] + [0] * (D88 - 1)
ONE = f4(E0)
Y1 = f4([0] * D88, E0)
Y2 = f4([0] * D88, [0] * D88, E0)
Y3 = f4([0] * D88, [0] * D88, [0] * D88, E0)
PHI = f_add(f_add(ONE, Y1), f_neg(f_add(f_add(ONE, Y1), f_add(Y2, Y3))))


def gamma(n):
    return f_sub(f_sub(f4([2] + [0] * (D88 - 1)), f4(monom88(n))), f4(monom88(88 - n)))


def evalC(A, dps_z=88):
    z88 = expj(2 * pi / dps_z)
    z5 = expj(2 * pi / 5)
    s = mpc(0)
    for j in range(4):
        pj = mpc(0)
        for i, c in enumerate(A[j]):
            if c:
                pj += c * z88 ** i
        s += pj * z5 ** j
    return s


def key_of(A):
    flat = []
    for j in range(4):
        flat.extend(A[j])
    g = 0
    for v in flat:
        g = math.gcd(g, abs(v))
    if g == 0:
        return (0,) * (4 * D88)
    flat = [v // g for v in flat]
    for v in flat:
        if v:
            if v < 0:
                flat = [-u for u in flat]
            break
    return tuple(flat)


def ratio_of(A, B):
    for j in range(4):
        for i in range(D88):
            if B[j][i]:
                q = Fraction(A[j][i], B[j][i])
                if all(A[jj][ii] * q.denominator == B[jj][ii] * q.numerator
                       for jj in range(4) for ii in range(D88)):
                    return q
                return None
    return None


def rational_ratios(elements):
    """回 {Fraction: [lab...]}：元素集內之全部精確有理比。"""
    groups = {}
    for lab, A in elements:
        groups.setdefault(key_of(A), []).append((lab, A))
    out = {}
    for mem in groups.values():
        if len(mem) < 2:
            continue
        A0 = mem[0][1]
        for lab, A in mem[1:]:
            q = ratio_of(A, A0)
            if q is not None:
                out.setdefault(q, []).append(f"{lab}/{mem[0][0]}")
    return out, groups


# ── 環變體：Cyc(N) 只做 γ 比（無 φ 扇區） ──
def cyc_gammas(N, nmax):
    red = cyc_poly(N)
    d = len(red)

    def mon(n):
        n %= N
        v = [0] * d
        if n < d:
            v[n] = 1
            return v
        return mulmod(mon(n - 1), mon(1), red)

    out = []
    for n in range(1, nmax + 1):
        a, b = mon(n), mon(N - n)
        v = [0] * d
        v[0] = 2
        out.append([v[i] - a[i] - b[i] for i in range(d)])
    return out


def key1(v):
    g = 0
    for t in v:
        g = math.gcd(g, abs(t))
    if g == 0:
        return (0,) * len(v)
    v = [t // g for t in v]
    for t in v:
        if t:
            return tuple(v if t > 0 else [-u for u in v])
    return tuple(v)