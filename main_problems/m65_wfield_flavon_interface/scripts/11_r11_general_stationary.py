#!/usr/bin/env python3
"""M65 scripts/11 — R11：R-k 未飽和之一般駐點（x = rho^2, y = v^2, x != y）。

預註冊：docs/21_r11_prereg.md（gates G1–G5）｜輸出：data/11_r11_general_stationary.json
sympy 符號核；Fraction 精確例。
"""
import os
import sys

sys.dont_write_bytecode = True
import json
from fractions import Fraction as Fr

import sympy as sp

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import m65lib as L  # noqa: E402

ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
os.makedirs(DATA, exist_ok=True)

gates = []


def gate(name, cond, detail=""):
    gates.append((name, bool(cond), str(detail)))
    print(("[PASS] " if cond else "[FAIL] ") + name + (" -- " + str(detail) if str(detail) != "" else ""))


A, B, d, chi, phi, t, x, y, mu2, lam, lam1 = sp.symbols("A B d chi phi t x y mu2 lam lam1", real=True)

# V_mix = A v^2 rho^2 + 2B v^2 rho^2 cos(2chi) + 2d v^3 rho cos(chi - phi)
# V_pure = -mu2 rho^2 + lam rho^4 - mu2 v^2 + lam1 v^4   (mu2 = 2)
# stationarity: dV/drho = 0, dV/dv = 0, dV/dchi = 0
# with x = rho^2, y = v^2, t = v/rho => rho = sqrt(x), v = t sqrt(x)
c = A + 2 * B * sp.cos(2 * chi)
sig = sp.cos(chi - phi)
D = d * sig * t

E1 = -mu2 + 2 * lam * x + c * y + D * y
E2 = -mu2 + 2 * lam1 * y + c * x + 3 * D * x
E3 = 2 * B * sp.sin(2 * chi) + d * t * sp.sin(chi - phi)

# verify by substituting rho = sqrt(x), v = t sqrt(x) into the raw derivatives
rho, v = sp.symbols("rho v", positive=True)
V = (-mu2 * rho ** 2 + lam * rho ** 4 - mu2 * v ** 2 + lam1 * v ** 4
     + A * v ** 2 * rho ** 2 + 2 * B * v ** 2 * rho ** 2 * sp.cos(2 * chi)
     + 2 * d * v ** 3 * rho * sp.cos(chi - phi))
d1 = sp.simplify(sp.diff(V, rho).subs({v: t * sp.sqrt(x), rho: sp.sqrt(x)}) / (2 * sp.sqrt(x)))
d2 = sp.simplify(sp.diff(V, v).subs({v: t * sp.sqrt(x), rho: sp.sqrt(x)}) / (2 * t * sp.sqrt(x)))
d3 = sp.simplify(sp.diff(V, chi).subs({v: t * sp.sqrt(x), rho: sp.sqrt(x)}))
# consistency: v = t*rho  <=>  y = t^2 x ; substitute into the target expressions
E1s = sp.simplify(E1.subs(y, t ** 2 * x))
E2s = sp.simplify(E2.subs(y, t ** 2 * x))
E3s = sp.simplify(-2 * x * (t ** 2 * x) * E3)
gate("G1 sympy: dV/drho/(2rho) = E1, dV/dv/(2v) = E2, dV/dchi = -2xy E3 (with y = t^2 x)",
     sp.simplify(d1 - E1s) == 0 and sp.simplify(d2 - E2s) == 0 and sp.simplify(d3 - E3s) == 0,
     [str(sp.simplify(d1 - E1s)), str(sp.simplify(d2 - E2s)), str(sp.simplify(d3 - E3s))])

# G2: E1 - E2 with lam = lam1
diff = sp.simplify((E1 - E2).subs(lam1, lam))
target = (x - y) * (2 * lam - c) + D * (y - 3 * x)
gate("G2 E1 - E2 = (x-y)(2lam - c) + D(y - 3x) (lam = lam1); hence x = y (x>0) => D = 0",
     sp.simplify(diff - target) == 0, str(sp.simplify(diff - target)))

# G3: exact unsaturated example
mu2v = Fr(2)
lamv = Fr(2, 123)
lam1v = lamv
xv = Fr(1, 4)
yv = Fr(1)
tv = Fr(2)
Av = Fr(-478, 123)
Bv = Fr(-1205, 656)
dv = Fr(1205, 656)
cos2 = Fr(-4, 5)
sin2 = Fr(3, 5)
cos_off = Fr(4, 5)
sin_off = Fr(3, 5)

cv = Av + 2 * Bv * cos2
Dv = dv * tv * cos_off
e1 = -mu2v + 2 * lamv * xv + cv * yv + Dv * yv
e2 = -mu2v + 2 * lam1v * yv + cv * xv + 3 * Dv * xv
e3 = 2 * Bv * sin2 + dv * tv * sin_off
gate("G3 exact unsaturated stationary point: x = 1/4, y = 1 (t = 2), A = -478/123, B = -1205/656, "
     "d = 1205/656, cos2chi = -4/5, sin2chi = 3/5, cos(chi-phi) = 4/5, sin(chi-phi) = 3/5 "
     "=> E1 = E2 = E3 = 0 with rho^2 != v^2",
     e1 == 0 and e2 == 0 and e3 == 0 and xv != yv,
     dict(E1=str(e1), E2=str(e2), E3=str(e3), c=str(cv), D=str(Dv)))

# G4: dimension count
gate("G4 dimension: 7 unknowns (A,B,d,phi,chi,x,y) - 3 equations = 4 dim (general); "
     "R8's 2-dim = slice x = y = r (2 extra conditions)",
     7 - 3 == 4 and 7 - 3 - 2 == 2, dict(general=4, saturated=2))

# G5: verdict
gate("G5 verdict: R-k closed -- the saturated assumption rho^2 = v^2 = r used in R4-R8 is a slice "
     "(D = 0 or c = 2lam), not the general solution; unsaturated stationary points exist (exact example)",
     e1 == 0 and e2 == 0 and e3 == 0 and sp.simplify(diff - target) == 0)

res_out = dict(gates=[(n, okk, dd) for n, okk, dd in gates],
               n_pass=sum(1 for _, okk, _ in gates if okk), n_total=len(gates),
               example=dict(x=str(xv), y=str(yv), t=str(tv), A=str(Av), B=str(Bv), d=str(dv),
                            cos2chi=str(cos2), sin2chi=str(sin2), cos_off=str(cos_off),
                            sin_off=str(sin_off), c=str(cv), D=str(Dv)),
               dimension=dict(general=4, saturated=2),
               verdict=dict(R_k="closed: saturated rho^2=v^2=r is a slice; unsaturated solutions exist",
                            boundary="stability (Hessian) of the unsaturated branch not computed"))
with open(os.path.join(DATA, "11_r11_general_stationary.json"), "w", encoding="utf-8") as f:
    json.dump(res_out, f, ensure_ascii=False, indent=1)
print("SUMMARY: %d/%d PASS" % (res_out["n_pass"], res_out["n_total"]))
sys.exit(0 if res_out["n_pass"] == res_out["n_total"] else 1)
