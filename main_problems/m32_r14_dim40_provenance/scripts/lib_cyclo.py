#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""lib_cyclo — 精確分圓域算術（純 Fraction／整數，零浮點）

用途：計 dim_ℚ span{1, γ_1..γ_{m−1}}，其中 γ_n = 4sin²(πn/m) = 2 − (ζ_m^n + ζ_m^{−n})。
座標系：ℚ(ζ_m) 以標準基 {ζ^0..ζ^{d−1}}（d = φ(m)）表出，乘法按 Φ_m 關係精確歸約。
"""
from fractions import Fraction

__all__ = [
    "phi", "divisors", "cyclotomic", "power_vectors", "gamma_vec",
    "rank_frac", "minpoly_coeffs", "zeta_power_of_zeta",
]


def divisors(n):
    return [k for k in range(1, n + 1) if n % k == 0]


def phi(n):
    """Euler φ，純整數。"""
    if n < 1:
        raise ValueError(n)
    out, k, r = n, 2, n
    while k * k <= r:
        if r % k == 0:
            out -= out // k
            while r % k == 0:
                r //= k
        k += 1
    if r > 1:
        out -= out // r
    return out


def _poly_mul(a, b):
    out = [0] * (len(a) + len(b) - 1)
    for i, ai in enumerate(a):
        if ai:
            for j, bj in enumerate(b):
                if bj:
                    out[i + j] += ai * bj
    return out


def _poly_exact_div(a, b):
    """整係數多項式精確除法（low→high），b 首項係數須為 ±1 之單項。"""
    a = list(a)
    b = list(b)
    while len(b) > 1 and b[-1] == 0:
        b.pop()
    if b[-1] != 1:
        raise ValueError("divisor not monic")
    db = len(b) - 1
    q = [0] * (len(a) - db)
    for i in range(len(a) - 1, db - 1, -1):
        c = a[i]
        if c:
            q[i - db] = c
            for j in range(db + 1):
                a[i - db + j] -= c * b[j]
    if any(a):
        raise ValueError("not exact")
    return q


_CYCLO_CACHE = {}
_POW_CACHE = {}


def cyclotomic(n):
    """Φ_n(x) 係數（low→high），整數，monic。"""
    if n in _CYCLO_CACHE:
        return list(_CYCLO_CACHE[n])
    num = [0] * (n + 1)
    num[0], num[n] = -1, 1                      # x^n − 1
    for d in divisors(n):
        if d == n:
            continue
        num = _poly_exact_div(num, cyclotomic(d))
    _CYCLO_CACHE[n] = list(num)
    return list(num)


def power_vectors(m):
    """{ζ_m^k : 0 ≤ k < m} 於基 {ζ^0..ζ^{d−1}} 之座標（Fraction 向量，已快取）。"""
    hit = _POW_CACHE.get(m)
    if hit is not None:
        return hit
    d = phi(m)
    c = cyclotomic(m)                            # x^d + Σ_{i<d} c_i x^i
    low = c[:d]                                  # ζ^d = −Σ c_i ζ^i
    def mul_zeta(v):
        cd = v[d - 1]
        out = [Fraction(0)] * d
        for i in range(d - 1, 0, -1):
            out[i] = v[i - 1] - cd * low[i]
        out[0] = -cd * low[0]
        return out
    vecs = [[Fraction(1)] + [Fraction(0)] * (d - 1)]
    for _ in range(1, m):
        vecs.append(mul_zeta(vecs[-1]))
    _POW_CACHE[m] = vecs
    return vecs


def gamma_vec(m, n, vecs=None):
    """γ_n = 2 − (ζ^n + ζ^{−n}) 之座標。"""
    vecs = vecs if vecs is not None else power_vectors(m)
    d = phi(m)
    out = [Fraction(0)] * d
    out[0] = Fraction(2)
    for k in (n % m, (-n) % m):
        v = vecs[k]
        for i in range(d):
            out[i] -= v[i]
    return out


def rank_frac(rows):
    """精確 ℚ-秩（Fraction 高斯消元）。"""
    mat = [[Fraction(x) for x in row] for row in rows]
    if not mat:
        return 0
    ncol = len(mat[0])
    rank, piv_row = 0, 0
    for col in range(ncol):
        piv = None
        for r in range(piv_row, len(mat)):
            if mat[r][col] != 0:
                piv = r
                break
        if piv is None:
            continue
        mat[piv_row], mat[piv] = mat[piv], mat[piv_row]
        pv = mat[piv_row][col]
        mat[piv_row] = [x / pv for x in mat[piv_row]]
        for r in range(len(mat)):
            if r != piv_row and mat[r][col] != 0:
                f = mat[r][col]
                mat[r] = [a - f * b for a, b in zip(mat[r], mat[piv_row])]
        rank += 1
        piv_row += 1
        if piv_row == len(mat):
            break
    return rank


def _mul_in_basis(u, v, m):
    """兩元素（基座標）相乘：用 ζ^a·ζ^b = ζ^{a+b}，經 power_vectors 表出。"""
    vecs = power_vectors(m)
    d = phi(m)
    out = [Fraction(0)] * d
    for i in range(d):
        if u[i] == 0:
            continue
        for j in range(d):
            if v[j] == 0:
                continue
            w = vecs[(i + j) % m]
            coef = u[i] * v[j]
            for t in range(d):
                if w[t]:
                    out[t] += coef * w[t]
    return out


def minpoly_coeffs(m, alpha, max_deg=None):
    """α（基座標）之最小多項式係數（low→high，monic）；回傳 (coeffs, deg)。"""
    d = phi(m)
    max_deg = d if max_deg is None else max_deg
    powers = [[Fraction(1)] + [Fraction(0)] * (d - 1)]   # α^0
    cur = [Fraction(1)] + [Fraction(0)] * (d - 1)
    for k in range(1, max_deg + 1):
        cur = _mul_in_basis(cur, alpha, m)
        powers.append(cur)
        if rank_frac(powers) < k + 1:                    # α^k 已依賴於前 k 個
            # 解 α^k = Σ_{i<k} f_i α^i（在已獨立的前 k 個中唯一）
            A = [[powers[i][j] for i in range(k)] for j in range(d)]
            b = [powers[k][j] for j in range(d)]
            f = _solve_least(A, b, k)
            coeffs = [(-x) for x in f] + [Fraction(1)]
            return coeffs, k
    return None, d


def _solve_least(A, b, nvars):
    """解 A f = b（A: d×nvars，b: d），ncols 為獨立 ⟹ 唯一解。"""
    mat = [[A[i][j] for j in range(nvars)] + [b[i]] for i in range(len(A))]
    row = 0
    pivots = []
    for col in range(nvars):
        piv = None
        for r in range(row, len(mat)):
            if mat[r][col] != 0:
                piv = r
                break
        if piv is None:
            continue
        mat[row], mat[piv] = mat[piv], mat[row]
        pv = mat[row][col]
        mat[row] = [x / pv for x in mat[row]]
        for r in range(len(mat)):
            if r != row and mat[r][col] != 0:
                fc = mat[r][col]
                mat[r] = [a - fc * bb for a, bb in zip(mat[r], mat[row])]
        pivots.append((col, row))
        row += 1
    sol = [Fraction(0)] * nvars
    for col, r in pivots:
        sol[col] = mat[r][nvars]
    return sol


def zeta_power_of_zeta(m, k):
    """ζ_m^k 之座標（direct）。"""
    return power_vectors(m)[k % m]
