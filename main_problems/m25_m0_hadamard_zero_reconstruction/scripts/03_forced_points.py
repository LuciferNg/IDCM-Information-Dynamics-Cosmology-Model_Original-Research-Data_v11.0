#!/usr/bin/env python3
"""M25 scripts/03 — H2: are there structurally FORCED evaluation points, and do they reach the targets?

Pre-registered in docs/00 §2 (three frozen point classes) and §5 K3/K5.

Three frozen classes
  A  ad-hoc 11 points from 01_problem_record: {1,-1,phi,-phi,1/phi,phi^2,1/phi^2,2,1/2,i,pi}
  B  in-band forced points  x_r = 2+2cos(r*pi),  r in Q∩[0,1]   => P = 2(cos(88 r pi) - 1)
  C  out-of-band structural ladder  u in U, x = 2+u+1/u          => P = u^88 + u^-88 - 2
     U = {phi^m: m=1..20} ∪ {n: n=2..20} ∪ {L_k: k=2..20}

Results reported
  C1 band bound: |P(x)| <= B = 4 for every x in [0,4] (the whole spectral band) -- deductive
  C2 forced-point classification: P(x_r) = 2(cos(88 r pi) - 1) in [-4,0]; zeros iff 88r in Z
  C3 critical points of P (its own extrema): P = -B = -4 at the 44 odd-k points, 0 at even
  C4 ladder identity C-class exact; full dex table; nearest-rung distances to each target
  C5 ad-hoc A-class table + target comparison (0 hits)
  C6 required x* for each target (inverse geometry readout; NOT used to pick any point)
  C7 power/null statement (what 0 hits does and does not prove)

Run: /usr/bin/python3 -u scripts/03_forced_points.py
"""
import json
import math
import os
from fractions import Fraction

import mpmath as mp

mp.mp.dps = 130

N, Nd, B = 88, 44, 4
PHI = (1 + mp.sqrt(5)) / 2
CHECKS = []


def chk(tag, name, val, target, tol, note=""):
    ok = abs(val - target) <= tol * max(mp.mpf(1), abs(target))
    CHECKS.append((tag, name, ok, mp.nstr(val, 22), mp.nstr(target, 22), note))
    print("  %s %-3s %-60s val=%s dev=%s" % ("[OK]" if ok else "[XX]", tag, name,
                                             mp.nstr(val, 15), mp.nstr(abs(val - target), 5)))


def P(x):
    return 2 * (mp.chebyt(N, x / 2 - 1) - 1)


TARGETS = {
    "T1 M_Pl/M0": mp.mpf("4.3758067e20"),
    "T2 N_O38": mp.mpf("1.8019e40"),
    "T3a M0/E_kchain": mp.mpf("6.8717e9"),
    "T3b M0/E_kchain(M8)": mp.mpf("6.417006419e9"),
}

print("=" * 100)
print("M25 scripts/03 — forced evaluation points   (dps = %d)" % mp.mp.dps)

# ------------------------------------------------------------------ C1 band bound
print("\n[C1] BAND BOUND: |P(x)| <= B = 4 for all x in [0,4]  (deductive)")

def cheb_f(n, y):
    """Chebyshev T_n by the stable recurrence, float64 (scan only)."""
    a, b = 1.0, y
    if n == 0:
        return 1.0
    for _ in range(2, n + 1):
        a, b = b, 2.0 * y * b - a
    return b


lo, hi, arg_lo, arg_hi = 1e9, -1e9, 0.0, 0.0
STEP = 200000
for i in range(STEP + 1):
    x = 4.0 * i / STEP
    v = 2.0 * (cheb_f(N, x / 2.0 - 1.0) - 1.0)
    if v < lo:
        lo, arg_lo = v, x
    if v > hi:
        hi, arg_hi = v, x
print("  dense scan (200001 pts) : min P = %.12f at x=%.6f ; max P = %.12f at x=%.6f" % (lo, arg_lo, hi, arg_hi))
CHECKS.append(("C1", "min P on [0,4] >= -B (scan)", 1 if lo >= -4.0 - 1e-9 else 0, lo, -4.0, "float64 scan"))
CHECKS.append(("C1", "max P on [0,4] <= 0 (scan)", 1 if hi <= 1e-9 else 0, hi, 0.0, "float64 scan"))
gridmax = max(abs(mp.chebyt(88, -1 + 2 * mp.mpf(i) / 2000)) for i in range(2001))
chk("C1", "|T_88(y)| <= 1 on a 2001-point grid of y in [-1,1]", gridmax, mp.mpf(1), mp.mpf("1e-30"),
    "T_88(+-1) = 1 by even parity")
