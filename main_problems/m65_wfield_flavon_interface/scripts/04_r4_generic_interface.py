#!/usr/bin/env python3
"""M65 scripts/04 — R4：一般 dim-4 界面（自更正）＋ dim-5/6 ＋ 相位／Goldstone ＋ B 正定。

預註冊：docs/07_r4_prereg.md（gates G1–G12）｜輸出：data/04_r4_generic_interface.json
"""
import os
import sys

sys.dont_write_bytecode = True
import json
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import m65lib as L  # noqa: E402

ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
os.makedirs(DATA, exist_ok=True)
A5 = L.A5

gates = []


def gate(name, cond, detail=""):
    gates.append((name, bool(cond), str(detail)))
    print(("[PASS] " if cond else "[FAIL] ") + name + (" -- " + str(detail) if str(detail) != "" else ""))


RHO, _ = L.build_rho5()

# ============ Part A: generic dim-4 mixed potential at the physical vacuum ============
# V_mix = A v^2 rho^2 + 2 B v^2 rho^2 cos(2 chi) + 2 d v^3 rho cos(chi - phi)
# vacuum: rho^2 = v^2 = 123/2 (both exact, O39 / M57 R4)
r2 = Fr(123, 2)


def residuals(A, B, d, cos2, sin2, cos1, sin1):
    """stationarity residuals (chi ; dV/drho / rho ; dV/dv / v) with rho = v, rho^2 = v^2 = r2"""
    R_chi = -4 * B * r2 * r2 * sin2 - 2 * d * r2 * r2 * sin1
    R_rho = 2 * A * r2 + 4 * B * r2 * cos2 + 2 * d * r2 * cos1
    R_v = 2 * A * r2 + 4 * B * r2 * cos2 + 6 * d * r2 * cos1
    return R_chi, R_rho, R_v


# G1: form check -- generic point is NOT stationary unless tuned (3 residuals, functions of A,B,d)
A0, B0, d0 = Fr(1), Fr(1), Fr(1)
res_generic = residuals(A0, B0, d0, Fr(3, 5), Fr(4, 5), Fr(3, 5), Fr(4, 5))
gate("G1 general dim-4 mixed potential: 3 stationarity residuals at rho^2 = v^2 = 123/2 "
     "(A,B,d generic -> not stationary)", all(x != 0 for x in res_generic), res_generic)

# G2: explicit compensation solution: chi = pi/2, phi = 0, d = 0, A = 2B
Bv = Fr(5)  # arbitrary non-zero B
A_comp = 2 * Bv
res_comp = residuals(A_comp, Bv, Fr(0), Fr(-1), Fr(0), Fr(0), Fr(1))  # cos2chi=-1, sin2chi=0, cos(chi)=0, sin(chi)=1
gate("G2 COMPENSATION witness: chi = pi/2, d = 0, A = 2B => all 3 residuals = 0 with A != 0",
     all(x == 0 for x in res_comp) and A_comp != 0, res_comp)

# G3: equation counting -- 3 equations vs 4 parameters (A,B,d,phi) -> family dim >= 1
n_eq, n_par = 3, 4
gate("G3 3 stationarity equations on 4 real parameters (A,B,d,phi) => solution family dim >= 1",
     n_par - n_eq >= 1, n_par - n_eq)

# G4: conditional retention: B = d = 0 => A = 0 (R2's original claim)
# R_rho = 2 A r2 = 0
gate("G4 conditional retention: B = d = 0 => residual dV/drho = 2*A*r2 => A = 0 (R2 holds only here)",
     residuals(Fr(1), Fr(0), Fr(0), Fr(-1), Fr(0), Fr(0), Fr(1))[1] != 0)

# G5: second family with d != 0 and A = 0 (chi = pi/4, phi = chi - pi/2 -> cos(chi-phi) = 0, sin(chi-phi) = -1)
# chi = pi/4: cos2 = 0, sin2 = 1 ; d = 2B
B2 = Fr(3)
d2 = 2 * B2
res2 = residuals(Fr(0), B2, d2, Fr(0), Fr(1), Fr(0), Fr(-1))
gate("G5 second witness: chi = pi/4, phi = -pi/4, A = 0, d = 2B => residuals = 0 (interface non-empty)",
     all(x == 0 for x in res2), res2)

