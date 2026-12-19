#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""92 — CU11：reach 之精確上下界（定理 C／D）＋ 十鏈擴充。凍結 docs/127"""
import json
import os
import sys

import mpmath as mp
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib_full as F

mp.mp.dps = 50
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "data")

CHAIN = [88, 90, 91, 105, 120, 176, 180, 210, 240]
NEW = [90, 176, 210]
REC_REACH = {88: 16, 90: 20, 120: 25, 176: 35, 180: 35, 210: 44, 240: 48}
REC_MERGE = {88: 16, 90: 22, 120: 27, 176: 31, 180: 34, 210: 40, 240: 45}


def gam(k, m):
    return 2 - 2 * mp.cos(2 * mp.pi * k / m)


def gam_inv(y, m):
    """γ^{-1}(y)：k 使 2−2cos(2πk/m) = y（實值）；y ≤ 0 時下界平凡，回 0"""
    if y <= 0:
        return mp.mpf(0)
    return (m / (2 * mp.pi)) * mp.acos(1 - y / 2)


print("=" * 84)
print("M32/92 — CU11：reach 精確上下界（定理 C／D）＋ 十鏈（九鏈實算）")
print("=" * 84)
res = {}
viol_d = viol_lb = viol_ub = 0
for m in CHAIN:
    n, _deltas, argmins, sec = F.delta_argmins(m)
    S = n
    g1 = gam(1, m)
    x, kmax, viol = [], [], 0
    for k in range(1, S + 1):
        idx = sorted(int(t) + 1 for t in argmins[k - 1])
        kk = max(idx)
        kmax.append(kk)
        x.append(kk / k)
        if gam(kk, m) < (gam(k, m) - 4 * g1) / 5 - mp.mpf(10) ** (-40):
            viol_d += 1
            viol += 1
    x = np.array(x, float)
    idx = np.arange(1, S + 1)
    reach = int(((1 <= S - idx) & ((S - idx) <= x * idx)).sum())   # docs/26 慣例：σ ≥ 1
    rate = reach / S
    mu = float(np.median(x))
    pred = mu / (1 + mu)
    ub = S // 2
    lb = 0
    for k in range(1, S + 1):
        K = int(mp.ceil(gam_inv((gam(k, m) - 4 * g1) / 5, m)))
        if 1 <= S - k <= K:
            lb += 1
    if reach < lb:
        viol_lb += 1
    if reach > ub:
        viol_ub += 1
    res[str(m)] = {"S": S, "reach": reach, "rate": rate, "mu_med": mu, "pred": pred,
                   "err": abs(rate - pred), "lb": lb, "lb_rate": lb / S,
                   "ub": ub, "ub_rate": ub / S, "viol_D": viol, "sec": sec,
                   "rec_reach": REC_REACH.get(m), "rec_merge": REC_MERGE.get(m),
                   "x": [round(float(v), 6) for v in x]}
    tag = "*" if m in NEW else " "
    print(f" {tag}m={m:<4} S {S:<4} reach {reach:<4} rate {rate:.4f}"
          f"｜μ {mu:.4f} pred {pred:.4f}（誤 {abs(rate-pred):.4f}）"
          f"｜帶 [{lb/S:.4f}, {ub/S:.4f}]｜D 違 {viol}"
          f"｜docs/26 reach {REC_REACH.get(m, '—')}")

fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    tag = "[PASS] " if cond else ("[FAIL] " if kind == "machine" else "[預言否] ")
    print("  " + tag + name + (f"  {detail}" if detail else ""))


r = res
gate("R1 九鏈齊", len(r) == len(CHAIN), str(len(r)))
gate("Q1 新鏈 |rate − μ/(1+μ)| ≤ 0.05",
     all(r[str(m)]["err"] <= 0.05 for m in NEW),
     str({m: round(r[str(m)]["err"], 4) for m in NEW}), kind="prediction")
gate("Q2 新鏈 rate ≤ 0.5 且 μ ∈ [0.60,0.75]",
     all(r[str(m)]["rate"] <= 0.5 and 0.60 <= r[str(m)]["mu_med"] <= 0.75 for m in NEW),
     str({m: (round(r[str(m)]["rate"], 4), round(r[str(m)]["mu_med"], 4)) for m in NEW}),
     kind="prediction")
gate("Q3 定理 D 零違例（九鏈全 n）", viol_d == 0, f"違例 {viol_d}", kind="prediction")
gate("Q4 LB ≤ reach 且 reach ≤ ⌊S/2⌋", viol_lb == 0 and viol_ub == 0,
     f"LB 違 {viol_lb}｜UB 違 {viol_ub}", kind="prediction")
gate("Q5 LB/S ≥ 0.25", all(v["lb_rate"] >= 0.25 for v in r.values()),
     str({k: round(v["lb_rate"], 4) for k, v in r.items()}), kind="prediction")
gate("Q6 rate ∈ [LB/S, UB/S]", all(v["lb_rate"] <= v["rate"] <= v["ub_rate"] for v in r.values()),
     "", kind="prediction")
mean_rate = float(np.mean([v["rate"] for v in r.values()]))
gate("Q7 九鏈 rate 均值 ∈ [0.39,0.42]", 0.39 <= mean_rate <= 0.42, f"{mean_rate:.4f}",
     kind="prediction")
gate("Q8 docs/26 reach 記錄與重算一致（偶四）",
     all(r[str(m)]["rec_reach"] == r[str(m)]["reach"] for m in (88, 120, 180, 240)),
     str({m: (r[str(m)]["rec_reach"], r[str(m)]["reach"]) for m in (88, 120, 180, 240)}),
     kind="prediction")
gate("Q8b docs/26 reach 記錄與重算一致（六鏈）",
     all(r[str(m)]["rec_reach"] == r[str(m)]["reach"] for m in REC_REACH),
     str({m: (r[str(m)]["rec_reach"], r[str(m)]["reach"]) for m in REC_REACH}),
     kind="prediction")

res["summary"] = {"mean_rate": mean_rate, "viol_D": viol_d, "viol_lb": viol_lb,
                  "viol_ub": viol_ub, "fail": fail}
with open(os.path.join(OUT, "92_cu11_bounds.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  rate 均值 {mean_rate:.4f}")
print(f"  FAIL = {fail}")
sys.exit(1 if fail else 0)