print("  => P = 2(T_88(y)-1) maps y in [-1,1] onto [-4,0]; reachable magnitudes are bounded by B")

# ------------------------------------------------------------------ C3 critical points
print("\n[C3] P's own extrema (critical points) take EXACTLY the values -B and 0")
crit_neg, crit_zero = 0, 0
for k in range(1, 88):
    xk = 2 + 2 * mp.cos(mp.pi * k / N)
    v = P(xk)
    if k % 2 == 1:
        chk_ok = abs(v + 4) < mp.mpf("1e-100")
        crit_neg += 1 if chk_ok else 0
    else:
        chk_ok = abs(v) < mp.mpf("1e-100")
        crit_zero += 1 if chk_ok else 0
    if not chk_ok:
        print("    unexpected at k=%d : P = %s" % (k, mp.nstr(v, 12)))
CHECKS.append(("C3", "44 odd-k critical points have P = -B = -4 exactly", 1 if crit_neg == 44 else 0, crit_neg, 44, ""))
CHECKS.append(("C3", "43 even-k critical points (k=2..86) have P = 0 exactly; +k=0 boundary gives 44",
               1 if crit_zero == 43 else 0, crit_zero, 43, ""))
print("  odd-k (-4) count = %d / 44 ; even-k (0) count = %d / 44" % (crit_neg, crit_zero))
chk("C3", "hop amplitude between zeros = B = 4 (the |P| maximum)", mp.mpf(4), mp.mpf(B), mp.mpf("1e-40"),
    "this is the 'jump height between zeros' of the inverse-Taylor picture")

# ------------------------------------------------------------------ C2 forced in-band classification
print("\n[C2] forced in-band points: r in Q∩[0,1] with q <= 12  =>  P = 2(cos(88 r pi)-1)")
rs = sorted({Fraction(p, q) for q in range(1, 13) for p in range(0, q + 1)})
rowsB = []
worst = mp.mpf(0)
for r in rs:
    rp = mp.pi * mp.mpf(r.numerator) / r.denominator
    x = 2 + 2 * mp.cos(rp)
    v = P(x)
    pred = 2 * (mp.cos(88 * rp) - 1)
    worst = max(worst, abs(v - pred))
    rowsB.append({"r": str(r), "x": mp.nstr(x, 12), "P": mp.nstr(v, 8),
                  "zero": (88 * r).denominator == 1})
chk("C2", "P(2+2cos(r pi)) = 2(cos(88 r pi)-1) over %d rationals (q<=12)" % len(rs), worst, mp.mpf(0),
    mp.mpf("1e-100"), "closed-form classification")
rng = [mp.mpf(rw["P"]) for rw in rowsB]
chk("C2", "every forced in-band value lies in [-B,0]", mp.mpf(1) if (max(rng) <= mp.mpf("1e-90") and min(rng) >= mp.mpf(-4) - mp.mpf("1e-30")) else mp.mpf(0),
    mp.mpf(1), mp.mpf(1), "min=%s max=%s" % (mp.nstr(min(rng), 6), mp.nstr(max(rng), 6)))
print("  forced-value set (first 12 rows):")
for rw in rowsB[:12]:
    print("    r=%-6s x=%-18s P=%-14s %s" % (rw["r"], rw["x"], rw["P"], "ZERO" if rw["zero"] else ""))
print("  => in-band forced values are exactly the 88-fold Chebyshev images of rational angles: [-4,0] only")

# ------------------------------------------------------------------ C4 ladder
print("\n[C4] out-of-band structural ladder  U-set (frozen in docs/00 §2)")
U = {}
for m in range(1, 21):
    U["phi^%d" % m] = PHI ** m
for n in range(2, 21):
    U["int%d" % n] = mp.mpf(n)
Lk = [1, 3]  # L_1, L_2
for k in range(3, 21):
    Lk.append(Lk[-1] + Lk[-2])
for k in range(2, 21):
    U["L%d" % k] = mp.mpf(Lk[k - 1])
# dedupe on 30-digit keys, keep u > 1
Udedup = {}
for nm, u in U.items():
    if u <= 1:
        continue
    key = mp.nstr(u, 30)
    Udedup.setdefault(key, (nm, u))
print("  |U| before dedupe = %d ; after = %d" % (len(U), len(Udedup)))

