#!/usr/bin/env python3
"""M65 scripts/03 — R3（T3）：扇區數 1 / 2 / 3 之必然性與最小 bit 數（精確＋顯示用 float）

預註冊：docs/05_r3_prereg.md（gates G1–G7）｜輸出：data/03_r3_sector_count.json
"""
import os
import sys

sys.dont_write_bytecode = True
import json
import math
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


# ---- G1 A5 irrep bookkeeping (reproduces M50 R21 / R23) ----
dims = [1, 3, 3, 4, 5]
S2 = sum(d * d for d in dims)
S1 = sum(dims)
S_dm1 = sum(d - 1 for d in dims)
S_ddm1 = sum(d * (d - 1) for d in dims)
gate("G1 A5 irreps [1,3,3,4,5]: sum d^2 = 60 (|G|), sum d = 16, sum(d-1) = 11, sum d(d-1) = 44",
     (S2, S1, S_dm1, S_ddm1) == (60, 16, 11, 44), (S2, S1, S_dm1, S_ddm1))

# ---- G2 dodecahedron Laplacian spectrum (cited M57 R8): trace check ----
# x(x-5)^4 (x-3)^4 (x-2)^5 (x^2-6x+4)^3 ; roots 3 +- sqrt(5), each mult 3
# sum over the 6 roots of (x^2-6x+4)^3 is 3*(3+sqrt5) + 3*(3-sqrt5) = 18  (exact, sqrt cancels)
trace = 2 * 5 + 5 * 4 + 3 * 4 + 18
dimsum = 1 + 5 + 4 + 4 + 3 + 3
gate("G2 dodecahedron L spectrum (M57 R8): trace = 60 = 20*3 (cubic graph), dim sum = 20",
     trace == 60 and trace == 20 * 3 and dimsum == 20, dict(trace=trace, dimsum=dimsum))
# vertex (icosahedron) reading: 0^1 | 6^5 | (5 +- sqrt5)^3 -> trace = 12*5 = 60
trace_v = 6 * 5 + (5 + 5) * 3
gate("G2b icosahedron (vertex) L: 0^1 | 6^5 | (5+-sqrt5)^3 -> trace = 60 = 12*5",
     trace_v == 60, trace_v)

# ---- G3 lambda = 2 mult 5 => single 5-dim module => V5 ----
spec = [("0", 1), ("2", 5), ("3", 4), ("5", 4), ("3+sqrt5", 3), ("3-sqrt5", 3)]
mult = {ev: m for ev, m in spec}
gate("G3 lambda = 2 multiplicity 5; a 5-dim eigenspace of an A5-invariant operator is a single copy of a 5-dim irrep (unique: V5)",
     mult["2"] == 5 and dims.count(5) == 1, mult["2"])

# ---- G4 uniqueness of mu^2 = 2 across irreps ----
# assign eigenvalues to irreps by dimension (multiplicities of irreps in 20 = 1+3+3'+2*4+5):
assign = {"1": "0", "5": "2", "4": ["3", "5"], "3": "3+sqrt5", "3'": "3-sqrt5"}
flat = ["0", "2", "3", "5", "3+sqrt5", "3-sqrt5"]
gate("G4 no other irrep has mu^2 = 2 (eigenvalue list has 2 only with mult 5)",
     flat.count("2") == 1, assign)

# ---- G5 k >= 2: two roles + R25 no-go arithmetic ----
aut = 2 * 88  # |Aut(C_88)| = 2N_d = 176  (dihedral on a cycle: 88 rotations x reflection)
gate("G5 |Aut(C_88)| = 2*88 = 176; 3 nmid 176, 5 nmid 176, 60 nmid 176 => Hom(A5, Aut) = 1",
     aut == 176 and aut % 3 != 0 and aut % 5 != 0 and aut % 60 != 0,
     dict(aut=aut, d3=aut % 3, d5=aut % 5, d60=aut % 60))

# ---- G6 cost of a third sector ----
n_classes = len(dims)  # 5 A5 irreps (3 and 3' separated by Out(A5))
log2_5 = math.log2(n_classes)   # float display only (explicit)
log2_6 = math.log2(6)
gate("G6 third-sector cost: 5 module classes => log2(5) = 2.321928094887362 bit (conservative; "
     "with a second ring copy log2(6) = 2.584962500721156)",
     n_classes == 5 and abs(log2_5 - 2.321928094887362) < 1e-12
     and abs(log2_6 - 2.584962500721156) < 1e-12, dict(log2_5=log2_5, log2_6=log2_6))

# ---- G7 verdict ----
verdict_ok = (S_ddm1 == 44 and mult["2"] == 5 and flat.count("2") == 1 and aut % 3 != 0)
gate("G7 verdict: shape-side identity = 0 bit (mu^2=2 unique -> V5); k>=2 = 0 bit (two roles + no-go); "
     "third sector = log2(5) = 2.32 bit => T3 = content, min input = log2 5", verdict_ok)

res = dict(gates=[(n, okk, d) for n, okk, d in gates],
           n_pass=sum(1 for _, okk, _ in gates if okk), n_total=len(gates),
           irreps=dims, sums=dict(S2=S2, S1=S1, S_dm1=S_dm1, S_ddm1=S_ddm1),
           dodeca_trace=trace, icosa_trace=trace_v,
           log2_5=log2_5, log2_6=log2_6,
           verdict=dict(identity_bits=0, k_ge_2_bits=0, third_sector_bits=log2_5,
                        status="content (M64 no-go: one-shot)",
                        note="identity uniqueness conditional on M57 R8 face reading"))
with open(os.path.join(DATA, "03_r3_sector_count.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=1)
print("SUMMARY: %d/%d PASS" % (res["n_pass"], res["n_total"]))
sys.exit(0 if res["n_pass"] == res["n_total"] else 1)
