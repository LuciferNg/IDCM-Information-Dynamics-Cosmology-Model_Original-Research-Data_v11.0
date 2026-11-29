#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""41 — MX7：連續極限（二次／四次展開）之三預言（凍結 docs/41）

P1 中心律 mean(E_n) ≈ n/√5
P2 四階欠賬 Δ2 ≈ 0.65797 n⁴/m²
P3 ε* 制度：n > 0.39|S| 之 δ 中位 ≤ 1/10 × 低位區
"""
import json
import os
import sys
from math import sqrt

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


print("=" * 78)
print("M32/41 — MX7：二次／四次展開預言")
print("=" * 78)
res = {"table": {}}
for m in CH:
    n, deltas, argmins, sec = F.delta_argmins(m)
    # δ 數值
    dnum = []
    for k in range(1, n + 1):
        s = mp.mpf(0)
        for t in argmins[k - 1]:
            s += gam(int(t) + 1, m)
        dnum.append(abs(s - gam(k, m)))
    # P1 中心律
    r_all, r_hi, r_lo = [], [], []
    for k in range(1, n + 1):
        E = [int(t) + 1 for t in argmins[k - 1]]
        ctr = sum(E) / 5.0
        pred = k / sqrt(5)
        r = ctr / pred
        r_all.append(r)
        if k >= 20:
            r_hi.append(r)
        if k <= 10:
            r_lo.append(r)
    # P2 四階欠賬
    dev = []
    lim = max(1, n // 4)
    for k in range(1, lim + 1):
        E = [int(t) + 1 for t in argmins[k - 1]]
        s2 = sum(x * x for x in E)
        pred = 0.6579715 * (k ** 4) / (m ** 2)
        delta2 = k * k - s2
        if pred > 1e-12:
            dev.append(delta2 / pred)
    # P3 制度
    cut = 0.39 * n
    low = [dnum[k - 1] for k in range(1, n + 1) if k < cut]
    high = [dnum[k - 1] for k in range(1, n + 1) if k >= cut]

    def med(v):
        v = sorted(v)
        L = len(v)
        return v[L // 2] if L else mp.mpf(0)
    ml, mh = med(low), med(high)
    ratio = float(mh / ml) if ml > 0 else None
    res["table"][str(m)] = {
        "S": n, "distinct": len(set(deltas)),
        "P1_min_all": min(r_all), "P1_max_all": max(r_all),
        "P1_hi_lo": [min(r_hi), max(r_hi)] if r_hi else None,
        "P1_lo_lo": [min(r_lo), max(r_lo)] if r_lo else None,
        "P2_lo": min(dev) if dev else None, "P2_hi": max(dev) if dev else None,
        "P2_med": sorted(dev)[len(dev) // 2] if dev else None, "P2_n": len(dev),
        "P3_cut": cut, "P3_med_low": str(mp.nstr(ml, 6)), "P3_med_high": str(mp.nstr(mh, 6)),
        "P3_ratio": ratio,
    }
    r = res["table"][str(m)]
    print(f"  m = {m:<4}｜S｜ {n:<4}")
    print(f"    P1 中心律：全部比值 [{r['P1_min_all']:.3f}, {r['P1_max_all']:.3f}]"
          f"｜n≥20 [{r['P1_hi_lo'][0]:.3f}, {r['P1_hi_lo'][1]:.3f}]"
          f"｜n≤10 [{r['P1_lo_lo'][0]:.3f}, {r['P1_lo_lo'][1]:.3f}]")
    print(f"    P2 欠賬：Δ2/預言 中位 {r['P2_med']:.3f}"
          f"（範圍 [{r['P2_lo']:.3f}, {r['P2_hi']:.3f}]、n={r['P2_n']}）")
    print(f"    P3 制度：cut {cut:.1f}｜中位 δ 低 {r['P3_med_low']} 高 {r['P3_med_high']}"
          f"｜比 {ratio:.3f}")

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
gate("P1a 中心律 n≥20 比值 ∈ [0.85,1.15]",
     all(0.85 <= t[str(m)]["P1_hi_lo"][0] and t[str(m)]["P1_hi_lo"][1] <= 1.15 for m in CH),
     str({m: [round(t[str(m)]["P1_hi_lo"][0], 3), round(t[str(m)]["P1_hi_lo"][1], 3)] for m in CH}),
     kind="prediction")
gate("P1b 二次區 n≤10 比值 ∈ [0.95,1.05]",
     all(0.95 <= t[str(m)]["P1_lo_lo"][0] and t[str(m)]["P1_lo_lo"][1] <= 1.05 for m in CH),
     str({m: [round(t[str(m)]["P1_lo_lo"][0], 3), round(t[str(m)]["P1_lo_lo"][1], 3)] for m in CH}),
     kind="prediction")
gate("P2 欠賬比值中位 ∈ [0.5,2.0]",
     all(t[str(m)]["P2_med"] is not None and 0.5 <= t[str(m)]["P2_med"] <= 2.0 for m in CH),
     str({m: round(t[str(m)]["P2_med"], 3) if t[str(m)]["P2_med"] is not None else None for m in CH}),
     kind="prediction")
gate("P3 n>0.39|S| 之 δ 中位 ≤ 1/10 × 低位",
     all(t[str(m)]["P3_ratio"] is not None and t[str(m)]["P3_ratio"] <= 0.10 for m in CH),
     str({m: round(t[str(m)]["P3_ratio"], 3) if t[str(m)]["P3_ratio"] is not None else None for m in CH}),
     kind="prediction")

print("-" * 78)
res["gate_fail"] = fail
with open(os.path.join(OUT, "41_mx7_asymptotics.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1, default=str)
print(f"  data/41_mx7_asymptotics.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
