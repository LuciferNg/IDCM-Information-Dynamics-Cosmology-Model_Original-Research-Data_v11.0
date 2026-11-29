#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""42 — MX7：δ 制度分裂之位置（預言凍結 docs/42）

十分位表 δ 中位 vs n/|S|；定位轉折
"""
import json
import os
import sys

import mpmath as mp

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_full as F             # noqa: E402

mp.mp.dps = 50
OUT = os.path.join(HERE, "data")
CH = [88, 120, 180, 240, 300]
KNOWN = {88: 28, 120: 33, 180: 56, 240: 75}


def gam(k, m):
    return 2 - 2 * mp.cos(2 * mp.pi * k / m)


def med(v):
    v = sorted(v)
    return v[len(v) // 2] if v else mp.mpf(0)


print("=" * 78)
print("M32/42 — δ 制度分裂：十分位表")
print("=" * 78)
res = {"table": {}}
for m in CH:
    n, deltas, argmins, sec = F.delta_argmins(m)
    dnum = []
    for k in range(1, n + 1):
        s = mp.mpf(0)
        for t in argmins[k - 1]:
            s += gam(int(t) + 1, m)
        dnum.append(abs(s - gam(k, m)))
    dec = []
    for b in range(10):
        lo = 1 + (n * b) // 10
        hi = (n * (b + 1)) // 10
        v = [dnum[k - 1] for k in range(lo, hi + 1)]
        dec.append(str(mp.nstr(med(v), 6)) if v else None)
    # 轉折：相鄰十分位比值最大者
    ratios = []
    for b in range(9):
        if dec[b] and dec[b + 1]:
            ratios.append((b, float(mp.mpf(dec[b]) / mp.mpf(dec[b + 1]))))
    trans = max(ratios, key=lambda t: t[1]) if ratios else None
    res["table"][str(m)] = {"S": n, "distinct": len(set(deltas)), "deciles": dec,
                            "trans_bin": trans[0] if trans else None,
                            "trans_ratio": trans[1] if trans else None,
                            "top_over_bottom": (float(mp.mpf(dec[9]) / mp.mpf(dec[0]))
                                                if dec[0] and dec[9] else None)}
    r = res["table"][str(m)]
    print(f"  m = {m:<4}｜S｜ {n:<4}｜distinct {r['distinct']}")
    print(f"    十分位 δ 中位：" + " ".join(f"{x}" for x in dec))
    print(f"    最大跌點在第 {r['trans_bin']} 界（比值 {r['trans_ratio']:.2f}）"
          f"⟹ 分數位置 ≈ {(r['trans_bin'] + 1) / 10:.2f}"
          f"｜頂/底 = {r['top_over_bottom']:.4f}")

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
gate("M1 δ 計數復現（88⟹28、120⟹33、180⟹56、240⟹75）",
     all(t[str(m)]["distinct"] == KNOWN[m] for m in KNOWN),
     str({m: t[str(m)]["distinct"] for m in KNOWN}))
gate("P1 頂十分位 δ 中位 ≤ 1/10 × 底十分位",
     all(t[str(m)]["top_over_bottom"] is not None and t[str(m)]["top_over_bottom"] <= 0.10 for m in CH),
     str({m: round(t[str(m)]["top_over_bottom"], 4) for m in CH}), kind="prediction")
gate("P2 轉折位置 n/|S| ∈ [0.60, 0.85]",
     all(0.60 <= (t[str(m)]["trans_bin"] + 1) / 10 <= 0.85 for m in CH),
     str({m: (t[str(m)]["trans_bin"] + 1) / 10 for m in CH}), kind="prediction")
gate("P3 五鏈轉折十分位相同（±1）",
     max(t[str(m)]["trans_bin"] for m in CH) - min(t[str(m)]["trans_bin"] for m in CH) <= 1,
     str({m: t[str(m)]["trans_bin"] for m in CH}), kind="prediction")

print("-" * 78)
res["gate_fail"] = fail
with open(os.path.join(OUT, "42_regime_split.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1, default=str)
print(f"  data/42_regime_split.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