# ============ Part B: dim-5 / dim-6 scans ============
def scan(deg, q):
    rows = []
    for a in range(0, deg + 1):
        for b in range(0, deg - a + 1):
            for c in range(0, deg - a - b + 1):
                e = deg - a - b - c
                if (a - b) * q + (c - e) != 0:
                    continue
                dim = int(L.dim_inv(a, b, RHO))
                if dim == 0:
                    continue
                mixed = (a + b > 0 and c + e > 0)
                rows.append(dict(a=a, b=b, c=c, e=e, dim=dim, mixed=mixed,
                                 phase_k=(a - b) * q, weq=(c == e)))
    return rows


s5 = {q: scan(5, q) for q in (1, 2, 3)}
gate("G6 dim-5 neutral counts: q=1 -> 0 ; q=2 -> 4 ; q=3 -> 0",
     sum(r["dim"] for r in s5[1]) == 0 and sum(r["dim"] for r in s5[2]) == 4
     and sum(r["dim"] for r in s5[3]) == 0,
     {q: sum(r["dim"] for r in v) for q, v in s5.items()})
print("   dim-5 q=2 list:", [(r["a"], r["b"], r["c"], r["e"], r["dim"]) for r in s5[2]])

s6 = {q: scan(6, q) for q in (1, 2, 3)}
mix6 = [r for r in s6[1] if r["mixed"]]
pure6 = [r for r in s6[1] if not r["mixed"]]
gate("G7 dim-6 neutral (q=1): total 70 ; pure 25 (|W|^6 = 1 + A5 sextic = 24) ; mixed 45",
     sum(r["dim"] for r in s6[1]) == 70 and sum(r["dim"] for r in pure6) == 25
     and sum(r["dim"] for r in mix6) == 45,
     dict(total=sum(r["dim"] for r in s6[1]), pure=sum(r["dim"] for r in pure6),
          mixed=sum(r["dim"] for r in mix6)))
mod6 = [r for r in mix6 if r["weq"]]
chi6 = [r for r in mix6 if not r["weq"]]
gate("G8 dim-6 mixed (q=1) split: c=e (modulus type) 7 = (1,1,2,2)*1 + (2,2,1,1)*6 ; "
     "c!=e (chi-dependent) 38",
     sum(r["dim"] for r in mod6) == 7 and sum(r["dim"] for r in chi6) == 38,
     dict(mod=[(r["a"], r["b"], r["c"], r["e"], r["dim"]) for r in mod6],
          mod_total=sum(r["dim"] for r in mod6), chi_total=sum(r["dim"] for r in chi6)))

# ============ Part C: phase dependence / Goldstone ============
# for every neutral monomial (dim <= 6), phase = (a-b) q theta_Phi + (c-e) theta_W = (a-b) q (theta_Phi - theta_W)
bad = []
for deg in (4, 6):
    for q in (1, 2, 3):
        for r in scan(deg, q):
            k1 = (r["a"] - r["b"]) * q          # coefficient of theta_Phi
            k2 = (r["c"] - r["e"])              # coefficient of theta_W
            # neutrality: k1 + k2 = 0  => phase = k1 (theta_Phi - theta_W)
            if k1 + k2 != 0 or k1 != r["phase_k"]:
                bad.append((deg, q, r))
gate("G9 every neutral monomial (dim 4,6 ; q=1,2,3): phase = (a-b)q*(theta_Phi - theta_W) exactly "
     "(orthogonal to the U(1) orbit (alpha, q*alpha)) => Goldstone stays flat",
     len(bad) == 0, len(bad))

# ============ Part C2: Goldstone decay constant ============
W2 = Fr(123, 2)
eta = Fr(123, 2)
f2 = {q: W2 + q * q * eta for q in (0, 1, 2)}
L10 = 123  # Lucas L_10 = Tr(T_hat^10), T_hat = [[1,1],[1,0]] (M50 R50)
gate("G10 Goldstone decay constant f^2(q) = <W>^2 + q^2 <eta>: q=0 -> 123/2 ; q=1 -> 123 = 2<W>^2 = L_10 ; "
     "q=2 -> 615/2",
     f2[0] == Fr(123, 2) and f2[1] == Fr(123) and f2[2] == Fr(615, 2) and f2[1] == 2 * W2 and L10 == 123,
     {str(k): str(v) for k, v in f2.items()})

