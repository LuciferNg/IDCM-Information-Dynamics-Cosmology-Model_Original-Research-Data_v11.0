#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""49 — 密度指數 a 之延伸窗（ε 至 10⁴δ）（凍結 docs/54）"""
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
CH = [88, 120, 240]
EPS_MULT = [2, 5, 20, 100, 1000, 10000]


def build_upto(m, n):
    vals = np.array([2.0 - 2.0 * np.cos(2.0 * np.pi * k / m) for k in range(1, n + 1)])
    i2 = np.array([(a, b) for a, b in combinations_with_replacement(range(n), 2)])
    s2 = vals[i2[:, 0]] + vals[i2[:, 1]]
    i3 = np.array([(a, b, c) for a, b, c in combinations_with_replacement(range(n), 3)])
    s3 = vals[i3[:, 0]] + vals[i3[:, 1]] + vals[i3[:, 2]]
    return vals, np.sort(s2), np.sort(s3)


def count_within(target, eps, s2, s3):
    tot = 0
    for k in range(s2.size):
        lo = np.searchsorted(s3, target - eps - s2[k], side="left")
        hi = np.searchsorted(s3, target + eps - s2[k], side="right")
        tot += int(hi - lo)
    return tot


def slope(xs, ys):
    nb = len(xs)
    mx = sum(xs) / nb
    my = sum(ys) / nb
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    return sxy / sxx


print("=" * 78)
print("M32/49 — 密度指數 a（延伸窗至 10⁴δ）")
print("=" * 78)
res = {"table": {}}
for m in CH:
    n_all, deltas, argmins, sec = F.delta_argmins(m)
    dnum = {}
    for k in range(1, n_all + 1):
        s = mp.mpf(0)
        for t in argmins[k - 1]:
            s += 2 - 2 * mp.cos(2 * mp.pi * (int(t) + 1) / m)
        dnum[k] = abs(s - (2 - 2 * mp.cos(2 * mp.pi * k / m)))
    ns = sorted({max(2, n_all // 10), max(3, 3 * n_all // 10),
                 max(4, 6 * n_all // 10), n_all})
    rows = {}
    for n in ns:
        vals, s2, s3 = build_upto(m, n)
        tgt = float(vals[n - 1])
        d = float(dnum[n])
        Ns = [count_within(tgt, mult * d, s2, s3) for mult in EPS_MULT]
        xs = [math.log(mult * d) for mult in EPS_MULT]
        ys = [math.log(max(N, 1)) for N in Ns]
        a_all = slope(xs, ys)
        a_hi = slope(xs[-3:], ys[-3:])
        a_lo = slope(xs[:4], ys[:4])
        rows[str(n)] = {"delta": d, "N": Ns, "a_all": a_all, "a_lo": a_lo, "a_hi": a_hi,
                        "mono": all(Ns[i] <= Ns[i + 1] for i in range(len(Ns) - 1))}
        print(f"  m = {m:<4}｜n = {n:<4}｜δ {d:.2e}｜N {Ns}")
        print(f"      a_lo(2–100δ) = {a_lo:.3f}｜a_hi(100–10⁴δ) = {a_hi:.3f}｜單調 {rows[str(n)]['mono']}")
    hi = [r["a_hi"] for r in rows.values()]
    res["table"][str(m)] = {"S": n_all, "rows": rows,
                            "a_hi_min": min(hi), "a_hi_max": max(hi)}
    print(f"      ⟹ 同鏈 a_hi 範圍 [{min(hi):.3f}, {max(hi):.3f}]")

print("-" * 78)
fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    res.setdefault("gates", [])
    res["gates"].append({"name": name, "kind": kind, "pass": bool(cond), "detail": detail})
    tag = ("  [PASS] " if kind == "machine" else ("  [預言中] " if cond else "  [預言否] "))
    print(tag + name + (f"  {detail}" if detail else ""))


t = res["table"]
allHi = [(m, int(n), r["a_hi"]) for m in CH for n, r in t[str(m)]["rows"].items()]
gate("M1 N(ε) 全部單調",
     all(r["mono"] for m in CH for r in t[str(m)]["rows"].values()),
     str({m: all(r["mono"] for r in t[str(m)]["rows"].values()) for m in CH}))
gate("P1 a_hi ∈ [2.5, 4.5]（窗太窄 ⟹ 漸近 4）",
     all(2.5 <= a <= 4.5 for _, _, a in allHi),
     str({f"{m}/{n}": round(a, 2) for m, n, a in allHi}), kind="prediction")
gate("P2 a_hi ∈ [0.7, 1.5]（真 1 維族）",
     all(0.7 <= a <= 1.5 for _, _, a in allHi),
     str({f"{m}/{n}": round(a, 2) for m, n, a in allHi}), kind="prediction")

print("-" * 78)
res["gate_fail"] = fail
with open(os.path.join(OUT, "49_density_wide.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1, default=str)
print(f"  data/49_density_wide.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
