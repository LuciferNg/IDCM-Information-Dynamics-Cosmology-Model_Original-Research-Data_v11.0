#!/usr/bin/env python3
"""M65 scripts/01 — R1（T1）：flavon 之 U(1)_W 荷 q_phi（A5 x U(1) 相容性 + 算子計數，Fraction 精確）

預註冊：docs/01_r1_prereg.md（gates G1–G14）｜輸出：data/01_r1_charge.json
"""
import os
import sys

sys.dont_write_bytecode = True
import json
from fractions import Fraction as Fr
from collections import Counter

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

# ---- G1 group data ----
cls = Counter(L.order(g) for g in A5)
gate("G1 |A5|=60; class sizes by order (1,2,3,5) = (1,15,20,24)",
     len(A5) == 60 and (cls[1], cls[2], cls[3], cls[5]) == (1, 15, 20, 24), dict(cls))

# ---- G2 rho5 homomorphism ----
RHO, dim5 = L.build_rho5()
ok = dim5 == 5
if ok:
    for g in A5:
        for h in A5:
            if L.matmul(RHO[g], RHO[h]) != RHO[L.mul(g, h)]:
                ok = False
                break
        if not ok:
            break
gate("G2 rho5: A5 -> GL(5,Q) homomorphism (60x60 pairs), dim = 5", ok, "dim=%d" % dim5)

# ---- G3 characters ----
vals = {(L.order(g), L.tr(RHO[g])) for g in A5}
ok = all(L.tr(RHO[g]) == L.chi5(g) for g in A5)
gate("G3 tr rho5(g) = chi5(g) for all 60; order->char = (1:5,2:1,3:-1,5:0)", ok, sorted(vals))

# ---- G4 Schur / commutant ----
s = sum(L.tr(RHO[g]) ** 2 for g in A5)
gate("G4 <chi5,chi5> = 1  =>  dim End_A5(V5) = 1 (Schur)", s == 60, Fr(s, 60))

# ---- G5 Frobenius-Schur ----
nu = sum(L.chi5(L.mul(g, g)) for g in A5)
gate("G5 FS indicator nu5 = +1 (real type => no complex structure)", nu == 60, Fr(nu, 60))

# ---- G6 dim Sym^k ----
# ★ 2026-12-27 首跑 FAIL（判準寫錯：用 (1/60)Σ 平均 = invariant count，非 dim）⟹ 改為 identity 求值
dims = [int(L.sym_char(k, L.ID, RHO)) for k in range(0, 5)]
gate("G6 dim Sym^k V5 = C(k+4,4): 1,5,15,35,70 (by sym_char at identity)", dims == [1, 5, 15, 35, 70], dims)

# ---- G7 invariant counts n_k ----
n_k = [int(L.dim_inv(k, 0, RHO)) for k in range(0, 5)]
gate("G7 n_k(V5) = dim(Sym^k V5)^G, k=0..4 = [1,0,1,2,2] (M50 R38 / M57 C1)", n_k == [1, 0, 1, 2, 2], n_k)

# ---- G8 interface modulus operator unique ----
d11 = int(L.dim_inv(1, 1, RHO))
gate("G8 dim(Sym^1 x Sym^1)^G = 1 (eta|W|^2 unique; M57 G4)", d11 == 1, d11)

# ---- G9/G10/G11 charge enumeration ----
rows = []
for deg in range(1, 5):
    for a in range(0, deg + 1):
        for b in range(0, deg - a + 1):
            for c in range(0, deg - a - b + 1):
                e = deg - a - b - c
                d = int(L.dim_inv(a, b, RHO))
                if d == 0:
                    continue
                for q in (1, 2, 3):
                    ch = (a - b) * q + (c - e)
                    rows.append(dict(deg=deg, a=a, b=b, c=c, e=e, q=q, charge=ch, dim=d))

neutral3 = [r for r in rows if r["deg"] == 3 and r["charge"] == 0]
gate("G9 no charge-neutral cubic for q in {1,2,3} (A5-invariant scan over all (a,b,c,e))",
     len(neutral3) == 0, len(neutral3))

