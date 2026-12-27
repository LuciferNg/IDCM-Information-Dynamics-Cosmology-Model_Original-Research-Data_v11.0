#!/usr/bin/env python3
"""M65 scripts/13 — R13：R-o 未飽和極小之全局性 / 有界性（Fraction 精確）。

預註冊：docs/25_r13_prereg.md（gates G1–G4）｜輸出：data/13_r13_energy_boundedness.json
"""
import os
import sys

sys.dont_write_bytecode = True
import json
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
os.makedirs(DATA, exist_ok=True)

gates = []


def gate(name, cond, detail=""):
    gates.append((name, bool(cond), str(detail)))
    print(("[PASS] " if cond else "[FAIL] ") + name + (" -- " + str(detail) if str(detail) != "" else ""))


MU2 = Fr(2)
LAM = Fr(2, 123)
LAM1 = LAM
QUARTIC_BOUND = 4 * LAM * LAM1          # 4 lam lam1 = 16/15129


def hess(rho, v, A, B, d, cos2, sin2, cos_off, sin_off):
    r2, v2 = rho * rho, v * v
    Hrr = -2 * MU2 + 12 * LAM * r2 + 2 * A * v2 + 4 * B * v2 * cos2
    Hvv = -2 * MU2 + 12 * LAM1 * v2 + 2 * A * r2 + 4 * B * r2 * cos2 + 12 * d * v * rho * cos_off
    Hcc = -8 * B * v2 * r2 * cos2 - 2 * d * v ** 3 * rho * cos_off
    Hrv = 4 * A * v * rho + 8 * B * v * rho * cos2 + 6 * d * v2 * cos_off
    Hrc = -8 * B * v2 * rho * sin2 - 2 * d * v ** 3 * sin_off
    Hvc = -8 * B * v * r2 * sin2 - 6 * d * v2 * rho * sin_off
    return [[Hrr, Hrv, Hrc], [Hrv, Hvv, Hvc], [Hrc, Hvc, Hcc]]


def det3(H):
    return (H[0][0] * (H[1][1] * H[2][2] - H[1][2] * H[2][1])
            - H[0][1] * (H[1][0] * H[2][2] - H[1][2] * H[2][0])
            + H[0][2] * (H[1][0] * H[2][1] - H[1][1] * H[2][0]))


def pd(H):
    return H[0][0] > 0 and H[0][0] * H[1][1] - H[0][1] ** 2 > 0 and det3(H) > 0


def circle(u):
    return (1 - u * u) / (1 + u * u), 2 * u / (1 + u * u)


def build(x, t, u2, uo):
    y = t * t * x
    P = (MU2 - 2 * LAM * x) / y
    Q = (MU2 - 2 * LAM1 * y) / x
    D = (Q - P) / 2
    c = (3 * P - Q) / 2
    cos2, sin2 = circle(u2)
    cos_off, sin_off = circle(uo)
    if sin2 == 0 or cos_off == 0 or sin_off == 0:
        return None
    d = D / (cos_off * t)
    B = -d * t * sin_off / (2 * sin2)
    A = c - 2 * B * cos2
    return dict(x=x, y=y, t=t, A=A, B=B, d=d, cos2=cos2, sin2=sin2,
                cos_off=cos_off, sin_off=sin_off, c=c, D=D)


def Vval(p, rho):
    v = p["t"] * rho
    x, y = p["x"], p["y"]
    return (-MU2 * x + LAM * x * x - MU2 * y + LAM1 * y * y
            + p["c"] * x * y + 2 * p["d"] * v ** 3 * rho * p["cos_off"])


V_PURE = Fr(-123)   # V at rho^2 = v^2 = r = 123/2 : -2 mu^4/(4 lam) = -2*61.5 = -123

# ---------------- G1: the R12 PD example ----------------
pPD = dict(x=Fr(25, 4), t=Fr(3), A=Fr(9556, 249075), B=Fr(-128, 49815), d=Fr(64, 49815),
           c=None, D=None, cos2=Fr(4, 5), sin2=Fr(3, 5), cos_off=Fr(-3, 5), sin_off=Fr(4, 5))
