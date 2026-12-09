#!/usr/bin/python3
"""M43 scripts/_probe_flat — 診斷：引擎對「非對角平坦度量」是否報假曲率。

兩個獨立實作對打：
  (i)  本輪 scripts/00 引擎
  (ii) sympy.diffgeom 之 RiemannTensor（完全獨立程式庫）

案例：g = e^*η，e = (t, x + t y, y, z) —— Minkowski 之微分同胚像，必然平坦，
      但分量有交叉項 g_tx = y, g_xy = t。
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
g = sp.simplify(J.T * eta * J)
print("g =")
sp.pprint(g)

r = lib.curvature(g, co, (sp.Rational(1, 3), sp.Rational(1, 2), 5, sp.Rational(-2, 3)))
print("engine: max|Riem| =", mp.nstr(r["maxRiem"], 10),
      " |R| =", mp.nstr(r["R"], 10), " max|Weyl| =", mp.nstr(r["maxWeyl"], 10))

# ---- 獨立實作：sympy.diffgeom
from sympy.diffgeom import (Manifold, Patch, CoordSystem, TensorProduct,
                            metric_to_Christoffel_2nd, RiemannTensor,
                            RicciTensor, RicciScalar, tensorhead)
M = Manifold("M", 4)
P = Patch("P", M)
cs = CoordSystem("cs", P, [t, x, y, z])
Tt, Xx, Yy, Zz = cs.coord_functions()
base = cs.base_oneforms()
metric = sp.Matrix(4, 4, lambda i, j: g[i, j])
metric_dg = sum(metric[i, j] * (base[i] * base[j]) for i in range(4) for j in range(4))
assert metric_dg.tensor.rank == 2
Riem = RiemannTensor(cs, metric_dg)
R_up = Riem.data
R_down = Riem.tensor.contract(0, 1, 1).data  # 降指標：g_{a c} R^c{}_{b d e}
Rdn = sp.Matrix(4, 4, lambda i, j: sum(metric[i, k] * R_up[k][j][i][j] * 0 for k in range(4)))
# 直接以分量形式檢查（R^rho_{sigma mu nu}）
mx = 0
for rho in range(4):
    for sig in range(4):
        for mu in range(4):
            for nu in range(4):
                val = sp.simplify(R_up[rho][sig][mu][nu])
                mx = max(mx, 0 if val == 0 else 1)
print("diffgeom: 非零分量數 =", mx, "（0 ⟹ 平坦）")
print("RESULT diffgeom_flat=%s engine_max=%s" % (mx == 0, mp.nstr(r["maxRiem"], 4)))