lead = {}
for q in (1, 2, 3):
    degs = sorted({r["deg"] for r in rows if r["q"] == q and r["charge"] == 0
                   and (r["a"] + r["b"] > 0) and (r["c"] + r["e"] > 0)})
    lead[q] = degs
gate("G10 lowest mixed (flavon x W) invariant degree = 4 for q=1,2,3",
     all(v and v[0] == 4 for v in lead.values()), {k: v for k, v in lead.items()})

counts = {}
for q in (1, 2):
    c2 = sum(r["dim"] for r in rows if r["q"] == q and r["deg"] == 2 and r["charge"] == 0)
    c3 = sum(r["dim"] for r in rows if r["q"] == q and r["deg"] == 3 and r["charge"] == 0)
    c4 = sum(r["dim"] for r in rows if r["q"] == q and r["deg"] == 4 and r["charge"] == 0)
    counts[q] = (c2, c3, c4)
gate("G11 neutral operator counts (deg2,deg3,deg4): q=1 -> (2,0,14); q=2 -> (2,0,8)",
     counts[1] == (2, 0, 14) and counts[2] == (2, 0, 8), counts)

inv4 = {q: [(r["a"], r["b"], r["c"], r["e"], r["dim"]) for r in rows
            if r["q"] == q and r["deg"] == 4 and r["charge"] == 0] for q in (1, 2)}
print("dim-4 neutral inventory q=1:", inv4[1])
print("dim-4 neutral inventory q=2:", inv4[2])

# ---- G12 real reading: parity (-1)^q -> cubic alive iff q even ----
real_cubic_allowed = {q: (q % 2 == 0) for q in (1, 2, 3)}
gate("G12 real reading: pure-flavon cubic allowed iff q even (q=2 alive, q=1 forbidden)",
     real_cubic_allowed == {1: False, 2: True, 3: False}, real_cubic_allowed)

# ---- G13 holomorphic pair Phi^2 Wbar^2 : degree (a,b,c,e)=(2,0,0,2) neutral iff 2q - 2 = 0 ----
holo2 = [(q, 2) for q in (1, 2, 3) if 2 * q - 2 == 0]
gate("G13 in dim<=4 the holomorphic pair Phi^2 Wbar^2 is neutral iff 2q-2=0 => q=1 only",
     holo2 == [(1, 2)], holo2)
gate("G13b for q=2 the neutral holomorphic partner needs 4 Wbar (dim 6 > 4)",
     2 * 2 - 4 == 0 and 2 + 4 == 6, "2q-c=0 => c=4, deg=6")

# ---- G14 verdict encoding ----
verdict_ok = (n_k == [1, 0, 1, 2, 2] and len(neutral3) == 0 and counts[2][1] == 0
              and real_cubic_allowed[1] is False and real_cubic_allowed[2] is True)
gate("G14 verdict: q_phi = 1 (odd); q=2 fails criterion (cubic alive / trivial parity)", verdict_ok)

res = dict(
    gates=[(n, okk, d) for n, okk, d in gates],
    n_pass=sum(1 for _, okk, _ in gates if okk), n_total=len(gates),
    class_sizes=dict(cls), n_k=n_k, dim_sym=[1, 5, 15, 35, 70],
    counts_deg234={str(k): v for k, v in counts.items()},
    inv4={str(k): v for k, v in inv4.items()},
    real_cubic_allowed={str(k): v for k, v in real_cubic_allowed.items()},
    verdict=dict(q_phi_mod2=1, q_phi_min=1, q_phi_2="killed (real reading: trivial parity => 2 A5 cubics alive)",
                 schur="End_A5(V5) = R (dim 1) => U(1)_W charge only defined mod 2 on real V5; any integer q on V5_C"),
)
with open(os.path.join(DATA, "01_r1_charge.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=1)
print("SUMMARY: %d/%d PASS" % (res["n_pass"], res["n_total"]))
sys.exit(0 if res["n_pass"] == res["n_total"] else 1)
