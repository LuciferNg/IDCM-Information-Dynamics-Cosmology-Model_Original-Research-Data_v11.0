#!/usr/bin/python3
"""M43 scripts/_probe_d3 — 診斷 D3b 之分解恆等式殘差。"""
import sympy as sp

t, x, y, z = sp.symbols("t x y z", real=True)
co = (t, x, y, z)
etainv = sp.diag(-1, 1, 1, 1)
Om = 1 + x ** 2 + sp.Rational(1, 2) * y * z
W = sp.Function("W")(t)


def grad_sq(O):
    return sum(etainv[i, j] * sp.diff(O, co[i]) * sp.diff(O, co[j])
               for i in range(4) for j in range(4))


def div_O(O):
    tot = sp.Integer(0)
    for mu in range(4):
        Vmu = sum(O * etainv[mu, nu] * sp.diff(O, co[nu]) for nu in range(4))
        tot += sp.diff(Vmu, co[mu])
    return tot


def div_gen(V):
    return sum(sp.diff(V[mu], co[mu]) for mu in range(4))


def V_of(fac):
    return [sum(fac * etainv[mu, nu] * sp.diff(Om, co[nu]) for nu in range(4))
            for mu in range(4)]


lhs = W * (6 * grad_sq(Om) - 6 * div_O(Om))
rhs = (6 * W * grad_sq(Om) - 6 * div_gen([W * Om * v for v in V_of(Om)])
       + 6 * sum(sp.diff(W, co[mu]) *
                 sum(Om * etainv[mu, nu] * sp.diff(Om, co[nu]) for nu in range(4))
                 for mu in range(4)))
print("lhs =", sp.simplify(lhs))
print("rhs =", sp.simplify(rhs))
print("lhs − rhs =", sp.simplify(sp.expand(lhs - rhs)))
print("lhs − rhs (simplify only) =", sp.simplify(lhs - rhs))
print("div_O(Om) =", sp.simplify(div_O(Om)))
print("div_gen(V_of(Om)) − div_O =", sp.simplify(div_gen(V_of(Om)) - div_O(Om)))