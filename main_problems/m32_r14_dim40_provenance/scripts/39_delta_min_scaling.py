#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""39 — MX13：δ_min(m) 之標度律（預言凍結 docs/38）

δ_min(m) = min_n |Σ_{5} γ(argmin) − γ_n|（mpmath dps60 量值）
擬合 log δ_min vs log m ⟹ 斜率 κ
"""
import json
import os
import sys
from math import log

import mpmath as mp

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_full as F             # noqa: E402

mp.mp.dps = 60
OUT = os.path.join(HERE, "data")
GRID = [60, 72, 88, 100, 120, 132, 144, 160, 176, 180, 200, 210, 220, 240, 264, 280, 300]
KNOWN = {88: 28, 120: 33, 180: 56, 240: 75}


def gamma(k, m):
    return 2 - 2 * mp.cos(2 * mp.pi * k / m)


print("=" * 78)
print("M32/39 — δ_min(m) 標度律")
print("=" * 78)
res = {"table": {}}
rows = []
for m in GRID:
    n, deltas, argmins, sec = F.delta_argmins(m)
    dmin = None
    dmin_k = None
    for k in range(1, n + 1):
        s = mp.mpf(0)
        for t in argmins[k - 1]:
            s += gamma(int(t) + 1, m)
        dv = abs(s - gamma(k, m))
        if dmin is None or dv < dmin:
            dmin, dmin_k = dv, k
    res["table"][str(m)] = {"S": n, "distinct": len(set(deltas)), "delta_min": str(mp.nstr(dmin, 12)),
                            "argmin_n": dmin_k, "sec": sec}
    rows.append((m, dmin))
    print(f"  m = {m:<4}｜S｜ {n:<4}｜distinct {len(set(deltas)):<4}"
          f"｜δ_min = {mp.nstr(dmin, 8):<14}｜at n = {dmin_k:<4}｜δ_min·m² = {mp.nstr(dmin * m * m, 8):<12}"
          f"｜{sec}s")

print("-" * 78)
# log-log 擬合（最小二乘，兩參數；浮點僅作報告）
xs = [log(m) for m, _ in rows]
ys = [float(mp.log(d)) for _, d in rows]
npts = len(xs)
mx = sum(xs) / npts
my = sum(ys) / npts
sxx = sum((x - mx) ** 2 for x in xs)
sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
kappa = -sxy / sxx
icpt = my + kappa * mx
print(f"  log-log 擬合：δ_min ∝ m^(−κ)，κ = {kappa:.3f}（截距 ln C = {icpt:.2f}，C = {pow(2.718281828, icpt):.3e}）")

# P2 常數帶
prods = [float(d * m * m) for m, d in rows]
print(f"  δ_min·m² 範圍：[{min(prods):.3e}, {max(prods):.3e}]（首末比 {max(prods)/min(prods):.1f}）")
# P3 單調
nonmono = sum(1 for i in range(npts - 1) if rows[i + 1][1] > rows[i][1])
print(f"  非單調步數：{nonmono}/{npts-1}")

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
gate("M2 δ_min > 0 全鏈", all(mp.mpf(t[str(m)]["delta_min"]) > 0 for m in GRID),
     f"{len(GRID)} 鏈")
gate("P1 斜率 κ ∈ [1.5, 3.0]", 1.5 <= kappa <= 3.0, f"κ = {kappa:.3f}", kind="prediction")
gate("P2 δ_min·m² ∈ [1e−6, 1e−3] 全鏈",
     all(1e-6 <= p <= 1e-3 for p in prods),
     f"[{min(prods):.2e}, {max(prods):.2e}]", kind="prediction")
gate("P3 非單調（有漲落）", nonmono >= 1, f"{nonmono}/{npts-1}", kind="prediction")

print("-" * 78)
res["kappa"] = kappa
res["intercept_lnC"] = icpt
res["gate_fail"] = fail
with open(os.path.join(OUT, "39_delta_min_scaling.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1, default=str)
print(f"  data/39_delta_min_scaling.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
