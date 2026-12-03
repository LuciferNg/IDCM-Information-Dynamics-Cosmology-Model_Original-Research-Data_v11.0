#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""72 — CU2：尺度依賴之有效率 λ_eff（凍結 docs/93）"""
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
CHAINS = [88, 144, 240]
KS = [1.5, 3.0, 10.0, 30.0, 100.0, 300.0]
LN2 = math.log(2.0)


def build(m, n):
    vals = np.array([2.0 - 2.0 * np.cos(2.0 * np.pi * k / m) for k in range(1, n + 1)])
    i2 = np.array([(a, b) for a, b in combinations_with_replacement(range(n), 2)])
    s2 = np.sort(vals[i2[:, 0]] + vals[i2[:, 1]])
    i3 = np.array([(a, b, c) for a, b, c in combinations_with_replacement(range(n), 3)])
    s3 = np.sort(vals[i3[:, 0]] + vals[i3[:, 1]] + vals[i3[:, 2]])
    return vals, s2, s3


def count_within(target, eps, s2, s3):
    tot = 0
    for k in range(s2.size):
        lo = np.searchsorted(s3, target - eps - s2[k], side="left")
        hi = np.searchsorted(s3, target + eps - s2[k], side="right")
        tot += int(hi - lo)
    return tot


print("=" * 78)
print("M32/72 — CU2：λ_eff 之尺度依賴")
print("=" * 78)
res = {}
for m in CHAINS:
    n_all, dv, argmins, sec = F.delta_argmins(m)
    us = {k: [] for k in KS}
    for n in range(1, n_all + 1):
        acc = mp.mpf(0)
        for t in argmins[n - 1]:
            acc += 2 - 2 * mp.cos(2 * mp.pi * (int(t) + 1) / m)
        d = float(abs(acc - (2 - 2 * mp.cos(2 * mp.pi * n / m))))
        if d <= 0:
            continue
        vals, s2, s3 = build(m, n)
        tgt = float(vals[n - 1])
        for k in KS:
            eps = k * d
            N = count_within(tgt, eps, s2, s3)
            lam = max(N, 1) / (2.0 * eps)
            us[k].append(lam * d)
    row = {}
    print(f"  m={m}（n={len(us[KS[0]])}）")
    for k in KS:
        med = float(np.median(us[k]))
        row[str(k)] = {"median_u": med, "r": med / LN2}
        print(f"    k={k:<6} median u {med:.4f}｜r = u/ln2 {med/LN2:.3f}")
    res[str(m)] = {"n_pts": len(us[KS[0]]), "rows": row}

fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    print(("  [PASS] " if kind == "machine" else ("  [預言中] " if cond else "  [預言否] ")) + name
          + (f"  {detail}" if detail else ""))


gate("M1 每鏈 ≥ 40 n", all(v["n_pts"] >= 40 for v in res.values()),
     str({k: v["n_pts"] for k, v in res.items()}))
p1 = all(v["rows"]["1.5"]["r"] > v["rows"]["100.0"]["r"] for v in res.values())
gate("P1 r(1.5) > r(100)", p1,
     str({k: (round(v["rows"]["1.5"]["r"], 3), round(v["rows"]["100.0"]["r"], 3))
          for k, v in res.items()}), kind="prediction")
p2 = all(any(abs(v["rows"][str(k)]["r"] - 1.0) <= 0.25 for k in KS) for v in res.values())
gate("P2 存在 k* 使 |r−1| ≤ 0.25", p2,
     str({k: [kk for kk in v["rows"] if abs(v["rows"][kk]["r"] - 1) <= 0.25]
          for k, v in res.items()}), kind="prediction")
def mono(v):
    seq = [v["rows"][str(k)]["r"] for k in KS]
    return all(seq[i] < seq[i + 1] for i in range(len(seq) - 1)) or \
           all(seq[i] > seq[i + 1] for i in range(len(seq) - 1))
gate("P3 r_k 單調", all(mono(v) for v in res.values()),
     str({k: [round(v["rows"][str(kk)]["r"], 2) for kk in KS] for k, v in res.items()}),
     kind="prediction")

res["fail"] = fail
with open(os.path.join(OUT, "72_cu2_scale.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  FAIL = {fail}")
sys.exit(1 if fail else 0)