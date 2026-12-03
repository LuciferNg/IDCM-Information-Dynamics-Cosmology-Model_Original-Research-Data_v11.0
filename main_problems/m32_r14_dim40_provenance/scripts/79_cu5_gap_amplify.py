#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""79 — CU5：L57 之機制（譜點是否落於較大間隙）；凍結 docs/107"""
import json
import math
import os
import sys
from itertools import combinations_with_replacement

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "data")
CHAINS = [60, 72, 88, 132, 144, 160, 180, 240]
RNG = np.random.default_rng(20261205)


def build(m, n):
    vals = np.array([2.0 - 2.0 * np.cos(2.0 * np.pi * k / m) for k in range(1, n + 1)])
    i2 = [(a, b) for a, b in combinations_with_replacement(range(n), 2)]
    s2 = np.sort(vals[[p[0] for p in i2]] + vals[[p[1] for p in i2]])
    i3 = [(a, b, c) for a, b, c in combinations_with_replacement(range(n), 3)]
    s3 = np.sort(vals[[p[0] for p in i3]] + vals[[p[1] for p in i3]] + vals[[p[2] for p in i3]])
    return vals, s2, s3


def gap_of(tgt, s2, s3):
    lo_best, hi_best = -np.inf, np.inf
    for k in range(s2.size):
        x = tgt - s2[k]
        j = np.searchsorted(s3, x, side="left")
        if j > 0:
            v = s2[k] + s3[j - 1]
            if lo_best < v < tgt:
                lo_best = v
        j2 = np.searchsorted(s3, x, side="right")
        if j2 < s3.size:
            v = s2[k] + s3[j2]
            if tgt < v < hi_best:
                hi_best = v
    return float(lo_best), float(hi_best)


print("=" * 78)
print("M32/79 — CU5：L57 之機制（間隙放大）")
print("=" * 78)
null = json.load(open(os.path.join(OUT, "40_random_null.json"), encoding="utf-8"))["table"]
res = {}
for m in CHAINS:
    nmax = m // 2
    GA, GB = [], []
    for n in range(1, nmax + 1):
        vals, s2, s3 = build(m, n)
        tgt = float(vals[n - 1])
        lo, hi = gap_of(tgt, s2, s3)
        if np.isfinite(lo) and np.isfinite(hi):
            GA.append(hi - lo)
        lo_t, hi_t = float(s3[0]), float(s3[-1])
        rt = lo_t + (hi_t - lo_t) * RNG.random()
        lo2, hi2 = gap_of(rt, s2, s3)
        if np.isfinite(lo2) and np.isfinite(hi2):
            GB.append(hi2 - lo2)
    GA = np.array(GA)
    GB = np.array(GB)
    R = float(np.median(GA) / np.median(GB))
    rho = null.get(str(m), {}).get("ratio")
    res[str(m)] = {"n": int(GA.size), "nmax": int(nmax), "median_GA": float(np.median(GA)),
                   "median_GB": float(np.median(GB)), "R": R,
                   "rho_obs": rho, "R_over_rho": (R / rho) if rho else None,
                   "frac_GA_gt_GB": float((np.median(GA) > np.median(GB)))}
    print(f"  m={m:<4} n {GA.size:<4} 中位 G_A {np.median(GA):.4e}｜G_B {np.median(GB):.4e}"
          f"｜R {R:7.3f}｜ρ_obs {rho if rho else float('nan'):8.2f}"
          f"｜R/ρ {(R/rho) if rho else float('nan'):6.3f}")

mk = [k for k, v in res.items() if v["rho_obs"]]
x = np.array([res[k]["R"] for k in mk])
y = np.array([res[k]["rho_obs"] for k in mk])
rx = np.argsort(np.argsort(x)).astype(float)
ry = np.argsort(np.argsort(y)).astype(float)
rx -= rx.mean()
ry -= ry.mean()
rho_s = float((rx @ ry) / math.sqrt((rx @ rx) * (ry @ ry)))
inband = sum(1 for k in mk if 0.50 <= res[k]["R_over_rho"] <= 2.00)
print(f"  Spearman(ρ, R) = {rho_s:+.4f}（{len(mk)} 鏈）｜R/ρ ∈ [0.5,2] : {inband}/{len(mk)}")

fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    tag = "[PASS] " if cond else ("[FAIL] " if kind == "machine" else "[預言否] ")
    print("  " + tag + name + (f"  {detail}" if detail else ""))


gate("M1 ρ 可得之鏈 ≥ 5", len(mk) >= 5, f"{len(mk)} 鏈")
gate("M2 每鏈樣本 n ≥ n_max − 2（界外跳過上限 2）",
     all(v["n"] >= v["nmax"] - 2 for v in res.values()),
     str({k: f"{v['n']}/{v['nmax']}" for k, v in res.items()}))
gate("P1 Spearman(ρ, R) ≥ 0.80", rho_s >= 0.80, f"{rho_s:+.4f}", kind="prediction")
gate("P2 R/ρ ∈ [0.50, 2.00] 之鏈 ≥ 6/8", inband >= 6, f"{inband}/{len(mk)}", kind="prediction")
exc = ["72", "88", "160"]
ok_exc = all(res[k]["R"] <= 5.0 for k in exc)
ok_rest = all(res[k]["R"] >= 5.0 for k in mk if k not in exc)
gate("P3 例外 72/88/160 之 R ≤ 5；其餘 R ≥ 5", ok_exc and ok_rest,
     str({k: round(res[k]["R"], 3) for k in res}), kind="prediction")
gate("P4 median(G_A) > median(G_B)（全部）",
     all(v["median_GA"] > v["median_GB"] for v in res.values()), "", kind="prediction")

res["fail"] = fail
res["spearman"] = rho_s
res["inband"] = inband
with open(os.path.join(OUT, "79_cu5_gap_amplify.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  FAIL = {fail}")
sys.exit(1 if fail else 0)