#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M35 scripts/17 — 質量譜之「有效維數」：達到某精度最少要幾個參數？
產物: data/17_spectrum_complexity.json

方法（先寫死）：以多項式（對數域）擬合 log₁₀(m/M₀) vs 自變量 x ∈ {n, log₁₀γ_n, n²}，
逐 degree d = 0..8 最小二乘，報 max|殘差|；定義「有效參數數」= d+1。
判準：有效參數數 ≥ 7 ⟹ 譜近乎任意（與 docs/14 之 bit 需求一致）。
"""
import json
import os
from mpmath import mp, mpf, sin, pi, log10, nstr

mp.dps = 40
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
os.makedirs(OUT, exist_ok=True)

M0 = mpf("27.900915")
gamma = {n: 4 * sin(pi * n / 88) ** 2 for n in range(1, 45)}
MASS = {"u": "2.160", "d": "4.670", "s": "93.40", "c": "1270.0",
        "b": "4180.0", "t": "172760.0", "e": "0.5110", "mu": "105.66", "tau": "1776.86"}
order = sorted(MASS, key=lambda k: mpf(MASS[k]))
m = [mpf(MASS[f]) for f in order]
N = 9
ly = [log10(mm / M0) for mm in m]

def solve(A, b):
    """高斯消元（部分主元），A: n×n mpf 列表"""
    n = len(A)
    Mx = [row[:] + [b[i]] for i, row in enumerate(A)]
    for c in range(n):
        p = max(range(c, n), key=lambda r: abs(Mx[r][c]))
        if abs(Mx[p][c]) < mpf("1e-40"):
            return None
        Mx[c], Mx[p] = Mx[p], Mx[c]
        piv = Mx[c][c]
        Mx[c] = [v / piv for v in Mx[c]]
        for r in range(n):
            if r != c and Mx[r][c] != 0:
                f = Mx[r][c]
                Mx[r] = [Mx[r][k] - f * Mx[c][k] for k in range(n + 1)]
    return [Mx[i][n] for i in range(n)]

def poly_fit(xs, ys, d):
    """最小二乘多項式（正規方程），回傳 max|殘差|"""
    A = [[sum(x ** (i + j) for x in xs) for j in range(d + 1)] for i in range(d + 1)]
    b = [sum((x ** i) * y for x, y in zip(xs, ys)) for i in range(d + 1)]
    co = solve(A, b)
    if co is None:
        return None, None
    res = [ys[k] - sum(co[j] * xs[k] ** j for j in range(d + 1)) for k in range(len(xs))]
    return max(abs(r) for r in res), co

x_sets = {
    "n": [mpf(i + 1) for i in range(N)],
    "log10_gamma": [log10(gamma[i + 1]) for i in range(N)],
    "n_sq": [mpf((i + 1) ** 2) for i in range(N)],
}

table = {}
for name, xs in x_sets.items():
    rows = []
    for d in range(0, 9):
        mx, co = poly_fit(xs, ly, d)
        rows.append({"degree": d, "params": d + 1,
                     "max_abs_res_log10": None if mx is None else nstr(mx, 6)})
    table[name] = rows

# 最少參數（首個達標者）
thresholds = {"0.30": mpf("0.30"), "0.10": mpf("0.10"), "0.05": mpf("0.05"), "0.02": mpf("0.02")}
minimal = {}
for name, rows in table.items():
    minimal[name] = {}
    for th, tv in thresholds.items():
        hit = next((r for r in rows if r["max_abs_res_log10"] is not None and mpf(r["max_abs_res_log10"]) < tv), None)
        minimal[name][th] = None if hit is None else hit["params"]

rep = {
    "note": "有效參數數 = 多項式 degree + 1（另加 M₀ 標度錨，不計入）",
    "spectrum_log10_range": nstr(max(ly) - min(ly), 6),
    "table": table,
    "minimal_params_for_threshold": minimal,
    "verdict": (
        "若『12%（0.05 dex）』需 ≥7 個參數，則質量譜之有效維數接近自由係數數（9），"
        "與 docs/14 之 bit 需求（14.077 bit）一致：譜本身近乎任意，唔存在低維定律。"
    ),
}

with open(os.path.join(OUT, "17_spectrum_complexity.json"), "w", encoding="utf-8") as f:
    json.dump(rep, f, ensure_ascii=False, indent=2)

print("=== scripts/17 — 質量譜有效維數 ===")
print(f"log₁₀ 跨度 = {nstr(max(ly)-min(ly),4)} dex")
for name, rows in table.items():
    print(f"\n[自變量 {name}]")
    for r in rows:
        print(f"  d={r['degree']} 參數={r['params']:2d}  max|res|={r['max_abs_res_log10']}")
print("\n[達標所需參數數]")
for name, d in minimal.items():
    print(f"  {name:12s} " + "  ".join(f"{th} dex → {d[th]}" for th in ["0.30", "0.10", "0.05", "0.02"]))
print(f"\n判：{rep['verdict']}")
print(f"data -> {os.path.join(OUT,'17_spectrum_complexity.json')}")