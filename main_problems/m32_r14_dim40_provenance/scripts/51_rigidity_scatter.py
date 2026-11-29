#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""51 — 剛性因子 R 之散佈與跨鏈同形（凍結 docs/58）

每鏈 8 個 n：G(n)=N(ε)/ε 中位、R=δ·G、殘差 r=ln R − (0.231 ln m − 0.478 ln n)
"""
import json
import math
import os
import sys
from itertools import combinations_with_replacement

import mpmath as mp
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_full as F             # noqa: E402

mp.mp.dps = 50
OUT = os.path.join(HERE, "data")
CH = [88, 180, 240]
EPS_MULT = [100, 1000, 10000]
SL_M, SL_N = 0.231, -0.478      # docs/57 之去趨勢斜率


def build_upto(m, n):
    vals = np.array([2.0 - 2.0 * np.cos(2.0 * np.pi * k / m) for k in range(1, n + 1)])
    i2 = np.array([(a, b) for a, b in combinations_with_replacement(range(n), 2)])
    s2 = vals[i2[:, 0]] + vals[i2[:, 1]]
    i3 = np.array([(a, b, c) for a, b, c in combinations_with_replacement(range(n), 3)])
    s3 = vals[i3[:, 0]] + vals[i3[:, 1]] + vals[i3[:, 2]]
    return vals, np.sort(s2), np.sort(s3)


def count_within(target, eps, s2, s3):
    tot = 0
    for k in range(s2.size):
        lo = np.searchsorted(s3, target - eps - s2[k], side="left")
        hi = np.searchsorted(s3, target + eps - s2[k], side="right")
        tot += int(hi - lo)
    return tot


print("=" * 78)
print("M32/51 — 剛性因子 R 之散佈與跨鏈同形")
print("=" * 78)
res = {"table": {}}
meds = {}
for m in CH:
    n_all, deltas, argmins, sec = F.delta_argmins(m)
    dnum = {}
    for k in range(1, n_all + 1):
        s = mp.mpf(0)
        for t in argmins[k - 1]:
            s += 2 - 2 * mp.cos(2 * mp.pi * (int(t) + 1) / m)
        dnum[k] = abs(s - (2 - 2 * mp.cos(2 * mp.pi * k / m)))
    ns = [max(2, (n_all * j + 7) // 8) for j in range(1, 9)]
    rows = {}
    rs = []
    for n in ns:
        vals, s2, s3 = build_upto(m, n)
        tgt = float(vals[n - 1])
        d = float(dnum[n])
        Ns = [count_within(tgt, mult * d, s2, s3) for mult in EPS_MULT]
        Gs = sorted(N / (mult * d) for N, mult in zip(Ns, EPS_MULT))
        G = Gs[len(Gs) // 2]
        R = d * G
        r = math.log(R) - (SL_M * math.log(m) + SL_N * math.log(n))
        rows[str(n)] = {"delta": d, "N": Ns, "G": G, "R": R, "r": r,
                        "mono": all(Ns[i] <= Ns[i + 1] for i in range(len(Ns) - 1))}
        rs.append(r)
    sd = float(np.std(rs))
    md = float(np.median(rs))
    meds[m] = md
    res["table"][str(m)] = {"S": n_all, "rows": rows, "r_sd": sd, "r_med": md,
                            "r_min": min(rs), "r_max": max(rs)}
    print(f"  m = {m:<4}｜S｜ {n_all:<4}｜r 中位 {md:+.3f}｜sd {sd:.3f}"
          f"｜範圍 [{min(rs):+.3f}, {max(rs):+.3f}]")
    for n in ns:
        r = rows[str(n)]
        print(f"      n={n:<4} δ {r['delta']:.2e}｜R {r['R']:.2f}｜r {r['r']:+.3f}")

print("-" * 78)
fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    res.setdefault("gates", [])
    res["gates"].append({"name": name, "kind": kind, "pass": bool(cond), "detail": detail})
    tag = ("  [PASS] " if kind == "machine" else ("  [預言中] " if cond else "  [預言否] "))
    print(tag + name + (f"  {detail}" if detail else ""))


t = res["table"]
gate("M1 每鏈 N(ε) 單調", all(r["mono"] for m in CH for r in t[str(m)]["rows"].values()),
     str({m: all(r["mono"] for r in t[str(m)]["rows"].values()) for m in CH}))
gate("M2 δ_n > 0", all(r["delta"] > 0 for m in CH for r in t[str(m)]["rows"].values()), "全部")
gate("P1 同鏈 r 之 sd ≤ 0.3（平滑）", all(t[str(m)]["r_sd"] <= 0.3 for m in CH),
     str({m: round(t[str(m)]["r_sd"], 3) for m in CH}), kind="prediction")
gate("P2 同鏈 r 之 sd ≥ 0.7（隨機散佈）", all(t[str(m)]["r_sd"] >= 0.7 for m in CH),
     str({m: round(t[str(m)]["r_sd"], 3) for m in CH}), kind="prediction")
gate("P3 三鏈 r 中位差 ≤ 0.5", max(meds.values()) - min(meds.values()) <= 0.5,
     str({m: round(meds[m], 3) for m in meds}), kind="prediction")

print("-" * 78)
res["gate_fail"] = fail
with open(os.path.join(OUT, "51_rigidity_scatter.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1, default=str)
print(f"  data/51_rigidity_scatter.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
