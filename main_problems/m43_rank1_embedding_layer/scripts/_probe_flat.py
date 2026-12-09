#!/usr/bin/python3
"""M43 scripts/_probe_flat — 診斷探針（保留為時序證據，非正典鏈）。

背景：scripts/02 首跑 6/17 FAIL（三個非平凡 e 全報假曲率）。本探針用以分辨
      「引擎錯」抑或「拉回公式錯」：
      以 e = (t, x + t y, y, z)（Minkowski 之微分同胚像，必然平坦，但分量帶交叉項
      g_tx = y）作對打。若引擎對該度量報 Riem ≠ 0 ⟹ 引擎錯；若報 0 而 e1 報非零 ⟹
      公式（指標次序）錯。

結果（2026-12-10 06:14）：引擎 1.2e−59，e1 報 42.3 ⟹ 判定為公式錯（JᵀηJ → JηJᵀ）。
"""
import os
import sys

import sympy as sp
import mpmath as mp

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from importlib import import_module
lib = import_module("00_curv_lib")

mp.mp.dps = 60
t, x, y, z = sp.symbols("t x y z", real=True)
co = (t, x, y, z)
eta = sp.diag(-1, 1, 1, 1)

fields = [t, x + t * y, y, z]
J = sp.Matrix(4, 4, lambda mu, a: sp.diff(fields[a], co[mu]))
g = sp.simplify(J * eta * J.T)
print("g（shear 拉回，正確式 JηJᵀ）= ")
sp.pprint(g)

pt = (sp.Rational(1, 3), sp.Rational(1, 2), 5, sp.Rational(-2, 3))
r = lib.curvature(g, co, pt)
print("engine: max|Riem| =", mp.nstr(r["maxRiem"], 10),
      " |R| =", mp.nstr(r["R"], 10), " max|Weyl| =", mp.nstr(r["maxWeyl"], 10))
ok = r["maxRiem"] < mp.mpf("1e-40")
print("[%s] P1    shear diffeo of Minkowski 必須平坦（交叉項 g_tx = %s）"
      % ("PASS" if ok else "FAIL", mp.nstr(r["g"][0][1], 3)))
print("RESULT %d/%d PASS" % (1 if ok else 0, 1))
sys.exit(0 if ok else 1)