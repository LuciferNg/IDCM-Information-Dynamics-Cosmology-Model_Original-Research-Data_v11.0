#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""77 — CU4b：形狀預言之 CI 檢定（重設 P3 閘；凍結 docs/102 §三）"""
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
CHAINS = [(91, "odd"), (105, "odd"), (88, "even"), (240, "even")]
RNG = np.random.default_rng(20261204)
NSIM = 10000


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
print("M32/77 — CU4b：形狀預言 CI 檢定")
print("=" * 78)
res = {}
for m, par in CHAINS:
    n_all, dv, argmins, sec = F.delta_argmins(m)
    Gs, ds = [], []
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
        Gs.append(hi - lo)
        ds.append(min(tgt - lo, hi - tgt))
    Gs = np.array(Gs)
    ds = np.array(ds)
    n_s = ds.size
    # 模型：以實測 G 配 U(0,1)，生成 NSIM 個大小 n_s 之樣本
    idx = RNG.integers(0, n_s, size=(NSIM, n_s))
    sim = (Gs[idx] / 2.0) * RNG.random((NSIM, n_s))
    r90 = np.quantile(sim, 0.90, axis=1) / np.quantile(sim, 0.50, axis=1)
    r10 = np.quantile(sim, 0.10, axis=1) / np.quantile(sim, 0.50, axis=1)
    o90 = float(np.quantile(ds, 0.90) / np.quantile(ds, 0.50))
    o10 = float(np.quantile(ds, 0.10) / np.quantile(ds, 0.50))
    lo90, hi90 = np.quantile(r90, [0.025, 0.975])
    lo10, hi10 = np.quantile(r10, [0.025, 0.975])
    in90 = bool(lo90 <= o90 <= hi90)
    in10 = bool(lo10 <= o10 <= hi10)
    res[str(m)] = {"parity": par, "n": int(n_s), "q90_obs": o90, "q90_CI": [float(lo90), float(hi90)],
                   "in90": in90, "q10_obs": o10, "q10_CI": [float(lo10), float(hi10)],
                   "in10": in10, "G": [float(x) for x in Gs]}
    print(f"  m={m:<4}({par}) n {n_s:<4}")
    print(f"    q90/q50 實 {o90:8.3f}｜模型 95% [{lo90:8.3f}, {hi90:8.3f}] ⟹ {'在內' if in90 else '在外'}")
    print(f"    q10/q50 實 {o10:8.3f}｜模型 95% [{lo10:8.3f}, {hi10:8.3f}] ⟹ {'在內' if in10 else '在外'}")

fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    tag = "[PASS] " if cond else ("[FAIL] " if kind == "machine" else "[預言否] ")
    print("  " + tag + name + (f"  {detail}" if detail else ""))


n_in90 = sum(1 for v in res.values() if v["in90"])
n_in10 = sum(1 for v in res.values() if v["in10"])
gate("P1 q90/q50 落於模型 95% CI（≥3/4 鏈）", n_in90 >= 3, f"{n_in90}/4", kind="prediction")
gate("P2 q10/q50 落於模型 95% CI（≥3/4 鏈）", n_in10 >= 3, f"{n_in10}/4", kind="prediction")

res["fail"] = fail
with open(os.path.join(OUT, "77_cu4b_shape_ci.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  FAIL = {fail}")
sys.exit(1 if fail else 0)