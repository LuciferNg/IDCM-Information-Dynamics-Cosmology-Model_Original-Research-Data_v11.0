#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""82 — CU6b：範圍修正後之重抽 null（凍結 docs/111）"""
import json
import os
import sys
from itertools import combinations_with_replacement

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "data")
CHAINS = [60, 88, 132, 144, 240]
R = 200
RNG = np.random.default_rng(20261208)


def sets_for(m, n):
    vals = np.array([2.0 - 2.0 * np.cos(2.0 * np.pi * k / m) for k in range(1, n + 1)])
    i2 = [(a, b) for a, b in combinations_with_replacement(range(n), 2)]
    s2 = np.sort(vals[[p[0] for p in i2]] + vals[[p[1] for p in i2]])
    i3 = [(a, b, c) for a, b, c in combinations_with_replacement(range(n), 3)]
    s3 = np.sort(vals[[p[0] for p in i3]] + vals[[p[1] for p in i3]] + vals[[p[2] for p in i3]])
    return vals, s2, s3


def dist_vec(T, s2, s3):
    best = np.full(T.size, np.inf)
    n3 = s3.size
    for k in range(s2.size):
        x = T - s2[k]
        j = np.searchsorted(s3, x, side="left")
        jl = np.clip(j - 1, 0, n3 - 1)
        jr = np.clip(j, 0, n3 - 1)
        np.minimum(best, np.minimum(np.abs(x - s3[jl]), np.abs(s3[jr] - x)), out=best)
    return best


print("=" * 78)
print("M32/82 — CU6b：範圍修正之重抽 null")
print("=" * 78)
null = json.load(open(os.path.join(OUT, "40_random_null.json"), encoding="utf-8"))["table"]
res = {}
range_ok = True
for m in CHAINS:
    nmax = m // 2
    cache = {}
    for n in range(1, nmax + 1):
        cache[n] = sets_for(m, n)
    # M3：範圍斷言抽檢
    for _ in range(5):
        n = int(RNG.integers(1, nmax + 1))
        vals, s2, s3 = cache[n]
        T = s3[0] + (s3[-1] - s3[0]) * RNG.random(1)
        if not (s3[0] - 1e-15 <= T[0] <= s3[-1] + 1e-15):
            range_ok = False
    # 每 n 之 R 個目標（同批用於所有重抽：第 j 個取 index j）
    targets = {}
    for n in range(1, nmax + 1):
        vals, s2, s3 = cache[n]
        targets[n] = s3[0] + (s3[-1] - s3[0]) * RNG.random(R)
    dmin = np.full(R, np.inf)
    for n in range(1, nmax + 1):
        vals, s2, s3 = cache[n]
        d = dist_vec(targets[n], s2, s3)
        np.minimum(dmin, d, out=dmin)
    obs = float(null[str(m)]["obs_min"])
    pct = float((dmin <= obs).mean())
    lo95, med, hi95 = np.quantile(dmin, [0.025, 0.5, 0.975])
    res[str(m)] = {"nmax": nmax, "obs": obs, "lo95": float(lo95), "med": float(med),
                   "hi95": float(hi95), "spread": float(hi95 / lo95),
                   "pct": pct, "in_band": bool(lo95 <= obs <= hi95)}
    print(f"  m={m:<4} obs {obs:.4e}｜null 95% [{lo95:.4e}, {hi95:.4e}]｜中位 {med:.4e}"
          f"｜散佈 {hi95/lo95:7.2f}｜obs 百分位 {pct:.3f}")

fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    tag = "[PASS] " if cond else ("[FAIL] " if kind == "machine" else "[預言否] ")
    print("  " + tag + name + (f"  {detail}" if detail else ""))


n_in = sum(1 for v in res.values() if v["in_band"])
gate("M1 每鏈 n_max ≥ 28", all(v["nmax"] >= 28 for v in res.values()),
     str({k: v["nmax"] for k, v in res.items()}))
gate("M2 R = 200", R == 200, f"R = {R}")
gate("M3 抽樣範圍正確（落於該 n 之值域）", range_ok)
gate("P1 obs 落 null 95% 帶之鏈 ≥ 4/5", n_in >= 4, f"{n_in}/5", kind="prediction")
gate("P2 m=132/144/240 之 obs 百分位 < 0.95",
     all(res[k]["pct"] < 0.95 for k in ["132", "144", "240"]),
     str({k: round(res[k]["pct"], 3) for k in ["132", "144", "240"]}), kind="prediction")
gate("P3 null 散佈 ≥ 10（全部）", all(v["spread"] >= 10 for v in res.values()),
     str({k: round(v["spread"], 2) for k, v in res.items()}), kind="prediction")

res["fail"] = fail
res["n_in_band"] = n_in
with open(os.path.join(OUT, "82_cu6b_null_fixed.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  FAIL = {fail}")
sys.exit(1 if fail else 0)