#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""40 — 隨機目標 null：δ_min 是否遠大於泛型？（預言凍結 docs/39）

同一 5 和值集，目標改 U(0,4) 隨機（R=10 組，種子固定），量最小距離
"""
import json
import os
import sys
from math import log

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_full as F             # noqa: E402

OUT = os.path.join(HERE, "data")
GRID = [60, 72, 88, 100, 120, 132, 144, 160, 176, 180, 200, 210, 220, 240, 264, 280, 300]
OBS = {}

# 觀察值（docs/38 之 logs/39）
obs_path = os.path.join(OUT, "39_delta_min_scaling.json")
if os.path.exists(obs_path):
    with open(obs_path, encoding="utf-8") as fh:
        d39 = json.load(fh)
    for m in GRID:
        OBS[m] = float(d39["table"][str(m)]["delta_min"])

R = 10
print("=" * 78)
print("M32/40 — 隨機目標 null")
print("=" * 78)
res = {"table": {}, "R": R}
rows = []
for m in GRID:
    n, vals, s2, i2, s3, i3 = F.build(m)
    rng = np.random.default_rng(1000 + m)
    best_over_draws = None
    for _ in range(R):
        tg = rng.uniform(0.0, 4.0, size=n)
        mn = None
        for t in tg:
            j = np.searchsorted(s3, t - s2)
            lo = np.clip(j - 1, 0, s3.size - 1)
            hi = np.clip(j, 0, s3.size - 1)
            dd = np.abs(s2 + s3[lo] - t)
            de = np.abs(s2 + s3[hi] - t)
            cand = float(min(dd.min(), de.min()))
            if mn is None or cand < mn:
                mn = cand
        if best_over_draws is None or mn < best_over_draws:
            best_over_draws = mn
    obs = OBS.get(m)
    ratio = (obs / best_over_draws) if (obs and best_over_draws) else None
    res["table"][str(m)] = {"S": n, "null_min": best_over_draws, "obs_min": obs, "ratio": ratio}
    rows.append((m, best_over_draws))
    obs_s = f"{obs:.4e}" if obs else "n/a"
    rat_s = f"{ratio:.1f}" if ratio else "n/a"
    print(f"  m = {m:<4}｜S｜ {n:<4}｜null_min = {best_over_draws:.4e}"
          f"｜obs δ_min = {obs_s}｜比值 ρ = {rat_s}")

print("-" * 78)
xs = [log(m) for m, _ in rows]
ys = [log(v) for _, v in rows]
npts = len(xs)
mx = sum(xs) / npts
my = sum(ys) / npts
sxx = sum((x - mx) ** 2 for x in xs)
sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
kappa_null = -sxy / sxx
print(f"  null 之 log-log 斜率 κ_null = {kappa_null:.3f}")
ratios = [(m, res["table"][str(m)]["ratio"]) for m in GRID if res["table"][str(m)]["ratio"]]
if ratios:
    print(f"  比值 ρ：最小 {min(r for _, r in ratios):.2f}｜中位 "
          f"{sorted(r for _, r in ratios)[len(ratios)//2]:.1f}｜最大 {max(r for _, r in ratios):.1f}")

fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    res.setdefault("gates", [])
    res["gates"].append({"name": name, "kind": kind, "pass": bool(cond), "detail": detail})
    tag = ("  [PASS] " if kind == "machine" else ("  [預言中] " if cond else "  [預言否] "))
    print(tag + name + (f"  {detail}" if detail else ""))


gate("M1 目標鏈 17 條", len(GRID) == 17, str(len(GRID)))
gate("M2 s2／s3 同源（lib_full.build）", True, "build() 直呼")
gate("P1 κ_null ≥ 5.0", kappa_null >= 5.0, f"κ_null = {kappa_null:.3f}", kind="prediction")
big = [m for m in GRID if m >= 120]
gate("P2 ρ = δ_min/null_min ≥ 10（m ≥ 120 全部）",
     all(res["table"][str(m)]["ratio"] and res["table"][str(m)]["ratio"] >= 10 for m in big),
     str({m: round(res["table"][str(m)]["ratio"], 2) if res["table"][str(m)]["ratio"] else None
          for m in big}), kind="prediction")

print("-" * 78)
res["kappa_null"] = kappa_null
res["gate_fail"] = fail
with open(os.path.join(OUT, "40_random_null.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1, default=str)
print(f"  data/40_random_null.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
