#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""83 — CU6c：聯合迴避（凍結 docs/112）"""
import json
import os
import sys
from itertools import combinations_with_replacement

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "data")
CHAINS = [60, 88, 132, 144, 240]
NR = 200
RNG = np.random.default_rng(20261209)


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
print("M32/83 — CU6c：聯合迴避")
print("=" * 78)
res = {}
for m in CHAINS:
    nmax = m // 2
    pn, med_pn, Mj = [], [], np.full(NR, np.inf)
    for n in range(1, nmax + 1):
        vals, s2, s3 = sets_for(m, n)
        tgt = float(vals[n - 1])
        d_g = float(dist_vec(np.array([tgt]), s2, s3)[0])
        T = s3[0] + (s3[-1] - s3[0]) * RNG.random(NR)
        d_r = dist_vec(T, s2, s3)
        # 分位：γ 在隨機分佈中之位置（含中間法）
        p = float(((d_r < d_g).sum() + 0.5 * (d_r == d_g).sum()) / NR)
        pn.append(p)
        # 虛擬觀測 j 於此 n 之分位
        order = np.argsort(np.argsort(d_r)).astype(float)
        pj = (order + 0.5) / NR
        np.minimum(Mj, pj, out=Mj)
    pn = np.array(pn)
    M = float(pn.min())
    lo, med, hi = np.quantile(Mj, [0.025, 0.5, 0.975])
    res[str(m)] = {"nmax": nmax, "n": int(pn.size), "M_obs": M,
                   "median_pn": float(np.median(pn)),
                   "M_null_lo": float(lo), "M_null_med": float(med), "M_null_hi": float(hi),
                   "ratio": M / med if med > 0 else float("inf"),
                   "frac_pn_above_half": float((pn >= 0.5).mean())}
    print(f"  m={m:<4} n {pn.size:<4} M_obs {M:.4f}｜median p_n {np.median(pn):.3f}"
          f"｜M_null 中位 {med:.5f} [{lo:.5f}, {hi:.5f}]｜比值 {M/med:8.1f}"
          f"｜p_n≥0.5 比例 {(pn>=0.5).mean():.3f}")

fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    tag = "[PASS] " if cond else ("[FAIL] " if kind == "machine" else "[預言否] ")
    print("  " + tag + name + (f"  {detail}" if detail else ""))


gate("M1 每鏈 n_max ≥ 28", all(v["nmax"] >= 28 for v in res.values()),
     str({k: v["nmax"] for k, v in res.items()}))
gate("M2 每 n 抽樣 = 200", NR == 200, f"NR = {NR}")
gate("M3 median p_n ∈ [0.3, 0.7]",
     all(0.3 <= v["median_pn"] <= 0.7 for v in res.values()),
     str({k: round(v["median_pn"], 3) for k, v in res.items()}))
gate("P1 M_obs ≥ 0.30（五鏈）", all(v["M_obs"] >= 0.30 for v in res.values()),
     str({k: round(v["M_obs"], 3) for k, v in res.items()}), kind="prediction")
gate("P2 M_obs / median(M_null) ≥ 10（全部）",
     all(v["ratio"] >= 10 for v in res.values()),
     str({k: round(v["ratio"], 1) for k, v in res.items()}), kind="prediction")
gate("P3 median(M_null) ≤ 0.05（全部）",
     all(v["M_null_med"] <= 0.05 for v in res.values()),
     str({k: round(v["M_null_med"], 4) for k, v in res.items()}), kind="prediction")
gate("P4 m=88 之 M_obs 為五鏈最低", res["88"]["M_obs"] == min(v["M_obs"] for v in res.values()),
     str({k: round(v["M_obs"], 3) for k, v in res.items()}), kind="prediction")

res["fail"] = fail
with open(os.path.join(OUT, "83_cu6c_joint.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  FAIL = {fail}")
sys.exit(1 if fail else 0)