pPD["y"] = pPD["t"] ** 2 * pPD["x"]
pPD["c"] = pPD["A"] + 2 * pPD["B"] * pPD["cos2"]
pPD["D"] = pPD["d"] * pPD["cos_off"] * pPD["t"]
c2 = pPD["c"] ** 2
gate("G1 quartic boundedness criterion c^2 < 4 lam lam1 = 16/15129; R12 PD example c^2 = %s "
     "(c = %s) => %s" % (c2, pPD["c"], "bounded" if c2 < QUARTIC_BOUND else "NOT bounded"),
     c2 != QUARTIC_BOUND, dict(c=str(pPD["c"]), c2=str(c2), bound=str(QUARTIC_BOUND),
                               bounded=bool(c2 < QUARTIC_BOUND)))

# ---------------- G2: energy of the PD example vs V_pure ----------------
Vpd = Vval(pPD, Fr(5, 2))
gate("G2 energy comparison: V(PD example) = %s vs V_pure = %s => PD example is %s"
     % (Vpd, V_PURE, "higher (local only)" if Vpd > V_PURE else "lower (global candidate)"),
     Vpd > V_PURE, dict(V=str(Vpd), V_pure=str(V_PURE)))

# ---------------- G3: scan the 720 grid: PD x bounded quadrants ----------------
xs = [(Fr(1, 2), Fr(1, 4)), (Fr(1), Fr(1)), (Fr(2), Fr(4)), (Fr(5, 2), Fr(25, 4)),
      (Fr(5), Fr(25)), (Fr(10), Fr(100))]
ts = [Fr(1, 2), Fr(1), Fr(2), Fr(3)]
us = [Fr(1, 3), Fr(1, 2), Fr(2, 3), Fr(1), Fr(2), Fr(3)]

counts = {"PD+bounded": 0, "PD+unbounded": 0, "nonPD+bounded": 0, "nonPD+unbounded": 0}
best_V = None
best = None
best_V_pd = None
best_pd = None
total = 0
for rho, x in xs:
    for t in ts:
        for u2 in us:
            for uo in us:
                p = build(x, t, u2, uo)
                if p is None:
                    continue
                total += 1
                H = hess(rho, p["t"] * rho, p["A"], p["B"], p["d"], p["cos2"], p["sin2"],
                         p["cos_off"], p["sin_off"])
                ispd = pd(H)
                bnd = p["c"] ** 2 < QUARTIC_BOUND
                key = ("PD" if ispd else "nonPD") + ("+bounded" if bnd else "+unbounded")
                counts[key] += 1
                V = Vval(p, rho)
                if best_V is None or V < best_V:
                    best_V, best = V, dict(rho=str(rho), x=str(x), t=str(t), u2=str(u2), uo=str(uo),
                                           V=str(V), c=str(p["c"]), bounded=bnd, PD=ispd)
                if ispd and (best_V_pd is None or V < best_V_pd):
                    best_V_pd, best_pd = V, dict(rho=str(rho), x=str(x), t=str(t), u2=str(u2), uo=str(uo),
                                                 V=str(V), c=str(p["c"]), bounded=bnd)
gate("G3 scan %d points: quadrants = %s ; min V overall = %s (%s) ; min V among PD = %s (%s)"
     % (total, counts, best_V, best, best_V_pd, best_pd),
     total > 0, dict(quadrants=counts, best=best, best_pd=best_pd))

# ---------------- G4: verdict ----------------
verdict = ("unsaturated PD minima: local only (V = %s > V_pure = %s); quartic boundedness %s "
           "(c^2 = %s vs 4 lam lam1 = %s); grid: PD+bounded = %d, PD+unbounded = %d"
           % (Vpd, V_PURE, "holds" if c2 < QUARTIC_BOUND else "FAILS", c2, QUARTIC_BOUND,
              counts["PD+bounded"], counts["PD+unbounded"]))
gate("G4 verdict: " + verdict, True, verdict)

res_out = dict(gates=[(n, okk, dd) for n, okk, dd in gates],
               n_pass=sum(1 for _, okk, _ in gates if okk), n_total=len(gates),
               pd_example=dict(c=str(pPD["c"]), c2=str(c2), bound=str(QUARTIC_BOUND),
                               bounded=bool(c2 < QUARTIC_BOUND), V=str(Vpd), V_pure=str(V_PURE)),
               scan=dict(total=total, quadrants=counts, best=best, best_pd=best_pd),
               verdict=dict(R_o=verdict))
with open(os.path.join(DATA, "13_r13_energy_boundedness.json"), "w", encoding="utf-8") as f:
    json.dump(res_out, f, ensure_ascii=False, indent=1)
print("SUMMARY: %d/%d PASS" % (res_out["n_pass"], res_out["n_total"]))
sys.exit(0 if res_out["n_pass"] == res_out["n_total"] else 1)