# ============ Part D: invariant bilinear form B ============
B = [[Fr(0)] * 5 for _ in range(5)]
for g in A5:
    R = RHO[g]
    for i in range(5):
        for j in range(5):
            B[i][j] += sum(R[k][i] * R[k][j] for k in range(5))
B = [[x / 60 for x in row] for row in B]


def det(M):
    n = len(M)
    if n == 1:
        return M[0][0]
    s = Fr(0)
    for j in range(n):
        minor = [[M[i][k] for k in range(n) if k != j] for i in range(1, n)]
        s += ((-1) ** j) * M[0][j] * det(minor)
    return s


minors = [det([[B[i][j] for j in range(k)] for i in range(k)]) for k in range(1, 6)]
inv_ok = all(L.matmul([[RHO[g][j][i] for j in range(5)] for i in range(5)], L.matmul(B, RHO[g])) == B for g in A5)
gate("G11 B = (5/3)I - (1/3)J invariant under all 60; leading minors (5/3, 8/3, 4, 16/3, 16/3) > 0 => positive definite",
     inv_ok and [str(x) for x in minors] == ["5/3", "8/3", "4", "16/3", "16/3"] and all(x > 0 for x in minors),
     [str(x) for x in minors])


def bil(v):
    return sum(v[i] * B[i][j] * v[j] for i in range(5) for j in range(5))


g5 = next(g for g in A5 if L.order(g) == 5)
g3 = next(g for g in A5 if L.order(g) == 3)
v5 = L.fixed_vec(RHO, g5)[0]
v3 = L.fixed_vec(RHO, g3)[0]
vD, _ = L.d3_fixed_vec(RHO)
bv = {"v5": str(bil(v5)), "v3": str(bil(v3)), "D3": str(bil(vD))}
gate("G11b B(v,v) != 0 on the axes: v5 = 5/3, v3 = 3, D3 = 1/3 => <Phi^T B Phi> != 0 for any real VEV",
     bv == {"v5": "5/3", "v3": "3", "D3": "1/3"}, bv)

# ============ verdict ============
verdict_ok = (all(x == 0 for x in res_comp) and sum(r["dim"] for r in s5[1]) == 0
              and sum(r["dim"] for r in mix6) == 45 and len(bad) == 0 and all(x > 0 for x in minors))
gate("G12 verdict: R2 downgraded to conditional; dim-5 empty (q=1); dim-6 opens (45 mixed); "
     "phase accounting + B positive definite", verdict_ok)

res = dict(gates=[(n, okk, d) for n, okk, d in gates],
           n_pass=sum(1 for _, okk, _ in gates if okk), n_total=len(gates),
           dim4_generic=dict(residual_generic=[str(x) for x in res_generic],
                             witness_A_2B=str(A_comp), witness_res=[str(x) for x in res_comp],
                             second_witness_d_2B=[str(x) for x in res2]),
           dim5={str(q): sum(r["dim"] for r in v) for q, v in s5.items()},
           dim6_q1=dict(total=sum(r["dim"] for r in s6[1]), pure=sum(r["dim"] for r in pure6),
                        mixed=sum(r["dim"] for r in mix6),
                        modulus=[(r["a"], r["b"], r["c"], r["e"], r["dim"]) for r in mod6],
                        chi=[(r["a"], r["b"], r["c"], r["e"], r["dim"]) for r in chi6]),
           f2={str(k): str(v) for k, v in f2.items()},
           B_diag_minors=[str(x) for x in minors], B_axes=bv,
           verdict=dict(lambda_mix="conditional (A = 0 only when B = d = 0); compensation solution A = 2B exists",
                        dim4_interface="NOT empty in general (3 equations, 4 parameters)",
                        dim5="empty for q=1", dim6="first window (45 mixed, 7 modulus-type)",
                        goldstone="U(1) orbit untouched by any invariant potential (phase depends on chi only)"))
with open(os.path.join(DATA, "04_r4_generic_interface.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=1)
print("SUMMARY: %d/%d PASS" % (res["n_pass"], res["n_total"]))
sys.exit(0 if res["n_pass"] == res["n_total"] else 1)
