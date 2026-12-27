#!/usr/bin/env python3
"""M65 scripts/08 — R8：dim-4 駐點解之完備分類 ＋ dof 重算（更正 R5 Q4）。

預註冊：docs/15_r8_prereg.md（gates G1–G7）｜輸出：data/08_r8_stationary_completeness.json
sympy 作符號恆等式；數值判準 Fraction。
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


A, B, d, r, chi, phi, sigma = sp.symbols("A B d r chi phi sigma", real=True)

# stationarity residuals of V_mix = A v^2 rho^2 + 2 B v^2 rho^2 cos(2 chi) + 2 d v^3 rho cos(chi - phi)
# at rho = v > 0 with rho^2 = v^2 = r
R_chi = -4 * B * r ** 2 * sp.sin(2 * chi) - 2 * d * r ** 2 * sp.sin(chi - phi)
R_rho = 2 * A * r + 4 * B * r * sp.cos(2 * chi) + 2 * d * r * sp.cos(chi - phi)
R_v = 2 * A * r + 4 * B * r * sp.cos(2 * chi) + 6 * d * r * sp.cos(chi - phi)

# G1 difference identity
diff = sp.simplify(R_v - R_rho - 4 * d * r * sp.cos(chi - phi))
gate("G1 sympy: R_v - R_rho = 4 d r cos(chi - phi) identically",
     diff == 0, str(diff))

# G2: d = 0 branch
Rchi0 = sp.simplify(R_chi.subs(d, 0))
factor = sp.factor(Rchi0)
sol_chi0 = sp.solve(R_rho.subs({d: 0, chi: 0}), A)[0]
sol_chihalf = sp.solve(R_rho.subs({d: 0, chi: sp.pi / 2}), A)[0]
gate("G2 d = 0: R_chi = -4 B r^2 sin(2 chi) => sin(2chi) = 0 ; chi=0 => A = %s ; chi=pi/2 => A = %s" %
     (sol_chi0, sol_chihalf),
     sp.simplify(Rchi0 + 4 * B * r ** 2 * sp.sin(2 * chi)) == 0
     and sp.simplify(sol_chi0 + 2 * B) == 0 and sp.simplify(sol_chihalf - 2 * B) == 0,
     [str(factor), str(sol_chi0), str(sol_chihalf)])

# G3: cos(chi - phi) = 0 branch (F2)
Rrho_f2 = R_rho.subs(sp.cos(chi - phi), 0)
A_f2 = sp.solve(Rrho_f2, A)[0]
Rchi_f2 = R_chi.subs({sp.sin(chi - phi): sigma, sp.cos(chi - phi): 0})
d_f2 = sp.solve(Rchi_f2, d)[0]
gate("G3 cos(chi-phi) = 0: A = %s ; d = %s  (F2 family)" % (A_f2, d_f2),
     sp.simplify(A_f2 + 2 * B * sp.cos(2 * chi)) == 0
     and sp.simplify(d_f2 + 2 * B * sp.sin(2 * chi) / sigma) == 0,
     [str(A_f2), str(d_f2)])

# G4: completeness -- B = 0 with d-free cases collapses to trivial
triv1 = sp.solve([R_chi.subs({B: 0, d: 0}), R_rho.subs({B: 0, d: 0})], [A])
triv2 = sp.solve([R_chi.subs({B: 0, sp.cos(chi - phi): 0, sp.sin(chi - phi): sigma}),
                  R_rho.subs({B: 0, sp.cos(chi - phi): 0})], [A, d])
# sympy returns a bare dict when the solve is over a single list -> normalise to a list
if isinstance(triv1, dict):
    triv1 = [triv1]
if isinstance(triv2, dict):
    triv2 = [triv2]
gate("G4 completeness: product 4 d r cos(chi-phi) = 0 splits into {d=0} u {cos(chi-phi)=0}; "
     "B=0 sub-cases collapse to trivial (A=d=0) => 3 branches exhaustive",
     triv1 == [{A: 0}] and triv2 == [{A: 0, d: 0}], [str(triv1), str(triv2)])

# G5 stability table with Fractions
rF = Fr(123, 2)
mu2 = Fr(2)
lam = Fr(2, 123)


def hess(Av, Bv, dv, c2, s2, c1, s1):
    Drr = -2 * mu2 + 12 * lam * rF + 2 * Av * rF + 4 * Bv * rF * c2
    Dvv = Drr
    Dcc = -8 * Bv * rF * rF * c2 - 2 * dv * rF * rF * c1
    Drv = 4 * Av * rF + 8 * Bv * rF * c2 + 6 * dv * rF * c1
    return Drr, Dvv, Dcc, Drv


# chi = 0 branch: A = -2B, d = 0, cos2chi = 1, sin2chi = 0
Bv = Fr(1)
Drr, Dvv, Dcc, Drv = hess(-2 * Bv, Bv, Fr(0), Fr(1), Fr(0), Fr(0), Fr(1))
chi0_ok = (Drr == 8 and Dvv == 8 and Dcc == -8 * Bv * rF * rF and Drv == 0)
# chi = pi/2 branch: A = 2B, cos2chi = -1
Drr2, Dvv2, Dcc2, Drv2 = hess(2 * Bv, Bv, Fr(0), Fr(-1), Fr(0), Fr(0), Fr(1))
chihalf_ok = (Drr2 == 8 and Dvv2 == 8 and Dcc2 == 8 * Bv * rF * rF and Drv2 == 0)
gate("G5 stability: chi=0 branch (A=-2B): Hessian diag = (8, 8, -8 B r^2) => PD iff B < 0 ; "
     "chi=pi/2 branch (A=2B): diag = (8, 8, +8 B r^2) => PD iff B > 0 (exact)",
     chi0_ok and chihalf_ok, [str(Dcc), str(Dcc2)])

# G6 dof recount: unknowns (A,B,d,phi,chi) = 5 ; equations = 3 => 2-dim
#    exhibit two F2 solutions with the same B and distinct (A,d) at different chi
Bv = Fr(1, 100)
# chi = pi/4 : cos2chi = 0, sin2chi = 1, sigma = 1  => A = 0, d = -2B
A_a, d_a = -2 * Bv * Fr(0), -2 * Bv * Fr(1) / Fr(1)
# cos2chi = -4/5, sin2chi = 3/5, sigma = -1 => A = 8B/5, d = 6B/5
A_b, d_b = -2 * Bv * Fr(-4, 5), -2 * Bv * Fr(3, 5) / Fr(-1)
res_a = (2 * A_a * rF + 4 * Bv * rF * Fr(0) + 2 * d_a * rF * Fr(0),
         -4 * Bv * rF * rF * Fr(1) - 2 * d_a * rF * rF * Fr(1))
res_b = (2 * A_b * rF + 4 * Bv * rF * Fr(-4, 5) + 2 * d_b * rF * Fr(0),
         -4 * Bv * rF * rF * Fr(3, 5) - 2 * d_b * rF * rF * Fr(-1))
gate("G6 dof recount: 5 unknowns (A,B,d,phi,chi) - 3 equations = 2-dim ; F2 explicit 2-parameter family "
     "(B, chi): same B = 1/100 with chi=pi/4 gives (A,d) = (%s,%s) and cos2chi=-4/5 gives (%s,%s) ; both residuals 0"
     % (A_a, d_a, A_b, d_b),
     all(x == 0 for x in res_a) and all(x == 0 for x in res_b) and (A_a, d_a) != (A_b, d_b),
     dict(a=[str(A_a), str(d_a)], b=[str(A_b), str(d_b)]))

# G7 verdict
verdict_ok = (diff == 0 and chi0_ok and chihalf_ok and all(x == 0 for x in res_a)
              and all(x == 0 for x in res_b) and triv1 == [{A: 0}] and triv2 == [{A: 0, d: 0}])
gate("G7 verdict: stationary set = {chi=0, A=-2B} u {chi=pi/2, A=2B} u {F2}; stability by sign of B; "
     "residual dimension = 2 (R5 Q4 '1 dof' corrected)", verdict_ok)

res_out = dict(gates=[(n, okk, dd) for n, okk, dd in gates],
               n_pass=sum(1 for _, okk, _ in gates if okk), n_total=len(gates),
               branches=dict(b1="chi=0, A=-2B, d=0 (stable iff B<0)",
                             b2="chi=pi/2, A=2B, d=0 (stable iff B>0)",
                             b3="F2: cos(chi-phi)=0, A=-2Bcos2chi, d=-2B sin2chi/sigma (stable iff det>0)"),
               dof=dict(unknowns=5, equations=3, dim=2, note="R5 Q4 said 1 dof: missing chi"),
               verdict=dict(completeness="3 branches exhaustive (product 4 d r cos(chi-phi)=0)",
                            dof="2", correction="R5 Q4 dof 1 -> 2"))
with open(os.path.join(DATA, "08_r8_stationary_completeness.json"), "w", encoding="utf-8") as f:
    json.dump(res_out, f, ensure_ascii=False, indent=1)
print("SUMMARY: %d/%d PASS" % (res_out["n_pass"], res_out["n_total"]))
sys.exit(0 if res_out["n_pass"] == res_out["n_total"] else 1)
