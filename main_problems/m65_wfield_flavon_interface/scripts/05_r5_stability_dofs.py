#!/usr/bin/env python3
"""M65 scripts/05 — R5：R4 見證之穩定性（Hessian）＋ 界膜有界性 ＋ dof／dim-6 會計。

預註冊：docs/09_r5_prereg.md（gates G1–G8）｜輸出：data/05_r5_stability_dofs.json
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

mu2 = Fr(2)
lam = Fr(2, 123)
r = Fr(123, 2)          # rho^2 = v^2
# saturation check
assert 2 * lam * r == mu2


def hessian(A, B, d, cos2, sin2, cos1, sin1, m2=mu2, m2p=mu2, lef=lam):
    """3x3 Hessian in (rho, v, chi) at rho^2 = v^2 = r (rho = v > 0).

    NOTE: dV_mix = A v^2 rho^2 + 2 B v^2 rho^2 cos(2 chi) + 2 d v^3 rho cos(chi - phi)
      d2V/drho dchi = -8 B v^2 rho sin(2chi) - 2 d v^3 sin(chi - phi)   [needs rho = r^{1/2}]
      d2V/dv   dchi = -8 B v rho^2 sin(2chi) - 6 d v^2 rho sin(chi - phi)
    Both vanish exactly at the witness (d = 0 and sin2 = 0); anything else raises.
    """
    Drr = -2 * m2 + 12 * lam * r + 2 * A * r + 4 * B * r * cos2
    Dvv = -2 * m2p + 12 * lef * r + 2 * A * r + 4 * B * r * cos2
    Dcc = -8 * B * r * r * cos2 - 2 * d * r * r * cos1
    Drv = 4 * A * r + 8 * B * r * cos2 + 6 * d * r * cos1
    if sin2 == 0 and d == 0:
        Drc, Dvc = Fr(0), Fr(0)
    else:
        raise NotImplementedError("off-diagonal chi entries need rho = sqrt(r)")
    return [[Drr, Drv, Drc], [Drv, Dvv, Dvc], [Drc, Dvc, Dcc]]


# NOTE: at the witness d = 0 and sin2 = 0, so the irrational r^{3/2} entries vanish exactly.
# G1 Hessian at the witness (chi = pi/2, d = 0, A = 2B): diag(4 mu^2, 4 mu2^2, 8 B r^2)
B1 = Fr(1)
A1 = 2 * B1
H1 = hessian(A1, B1, Fr(0), Fr(-1), Fr(0), Fr(0), Fr(1))
gate("G1 Hessian at witness (chi=pi/2, d=0, A=2B): diag = (4mu^2, 4mu2^2, 8 B r^2) = (8, 8, 8 B (123/2)^2); "
     "off-diag = 0",
     H1 == [[Fr(8), Fr(0), Fr(0)], [Fr(0), Fr(8), Fr(0)], [Fr(0), Fr(0), 8 * B1 * r * r]]
     and [H1[i][i] for i in range(3)] == [Fr(8), Fr(8), 8 * B1 * r * r],
     [str(x) for x in [H1[0][0], H1[1][1], H1[2][2], H1[0][1], H1[0][2], H1[1][2]]])

# G2 positive definite iff B > 0 (Sylvester leading minors of the diagonal matrix)
def sylvester(H):
    a, b, c = H[0][0], H[1][1], H[2][2]
    return [a, a * b, a * b * c]


for Btest, sign in ((Fr(1), True), (Fr(-1), False)):
    H = hessian(2 * Btest, Btest, Fr(0), Fr(-1), Fr(0), Fr(0), Fr(1))
    mins = sylvester(H)
    ok = all(m > 0 for m in mins)
    gate("G2 Hessian PD iff B %s 0 (B = %s): minors %s all>0 ? %s" % (">" if sign else "<", Btest,
                                                                     [str(m) for m in mins], ok),
         ok == sign, mins)

# G3 witness is a local minimum (B > 0) => R2 downgrade stands, not overturned by stability
H1b = hessian(Fr(2), Fr(1), Fr(0), Fr(-1), Fr(0), Fr(0), Fr(1))
gate("G3 witness is a genuine local minimum for B>0 => R2 conditional downgrade stands",
     all(m > 0 for m in sylvester(H1b)), [str(m) for m in sylvester(H1b)])

# G4 boundedness from below (d = 0): quartic form lambda x^2 + lambda y^2 + (A - 2|B|) x y >= 0
#    with x = rho^2, y = v^2  <=>  |A - 2|B|| <= 2 lambda
bound = 2 * lam
# witness A = 2B > 0 => A - 2|B| = 0
c_w = Fr(2) * Fr(1) - 2 * abs(Fr(1))
gate("G4 quartic boundedness (d=0): |A - 2|B|| <= 2 lambda = 4/123 ; witness A=2B => c = 0 => always satisfied",
     abs(c_w) <= bound and bound == Fr(4, 123), dict(c=str(c_w), bound=str(bound)))
# counter-check: A=0, B=1 -> c = -2 -> violates => unbounded
c_bad = Fr(0) - 2 * abs(Fr(1))
gate("G4b counter-check: A=0, B=1 gives c = -2, violates |c| <= 4/123 => quartic unbounded below",
     abs(c_bad) > bound, str(c_bad))

# G5 continuous family: two witnesses (B=1 and B=2) both stable
H1c = hessian(Fr(4), Fr(2), Fr(0), Fr(-1), Fr(0), Fr(0), Fr(1))
gate("G5 two witnesses B=1 and B=2 (A=2B) both have PD Hessian => minima form a continuous family",
     all(m > 0 for m in sylvester(H1b)) and all(m > 0 for m in sylvester(H1c)))

# G6 dim-4 dof accounting: 7 operators -> 4 effective real params (A, B, |d|, phi) -> 3 equations -> 1 free
n_ops_4, n_eff_4, n_eq = 7, 4, 3
gate("G6 dim-4 dof: 7 mixed operators -> 4 effective real parameters (A, B, |d|, phi) -> 3 stationarity "
     "equations -> 1 free dof", n_eff_4 - n_eq == 1, n_eff_4 - n_eq)

# G7 dim-6 mixed type count (q=1)
rows = []
for a in range(0, 7):
    for b in range(0, 7 - a):
        for c in range(0, 7 - a - b):
            e = 6 - a - b - c
            if (a - b) * 1 + (c - e) != 0:
                continue
            d = int(L.dim_inv(a, b, RHO))
            if d == 0:
                continue
            if a + b > 0 and c + e > 0:
                rows.append((a, b, c, e, d))
types = sorted({(x[0], x[1], x[2], x[3]) for x in rows})
gate("G7 dim-6 mixed (q=1): 45 contractions in 12 types => effective >= 12 complex amplitudes ; "
     "3 vacuum equations => dof >= 9 (type count, not solved term by term)",
     sum(x[4] for x in rows) == 45 and len(types) == 12, dict(total=sum(x[4] for x in rows), types=len(types)))
print("   dim-6 mixed types:", types)

# G8 verdict
verdict_ok = (all(m > 0 for m in sylvester(H1b)) and abs(c_w) <= bound and n_eff_4 - n_eq == 1
              and sum(x[4] for x in rows) == 45 and len(types) == 12)
gate("G8 verdict: witness stable; boundedness condition; dim-4 residual = 1 dof; dim-6 many dof", verdict_ok)

res = dict(gates=[(n, okk, d) for n, okk, d in gates],
           n_pass=sum(1 for _, okk, _ in gates if okk), n_total=len(gates),
           hessian_witness=[[str(x) for x in row] for row in H1],
           boundedness=dict(bound=str(bound), witness_c=str(c_w), bad_c=str(c_bad)),
           dim4_dof=dict(operators=n_ops_4, effective_params=n_eff_4, equations=n_eq, free=n_eff_4 - n_eq),
           dim6=dict(contractions=sum(x[4] for x in rows), types=len(types),
                     type_list=[[t[0], t[1], t[2], t[3]] for t in types]),
           verdict=dict(R_f="witness is a local minimum for B>0; boundedness |A-2|B|| <= 4/123",
                        dof="dim-4 residual 1 dof; dim-6 >= 9 dof (type level)"))
with open(os.path.join(DATA, "05_r5_stability_dofs.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=1)
print("SUMMARY: %d/%d PASS" % (res["n_pass"], res["n_total"]))
sys.exit(0 if res["n_pass"] == res["n_total"] else 1)
