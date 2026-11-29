#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""52 — δ 分佈形狀之普遍性（凍結 docs/60）

x_n = δ_n / median(δ)；輸出分位與形狀指標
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
EVEN = [88, 120, 180, 240]
ODD = [91, 123, 195]
CH = EVEN + ODD


def gam(k, m):
    return 2 - 2 * mp.cos(2 * mp.pi * k / m)


def quant(v, q):
    """v 已排序；q ∈ [0,1]（線性插值）"""
    if not v:
        return None
    pos = q * (len(v) - 1)
    i = int(pos)
    frac = pos - i
    if i + 1 < len(v):
        return v[i] * (1 - frac) + v[i + 1] * frac
    return v[i]


print("=" * 78)
print("M32/52 — δ 分佈形狀普遍性")
print("=" * 78)
res = {"table": {}}
for m in CH:
    n, deltas, argmins, sec = F.delta_argmins(m)
    dnum = []
    for k in range(1, n + 1):
        s = mp.mpf(0)
        for t in argmins[k - 1]:
            s += 2 - 2 * mp.cos(2 * mp.pi * (int(t) + 1) / m)
        dnum.append(abs(s - (2 - 2 * mp.cos(2 * mp.pi * k / m))))
    srt = sorted(dnum)
    md = quant(srt, 0.5)
    x = sorted(float(d / md) for d in dnum)
    qs = {f"q{int(q*100):02d}": float(quant(x, q)) for q in (0.05, 0.10, 0.25, 0.50, 0.75, 0.90, 0.95)}
    S1 = qs["q10"] / qs["q50"]
    S2 = qs["q90"] / qs["q50"]
    S3 = qs["q90"] / qs["q10"]
    res["table"][str(m)] = {"S": n, "distinct": len(set(deltas)), "median": float(md),
                            "quantiles": qs, "S1": S1, "S2": S2, "S3": S3}
    print(f"  m = {m:<4}（{'奇' if m % 2 else '偶'}）｜S｜ {n:<4}｜median {float(md):.3e}")
    print(f"      q05 {qs['q05']:.3f}｜q10 {qs['q10']:.3f}｜q25 {qs['q25']:.3f}"
          f"｜q50 {qs['q50']:.3f}｜q75 {qs['q75']:.3f}｜q90 {qs['q90']:.3f}｜q95 {qs['q95']:.3f}")
    print(f"      S1 = {S1:.3f}｜S2 = {S2:.3f}｜S3 = {S3:.3f}")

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
gate("M1 每鏈 n ≥ 40", all(t[str(m)]["S"] >= 40 for m in CH),
     str({m: t[str(m)]["S"] for m in CH}))

for key in ("S1", "S2", "S3"):
    vals = [t[str(m)][key] for m in CH]
    gate(f"P1 {key} 跨鏈變動 ≤ ×2", max(vals) / min(vals) <= 2.0,
         f"[{min(vals):.3f}, {max(vals):.3f}]（比 {max(vals)/min(vals):.2f}）", kind="prediction")

gate("P2 S3 = q90/q10 ≥ 10", all(t[str(m)]["S3"] >= 10 for m in CH),
     str({m: round(t[str(m)]["S3"], 1) for m in CH}), kind="prediction")

ev1 = [t[str(m)]["S1"] for m in EVEN]
od1 = [t[str(m)]["S1"] for m in ODD]
ev2 = [t[str(m)]["S2"] for m in EVEN]
od2 = [t[str(m)]["S2"] for m in ODD]
m1r = (sum(od1) / len(od1)) / (sum(ev1) / len(ev1))
m2r = (sum(od2) / len(od2)) / (sum(ev2) / len(ev2))
gate("P3 奇偶 S1/S2 差 ≤ ×1.5", 1 / 1.5 <= m1r <= 1.5 and 1 / 1.5 <= m2r <= 1.5,
     f"奇/偶 S1 = {m1r:.3f}、S2 = {m2r:.3f}", kind="prediction")

print("-" * 78)
res["gate_fail"] = fail
with open(os.path.join(OUT, "52_shape_universality.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1, default=str)
print(f"  data/52_shape_universality.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
