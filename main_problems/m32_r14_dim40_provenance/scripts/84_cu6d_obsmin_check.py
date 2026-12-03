#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""84 — CU6d 診斷：data/40 之 obs_min 與 bracket 重算之 min over n 是否同一量"""
import json
import os
import sys
from itertools import combinations_with_replacement

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "data")
CHAINS = [60, 88, 132, 144, 240]


def sets_for(m, n):
    vals = np.array([2.0 - 2.0 * np.cos(2.0 * np.pi * k / m) for k in range(1, n + 1)])
    i2 = [(a, b) for a, b in combinations_with_replacement(range(n), 2)]
    s2 = np.sort(vals[[p[0] for p in i2]] + vals[[p[1] for p in i2]])
    i3 = [(a, b, c) for a, b, c in combinations_with_replacement(range(n), 3)]
    s3 = np.sort(vals[[p[0] for p in i3]] + vals[[p[1] for p in i3]] + vals[[p[2] for p in i3]])
    return vals, s2, s3


def gap_of(tgt, s2, s3):
    lo, hi = -np.inf, np.inf
    for k in range(s2.size):
        x = tgt - s2[k]
        j = np.searchsorted(s3, x, side="left")
        if j > 0:
            v = s2[k] + s3[j - 1]
            if lo < v < tgt:
                lo = v
        j2 = np.searchsorted(s3, x, side="right")
        if j2 < s3.size:
            v = s2[k] + s3[j2]
            if tgt < v < hi:
                hi = v
    return lo, hi


print("=" * 78)
print("M32/84 — CU6d：obs_min 一致性診斷")
print("=" * 78)
null = json.load(open(os.path.join(OUT, "40_random_null.json"), encoding="utf-8"))["table"]
res = {}
for m in CHAINS:
    nmax = m // 2
    best, bn, bg = np.inf, None, None
    for n in range(1, nmax + 1):
        vals, s2, s3 = sets_for(m, n)
        tgt = float(vals[n - 1])
        lo, hi = gap_of(tgt, s2, s3)
        if not (np.isfinite(lo) and np.isfinite(hi)):
            continue
        d = min(tgt - lo, hi - tgt)
        if d < best:
            best, bn, bg = d, n, hi - lo
    obs40 = float(null[str(m)]["obs_min"])
    res[str(m)] = {"min_bracket": float(best), "argmin_n": bn, "G_at_argmin": float(bg),
                   "obs_data40": obs40, "ratio": float(best / obs40)}
    print(f"  m={m:<4} min_bracket {best:.9e} @ n={bn}（G {bg:.6e}）｜data/40 obs {obs40:.9e}"
          f"｜比 {best/obs40:.6f}")

with open(os.path.join(OUT, "84_cu6d_obsmin_check.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
bad = [k for k, v in res.items() if abs(v["ratio"] - 1) > 1e-6]
print(f"  不一致鏈：{bad if bad else '無'}")
sys.exit(1 if bad else 0)