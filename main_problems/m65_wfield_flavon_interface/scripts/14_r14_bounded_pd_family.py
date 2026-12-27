#!/usr/bin/env python3
"""M65 scripts/14 — R14：R-p —— 有界 ∧ 正定之未飽和駐點（解析構造，sympy 精確）。

預註冊：docs/27_r14_prereg.md（gates G1–G5）｜輸出：data/14_r14_bounded_pd_family.json
"""
import os
import sys

sys.dont_write_bytecode = True
import json

import sympy as sp

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
os.makedirs(DATA, exist_ok=True)

gates = []


def gate(name, cond, detail=""):
    gates.append((name, bool(cond), str(detail)))
    print(("[PASS] " if cond else "[FAIL] ") + name + (" -- " + str(detail) if str(detail) != "" else ""))


lam = sp.Rational(2, 123)
r = sp.Rational(123, 2)
mu2 = sp.Integer(2)

# ansatz point
x = sp.Rational(615, 11)      # = 10 r / 11
y = sp.Rational(615, 22)      # = 5 r / 11
rho_val = sp.sqrt(x)
v_val = sp.sqrt(y)
t = v_val / rho_val           # = 1/sqrt(2)
B = sp.symbols("B", positive=True)
A = 2 * B
D = sp.Rational(2, 5) / r     # 2/(5 r)
d = D / t                     # = D sqrt(2)

chi = sp.symbols("chi", real=True)
phi = sp.symbols("phi", real=True)
rho = sp.symbols("rho", positive=True)
v = sp.symbols("v", positive=True)

V = (-mu2 * rho ** 2 + lam * rho ** 4
     - mu2 * v ** 2 + lam * v ** 4
     + A * v ** 2 * rho ** 2 + 2 * B * v ** 2 * rho ** 2 * sp.cos(2 * chi)
     + 2 * d * v ** 3 * rho * sp.cos(chi - phi))

subs_point = {rho: rho_val, v: v_val, chi: sp.pi / 2, phi: sp.pi / 2}

E1 = sp.simplify(sp.diff(V, rho).subs(subs_point) / (2 * rho_val))
E2 = sp.simplify(sp.diff(V, v).subs(subs_point) / (2 * v_val))
E3 = sp.simplify(sp.diff(V, chi).subs(subs_point))
gate("G1 sympy: stationarity at x = 615/11, y = 615/22, chi = phi = pi/2, A = 2B, d = 2 sqrt2/(5r): "
     "E1 = %s, E2 = %s, E3 = %s" % (E1, E2, E3),
     E1 == 0 and E2 == 0 and E3 == 0, dict(E1=str(E1), E2=str(E2), E3=str(E3)))

# G2: quartic boundedness
c = sp.simplify(A + 2 * B * sp.cos(sp.pi))     # A + 2B cos(2chi) at chi=pi/2
bound = sp.Rational(16, 15129)
gate("G2 c = A + 2B cos2chi = %s => c^2 = 0 < 4 lam lam1 = %s => quartic positive definite (bounded)"
     % (c, bound), c == 0 and 0 < bound, dict(c=str(c), bound=str(bound)))

# G3: Hessian
H = sp.hessian(V, (rho, v, chi)).subs(subs_point)
H = sp.simplify(H)
Hrr = sp.simplify(H[0, 0])
Hvv = sp.simplify(H[1, 1])
Hrv = sp.simplify(H[0, 1])
Hrc = sp.simplify(H[0, 2])
Hvc = sp.simplify(H[1, 2])
Hcc = sp.simplify(H[2, 2])
minor2 = sp.simplify(Hrr * Hvv - Hrv ** 2)
det = sp.simplify(H.det())

exp_Hrr = sp.Rational(76, 11)
exp_Hvv = sp.Rational(64, 11)
exp_minor2 = sp.Rational(4576, 121)
# Hcc = xy (8B - 2D) = (615/11)(615/22)(8B - 4/(5r))
exp_Hcc = sp.simplify(x * y * (8 * B - 2 * D))
gate("G3 Hessian: H_rr = %s (= 76/11), H_vv = %s (= 64/11), H_rv = %s, H_rc = %s, H_vc = %s, "
     "H_cc = %s (= xy(8B-2D)), minor2 = %s (= 4576/121 > 0), det = %s"
     % (Hrr, Hvv, Hrv, Hrc, Hvc, Hcc, minor2, det),
     sp.simplify(Hrr - exp_Hrr) == 0 and sp.simplify(Hvv - exp_Hvv) == 0
     and sp.simplify(minor2 - exp_minor2) == 0 and Hrc == 0 and Hvc == 0
     and sp.simplify(Hcc - exp_Hcc) == 0)

# PD threshold for B: Hcc > 0 <=> 8B - 2D > 0 <=> B > D/4 = 1/615
Bthr = sp.simplify(D / 4)
gate("G3b PD iff B > D/4 = %s (= 1/615): H_cc = %s > 0; det = %s > 0 there"
     % (Bthr, Hcc, det),
     Bthr == sp.Rational(1, 615), dict(B_threshold=str(Bthr)))

# G4: unsaturated + energy
Vpoint = sp.simplify(V.subs(subs_point).subs(B, 1))     # any B > 1/615
exp_V = sp.Rational(-165, 121) * r
gate("G4 unsaturated: x = %s != y = %s (x/y = 2); V = %s (= -165 r/121 = -20295/242) > V_pure = -123"
     % (x, y, Vpoint), x != y and sp.simplify(Vpoint - exp_V) == 0 and Vpoint > -123,
     dict(x=str(x), y=str(y), V=str(Vpoint), V_pure="-123"))

# G5: verdict
gate("G5 verdict: R-p = YES -- bounded (c = 0) + PD (B > 1/615) unsaturated stationary family exists; "
     "R13's 0/720 is a grid artefact (t = 1/sqrt2 irrational, sqrt(x) irrational)",
     E1 == 0 and E2 == 0 and E3 == 0 and c == 0 and sp.simplify(minor2 - exp_minor2) == 0)

res_out = dict(gates=[(n, okk, dd) for n, okk, dd in gates],
               n_pass=sum(1 for _, okk, _ in gates if okk), n_total=len(gates),
               family=dict(x=str(x), y=str(y), ratio="x/y = 2", chi="pi/2", phi="pi/2",
                           A="2B", d="2*sqrt(2)/(5r)", D=str(D), B_threshold=str(Bthr)),
               hessian=dict(Hrr=str(Hrr), Hvv=str(Hvv), Hrv=str(Hrv), Hcc=str(Hcc),
                            minor2=str(minor2), det=str(det)),
               energy=dict(V=str(Vpoint), V_pure="-123"),
               verdict=dict(R_p="YES: bounded PD unsaturated family exists (B > 1/615)",
                            R13_scope="0/720 was a grid artefact"))
with open(os.path.join(DATA, "14_r14_bounded_pd_family.json"), "w", encoding="utf-8") as f:
    json.dump(res_out, f, ensure_ascii=False, indent=1)
print("SUMMARY: %d/%d PASS" % (res_out["n_pass"], res_out["n_total"]))
sys.exit(0 if res_out["n_pass"] == res_out["n_total"] else 1)