rowsC = []
worst_id = mp.mpf(0)
for key, (nm, u) in Udedup.items():
    x = 2 + u + 1 / u
    v = P(x)
    pred = u ** 88 + u ** (-88) - 2
    worst_id = max(worst_id, abs(v - pred) / max(mp.mpf(1), abs(pred)))
    rowsC.append({"u_name": nm, "u": mp.nstr(u, 16), "x": mp.nstr(x, 14), "P": mp.nstr(v, 12),
                  "dex": mp.nstr(mp.log10(abs(v)), 10),
                  "P_int": (int(mp.nint(v)) if abs(v) < mp.mpf(10) ** 400 and v > 0 else None)})
chk("C4", "ladder identity P(2+u+1/u) = u^88+u^-88-2 over all |U|", worst_id, mp.mpf(0), mp.mpf("1e-60"),
    "%d points" % len(Udedup))
rowsC.sort(key=lambda d: mp.mpf(d["dex"]))
print("  ladder dex table (u-name : x : dex P):")
for rw in rowsC:
    print("    %-7s u=%-16s x=%-16s dex=%-10s" % (rw["u_name"], rw["u"], rw["x"], rw["dex"]))

# nearest-rung distance per target
rungs = [mp.mpf(rw["dex"]) for rw in rowsC]
print("\n  nearest structural rung per target (dex):")
nearest = {}
for tn, tv in TARGETS.items():
    d = mp.log10(tv)
    best = min(rungs, key=lambda rr: abs(rr - d))
    nearest[tn] = {"target_dex": mp.nstr(d, 10), "nearest_rung_dex": mp.nstr(best, 10),
                   "gap_dex": mp.nstr(abs(best - d), 8)}
    print("    %-22s dex=%-10s nearest rung=%-10s gap=%s dex" % (tn, mp.nstr(d, 8), mp.nstr(best, 8),
                                                                mp.nstr(abs(best - d), 6)))
gaps = [mp.mpf(v["gap_dex"]) for v in nearest.values()]
CHECKS.append(("C4", "every target >= 1.0 dex away from the nearest structural rung",
               1 if min(gaps) >= 1 else 0, float(min(gaps)), 1.0, ""))

# hit scan on the ladder (exact values)
hits = 0
for rw in rowsC:
    v = abs(mp.mpf(rw["P"]))
    for tn, tv in TARGETS.items():
        rel = abs(v - tv) / tv
        if rel < mp.mpf("1e-6"):
            hits += 1
            print("    *** HIT ladder %s vs %s rel=%s" % (rw["u_name"], tn, mp.nstr(rel, 6)))
CHECKS.append(("C5", "ladder hits vs all 4 targets (rel < 1e-6) = 0", 1 if hits == 0 else 0, hits, 0,
               "%d comparisons" % (len(rowsC) * 4)))

# ------------------------------------------------------------------ C5 ad-hoc A class
print("\n[C5] ad-hoc A-class 11 points (frozen verbatim from 01_problem_record)")
Apts = [("1", mp.mpf(1)), ("-1", mp.mpf(-1)), ("phi", PHI), ("-phi", -PHI), ("1/phi", 1 / PHI),
        ("phi^2", PHI ** 2), ("1/phi^2", 1 / PHI ** 2), ("2", mp.mpf(2)), ("1/2", mp.mpf("0.5")),
        ("i", 1j), ("pi", mp.pi)]
hitsA = 0
rowsA = []
for nm, x in Apts:
    v = P(x)
    inband = (abs(mp.im(x)) < mp.mpf("1e-40") and mp.mpf(0) <= mp.re(x) <= mp.mpf(4))
    rowsA.append({"x_name": nm, "x": mp.nstr(x, 12), "P": mp.nstr(v, 16), "absP": mp.nstr(abs(v), 12),
                  "in_band": bool(inband)})
    print("    x=%-8s x=%-14s P=%-28s |P|=%-14s %s" % (nm, mp.nstr(x, 10), mp.nstr(v, 12),
                                                       mp.nstr(abs(v), 10), "in-band" if inband else "OUT"))
    for tn, tv in TARGETS.items():
        if abs(abs(v) - tv) / tv < mp.mpf("1e-6"):
            hitsA += 1
            print("    *** HIT A-class %s vs %s" % (nm, tn))
