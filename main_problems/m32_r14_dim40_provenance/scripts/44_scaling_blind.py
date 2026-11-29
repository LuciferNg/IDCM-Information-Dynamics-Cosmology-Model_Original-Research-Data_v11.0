#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""44 — L61 標度律之樣本外盲測（凍結 docs/45）

δ_n ≈ C·m^(−p)·n^(−q)，C=2.74e3、p=2.247、q=2.555（由 docs/43 擬合）
盲測鏈：96 128 150 168 216 256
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
FIT = {88, 120, 180, 240, 300}
CH = [96, 128, 150, 168, 216, 256]
C0, P, Q = 2.7415e3, 2.247, 2.555


def gam(k, m):
    return 2 - 2 * mp.cos(2 * mp.pi * k / m)


def med(v):
    v = sorted(v)
    return v[len(v) // 2] if v else None


print("=" * 78)
print("M32/44 — L61 標度律樣本外盲測")
print(f"  律：δ_n ≈ {C0:.3e}·m^(−{P})·n^(−{Q})｜盲測鏈 {CH}")
print("=" * 78)
res = {"law": {"C": C0, "p": P, "q": Q}, "table": {}}
allr = []
for m in CH:
    n, deltas, argmins, sec = F.delta_argmins(m)
    dnum = []
    for k in range(1, n + 1):
        s = mp.mpf(0)
        for t in argmins[k - 1]:
            s += gam(int(t) + 1, m)
        dnum.append(abs(s - gam(k, m)))
    ratios = []
    for b in range(10):
        lo = 1 + (n * b) // 10
        hi = (n * (b + 1)) // 10
        v = [dnum[k - 1] for k in range(lo, hi + 1)]
        obs = med(v)
        if obs is None or obs <= 0:
            continue
        nbar = (lo + hi) / 2
        pred = C0 * (m ** (-P)) * (nbar ** (-Q))
        ratios.append(float(obs) / pred)
        allr.append(float(obs) / pred)
    ratios.sort()
    res["table"][str(m)] = {"S": n, "distinct": len(set(deltas)),
                            "ratio_med": ratios[len(ratios) // 2] if ratios else None,
                            "ratio_lo": ratios[0] if ratios else None,
                            "ratio_hi": ratios[-1] if ratios else None,
                            "bins": len(ratios), "sec": sec}
    r = res["table"][str(m)]
    print(f"  m = {m:<4}｜S｜ {n:<4}｜distinct {r['distinct']:<4}"
          f"｜obs/pred 中位 {r['ratio_med']:.3f}｜範圍 [{r['ratio_lo']:.3f}, {r['ratio_hi']:.3f}]"
          f"｜{r['bins']} 箱")

print("-" * 78)
import math
lall = sorted(math.log(x) for x in allr)
geo = math.exp(sum(lall) / len(lall))
in3 = sum(1 for x in allr if 1 / 3 <= x <= 3)
in10 = sum(1 for x in allr if 0.1 <= x <= 10)
print(f"  全部 {len(allr)} 箱：obs/pred ∈[1/3,3] 佔 {in3}/{len(allr)}"
      f"｜∈[0.1,10] 佔 {in10}/{len(allr)}｜幾何中位 {geo:.3f}")

fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    res.setdefault("gates", [])
    res["gates"].append({"name": name, "kind": kind, "pass": bool(cond), "detail": detail})
    tag = ("  [PASS] " if kind == "machine" else ("  [預言中] " if cond else "  [預言否] "))
    print(tag + name + (f"  {detail}" if detail else ""))


gate("M1 盲測鏈與擬合鏈無交集", not (set(CH) & FIT), str(sorted(set(CH) & FIT)))
gate("M2 每鏈 ≥ 8 非空分箱", all(res["table"][str(m)]["bins"] >= 8 for m in CH),
     str({m: res["table"][str(m)]["bins"] for m in CH}))
gate("B1 每鏈 obs/pred 中位 ∈ [1/3, 3]",
     all(1 / 3 <= res["table"][str(m)]["ratio_med"] <= 3 for m in CH),
     str({m: round(res["table"][str(m)]["ratio_med"], 3) for m in CH}), kind="prediction")
gate("B2 ≥90% 箱落於 [0.1, 10]", in10 / len(allr) >= 0.90,
     f"{in10}/{len(allr)} = {in10/len(allr):.3f}", kind="prediction")
gate("B3 幾何中位 ∈ [0.5, 2]", 0.5 <= geo <= 2.0, f"{geo:.3f}", kind="prediction")

print("-" * 78)
res.update({"geo_median": geo, "in3": in3, "in10": in10, "nbin": len(allr), "gate_fail": fail})
with open(os.path.join(OUT, "44_scaling_blind.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1, default=str)
print(f"  data/44_scaling_blind.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
