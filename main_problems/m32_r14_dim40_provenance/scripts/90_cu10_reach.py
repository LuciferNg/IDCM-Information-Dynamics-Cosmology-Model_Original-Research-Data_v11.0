#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""90 — CU10：3/8 之結構（reach 天花 1/2；rate = μ/(1+μ)）。凍結 docs/123"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "data")
CHAIN = [88, 120, 180, 240]
MERGES = {"88": 16, "120": 27, "180": 34, "240": 45}          # docs/26 記錄

print("=" * 78)
print("M32/90 — CU10：3/8 之結構（rate = μ/(1+μ)）")
print("=" * 78)
src = json.load(open(os.path.join(OUT, "88_cu8_max_mode.json"), encoding="utf-8"))
res = {}
for m in CHAIN:
    S = m // 2
    x = np.array(src["chains"][str(m)]["x"], float)          # x_n = max(E_n)/n, n=1..S
    n = np.arange(1, S + 1)
    reach = int(((S - n) <= x * n).sum())
    rate = reach / S
    mu_med = float(np.median(x))
    mu_mean = float(np.mean(x))
    pm = mu_med / (1 + mu_med)
    pmean = mu_mean / (1 + mu_mean)
    merge_rate = MERGES[str(m)] / S
    res[str(m)] = {"S": S, "reach": reach, "rate": rate,
                   "mu_med": mu_med, "mu_mean": mu_mean,
                   "pred_med": pm, "pred_mean": pmean,
                   "merge_rate": merge_rate,
                   "err_med": abs(rate - pm), "err_mean": abs(rate - pmean),
                   "err_merge": abs(rate - merge_rate)}
    print(f"  m={m:<4} S {S:<4} reach {reach:<4} rate {rate:.4f}"
          f"｜μ_med {mu_med:.4f} pred {pm:.4f}（誤 {abs(rate-pm):.4f}）"
          f"｜μ_mean {mu_mean:.4f} pred {pmean:.4f}（誤 {abs(rate-pmean):.4f}）"
          f"｜merge {merge_rate:.4f}")

fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    tag = "[PASS] " if cond else ("[FAIL] " if kind == "machine" else "[預言否] ")
    print("  " + tag + name + (f"  {detail}" if detail else ""))


r = res
gate("M1 四鏈皆有 x 序列", all(len(src["chains"][str(m)]["x"]) == m // 2 for m in CHAIN), "")
gate("M2 |S| = m/2", all(r[str(m)]["S"] == m // 2 for m in CHAIN), "")
gate("P1 |rate − μ/(1+μ)| ≤ 0.05（四鏈）",
     all(v["err_med"] <= 0.05 for v in r.values()),
     str({k: round(v["err_med"], 4) for k, v in r.items()}), kind="prediction")
gate("P2 rate ≤ 0.50（定理 B 推論）", all(v["rate"] <= 0.5 for v in r.values()),
     str({k: round(v["rate"], 4) for k, v in r.items()}), kind="prediction")
gate("P3 median 預言誤差 < mean 預言誤差",
     all(v["err_med"] < v["err_mean"] for v in r.values()),
     str({k: (round(v["err_med"], 4), round(v["err_mean"], 4)) for k, v in r.items()}),
     kind="prediction")
gate("P4 merge rate 落於 rate ± 0.06",
     all(v["err_merge"] <= 0.06 for v in r.values()),
     str({k: round(v["err_merge"], 4) for k, v in r.items()}), kind="prediction")
gate("P5 μ_med ∈ [0.66, 0.69]", all(0.66 <= v["mu_med"] <= 0.69 for v in r.values()),
     str({k: round(v["mu_med"], 4) for k, v in r.items()}), kind="prediction")

res["fail"] = fail
with open(os.path.join(OUT, "90_cu10_reach.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  FAIL = {fail}")
sys.exit(1 if fail else 0)