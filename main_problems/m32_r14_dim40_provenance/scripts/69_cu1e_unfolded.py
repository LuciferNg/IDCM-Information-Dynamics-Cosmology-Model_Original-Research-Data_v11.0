#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""69 — CU1e：展開座標 u = λ_n δ_n 與 Exp(1)（凍結 docs/87）"""
import json
import math
import os
import sys
from itertools import combinations_with_replacement

import mpmath as mp
import numpy as np

mp.mp.dps = 50
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_full as F             # noqa: E402

OUT = os.path.join(HERE, "data")
CHAINS = [88, 120, 144, 180, 240]
MULT = 100.0
Q90 = math.log(10.0) / math.log(2.0)   # 3.321928


def load_cache():
    cache = {}
    for fn in ("62_xi_cache.json", "63_xi_cache.json"):
        p = os.path.join(OUT, fn)
        if os.path.exists(p):
            for k, v in json.load(open(p, encoding="utf-8")).items():
                cache[int(k)] = np.array(v, float)
    return cache


def ks_exp(u):
    u = np.sort(np.asarray(u, float))
    n = u.size
    F_emp = np.arange(1, n + 1) / n
    F_th = 1.0 - np.exp(-u)
    D = float(np.max(np.abs(F_emp - F_th)))
    ne = n
    lam = (math.sqrt(ne) + 0.12 + 0.11 / math.sqrt(ne)) * D
    s = sum(((-1) ** (k - 1)) * math.exp(-2 * k * k * lam * lam) for k in range(1, 101))
    return D, max(0.0, min(1.0, 2 * s))


def build(m, n):
    vals = np.array([2.0 - 2.0 * np.cos(2.0 * np.pi * k / m) for k in range(1, n + 1)])
    i2 = np.array([(a, b) for a, b in combinations_with_replacement(range(n), 2)])
    s2 = np.sort(vals[i2[:, 0]] + vals[i2[:, 1]])
    i3 = np.array([(a, b, c) for a, b, c in combinations_with_replacement(range(n), 3)])
    s3 = np.sort(vals[i3[:, 0]] + vals[i3[:, 1]] + vals[i3[:, 2]])
    return vals, s2, s3


print("=" * 78)
print("M32/69 — CU1e：展開座標 u = λ δ")
print("=" * 78)
cache = load_cache()
res = {}
for m in CHAINS:
    if m in cache:
        xi = cache[m]
        print(f"  m={m}：ξ 快取 {xi.size} 值（用作 δ 樣本）")
        deltas = xi * 1.0   # ξ = δ/δ_med ⟹ 只須比例；用 ξ 之 δ 尺度由下面逐 n 重算
    else:
        xi = None
    # 逐 n 重算 δ（精度足夠；lib_full 為權威）
    n_all, dv, argmins, sec = F.delta_argmins(m)
    us, lam_ok, ns = [], 0, 0
    for n in range(1, n_all + 1):
        acc = mp.mpf(0)
        for t in argmins[n - 1]:
            acc += 2 - 2 * mp.cos(2 * mp.pi * (int(t) + 1) / m)
        d = float(abs(acc - (2 - 2 * mp.cos(2 * mp.pi * n / m))))
        if d <= 0:
            continue
        vals, s2, s3 = build(m, n)
        tgt = float(vals[n - 1])
        eps = MULT * d
        tot = 0
        for k in range(s2.size):
            lo = np.searchsorted(s3, tgt - eps - s2[k], side="left")
            hi = np.searchsorted(s3, tgt + eps - s2[k], side="right")
            tot += int(hi - lo)
        ns += 1
        if tot >= 20:
            lam_ok += 1
        lam = max(tot, 1) / (2.0 * eps)
        us.append(lam * d)
    us = np.array(us, float)
    D, p = ks_exp(us)
    q50 = float(np.median(us))
    q90 = float(np.quantile(us, 0.90))
    ratio = q90 / q50 if q50 > 0 else float("nan")
    Draw, praw = ks_exp(xi) if xi is not None else (float("nan"), float("nan"))
    res[str(m)] = {"n_n": len(us), "D_u": D, "p_u": p, "q90_q50_u": ratio,
                   "frac_lam_ok": lam_ok / max(ns, 1), "D_raw": Draw, "p_raw": praw,
                   "median_u": q50}
    print(f"    n={len(us):<4} D(u) {D:.4f}（p {p:.4g}）｜q90/q50 {ratio:.3f}"
          f"｜N≥20 比例 {lam_ok/max(ns,1):.2f}｜D(raw) {Draw:.4f}")

fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    print(("  [PASS] " if kind == "machine" else ("  [預言中] " if cond else "  [預言否] ")) + name
          + (f"  {detail}" if detail else ""))


n_ok_p1 = sum(1 for v in res.values() if v["p_u"] > 0.05)
n_ok_p2 = sum(1 for v in res.values() if abs(v["q90_q50_u"] - Q90) <= 0.50)
n_ok_p3 = sum(1 for v in res.values() if v["D_u"] < v["D_raw"])
N = len(res)
gate("M1 每鏈 u 樣本 ≥ 40", all(v["n_n"] >= 40 for v in res.values()),
     str({k: v["n_n"] for k, v in res.items()}))
gate("M2 每鏈 N(100δ) ≥ 20 之比例 ≥ 0.90", all(v["frac_lam_ok"] >= 0.90 for v in res.values()),
     str({k: round(v["frac_lam_ok"], 3) for k, v in res.items()}))
gate("P1 KS p > 0.05（≥3/5 鏈）", n_ok_p1 >= 3, f"{n_ok_p1}/{N}", kind="prediction")
gate("P2 |q90/q50 − 3.3219| ≤ 0.50（≥3/5）", n_ok_p2 >= 3, f"{n_ok_p2}/{N}", kind="prediction")
gate("P3 D(u) < D(raw)（≥4/5）", n_ok_p3 >= 4, f"{n_ok_p3}/{N}", kind="prediction")

res["fail"] = fail
with open(os.path.join(OUT, "69_cu1e_unfolded.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  FAIL = {fail}")
sys.exit(1 if fail else 0)