#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""81 — CU6：20–22× 超額之定位（逐 n 比較；凍結 docs/110）"""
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
CHAIN = [(60, "ctrl"), (88, "ctrl"), (132, "sig"), (144, "sig"), (240, "sig")]
NR = 200
RNG = np.random.default_rng(20261207)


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
print("M32/81 — CU6：逐 n 定位（20–22× 超額）")
print("=" * 78)
res = {}
n_mis = 0
for m, kind in CHAIN:
    nmax = m // 2
    rs, dg, dr_med, dg_q95, dnm = [], [], [], [], []
    GA, GB = [], []
    for n in range(1, nmax + 1):
        vals, s2, s3 = sets_for(m, n)
        tgt = float(vals[n - 1])
        # δ_γ 與 G_γ（用 s2/s3 全對）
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
        if not (np.isfinite(lo) and np.isfinite(hi)):
            continue
        dgy = min(tgt - lo, hi - tgt)
        GA.append(hi - lo)
        T = s3[0] + (s3[-1] - s3[0]) * RNG.random(NR)
        dr = dist_vec(T, s2, s3)
        GB.append(np.median(dr))
        rs.append(dgy / np.median(dr))
        dg.append(dgy)
        dr_med.append(np.median(dr))
        dg_q95.append(np.quantile(dr, 0.95))
        dnm.append(n)
    rs = np.array(rs)
    dg = np.array(dg)
    dr_med = np.array(dr_med)
    dg_q95 = np.array(dg_q95)
    frac_gt = float((dg > dr_med).mean())
    frac_q95 = float((dg > dg_q95).mean())
    GA = np.array(GA)
    # Spearman(log r, log n)
    x = np.log(np.array(dnm, float))
    y = np.log(np.clip(rs, 1e-300, None))
    rx = np.argsort(np.argsort(x)).astype(float)
    ry = np.argsort(np.argsort(y)).astype(float)
    rx -= rx.mean()
    ry -= ry.mean()
    sp = float((rx @ ry) / math.sqrt((rx @ rx) * (ry @ ry)))
    res[str(m)] = {"kind": kind, "nmax": nmax, "n": int(rs.size),
                   "median_r": float(np.median(rs)), "frac_gt": frac_gt,
                   "frac_q95": frac_q95, "spearman_logn": sp,
                   "q05_G": float(np.quantile(GA, 0.05))}
    print(f"  m={m:<4}({kind}) n {rs.size:<4} 中位 r_n {np.median(rs):7.3f}"
          f"｜frac(δ_γ>中位) {frac_gt:.3f}｜frac(>q95) {frac_q95:.3f}"
          f"｜Spearman(log r, log n) {sp:+.3f}")

# M3 抽檢
n_all, dv, argmins, sec = F.delta_argmins(88)
vals, s2, s3 = sets_for(88, 44)
tgt = float(vals[43])
d_b = float(dist_vec(np.array([tgt]), s2, s3)[0])
acc = mp.mpf(0)
for q in argmins[43]:
    acc += 2 - 2 * mp.cos(2 * mp.pi * (int(q) + 1) / 88)
d_lib = float(abs(acc - (2 - 2 * mp.cos(2 * mp.pi * 44 / 88))))
if abs(d_lib - d_b) > 1e-9:
    n_mis += 1
print(f"  M3 抽檢 m=88 n=44：δ_bracket {d_b:.12e}｜δ_lib {d_lib:.12e}｜不符 {n_mis}")

fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    tag = "[PASS] " if cond else ("[FAIL] " if kind == "machine" else "[預言否] ")
    print("  " + tag + name + (f"  {detail}" if detail else ""))


sig = {k: v for k, v in res.items() if v["kind"] == "sig"}
ctrl = {k: v for k, v in res.items() if v["kind"] == "ctrl"}
gate("M1 每鏈 n_max ≥ 28", all(v["nmax"] >= 28 for v in res.values()),
     str({k: v["nmax"] for k, v in res.items()}))
gate("M2 每 n 隨機樣本 = 200", NR == 200, f"NR = {NR}")
gate("M3 δ 抽檢一致", n_mis == 0, f"不符 {n_mis}")
gate("P1 顯著鏈 median r_n > 1.5；對照 0.7–1.5",
     all(v["median_r"] > 1.5 for v in sig.values())
     and all(0.7 <= v["median_r"] <= 1.5 for v in ctrl.values()),
     str({k: round(v["median_r"], 3) for k, v in res.items()}), kind="prediction")
gate("P2 顯著鏈 frac_gt ≥ 0.60", all(v["frac_gt"] >= 0.60 for v in sig.values()),
     str({k: round(v["frac_gt"], 3) for k, v in res.items()}), kind="prediction")
gate("P3 顯著鏈 frac_q95 ≥ 0.25", all(v["frac_q95"] >= 0.25 for v in sig.values()),
     str({k: round(v["frac_q95"], 3) for k, v in res.items()}), kind="prediction")
gate("P4 |Spearman(log r, log n)| < 0.50（五鏈）",
     all(abs(v["spearman_logn"]) < 0.50 for v in res.values()),
     str({k: round(v["spearman_logn"], 3) for k, v in res.items()}), kind="prediction")

res["fail"] = fail
with open(os.path.join(OUT, "81_cu6_per_n.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  FAIL = {fail}")
sys.exit(1 if fail else 0)