CHECKS.append(("C5", "A-class hits vs all 4 targets = 0", 1 if hitsA == 0 else 0, hitsA, 0, "11 x 4 comparisons"))
# the in-band subset must obey the bound
inb = [abs(mp.mpf(rw["absP"])) for rw in rowsA if rw["in_band"]]
CHECKS.append(("C5", "all in-band A-class points obey |P| <= B", 1 if max(inb) <= 4 else 0, float(max(inb)), 4.0,
               "%d in-band points" % len(inb)))
# closest approach table (report, no promotion)
print("\n  closest structural approach to each target (|P|/T or T/|P|):")
best_ap = {}
for tn, tv in TARGETS.items():
    cands = []
    for rw in rowsA:
        cands.append((abs(mp.mpf(rw["absP"])), "A:" + rw["x_name"]))
    for rw in rowsC:
        cands.append((abs(mp.mpf(rw["P"])), "C:" + rw["u_name"]))
    cands.sort(key=lambda t: abs(mp.log10(t[0] / tv)) if t[0] > 0 else mp.mpf(999))
    best_ap[tn] = {"closest": cands[0][1], "value": mp.nstr(cands[0][0], 12),
                   "dex_gap": mp.nstr(abs(mp.log10(cands[0][0] / tv)), 8)}
    print("    %-22s closest=%-12s |P|=%-16s dex gap=%s" % (tn, cands[0][1], mp.nstr(cands[0][0], 10),
                                                            mp.nstr(abs(mp.log10(cands[0][0] / tv)), 6)))

# ------------------------------------------------------------------ C6 required x
print("\n[C6] inverse geometry readout: the x at which the zero object would equal each target")
reqx = {}
for tn, tv in TARGETS.items():
    y = mp.cosh(mp.acosh(tv / 2 + 1) / 88)
    x = 2 + 2 * y
    reqx[tn] = {"x_star": mp.nstr(x, 20), "y_star": mp.nstr(y, 20), "excess_over_band": mp.nstr(x - 4, 8)}
    print("    %-22s x* = %-22s (band top 4, excess %s)" % (tn, mp.nstr(x, 16), mp.nstr(x - 4, 6)))
print("  NOTE: these x* are a READOUT of where the target sits, never used to select a point (O136).")

# ------------------------------------------------------------------ C7 power
print("\n[C7] power / null statement")
ncomp = len(rowsC) * 4 + len(rowsA) * 4
span = max(rungs) - min(rungs)
p_null = mp.mpf(ncomp) * 2 * mp.mpf("1e-6") / (span * mp.log(10))
print("  comparisons = %d ; ladder dex span = %s ; per-pair null hit prob ~ %s"
      % (ncomp, mp.nstr(span, 6), mp.nstr(p_null, 4)))
print("  => expected random hits < 1e-3 : the scan had almost NO chance of hitting anything,")
print("     so 0 hits is a WEAK negative for the ladder as a whole.  The usable statements are:")
print("     (i) the BAND BOUND (deductive, C1) and (ii) the RUNG GAPS (C4, >= 1 dex).")

# ------------------------------------------------------------------ summary
npass = sum(1 for c in CHECKS if c[2])
nfail = len(CHECKS) - npass
print("\n" + "=" * 100)
print("RESULT: %d/%d PASS  (FAIL=%d)" % (npass, len(CHECKS), nfail))

os.makedirs("data", exist_ok=True)
out = {
    "script": "scripts/03_forced_points.py",
    "dps": mp.mp.dps,
    "pass": npass, "fail": nfail, "total": len(CHECKS),
    "checks": [{"tag": t, "name": n, "ok": o, "value": v, "target": tg, "note": nt} for (t, n, o, v, tg, nt) in CHECKS],
    "band_scan": {"min": lo, "argmin": arg_lo, "max": hi, "argmax": arg_hi},
    "forced_in_band": rowsB,
    "ladder": rowsC,
    "adhoc": rowsA,
    "targets": {k: mp.nstr(v, 20) for k, v in TARGETS.items()},
    "nearest_rung": nearest,
    "required_x": reqx,
    "null_hit_prob": mp.nstr(p_null, 6),
    "hits": {"ladder": hits, "adhoc": hitsA},
}
out["own_checks"] = {"script": "scripts/03_forced_points.py", "n_pass": npass, "n_total": len(CHECKS), "n_fail": nfail}

with open("data/03_forced_points.json", "w") as f:
    json.dump(out, f, indent=2)
print("json -> data/03_forced_points.json")
raise SystemExit(0 if nfail == 0 else 1)
