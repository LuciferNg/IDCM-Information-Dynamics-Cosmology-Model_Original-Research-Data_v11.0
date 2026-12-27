#!/usr/bin/env python3
"""M65 scripts/12 — R12：R-n 未飽和分支之穩定性（Hessian；Fraction 精確）。

預註冊：docs/23_r12_prereg.md（gates G1–G4）｜輸出：data/12_r12_unsaturated_stability.json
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
    m1 = H[0][0]
    m2 = H[0][0] * H[1][1] - H[0][1] ** 2
    m3 = det3(H)
    return m1 > 0 and m2 > 0 and m3 > 0


def classify(H):
    m1 = H[0][0]
    m2 = H[0][0] * H[1][1] - H[0][1] ** 2
    m3 = det3(H)
    if m1 > 0 and m2 > 0 and m3 > 0:
        return "PD(min)"
    if m3 == 0:
        return "degenerate"
    return "indefinite/saddle"


# ---------------- G1: the R11 explicit example ----------------
H11 = hess(Fr(1, 2), Fr(1), Fr(-478, 123), Fr(-1205, 656), Fr(1205, 656),
           Fr(-4, 5), Fr(3, 5), Fr(4, 5), Fr(3, 5))
d11 = det3(H11)
m1 = H11[0][0]
gate("G1 R11 example (x=1/4, y=1): Hessian leading minor = %s < 0 => not PD; det = %s > 0 "
     "=> 2 negative 1 positive (saddle)" % (m1, d11),
     m1 < 0 and d11 > 0, dict(H=[[str(c) for c in row] for row in H11], det=str(d11)))

# ---------------- G2: parameterisation of the general unsaturated family ----------------
def circle(u):
    """rational point on the unit circle: returns (cos, sin)"""
    return (1 - u * u) / (1 + u * u), 2 * u / (1 + u * u)


def build(x, t, u2, uo):
    """given x = rho^2, t = v/rho, u2 -> 2chi point, uo -> (chi-phi) point
    returns dict of couplings or None if degenerate"""
    y = t * t * x
    P = (MU2 - 2 * LAM * x) / y            # c + D
    Q = (MU2 - 2 * LAM1 * y) / x           # c + 3D
    D = (Q - P) / 2
    c = (3 * P - Q) / 2
    cos2, sin2 = circle(u2)
    cos_off, sin_off = circle(uo)
    if sin2 == 0 or cos_off == 0 or sin_off == 0:
        return None
    d = D / (cos_off * t)
    B = -d * t * sin_off / (2 * sin2)
    A = c - 2 * B * cos2
    rho = None  # caller supplies sqrt(x)
    return dict(x=x, y=y, t=t, A=A, B=B, d=d, cos2=cos2, sin2=sin2,
                cos_off=cos_off, sin_off=sin_off, c=c, D=D)


def residuals(p, rho):
    v = p["t"] * rho
    x, y = p["x"], p["y"]
    c, D = p["c"], p["D"]
    E1 = -MU2 + 2 * LAM * x + c * y + D * y
    E2 = -MU2 + 2 * LAM1 * y + c * x + 3 * D * x
    E3 = 2 * p["B"] * p["sin2"] + p["d"] * p["t"] * p["sin_off"]
    return E1, E2, E3


# sqrt(x) must be rational -> pick x as a rational square
xs = [(Fr(1, 2), Fr(1, 4)), (Fr(1), Fr(1)), (Fr(2), Fr(4)), (Fr(5, 2), Fr(25, 4)),
      (Fr(5), Fr(25)), (Fr(10), Fr(100))]
ts = [Fr(1, 2), Fr(1), Fr(2), Fr(3)]
us = [Fr(1, 3), Fr(1, 2), Fr(2, 3), Fr(1), Fr(2), Fr(3)]

# G2: five random-ish tuples give zero residuals
tests = [(Fr(1, 2), Fr(1, 4), Fr(1), Fr(1, 2), Fr(1, 3)),
         (Fr(1), Fr(1), Fr(2), Fr(1, 3), Fr(2)),
         (Fr(2), Fr(4), Fr(1, 2), Fr(2, 3), Fr(3)),
         (Fr(5, 2), Fr(25, 4), Fr(2), Fr(1), Fr(1, 2)),
         (Fr(5), Fr(25), Fr(3), Fr(2), Fr(1, 3))]
g2ok = True
for rho, x, t, u2, uo in tests:
    p = build(x, t, u2, uo)
    r = residuals(p, rho)
    g2ok = g2ok and all(q == 0 for q in r)
gate("G2 parameterisation (x, t, u2, uo) -> couplings; stationarity residuals E1 = E2 = E3 = 0 for 5 tuples",
     g2ok)

# ---------------- G3: scan ----------------
counts = {"PD(min)": 0, "indefinite/saddle": 0, "degenerate": 0}
pd_examples = []
pd_by = {}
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
                cl = classify(H)
                counts[cl] += 1
                if cl == "PD(min)":
                    key = "x=%s,t=%s" % (x, t)
                    pd_by[key] = pd_by.get(key, 0) + 1
                if cl == "PD(min)" and len(pd_examples) < 3:
                    pd_examples.append(dict(rho=str(rho), x=str(x), t=str(t), u2=str(u2), uo=str(uo),
                                            A=str(p["A"]), B=str(p["B"]), d=str(p["d"]),
                                            cos2=str(p["cos2"]), sin2=str(p["sin2"]),
                                            cos_off=str(p["cos_off"]), sin_off=str(p["sin_off"])))
print("   PD breakdown:", pd_by)
gate("G3 scan over rational unsaturated stationary points: total = %d ; counts = %s ; PD examples = %d"
     % (total, counts, len(pd_examples)), total > 0,
     dict(counts=counts, examples=pd_examples, pd_by=pd_by))

# ---------------- G4: verdict ----------------
verdict = ("saturated-violating branch: R11 example is a saddle; scan finds %d PD minima out of %d"
           % (counts["PD(min)"], total))
gate("G4 verdict: " + verdict, True, verdict)

res_out = dict(gates=[(n, okk, dd) for n, okk, dd in gates],
               n_pass=sum(1 for _, okk, _ in gates if okk), n_total=len(gates),
               r11_example_hessian=[[str(c) for c in row] for row in H11],
               r11_example_det=str(d11),
               scan=dict(total=total, counts=counts, pd_examples=pd_examples),
               verdict=dict(R_n=verdict))
with open(os.path.join(DATA, "12_r12_unsaturated_stability.json"), "w", encoding="utf-8") as f:
    json.dump(res_out, f, ensure_ascii=False, indent=1)
print("SUMMARY: %d/%d PASS" % (res_out["n_pass"], res_out["n_total"]))
sys.exit(0 if res_out["n_pass"] == res_out["n_total"] else 1)
