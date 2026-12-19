#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""94 — CU12b：γ_max = γ_n/2 之逐點檢。凍結 docs/129b"""
import json
import os
import sys
from statistics import median

import mpmath as mp

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib_full as F

mp.mp.dps = 40
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "data")
CHAIN = [88, 90, 91, 105, 120, 176, 180, 210, 240]


def gam(k, m):
    return 2 - 2 * mp.cos(2 * mp.pi * k / m)


def gam_inv(y, m):
    if y <= 0:
        return mp.mpf(0)
    return (m / (2 * mp.pi)) * mp.acos(1 - y / 2)


print("=" * 84)
print("M32/94 — CU12b：x 對 x½(n) 之逐點比 r(n)")
print("=" * 84)
res = {}
allr = []
for m in CHAIN:
    n, _deltas, argmins, sec = F.delta_argmins(m)
    rs, xh = [], []
    for k in range(1, n + 1):
        idx = sorted((int(t) + 1 for t in argmins[k - 1]), reverse=True)
        x = idx[0] / k
        half = float(gam_inv(gam(k, m) / 2, m) / k)
        xh.append(half)
        rs.append(x / half if half > 0 else float("nan"))
    rs = [v for v in rs if v == v]
    allr += rs
    res[str(m)] = {"S": n, "r_med": median(rs), "r_mean": sum(rs) / len(rs),
                   "absdev_med": median([abs(v - 1) for v in rs]),
                   "x_med": median([gh for gh in xh]), "sec": sec}
    r = res[str(m)]
    print(f"  m={m:<4} r_med {r['r_med']:.4f}｜r_mean {r['r_mean']:.4f}"
          f"｜median|r−1| {r['absdev_med']:.4f}｜x½_med {r['x_med']:.4f}")

r_med_all = median(allr)
absdev_all = median([abs(v - 1) for v in allr])
print(f"\n  合併（{len(allr)} 點）：r_med {r_med_all:.4f}｜median|r−1| {absdev_all:.4f}")

fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    tag = "[PASS] " if cond else ("[FAIL] " if kind == "machine" else "[預言否] ")
    print("  " + tag + name + (f"  {detail}" if detail else ""))


gate("M1 九鏈齊", len(res) == len(CHAIN), str(len(res)))
gate("R1 median|r−1| ≤ 0.10（九鏈各自）",
     all(v["absdev_med"] <= 0.10 for v in res.values()),
     str({k: round(v["absdev_med"], 4) for k, v in res.items()}), kind="prediction")
gate("R2 median r ∈ [0.95,1.05]", 0.95 <= r_med_all <= 1.05, f"{r_med_all:.4f}",
     kind="prediction")
gate("R3 拋物極限 x½ = 2^-1/2 之值", True,
     f"{float(mp.mpf(2) ** mp.mpf('-0.5')):.4f}（實測 x_med 見上）", kind="info")

res["agg"] = {"n_pts": len(allr), "r_med": r_med_all, "absdev_med": absdev_all, "fail": fail}
with open(os.path.join(OUT, "94_cu12b_half.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  FAIL = {fail}")
sys.exit(1 if fail else 0)