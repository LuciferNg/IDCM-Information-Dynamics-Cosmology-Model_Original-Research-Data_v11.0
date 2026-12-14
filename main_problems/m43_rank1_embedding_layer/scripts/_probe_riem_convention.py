#!/usr/bin/python3
"""M43 scripts/_probe_riem_convention — 診斷 00_curv_lib 之 Riem 指標約定。"""
import os
import sys

import sympy as sp
import numpy as np
import mpmath as mp

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from importlib import import_module
lib = import_module("00_curv_lib")

mp.mp.dps = 30
t, x, y, z = sp.symbols("t x y z", real=True)
co = (t, x, y, z)
eta = sp.diag(-1, 1, 1, 1)
Om = 1 + sp.Rational(2, 3) * x ** 2 + sp.Rational(1, 4) * y * z + sp.Rational(1, 5) * t * x
h = sp.Matrix([[0, 0, 0, 0],
               [0, 0, sp.Rational(1, 9) * y, 0],
               [0, 0, 0, sp.Rational(1, 7) * z],
               [0, 0, 0, 0]])
g = sp.simplify(Om ** 2 * eta + sp.Rational(1, 10) * (h + h.T))
pt = (sp.Rational(1, 3), sp.Rational(1, 2), sp.Rational(-1, 4), sp.Rational(2, 5))
rc = lib.curvature(g, co, pt)

Rm = np.array([[float(rc["Riem"][i][j][k][l]) for l in range(4)]
               for k in range(4) for j in range(4) for i in range(4)]).reshape(4, 4, 4, 4)
gi = np.array([[float(rc["ginv"][i][j]) for j in range(4)] for i in range(4)])
gn = np.array([[float(rc["g"][i][j]) for j in range(4)] for i in range(4)])
Ri = np.array([[float(rc["Ricci"][i][j]) for j in range(4)] for i in range(4)])
Rs = float(rc["R"])

print("antisym (mu,nu): max|R[01ab]+R[10ab]| =", np.abs(Rm + np.swapaxes(Rm, 0, 1)).max())
print("antisym (rho,si): max|R[ab01]+R[ab10]| =", np.abs(Rm + np.swapaxes(Rm, 2, 3)).max())
print("pair sym        : max|R[mnrs]-R[rsmn]| =", np.abs(Rm - np.swapaxes(np.swapaxes(Rm, 0, 2), 1, 3)).max())

cands = {
    "g^{nr}g^{rs}? (nu,rho)": np.einsum("nr,rs,mnrs->ms", gi, gi, Rm),
    "g^{nr}g^{ls} (nu,si)": np.einsum("nl,rs,mnrs->ms", gi, gi, Rm),
    "g^{nr}g^{?}": np.einsum("nr,ns,mnrs->ms", gi, gi, Rm),
}
print("Ricci(engine) =\n", np.round(Ri, 6))
for k, v in cands.items():
    print(k, "max diff:", np.abs(v - Ri).max())

print("scalar candidates:",
      "p1(mr,ns)=", np.einsum("mr,ns,mnrs->", gi, gi, Rm),
      "p2(mn,rs)=", np.einsum("mn,rs,mnrs->", gi, gi, Rm),
      "p3(ms,nr)=", np.einsum("ms,nr,mnrs->", gi, gi, Rm),
      "R=", Rs)
print("mixed scalar g^{mn}Riem[mnrs] with metric g^{rs}:",
      np.einsum("mn,rs,mnrs->", gi, gn, Rm))
print("mixed2 g^{ms}g^{nr}:", np.einsum("ms,nr,mnrs->", gi, gi, Rm))