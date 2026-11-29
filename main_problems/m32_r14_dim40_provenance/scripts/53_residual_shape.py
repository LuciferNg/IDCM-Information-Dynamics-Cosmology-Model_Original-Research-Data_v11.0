#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""53 — 殘差形狀之普遍性（凍結 docs/62）

pred_n = C·m^−p·n^−q（docs/43 定值）；z = (δ/pred)/median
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
C0, P, Q = 2.7415e3, 2.247, 2.555


def quant(v, q):
    if not v:
        return None
    pos = q * (len(v) - 1)
    i = int(pos)
    frac = pos - i
    if i + 1 < len(v):
        return v[i] * (1 - frac) + v[i + 1] * frac
    return v[i]


print("=" * 78)
print("M32/53 — 殘差形狀普遍性（z = (δ/pred)/median）")
print("=" * 78)
res = {"table": {}}
for m in CH:
    n, deltas, argmins, sec = F.delta_argmins(m)
    ys = []
    for k in range(1, n + 1):
        s = mp.mpf(0)
        for t in argmins[k - 1]:
            s += 2 - 2 * mp.cos(2 * mp.pi * (int(t) + 1) / m)
        d = abs(s - (2 - 2 * mp.cos(2 * mp.pi * k / m)))
        pred = C0 * (m ** (-P)) * (k ** (-Q))
        ys.append(float(d) / pred)
    ys.sort()
    md = quant(ys, 0.5)
    z = sorted(y / md for y in ys)
    qs = {f"q{int(q*100):02d}": float(quant(z, q)) for q in (0.05, 0.10, 0.25, 0.50, 0.75, 0.90, 0.95)}
    S1 = qs["q10"] / qs["q50"]
    S2 = qs["q90"] / qs["q50"]
    res["table"][str(m)] = {"S": n, "median_y": md, "quantiles": qs, "S1": S1, "S2": S2,
                            "sd_log": float(mp.sqrt(sum((mp.log(y) - mp.log(md)) ** 2 for y in ys) / len(ys)))}
    print(f"  m = {m:<4}（{'奇' if m % 2 else '偶'}）｜S｜ {n:<4}｜median y {md:.3f}"
          f"｜sd(log) {res['table'][str(m)]['sd_log']:.3f}")
    print(f"      z: q05 {qs['q05']:.3f}｜q10 {qs['q10']:.3f}｜q25 {qs['q25']:.3f}"
          f"｜q50 {qs['q50']:.3f}｜q75 {qs['q75']:.3f}｜q90 {qs['q90']:.3f}｜q95 {qs['q95']:.3f}")
    print(f"      S1 {S1:.3f}｜S2 {S2:.3f}")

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
gate("M1 每鏈 n ≥ 40", all(t[str(m)]["S"] >= 40 for m in CH), str({m: t[str(m)]["S"] for m in CH}))
for key in ("S1", "S2"):
    vals = [t[str(m)][key] for m in CH]
    gate(f"R1 {key} 跨鏈變動 ≤ ×2", max(vals) / min(vals) <= 2.0,
         f"[{min(vals):.3f}, {max(vals):.3f}]（比 {max(vals)/min(vals):.2f}）", kind="prediction")
gate("R2 S2 ≥ 5", all(t[str(m)]["S2"] >= 5 for m in CH),
     str({m: round(t[str(m)]["S2"], 2) for m in CH}), kind="prediction")

print("-" * 78)
res["gate_fail"] = fail
with open(os.path.join(OUT, "53_residual_shape.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1, default=str)
print(f"  data/53_residual_shape.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
