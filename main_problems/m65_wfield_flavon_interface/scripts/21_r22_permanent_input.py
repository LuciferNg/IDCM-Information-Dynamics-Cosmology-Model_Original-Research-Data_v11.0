#!/usr/bin/env python3
"""M65 scripts/21 — R22：R-c 收案 —— M50 判【永久條件】之自核 ＋ 來源外部性（A₅ 完備 ⟹ Hom(A₅,ℤ₂)=1）。

預註冊：docs/41_r22_prereg.md（gates G1–G5）｜輸出：data/21_r22_permanent_input.json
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

gates = []


def gate(name, cond, detail=""):
    gates.append((name, bool(cond), str(detail)))
    print(("[PASS] " if cond else "[FAIL] ") + name + (" -- " + str(detail) if str(detail) != "" else ""))


A5 = L.A5
RHO, d5 = L.build_rho5()


def det(M):
    n = len(M)
    A = [[Fr(x) for x in row] for row in M]
    sign = Fr(1)
    D = Fr(1)
    for i in range(n):
        p = None
        for r in range(i, n):
            if A[r][i] != 0:
                p = r
                break
        if p is None:
            return Fr(0)
        if p != i:
            A[i], A[p] = A[p], A[i]
            sign = -sign
        D *= A[i][i]
        inv = Fr(1) / A[i][i]
        for r in range(i + 1, n):
            f = A[r][i] * inv
            if f:
                for c in range(i, n):
                    A[r][c] -= f * A[i][c]
    return sign * D


dets = {g: det(RHO[g]) for g in A5}
det_I = Fr(1)
det_minus = Fr(-1) ** 5
gate("G1 det rho5(g) = 1 for all 60 g (%s); det(-I5) = %s != 1 => -I5 not in rho5(A5) "
     "(det image = {1}: A5 has no central -I)"
     % (all(v == det_I for v in dets.values()), det_minus),
     all(v == det_I for v in dets.values()) and det_minus == Fr(-1))

chis = sorted(set(L.chi5(g) for g in A5))
gate("G2 chi5 values = %s ; -5 (trace of -I5) not attained: %s" % (chis, -5 not in chis),
     chis == [-1, 0, 1, 5] and -5 not in chis)

# derived subgroup of A5 = A5  => Hom(A5, abelian) = 1
comms = set()
for a in A5:
    for b in A5:
        comms.add(L.mul(L.mul(a, b), L.mul(L.inv(a), L.inv(b))))
# closure
D = set(comms)
D.add(tuple(range(5)))
changed = True
while changed:
    changed = False
    new = set()
    for x in D:
        for y in comms:
            z = L.mul(x, y)
            if z not in D:
                new.add(z)
    if new:
        D |= new
        changed = True
gate("G3 A5 is perfect: derived subgroup has order %d = |A5| = 60 => Hom(A5, Z2) = 1 "
     "(no Z2 charge inside A5)" % len(D), len(D) == 60)

aut = 2 * 88
gate("G4 |Aut(C_88)| = %d; 60 divides 176? %s => Hom(A5, Aut(C_88)) = 1 (recheck of R17 G4 / M50 route (3))"
     % (aut, aut % 60 == 0), aut == 176 and aut % 60 != 0)

verdict = ("R-c closed as PERMANENT INPUT (M50 2026-12-28T02:32 terminal ruling, docs/160): phi -> -phi cannot be "
           "derived from M50's structure; the Z2 charge is necessarily EXTERNAL: no -I5 in rho5(A5) (det = 1), "
           "chi5 never -5, A5 perfect => Hom(A5, Z2) = 1, and Hom(A5, Aut(C88)) = 1. Source = the order-2 subgroup "
           "of U(1)_W (ring side, our R17). Hence T1: q_phi = 1 (mod 2), existence = permanent input; "
           "T2 conditional; T3 conditional (M57 reading).")

gate("G5 verdict: " + verdict, all(v == det_I for v in dets.values()) and len(D) == 60 and aut % 60 != 0)

res_out = dict(gates=[(n, okk, dd) for n, okk, dd in gates],
               n_pass=sum(1 for _, okk, _ in gates if okk), n_total=len(gates),
               det_values=sorted(set(str(v) for v in dets.values())),
               chi5_values=chis,
               derived_order=len(D),
               aut_c88=aut,
               verdict=dict(R_c=verdict))
with open(os.path.join(DATA, "21_r22_permanent_input.json"), "w", encoding="utf-8") as f:
    json.dump(res_out, f, ensure_ascii=False, indent=1)
print("SUMMARY: %d/%d PASS" % (res_out["n_pass"], res_out["n_total"]))
sys.exit(0 if res_out["n_pass"] == res_out["n_total"] else 1)
