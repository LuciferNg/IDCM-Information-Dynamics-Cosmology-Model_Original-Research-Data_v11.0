#!/usr/bin/python3
"""M43 scripts/_probe_fd — 診斷有限差分 V^μ 與散度。"""
import mpmath as mp
import sympy as sp

mp.mp.dps = 50
t, x, y, z = sp.symbols("t x y z", real=True)
co = (t, x, y, z)
eta = sp.diag(-1, 1, 1, 1)
Om = 1 + x ** 2 + sp.Rational(1, 2) * y * z

V = [sp.simplify(sum(Om * eta[mu, nu] * sp.diff(Om, co[nu]) for nu in range(4)))
     for mu in range(4)]
print("V^μ =", V)
Vf = [sp.lambdify(co, v, modules="mpmath") for v in V]
pt = [(mp.mpf(1) / 3), (mp.mpf(1) / 2), (mp.mpf(-1) / 4), (mp.mpf(2) / 5)]
print("V @pt =", [mp.nstr(f(*pt), 8) for f in Vf])

h = mp.mpf("1e-5")
div = mp.mpf(0)
for mu in range(4):
    pp = list(pt)
    pm = list(pt)
    pp[mu] += h
    pm[mu] -= h
    d = (mp.mpf(Vf[mu](*pp)) - mp.mpf(Vf[mu](*pm))) / (2 * h)
    print("mu=%d  dV = %s" % (mu, mp.nstr(d, 10)))
    div += d
print("div_fd =", mp.nstr(div, 12))
print("div_sym(Om) =", sp.simplify(sum(sp.diff(V[mu], co[mu]) for mu in range(4))))