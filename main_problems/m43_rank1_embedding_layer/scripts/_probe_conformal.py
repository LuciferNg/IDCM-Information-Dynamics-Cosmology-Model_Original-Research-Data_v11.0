#!/usr/bin/python3
"""M43 scripts/_probe_conformal — 探針：4 維共形 Ricci 純量之正確形式（自算，非引用）。

取 g = Ω(x)² η（Ω 只依賴 x），以 sympy 從定義算 Christoffel → Ricci → R，
與兩個候選式比較：
  候選 A： R = −6 Ω⁻³ □Ω
  候選 B： R = −6 Ω⁻³ □Ω − 6 Ω⁻⁴ (∂Ω)²
  候選 C： R = −6 Ω⁻³ □Ω + 6 Ω⁻⁴ (∂Ω)²
（□ = η^{μν}∂_μ∂_ν = −∂_t² + ∇²）
"""
import sympy as sp

t, x, y, z = sp.symbols("t x y z", real=True)
co = (t, x, y, z)
Om = sp.Function("O")(x)
g = sp.diag(-Om ** 2, Om ** 2, Om ** 2, Om ** 2)

n = 4
ginv = sp.simplify(g.inv())


def christoffel():
    G = [[[sp.Integer(0) for _ in range(n)] for _ in range(n)] for _ in range(n)]
    for lam in range(n):
        for mu in range(n):
            for nu in range(n):
                G[lam][mu][nu] = sp.simplify(sum(
                    ginv[lam, s] * (sp.diff(g[mu, s], co[nu])
                                    + sp.diff(g[nu, s], co[mu])
                                    - sp.diff(g[mu, nu], co[s]))
                    for s in range(n)) / 2)
    return G


G = christoffel()
Ric = sp.zeros(n, n)
for mu in range(n):
    for nu in range(n):
        Ric[mu, nu] = sp.simplify(
            sum(sp.diff(G[lam][mu][nu], co[lam]) for lam in range(n))
            - sum(sp.diff(G[lam][mu][lam], co[nu]) for lam in range(n))
            + sum(G[lam][lam][s] * G[s][mu][nu] for lam in range(n) for s in range(n))
            - sum(G[lam][s][nu] * G[s][mu][lam] for lam in range(n) for s in range(n)))
R = sp.simplify(sum(ginv[mu, nu] * Ric[mu, nu] for mu in range(n) for nu in range(n)))
print("R[Ω(x)²η] =", sp.simplify(R))

Omr = sp.Symbol("O", positive=True)
d1 = sp.Symbol("O1", real=True)
d2 = sp.Symbol("O2", real=True)
R_expr = R.subs({sp.Derivative(Om, x): d1, sp.Derivative(Om, x, 2): d2}).subs(Om, Omr)
R_expr = sp.simplify(R_expr)
print("以 (Ω, Ω', Ω'') 表示：", sp.simplify(R_expr))

box = -d2 * 0 + d2          # □Ω = ∂_x²Ω（t 無關）
grad2 = d1 ** 2             # (∂Ω)² = (∂_xΩ)²
cA = sp.simplify(-6 * (Omr ** -3) * d2)
cB = sp.simplify(cA - 6 * (Omr ** -4) * grad2)
cC = sp.simplify(cA + 6 * (Omr ** -4) * grad2)
for name, cand in (("A", cA), ("B", cB), ("C", cC)):
    print("候選 %s 殘差 = %s" % (name, sp.simplify(R_expr - cand)))