#!/usr/bin/python3
"""M43 scripts/_probe_conformal2 — 探針：特定 Ω = 1 + x² + yz/2 之 R（三路對打）。

路徑 1：sympy 由定義算（Christoffel → Ricci → R）—— 獨立於本輪引擎
路徑 2：scripts/00 引擎（數值，dps 50）
路徑 3：閉式 R = −6 Ω⁻³ □Ω
"""
import os
import sys

import sympy as sp
import mpmath as mp

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from importlib import import_module
lib = import_module("00_curv_lib")

mp.mp.dps = 50
t, x, y, z = sp.symbols("t x y z", real=True)
co = (t, x, y, z)
n = 4
Om = 1 + x ** 2 + sp.Rational(1, 2) * y * z
g = sp.diag(-Om ** 2, Om ** 2, Om ** 2, Om ** 2)
ginv = sp.simplify(g.inv())

G = [[[sp.Integer(0) for _ in range(n)] for _ in range(n)] for _ in range(n)]
for lam in range(n):
    for mu in range(n):
        for nu in range(n):
            G[lam][mu][nu] = sp.simplify(sum(
                ginv[lam, s] * (sp.diff(g[mu, s], co[nu]) + sp.diff(g[nu, s], co[mu])
                                - sp.diff(g[mu, nu], co[s])) for s in range(n)) / 2)

Ric = sp.zeros(n, n)
for mu in range(n):
    for nu in range(n):
        Ric[mu, nu] = sp.simplify(
            sum(sp.diff(G[lam][mu][nu], co[lam]) for lam in range(n))
            - sum(sp.diff(G[lam][mu][lam], co[nu]) for lam in range(n))
            + sum(G[lam][lam][s] * G[s][mu][nu] for lam in range(n) for s in range(n))
            - sum(G[lam][s][nu] * G[s][mu][lam] for lam in range(n) for s in range(n)))
R_sym = sp.simplify(sum(ginv[mu, nu] * Ric[mu, nu] for mu in range(n) for nu in range(n)))
print("R（sympy 由定義）=", R_sym)

pt = (sp.Rational(1, 3), sp.Rational(1, 2), sp.Rational(-1, 4), sp.Rational(2, 5))
print("R @pt（sympy）=", sp.N(R_sym.subs({c: v for c, v in zip(co, pt)}), 20))

rc = lib.curvature(sp.simplify(g), co, pt)
print("R @pt（引擎）=", mp.nstr(rc["R"], 20))

box = sum(sp.diag(-1, 1, 1, 1)[i, i] * sp.diff(Om, co[i], 2) for i in range(n))
R_closed = sp.simplify(-6 * box / Om ** 3)
print("R（閉式 −6Ω⁻³□Ω）=", R_closed)
print("R @pt（閉式）=", sp.N(R_closed.subs({c: v for c, v in zip(co, pt)}), 20))
print("sympy − 閉式 =", sp.simplify(R_sym - R_closed))