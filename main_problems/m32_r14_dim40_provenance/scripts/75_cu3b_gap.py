#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""75 — CU3b：δ ≤ G/2 與間隙內均勻（凍結 docs/99）"""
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
CHAINS = [88, 120, 144, 180, 240]


def build(m, n):
    vals = np.array([2.0 - 2.0 * np.cos(2.0 * np.pi * k / m) for k in range(1, n + 1)])
    i2 = np.array([(a, b) for a, b in combinations_with_replacement(range(n), 2)])
    s2 = np.sort(vals[i2[:, 0]] + vals[i2[:, 1]])
    i3 = np.array([(a, b, c) for a, b, c in combinations_with_replacement(range(n), 3)])
    s3 = np.sort(vals[i3[:, 0]] + vals[i3[:, 1]] + vals[i3[:, 2]])
    return vals, s2, s3


def bracket(tgt, s2, s3):
    """回傳 (s_lo, s_hi)：所有 5 和（s2+s3）中最近之上下界"""
    lo_best, hi_best = -np.inf, np.inf
    for k in range(s2.size):
        x = tgt - s2[k]
        j = np.searchsorted(s3, x, side="left")          # 嚴格小於
        if j > 0:
            v = s2[k] + s3[j - 1]
            if v < tgt and v > lo_best:
                lo_best = v
        j2 = np.searchsorted(s3, x, side="right")        # 嚴格大於
        if j2 < s3.size:
            v = s2[k] + s3[j2]
            if v > tgt and v < hi_best:
                hi_best = v
    return float(lo_best), float(hi_best)


def ks_uniform(q):
    q = np.sort(np.asarray(q, float))
    N = q.size
    F_emp = np.arange(1, N + 1) / N
    D = float(np.max(np.abs(F_emp - q)))
    lam = (math.sqrt(N) + 0.12 + 0.11 / math.sqrt(N)) * D
    s = sum(((-1) ** (k - 1)) * math.exp(-2 * k * k * lam * lam) for k in range(1, 101))
    return D, max(0.0, min(1.0, 2 * s))


print("=" * 78)
print("M32/75 — CU3b：δ ≤ G/2 與間隙內均勻")
print("=" * 78)
res = {}
n_mismatch = 0
n_skip = 0
for m in CHAINS:
    n_all, dv, argmins, sec = F.delta_argmins(m)
    qs, Gs, ds = [], [], []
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
        if not np.isfinite(lo) or not np.isfinite(hi):
            n_skip += 1
            continue
        G = hi - lo
        d_re = min(tgt - lo, hi - tgt)
        if abs(d_re - d) > 1e-12:
            n_mismatch += 1
        q = d_re / (G / 2.0)
        qs.append(min(max(q, 0.0), 1.0))
        Gs.append(G)
        ds.append(d_re)
    qs = np.array(qs)
    Gs = np.array(Gs)
    ds = np.array(ds)
    D, p = ks_uniform(qs)
    i_max = int(np.argmax(ds))
    pct = float((Gs < Gs[i_max]).mean())
    d_med = float(np.median(ds))
    res[str(m)] = {"n": int(qs.size), "D_unif": D, "p_unif": p, "q_mean": float(qs.mean()),
                   "G_at_max_pct": pct, "delta_max": float(ds[i_max]),
                   "G_max": float(Gs[i_max]), "delta_med": d_med,
                   "bound_ok": bool(ds[i_max] <= Gs.max() / 2.0 + 1e-15)}
    print(f"  m={m:<4} n {qs.size:<4} KS(q,U) D {D:.4f}（p {p:.4f}）｜q 均值 {qs.mean():.3f}"
          f"｜δ_max 之 G 百分位 {pct:.3f}｜δ_max {ds[i_max]:.3e}｜G_max {Gs[i_max]:.3e}")

fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    tag = "[PASS] " if cond else ("[FAIL] " if kind == "machine" else "[預言否] ")
    print("  " + tag + name + (f"  {detail}" if detail else ""))


gate("M1 每鏈 ≥ 40 n", all(v["n"] >= 40 for v in res.values()),
     str({k: v["n"] for k, v in res.items()}))
gate("M2 重算一致（不符 0）", n_mismatch == 0, f"不符 {n_mismatch}｜界外跳過 {n_skip}")
gate("P1 KS(q,U(0,1)) p>0.05（多數鏈）",
     sum(1 for v in res.values() if v["p_unif"] > 0.05) >= 3,
     str({k: round(v["p_unif"], 4) for k, v in res.items()}), kind="prediction")
gate("P2 δ_max 之 G 百分位 ≥ 0.90（多數鏈）",
     sum(1 for v in res.values() if v["G_at_max_pct"] >= 0.90) >= 3,
     str({k: round(v["G_at_max_pct"], 2) for k, v in res.items()}), kind="prediction")
gate("P3 δ_max ≤ G_max/2（全部）", all(v["bound_ok"] for v in res.values()),
     str({k: v["bound_ok"] for k, v in res.items()}))

res["fail"] = fail
with open(os.path.join(OUT, "75_cu3b_gap.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  FAIL = {fail}")
sys.exit(1 if fail else 0)