#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""65 — CU1b：局部指數剖面 a(ε)（凍結 docs/83）"""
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
CHAINS = [180, 240]
NTARGET = 8
KMAX = 20


def build_upto(m, n):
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
print("M32/65 — CU1b：局部指數剖面")
print("=" * 78)
res = {}
mono_bad = []
for m in CHAINS:
    n_all, deltas, argmins, sec = F.delta_argmins(m)
    nset = [max(3, int(round((i + 1) * n_all / (NTARGET + 1)))) for i in range(NTARGET)]
    print(f"  m={m}：|S| {n_all}，目標 n {nset}")
    prof = {k: [] for k in range(KMAX)}
    for n in nset:
        s = mp.mpf(0)
        for t in argmins[n - 1]:
            s += 2 - 2 * mp.cos(2 * mp.pi * (int(t) + 1) / m)
        d = float(abs(s - (2 - 2 * mp.cos(2 * mp.pi * n / m))))
        vals, s2, s3 = build_upto(m, n)
        tgt = float(vals[n - 1])
        Ns = []
        for k in range(KMAX + 1):
            eps = d * (2 ** k)
            Ns.append(count_within(tgt, eps, s2, s3))
        if any(Ns[i] > Ns[i + 1] for i in range(KMAX)):
            mono_bad.append((m, n))
        for k in range(KMAX):
            N0, N1 = max(Ns[k], 1), max(Ns[k + 1], 1)
            prof[k].append(math.log(N1 / N0) / math.log(2))
    med = {k: float(np.median(v)) for k, v in prof.items()}
    print("    a(k)：" + " ".join(f"{k}:{med[k]:+.2f}" for k in range(KMAX)))
    small = float(np.median([med[0], med[1], med[2]]))
    big = float(np.median([med[18], med[19]]))
    mid = float(np.median([med[8], med[9], med[10]]))
    avg = float(np.median([(math.log(max(1, 1)) if False else 0.0)])) if False else None
    avg13 = float(np.mean([med[k] for k in range(14)]))
    res[str(m)] = {"nset": nset, "a_med": {str(k): med[k] for k in med},
                   "a_small": small, "a_mid": mid, "a_big": big, "a_avg_0_13": avg13}
    print(f"    a_small(k0-2) {small:+.3f}｜a_mid(k8-10) {mid:+.3f}｜a_big(k18-19) {big:+.3f}")

fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    print(("  [PASS] " if kind == "machine" else ("  [預言中] " if cond else "  [預言否] ")) + name
          + (f"  {detail}" if detail else ""))


gate("M1 N(ε) 全部單調", not mono_bad, str(mono_bad[:3]))
gate("M2 每鏈 8 目標 × 21 ε", all(len(res[str(m)]["nset"]) == NTARGET for m in CHAINS),
     str({m: len(res[str(m)]["nset"]) for m in CHAINS}))
gate("P1 a 單調下降（small > mid > big）",
     all(res[str(m)]["a_small"] > res[str(m)]["a_mid"] > res[str(m)]["a_big"] for m in CHAINS),
     str({m: (round(res[str(m)]["a_small"], 2), round(res[str(m)]["a_mid"], 2),
              round(res[str(m)]["a_big"], 2)) for m in CHAINS}), kind="prediction")
gate("P2 a_small ∈ [1.25, 1.75]",
     all(1.25 <= res[str(m)]["a_small"] <= 1.75 for m in CHAINS),
     str({m: round(res[str(m)]["a_small"], 3) for m in CHAINS}), kind="prediction")
gate("P4 平均斜率(k0-13) ∈ [0.90, 1.10]",
     all(0.90 <= res[str(m)]["a_avg_0_13"] <= 1.10 for m in CHAINS),
     str({m: round(res[str(m)]["a_avg_0_13"], 3) for m in CHAINS}), kind="prediction")
gate("P3 a_big ≤ 1.00",
     all(res[str(m)]["a_big"] <= 1.00 for m in CHAINS),
     str({m: round(res[str(m)]["a_big"], 3) for m in CHAINS}), kind="prediction")

res["fail"] = fail
with open(os.path.join(OUT, "65_cu1b_slope.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  FAIL = {fail}")
sys.exit(1 if fail else 0)