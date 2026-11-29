#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""47 — MX7：局部 Poisson 檢定（r2/r1）（凍結 docs/51）

★ 實作更正（v2）：首版以 (s2,s3) 分解取「次小距離」，但同一 5 和可有多個分解
   ⟹ r2 恆等於 r1（假象）。現改為【按多重集去重】後取兩個最小相異值。
"""
import json
import os
import sys

import mpmath as mp
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_full as F             # noqa: E402

mp.mp.dps = 50
OUT = os.path.join(HERE, "data")
CH = [88, 120, 240]
KNOWN = {88: 28, 120: 33, 240: 75}


def gamma_mp(t, m):
    return 2 - 2 * mp.cos(2 * mp.pi * t / m)


def best_float(target, s2, s3):
    j = np.searchsorted(s3, target - s2)
    lo = np.clip(j - 1, 0, s3.size - 1)
    hi = np.clip(j, 0, s3.size - 1)
    d1 = np.abs(s2 + s3[lo] - target)
    d2 = np.abs(s2 + s3[hi] - target)
    return float(min(d1.min(), d2.min()))


def two_smallest_distinct(m, target, s2, i2, s3, i3):
    """回傳 (r1, r2) 之精確值（mpmath），按多重集去重"""
    b = best_float(target, s2, s3)
    w = 3.0 * b + 1e-12
    seen = {}
    for k in range(s2.size):
        base = target - s2[k] - w
        lo = int(np.searchsorted(s3, base, side="left"))
        hi = int(np.searchsorted(s3, target - s2[k] + w, side="right"))
        for j in range(lo, hi):
            key = tuple(sorted(list(i2[k]) + list(i3[j])))
            if key in seen:
                continue
            s = mp.mpf(0)
            for t in key:
                s += gamma_mp(int(t) + 1, m)
            seen[key] = abs(s - target)
    vals = sorted(seen.values())
    r1 = vals[0]
    r2 = vals[1] if len(vals) > 1 else None
    return r1, r2, len(seen)


print("=" * 78)
print("M32/47 — 局部 Poisson 檢定（r2/r1）v2（按多重集去重）")
print("=" * 78)
res = {"table": {}, "impl": "v2 multiset-dedup"}
for m in CH:
    n, vals, s2, i2, s3, i3 = F.build(m)
    r1s, r2s = [], []
    nseen = []
    for k in range(1, n + 1):
        tgt = float(vals[k - 1])
        a, b, cnt = two_smallest_distinct(m, tgt, s2, i2, s3, i3)
        r1s.append(a)
        if b is not None:
            r2s.append(b / a)
        nseen.append(cnt)
    r2s.sort()
    L = len(r2s)
    q1 = float(r2s[L // 4]) if L else None
    md = float(r2s[L // 2]) if L else None
    q3 = float(r2s[(3 * L) // 4]) if L else None
    frac = (sum(1 for x in r2s if x > 2) / L) if L else None
    res["table"][str(m)] = {"S": n, "n_ratio": L, "q1": q1, "median": md, "q3": q3,
                            "frac_gt2": frac,
                            "r1_min": float(min(r1s)),
                            "r1_med": float(sorted(r1s)[n // 2]),
                            "cand_med": sorted(nseen)[n // 2]}
    print(f"  m = {m:<4}｜S｜ {n:<4}｜r2/r1 四分位 [{q1:.3f}, {md:.3f}, {q3:.3f}]"
          f"｜>2 比例 {frac:.3f}｜r1 中位 {float(sorted(r1s)[n//2]):.3e}"
          f"｜候選數中位 {sorted(nseen)[n//2]}")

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
gate("M2 r1 > 0 全部", all(t[str(m)]["r1_min"] > 0 for m in CH),
     str({m: t[str(m)]["r1_min"] for m in CH}))
gate("Q1 r2/r1 中位 ∈ [1.5, 3.0]",
     all(t[str(m)]["median"] is not None and 1.5 <= t[str(m)]["median"] <= 3.0 for m in CH),
     str({m: round(t[str(m)]["median"], 3) for m in CH}), kind="prediction")
gate("Q2 P(r2/r1 > 2) ∈ [0.35, 0.65]",
     all(t[str(m)]["frac_gt2"] is not None and 0.35 <= t[str(m)]["frac_gt2"] <= 0.65 for m in CH),
     str({m: round(t[str(m)]["frac_gt2"], 3) for m in CH}), kind="prediction")

print("-" * 78)
res["gate_fail"] = fail
with open(os.path.join(OUT, "47_poisson_local.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1, default=str)
print(f"  data/47_poisson_local.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
