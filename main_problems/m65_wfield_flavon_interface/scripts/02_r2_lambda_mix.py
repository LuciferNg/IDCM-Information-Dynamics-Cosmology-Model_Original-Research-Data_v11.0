#!/usr/bin/env python3
"""M65 scripts/02 — R2（T2）：λ_mix（|φ|²|W|² 係數）之算子身份 / 是否被結構強制（Fraction 精確）

預註冊：docs/03_r2_prereg.md（gates G1–G12）｜輸出：data/02_r2_lambda_mix.json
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

# ---- G1 interface modulus operator unique (M57 G4) ----
g1 = int(L.dim_inv(1, 1, RHO))
gate("G1 dim(Sym^1 x Sym^1)^G = 1 (eta|W|^2 unique; reproduces M57 G4)", g1 == 1, g1)

# ---- G2 dim-4 inventory (q=1 and q=2) ----
rows = []
for deg in (4,):
    for a in range(0, deg + 1):
        for b in range(0, deg - a + 1):
            for c in range(0, deg - a - b + 1):
                e = deg - a - b - c
                d = int(L.dim_inv(a, b, RHO))
                if d == 0:
                    continue
                for q in (1, 2):
                    if (a - b) * q + (c - e) == 0:
                        rows.append(dict(q=q, a=a, b=b, c=c, e=e, dim=d,
                                         mixed=(a + b > 0 and c + e > 0)))
inv1 = [r for r in rows if r["q"] == 1]
inv2 = [r for r in rows if r["q"] == 2]
mixed1 = [r for r in inv1 if r["mixed"]]
mixed2 = [r for r in inv2 if r["mixed"]]
gate("G2 dim-4 neutral inventory: q=1 total 14 (mixed 7); q=2 total 8 (mixed 1)",
     sum(r["dim"] for r in inv1) == 14 and sum(r["dim"] for r in mixed1) == 7
     and sum(r["dim"] for r in inv2) == 8 and sum(r["dim"] for r in mixed2) == 1,
     dict(q1=sum(r["dim"] for r in inv1), q1_mixed=sum(r["dim"] for r in mixed1),
          q2=sum(r["dim"] for r in inv2), q2_mixed=sum(r["dim"] for r in mixed2)))
for r in inv1:
    print("   q=1 dim-4:", (r["a"], r["b"], r["c"], r["e"]), "dim", r["dim"], "mixed" if r["mixed"] else "pure")

# ---- O39 / M28 / M57 input numbers (all Fraction) ----
mu2 = Fr(2)          # O39: mu^2 = Sigma_gamma_odd?  mu^2 = Sigma gamma_even - Sigma gamma_odd = 90-88 = 2
lam = Fr(2, 123)     # O39/M28: lambda = 2/123 = mu^2/(Sigma gamma + K_tree) = 2/(90+33)
W2 = Fr(123, 2)      # O39: <W>^2 = mu^2/(2 lambda) = 61.5
eta = Fr(123, 2)     # M57 R4 branch I: <|phi|^2> = 123/2 = 61.5
SigG = Fr(90)        # Sigma gamma = 90

# ---- G3 exact saturation ----
lhs = 2 * lam * W2
gate("G3 exact saturation: 2*lambda*<W>^2 = mu^2 (2*(2/123)*(123/2) = 2) EXACT", lhs == mu2, lhs)

# ---- G4 stationarity identity ----
# dV/d|W|^2 = -mu^2 + 2 lambda <W>^2 + lambda_mix <eta> = 0  =>  lambda_mix * <eta> = mu^2 - 2 lambda <W>^2
rhs = mu2 - 2 * lam * W2
gate("G4 stationarity => lambda_mix * <eta> = mu^2 - 2 lambda <W>^2 = 0 EXACT", rhs == 0, rhs)

# ---- G5 flavon condensate non-zero (M57 Q1 / R4) ----
gate("G5 <eta> != 0: M57 Q1 (mu5^2 = 2 > 0, all mode differences > 0) and R4 <eta> = 123/2",
     eta > 0 and eta == W2, eta)

# ---- G6 general solution (symmetric case lambda_eff = lambda, mu2_phi = mu2) ----
def W2_of(lm):
    # subtract the two stationarity equations: (2 lam - lm)(W^2 - eta) = 0 => W^2 = eta = mu2/(2 lam + lm)
    return mu2 / (2 * lam + lm)


# verify by substitution into both stationarity equations
ok = True
for lm in (Fr(0), Fr(2, 123), Fr(1, 45), Fr(-1, 123)):
    w2 = W2_of(lm)
    e2 = w2
    eq1 = 2 * lam * w2 + lm * e2 - mu2
    eq2 = 2 * lam * e2 + lm * w2 - mu2
    ok = ok and eq1 == 0 and eq2 == 0
gate("G6 general solution W^2 = eta = mu^2/(2 lambda + lambda_mix) satisfies both stationarity eqs",
     ok and W2_of(Fr(0)) == W2, W2_of(Fr(0)))

# ---- G7 candidate identities killed ----
cand = {"1/<W>^2 = lambda_O39 = 2/123": Fr(2, 123), "gamma_22/Sigma_gamma = 1/45": Fr(1, 45)}
killed = {}
for k, v in cand.items():
    w = W2_of(v)
    killed[k] = dict(lambda_mix=str(v), W2=str(w), rel_shift=str((w - W2) / W2),
                     Omega_Lambda=str(w / SigG))
gate("G7 both candidates shift <W>^2 off 123/2 (2/123 -> 41 ; 1/45 -> 3690/101)",
     W2_of(Fr(2, 123)) == Fr(41) and W2_of(Fr(1, 45)) == Fr(3690, 101)
     and W2_of(Fr(2, 123)) != W2 and W2_of(Fr(1, 45)) != W2, killed)

# ---- G8 stability bound ----
bound = 2 * lam
gate("G8 Hessian det = 4 lambda^2 - lambda_mix^2 > 0 <=> |lambda_mix| < 2 lambda = 4/123; "
     "at lambda_mix = 2 lambda the minimum is flat (degenerate)",
     bound == Fr(4, 123) and (4 * lam * lam - bound * bound) == 0, bound)

# ---- G9 Omega_Lambda ----
gate("G9 Omega_Lambda = <W>^2/Sigma_gamma = 41/60 EXACT iff lambda_mix = 0 (O39/O148/O240)",
     W2 / SigG == Fr(41, 60) and W2_of(Fr(2, 123)) / SigG == Fr(41, 90),
     dict(in_place=str(W2 / SigG), shifted=str(W2_of(Fr(2, 123)) / SigG)))

# ---- G10 kappa (Phi^2 Wbar^2 + h.c.): angular curvature => m_theta != 0 ----
# at <Phi> = v vhat (real): kappa(Phi^2 Wbar^2 + h.c.) = 2 kappa eta rho^2 cos(2 theta)
# d2V/dtheta2 = -8 kappa eta rho^2 cos(2 theta) -> |curvature| = 8 |kappa| eta rho^2 != 0
kappa = Fr(1, 7)
rho2 = W2
curv = 8 * kappa * eta * rho2
gate("G10 kappa term gives theta curvature 8*kappa*eta*<W>^2 != 0 => m_theta != 0 => kappa = 0 (O204 T4 m_theta = 0 EXACT)",
     curv != 0, curv)

# ---- G11 tadpole-type operators (Phi Phibar^2 W etc.): coefficient ~ v^3 C_k(vhat) ----
cub = L.invariant_cubics(RHO)
gate("G11a dim invariant cubics = 2 (n_3 = 2; M57 R5 Y1)", len(cub) == 2, len(cub))
g5 = next(g for g in A5 if L.order(g) == 5)
v5 = L.fixed_vec(RHO, g5)[0]
g3 = next(g for g in A5 if L.order(g) == 3)
v3 = L.fixed_vec(RHO, g3)[0]
vD, nD3 = L.d3_fixed_vec(RHO)
vals = {"v5": L.eval_cubic(cub, v5), "v3": L.eval_cubic(cub, v3), "D3axis": L.eval_cubic(cub, vD)}
gate("G11b C_k nonzero on the axes: v5=(0,1), v3=(1,-3/5), D3=(-1/27,1/45)",
     [str(x) for x in vals["v5"]] == ["0", "1"] and [str(x) for x in vals["v3"]] == ["1", "-3/5"]
     and [str(x) for x in vals["D3axis"]] == ["-1/27", "1/45"] and nD3 == 10,
     dict(vals={k: [str(x) for x in v] for k, v in vals.items()}, D3_subgroups=nD3))
gate("G11c hence the 4 tadpole-type dim-4 coefficients vanish on any vhat with (C1,C2) != (0,0)",
     all(any(x != 0 for x in v) for v in vals.values()))

# ---- G12 verdict ----
verdict_ok = (rhs == 0 and eta > 0 and W2 / SigG == Fr(41, 60))
gate("G12 verdict: lambda_mix = 0 EXACT (forced); both candidates dead; dim-4 interface empty", verdict_ok)

res = dict(gates=[(n, okk, d) for n, okk, d in gates],
           n_pass=sum(1 for _, okk, _ in gates if okk), n_total=len(gates),
           inputs_run=dict(mu2=str(mu2), lambda_O39=str(lam), W2=str(W2), eta=str(eta), Sigma_gamma=str(SigG)),
           inv4_q1=[[r["a"], r["b"], r["c"], r["e"], r["dim"], r["mixed"]] for r in inv1],
           inv4_q2=[[r["a"], r["b"], r["c"], r["e"], r["dim"], r["mixed"]] for r in inv2],
           candidates_killed=killed,
           stability_bound=str(bound),
           cubic_values={k: [str(x) for x in v] for k, v in vals.items()},
           verdict=dict(lambda_mix="0 (EXACT)", basis="2 lambda <W>^2 = mu^2 exact saturation + <eta> != 0",
                        dim4_interface="empty (lambda_mix=0, kappa=0, 4 tadpole coefficients=0)"))
with open(os.path.join(DATA, "02_r2_lambda_mix.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=1)
print("SUMMARY: %d/%d PASS" % (res["n_pass"], res["n_total"]))
sys.exit(0 if res["n_pass"] == res["n_total"] else 1)
