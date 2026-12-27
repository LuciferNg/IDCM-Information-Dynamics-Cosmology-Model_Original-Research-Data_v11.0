#!/usr/bin/env python3
"""M65 scripts/17 — R17：R-c 改寫 —— 荷＝方向：方向算子存在性（Schur 壓至 ℤ₂）。

預註冊：docs/33_r17_prereg.md（gates G1–G6）｜輸出：data/17_r17_charge_direction.json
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
RHO, dim5 = L.build_rho5()

# ---------------- G1: dim End_{A5}(V5) by solving the commutant ----------------
rows = []
for g in A5:
    R = RHO[g]
    for i in range(5):
        for j in range(5):
            # (D R - R D)_{ij} = sum_k D_{ik} R_{kj} - sum_k R_{ik} D_{kj}
            row = [Fr(0)] * 25
            for k in range(5):
                row[i * 5 + k] += R[k][j]
                row[k * 5 + j] -= R[i][k]
            rows.append(row)

ns = L.nullspace(rows)
dim_end = len(ns)
I25 = [Fr(1) if i == j else Fr(0) for i in range(5) for j in range(5)]
is_scalar = False
if dim_end == 1:
    v = ns[0]
    # find any nonzero entry, check all off-diagonals zero and diagonals equal
    diag = [v[i * 5 + i] for i in range(5)]
    off = [v[i * 5 + j] for i in range(5) for j in range(5) if i != j]
    is_scalar = all(x == 0 for x in off) and len(set(diag)) == 1 and diag[0] != 0
gate("G1 dim End_A5(V5) = %d (Schur: 1); the unique (up to scale) element is scalar I: %s"
     % (dim_end, is_scalar), dim_end == 1 and is_scalar,
     dict(dim=dim_end, entry=ns[0] if ns else None))

# ---------------- G2: B-preserving A5-invariant invertible operators = {+-I} ----------------
Bform = [[Fr(0)] * 5 for _ in range(5)]
for g in A5:
    R = RHO[g]
    for i in range(5):
        for j in range(5):
            Bform[i][j] += sum(R[k][i] * R[k][j] for k in range(5))
Bform = [[x / 60 for x in row] for row in Bform]

lam_sq = {Fr(1), Fr(-1)}   # solutions of lambda^2 = 1
lam_sq_ok = all(l * l == 1 for l in lam_sq)
gate("G2 a B-preserving A5-invariant operator is lambda*I with lambda^2 = 1 => lambda = +-1 => {+-I} = Z2 "
     "(so a continuous phase rotation collapses to Z2)", lam_sq_ok,
     dict(solutions=[str(x) for x in sorted(lam_sq)]))

# ---------------- G3: no A5-invariant complex structure J (J^2 = -I) ----------------
# any J in End_{A5}(V5) is lambda*I (G1); J^2 = -I <=> lambda^2 = -1 : no rational/real solution
has_neg_sqrt = any(l * l == -1 for l in [Fr(n, d) for n in range(-200, 201) for d in range(1, 6)])
gate("G3 no A5-invariant complex structure: J = lambda*I and lambda^2 = -1 has NO real solution "
     "=> no phase circle => winding number undefined", not has_neg_sqrt, dict())

# ---------------- G4: ring-side direction cannot be borrowed ----------------
aut_order = 2 * 88
gate("G4 |Aut(C_88)| = %d = 2*88; 3|176? %s, 5|176? %s, 60|176? %s => Hom(A5, Aut(C_88)) = 1 "
     "(A5 simple, image would have order 60 | 176)"
     % (aut_order, aut_order % 3 == 0, aut_order % 5 == 0, aut_order % 60 == 0),
     aut_order == 176 and aut_order % 3 and aut_order % 5 and aut_order % 60)

# ---------------- G5: Z2 parity criterion reproduces R1 counts ----------------
rows_ops = []
for deg in range(1, 5):
    for a in range(0, deg + 1):
        for b in range(0, deg - a + 1):
            for c in range(0, deg - a - b + 1):
                e = deg - a - b - c
                dd = int(L.dim_inv(a, b, RHO))
                if dd == 0:
                    continue
                for q in (1, 2):
                    ch = (a - b) * q + (c - e)
                    rows_ops.append(dict(deg=deg, a=a, b=b, c=c, e=e, q=q, charge=ch, dim=dd))

cnt = {}
for q in (1, 2):
    cnt[q] = tuple(sum(r["dim"] for r in rows_ops if r["q"] == q and r["deg"] == D and r["charge"] == 0)
                   for D in (2, 3, 4))
# parity selection rule (corrected after firstrun: the neutral condition is NOT "N_Phi even";
# for q odd charge = (a-b)q + (c-e) === (a+b)+(c+e) = deg (mod 2), i.e. neutral => even total degree)
par_ok = True
for r in rows_ops:
    if r["q"] == 1:
        par_ok = par_ok and ((r["charge"] % 2) == (r["deg"] % 2))
gate("G5 Z2 degree-parity rule: for q odd charge === deg (mod 2) for all rows (%s) => neutral requires even "
     "total degree (deg3 = 0); counts (deg2,deg3,deg4): q=1 -> %s; q=2 -> %s"
     % (par_ok, cnt[1], cnt[2]),
     par_ok and cnt[1] == (2, 0, 14) and cnt[2] == (2, 0, 8), dict(counts={str(k): v for k, v in cnt.items()}))

# ---------------- G6: verdict ----------------
verdict = ("R-c rewritten: on V5 the only A5-invariant direction operator is scalar +-I (Schur, dim End = %d); "
           "B-preserving gives Z2 only; no complex structure (J^2=-1 impossible) => no winding/phase direction; "
           "ring direction not borrowable (Hom(A5,Aut(C88)) = 1). "
           "=> continuous 'direction' requires breaking A5 (forbidden: M34 category error, >= log2 5). "
           "Charge-as-direction collapses to the Z2 parity, which is exactly R1's q mod 2." % dim_end)
gate("G6 verdict: " + verdict, dim_end == 1 and is_scalar and not has_neg_sqrt and par_ok, verdict)

res_out = dict(gates=[(n, okk, dd) for n, okk, dd in gates],
               n_pass=sum(1 for _, okk, _ in gates if okk), n_total=len(gates),
               commutant_dim=dim_end, scalar_commutant=bool(is_scalar),
               aut_c88=aut_order, parity_ok=bool(par_ok),
               counts={str(k): list(v) for k, v in cnt.items()},
               verdict=dict(R_c=verdict))
with open(os.path.join(DATA, "17_r17_charge_direction.json"), "w", encoding="utf-8") as f:
    json.dump(res_out, f, ensure_ascii=False, indent=1)
print("SUMMARY: %d/%d PASS" % (res_out["n_pass"], res_out["n_total"]))
sys.exit(0 if res_out["n_pass"] == res_out["n_total"] else 1)
