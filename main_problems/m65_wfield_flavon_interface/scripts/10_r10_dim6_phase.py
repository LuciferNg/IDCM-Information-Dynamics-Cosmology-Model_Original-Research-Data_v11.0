#!/usr/bin/env python3
"""M65 scripts/10 — R10：R-j dim-6 χ-型之相位分類（k 分佈）＋ 對見證分支之效應。

預註冊：docs/19_r10_prereg.md（gates G1–G6）｜輸出：data/10_r10_dim6_phase.json
精確：Fraction。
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

# ---------------- G1: enumerate dim-6 mixed types with phase index k = (a-b)q, q = 1 ----------------
rows = []
for a in range(0, 7):
    for b in range(0, 7 - a):
        for c in range(0, 7 - a - b):
            e = 6 - a - b - c
            if (a - b) * 1 + (c - e) != 0:      # U(1)_W neutrality
                continue
            dd = int(L.dim_inv(a, b, RHO))
            if dd == 0:
                continue
            if a + b > 0 and c + e > 0:        # mixed
                rows.append((a, b, c, e, dd, (a - b)))

types = sorted({r[:4] for r in rows})
tot = sum(r[4] for r in rows)

from collections import Counter  # noqa: E402

by_k = Counter()
for r in rows:
    by_k[abs(r[5])] += r[4]

gate("G1 dim-6 mixed: 45 contractions in 12 types; |k| split = {0: 7, 1: 26, 2: 8, 3: 4}",
     tot == 45 and len(types) == 12 and by_k[0] == 7 and by_k[1] == 26 and by_k[2] == 8
     and by_k[3] == 4,
     dict(total=tot, types=len(types), by_abs_k=dict(by_k)))
print("   k-list:", [(r[0], r[1], r[2], r[3], r[4], r[5]) for r in sorted(rows)])

# ---------------- G2: at chi = pi/2, even k preserve / odd k break ----------------
def sin_at(k, chi_pi_over_2=True):
    """sin(k * pi/2) as a Fraction (exact integer)"""
    r = k % 4
    return {0: Fr(0), 1: Fr(1), 2: Fr(0), 3: Fr(-1)}[r]


def cos_at(k):
    r = k % 4
    return {0: Fr(1), 1: Fr(0), 2: Fr(-1), 3: Fr(0)}[r]


odd_tot = sum(r[4] for r in rows if r[5] % 2 != 0)
even_tot = tot - odd_tot
break_ok = all(sin_at(r[5]) == 0 for r in rows if r[5] % 2 == 0) and \
           all(sin_at(r[5]) != 0 for r in rows if r[5] % 2 != 0)
gate("G2 at chi = pi/2: even-k terms have sin(k pi/2) = 0 (stationarity preserved); "
     "odd-k terms have sin(k pi/2) = +-1 (stationarity broken); odd-k = %d contractions, even-k = %d"
     % (odd_tot, even_tot), break_ok and odd_tot == 30 and even_tot == 15,
     dict(odd=odd_tot, even=even_tot))

# ---------------- G3: k = 1 toy, exact solution ----------------
# V = 2 B r^2 cos(2 chi) + eps r^3 cos(chi)
# dV/dchi = -4 B r^2 sin(2 chi) - eps r^3 sin(chi) = sin(chi)(-8 B r^2 cos(chi) - eps r^3)
# => sin(chi) = 0 or cos(chi) = -eps r/(8 B)
r = Fr(123, 2)
Bv = Fr(1)
eps = Fr(1, 1000)
cos_sol = -eps * r / (8 * Bv)
# verify: -8 B r^2 cos_sol - eps r^3 = 0
resid = -8 * Bv * r * r * cos_sol - eps * r ** 3
gate("G3 k=1 toy: dV/dchi = sin(chi)(-8 B r^2 cos chi - eps r^3); cos(chi) = -eps r/(8B) solves it exactly "
     "(residual = 0); delta chi = eps r/(8B)",
     resid == 0, dict(cos_sol=str(cos_sol), delta_chi=str(eps * r / (8 * Bv))))

# ---------------- G4: shift formula consistency ----------------
delta_formula = (r / (8 * Bv)) * (eps * 1 * sin_at(1))
gate("G4 linearized shift formula delta chi = (r/(8B)) * sum_t c_t k_t sin(k_t pi/2) reproduces the k=1 "
     "exact value", delta_formula == eps * r / (8 * Bv), str(delta_formula))

# ---------------- G5: asymptotic dominance of dim-6 ----------------
# degree-6 homogeneous vs degree-4: for large field (rho = v = R), quartic ~ R^4, dim-6 ~ R^6
Rval = Fr(10)
q4 = Fr(2, 123) * (Rval ** 4) * 2
q6 = Rval ** 6
gate("G5 asymptotic: dim-6 (degree 6) exceeds the quartic (degree 4) at large fields "
     "(R=10: quartic ~ %s vs dim-6 ~ %s) => boundedness needs the dim-6 form >= 0 (new condition, not automatic)"
     % (q4, q6), q6 > q4)

# ---------------- G6 verdict ----------------
verdict_ok = (tot == 45 and len(types) == 12 and odd_tot == 30 and resid == 0
              and delta_formula == eps * r / (8 * Bv) and q6 > q4)
gate("G6 verdict: 30 odd-k contractions break chi = pi/2 at O(1/Lambda^2); 15 even-k preserve it; "
     "dim-6 needs its own positivity for boundedness", verdict_ok)

res_out = dict(gates=[(n, okk, dd) for n, okk, dd in gates],
               n_pass=sum(1 for _, okk, _ in gates if okk), n_total=len(gates),
               by_abs_k=dict(by_k), odd=odd_tot, even=even_tot,
               k_list=[[r[0], r[1], r[2], r[3], r[4], r[5]] for r in sorted(rows)],
               toy=dict(cos_sol=str(cos_sol), delta_chi=str(eps * r / (8 * Bv))),
               verdict=dict(R_j="classified: k = 0 (7), |k|=1 (26), |k|=2 (8), |k|=3 (4); "
                                 "odd-k (30) break chi=pi/2 at O(1/Lambda^2)",
                            boundedness="dim-6 dominates asymptotically; needs dim-6 positivity"))
with open(os.path.join(DATA, "10_r10_dim6_phase.json"), "w", encoding="utf-8") as f:
    json.dump(res_out, f, ensure_ascii=False, indent=1)
print("SUMMARY: %d/%d PASS" % (res_out["n_pass"], res_out["n_total"]))
sys.exit(0 if res_out["n_pass"] == res_out["n_total"] else 1)
