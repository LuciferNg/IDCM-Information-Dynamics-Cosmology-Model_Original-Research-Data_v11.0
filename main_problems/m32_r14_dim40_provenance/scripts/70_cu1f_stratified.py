#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""70 — CU1f：λ 分層條件檢定（凍結 docs/89）"""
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
MULT = 100.0


def build(m, n):
    vals = np.array([2.0 - 2.0 * np.cos(2.0 * np.pi * k / m) for k in range(1, n + 1)])
    i2 = np.array([(a, b) for a, b in combinations_with_replacement(range(n), 2)])
    s2 = np.sort(vals[i2[:, 0]] + vals[i2[:, 1]])
    i3 = np.array([(a, b, c) for a, b, c in combinations_with_replacement(range(n), 3)])
    s3 = np.sort(vals[i3[:, 0]] + vals[i3[:, 1]] + vals[i3[:, 2]])
    return vals, s2, s3


def ks_exp(v):
    v = np.sort(np.asarray(v, float))
    n = v.size
    F_emp = np.arange(1, n + 1) / n
    F_th = 1.0 - np.exp(-v)
    D = float(np.max(np.abs(F_emp - F_th)))
    lam = (math.sqrt(n) + 0.12 + 0.11 / math.sqrt(n)) * D
    s = sum(((-1) ** (k - 1)) * math.exp(-2 * k * k * lam * lam) for k in range(1, 101))
    return D, max(0.0, min(1.0, 2 * s))


print("=" * 78)
print("M32/70 — CU1f：λ 分層條件檢定")
print("=" * 78)
res = {}
pool = []
for m in CHAINS:
    n_all, dv, argmins, sec = F.delta_argmins(m)
    rows = []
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
        lam = max(tot, 1) / (2.0 * eps)
        rows.append((lam, d, n))
    lam_arr = np.array([r[0] for r in rows])
    d_arr = np.array([r[1] for r in rows])
    q1, q2 = np.quantile(lam_arr, [1 / 3, 2 / 3])
    groups = [np.where(lam_arr <= q1)[0], np.where((lam_arr > q1) & (lam_arr <= q2))[0],
              np.where(lam_arr > q2)[0]]
    entry = {"n": len(rows), "groups": []}
    print(f"  m={m}（n={len(rows)}）：λ 三分位 {q1:.3e} / {q2:.3e}")
    for gi, idx in enumerate(groups):
        if idx.size < 10:
            entry["groups"].append({"g": gi + 1, "size": int(idx.size), "skip": True})
            print(f"    G{gi+1}: 樣本 {idx.size} < 10 ⟹ 跳過")
            continue
        dv_g = d_arr[idx]
        med = float(np.median(dv_g))
        v = dv_g / med
        D, p = ks_exp(v)
        entry["groups"].append({"g": gi + 1, "size": int(idx.size), "median_delta": med,
                                "D": D, "p": p})
        pool.extend(list(v))
        print(f"    G{gi+1}: 樣本 {idx.size:<3} 中位 δ {med:.3e}｜D {D:.4f}（p {p:.4f}）")
    ratio = entry["groups"][2]["median_delta"] / entry["groups"][0]["median_delta"]
    entry["ratio"] = float(ratio)
    print(f"    中位比 G3/G1 = {ratio:.3f}")
    res[str(m)] = entry

D_all, p_all = ks_exp(np.array(pool))
print(f"  池化（各組標準化後）：樣本 {len(pool)}｜D {D_all:.4f}（p {p_all:.4f}）")
res["pooled"] = {"size": len(pool), "D": D_all, "p": p_all}

fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    print(("  [PASS] " if kind == "machine" else ("  [預言中] " if cond else "  [預言否] ")) + name
          + (f"  {detail}" if detail else ""))


def p1_ok(e):
    gs = [g for g in e["groups"] if not g.get("skip")]
    return sum(1 for g in gs if g["p"] > 0.05) >= 2


gate("M1 每鏈每組 ≥ 10 樣本", all(len([g for g in v["groups"] if not g.get("skip")]) >= 2
                                 for k, v in res.items() if k != "pooled"),
     str({k: [g["size"] for g in v["groups"]] for k, v in res.items() if k != "pooled"}))
gate("P1 條件指數（每鏈 ≥2/3 組 p>0.05）",
     sum(1 for k, v in res.items() if k != "pooled" and p1_ok(v)) >= 3,
     f"{sum(1 for k, v in res.items() if k != 'pooled' and p1_ok(v))}/5", kind="prediction")
gate("P2 異質性（每鏈 G3/G1 中位比 ≥1.50）",
     sum(1 for k, v in res.items() if k != "pooled" and v["ratio"] >= 1.50) >= 3,
     str({k: round(v["ratio"], 2) for k, v in res.items() if k != "pooled"}), kind="prediction")
gate("P3 池化相容 Exp(1)（p>0.05）", p_all > 0.05, f"p {p_all:.4f}", kind="prediction")

res["fail"] = fail
with open(os.path.join(OUT, "70_cu1f_stratified.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  FAIL = {fail}")
sys.exit(1 if fail else 0)