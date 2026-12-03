#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""78 — CU4c：r2/r1 之間隙模型預言 vs L69 實測（一致性檢查）"""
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
CHAINS = [88, 240]


def build(m, n):
    vals = np.array([2.0 - 2.0 * np.cos(2.0 * np.pi * k / m) for k in range(1, n + 1)])
    i2 = np.array([(a, b) for a, b in combinations_with_replacement(range(n), 2)])
    s2 = np.sort(vals[i2[:, 0]] + vals[i2[:, 1]])
    i3 = np.array([(a, b, c) for a, b, c in combinations_with_replacement(range(n), 3)])
    s3 = np.sort(vals[i3[:, 0]] + vals[i3[:, 1]] + vals[i3[:, 2]])
    return vals, s2, s3


def bracket(tgt, s2, s3):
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
print("M32/78 — CU4c：r2/r1 一致性（間隙模型 vs L69）")
print("=" * 78)
res = {}
for m in CHAINS:
    n_all, dv, argmins, sec = F.delta_argmins(m)
    rr = []
    for n in range(1, n_all + 1):
        acc = mp.mpf(0)
        for t in argmins[n - 1]:
            acc += 2 - 2 * mp.cos(2 * mp.pi * (int(t) + 1) / m)
        d = float(abs(acc - (2 - 2 * mp.cos(2 * mp.pi * n / m))))
        if d <= 0:
            continue
        vals, s2, s3 = build(m, n)
        tgt = float(vals[n - 1])
        lo, hi = bracket(tgt, s2, s3)
        if not (np.isfinite(lo) and np.isfinite(hi)):
            continue
        G = hi - lo
        d_re = min(tgt - lo, hi - tgt)
        r2 = G - d_re          # 間隙另一端之距離（同間隙內之「次近」，與最近異側）
        rr.append(r2 / d_re)
    rr = np.array(rr)
    res[str(m)] = {"n": int(rr.size), "median_r2_r1": float(np.median(rr)),
                   "mean": float(rr.mean()),
                   "q25": float(np.quantile(rr, 0.25)), "q75": float(np.quantile(rr, 0.75)),
                   "frac_gt2": float((rr > 2).mean())}
    print(f"  m={m:<4} n {rr.size:<4} 中位 r2/r1 {np.median(rr):.3f}｜均值 {rr.mean():.3f}"
          f"｜[q25, q75] [{np.quantile(rr,0.25):.3f}, {np.quantile(rr,0.75):.3f}]"
          f"｜P(>2) {(rr>2).mean():.3f}")

print("-" * 78)
print("  模型（U(0,1) 均勻落點）之預言：r2/r1 = (1−U)/U ⟹ 中位數 = 1.000（對稱配對）")
print("  註：本輪以 r2 = G − δ（同間隙另一端），故 r2/r1 = (1−q/2)/(q/2)；q~U(0,1) 時中位 = 3.000")
print("  L69 實測（docs/51、scripts/47）：中位 r2/r1 1.143–1.517")

fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    tag = "[PASS] " if cond else ("[FAIL] " if kind == "machine" else "[預言否] ")
    print("  " + tag + name + (f"  {detail}" if detail else ""))


gate("M1 每鏈 n ≥ 40", all(v["n"] >= 40 for v in res.values()),
     str({k: v["n"] for k, v in res.items()}))
gate("P1 間隙模型預言中位 = 3.000（±0.50）",
     all(abs(v["median_r2_r1"] - 3.0) <= 0.50 for v in res.values()),
     str({k: round(v["median_r2_r1"], 3) for k, v in res.items()}), kind="prediction")
gate("P2 與 L69 一致（中位落入 1.143–1.517）",
     all(1.143 <= v["median_r2_r1"] <= 1.517 for v in res.values()),
     str({k: round(v["median_r2_r1"], 3) for k, v in res.items()}), kind="prediction")

res["fail"] = fail
with open(os.path.join(OUT, "78_cu4c_r2r1.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  FAIL = {fail}")
sys.exit(1 if fail else 0)