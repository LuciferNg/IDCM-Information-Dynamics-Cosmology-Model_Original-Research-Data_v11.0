#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""48 — 量測局部密度指數 a（N(ε) ∝ ε^a）（凍結 docs/53）

對 (m,n)：建 indices ≤ n 之 2/3 和集；數窗內 (pair,triple) 組數
"""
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
EPS_MULT = [2, 5, 20, 100]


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


print("=" * 78)
print("M32/48 — 局部密度指數 a")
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
        Ns = []
        for mult in EPS_MULT:
            Ns.append(count_within(tgt, mult * d, s2, s3))
        xs = [math.log(mult * d) for mult in EPS_MULT]
        ys = [math.log(max(N, 1)) for N in Ns]
        nb = len(xs)
        mx = sum(xs) / nb
        my = sum(ys) / nb
        sxx = sum((x - mx) ** 2 for x in xs)
        sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
        a = sxy / sxx
        rows[str(n)] = {"delta": d, "N": Ns, "a": a}
        print(f"  m = {m:<4}｜n = {n:<4}｜δ_n = {d:.3e}"
              f"｜N(2δ,5δ,20δ,100δ) = {Ns}｜a = {a:.3f}")
    aa = [r["a"] for r in rows.values()]
    res["table"][str(m)] = {"S": n_all, "rows": rows, "a_min": min(aa), "a_max": max(aa)}
    print(f"      ⟹ 同鏈 a 範圍 [{min(aa):.3f}, {max(aa):.3f}]")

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
allA = []
for m in CH:
    for n, r in t[str(m)]["rows"].items():
        allA.append((m, int(n), r["a"]))
gate("P1 所有樣本 a ∈ [3.5, 4.5]",
     all(3.5 <= a <= 4.5 for _, _, a in allA),
     str({f"{m}/{n}": round(a, 2) for m, n, a in allA}), kind="prediction")
gate("P2 多數樣本 a > 4.5",
     sum(1 for _, _, a in allA if a > 4.5) > len(allA) / 2,
     f"{sum(1 for _, _, a in allA if a > 4.5)}/{len(allA)}", kind="prediction")
gate("P3 同鏈 a 變動 ≤ 0.5",
     all(t[str(m)]["a_max"] - t[str(m)]["a_min"] <= 0.5 for m in CH),
     str({m: round(t[str(m)]["a_max"] - t[str(m)]["a_min"], 3) for m in CH}), kind="prediction")

print("-" * 78)
res["gate_fail"] = fail
with open(os.path.join(OUT, "48_density_exponent.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1, default=str)
print(f"  data/48_density_exponent.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
