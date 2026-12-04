#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""91 — CU10b：奇 m 之樣本外檢（rate = μ/(1+μ)）。凍結 docs/125"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib_full as F

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "data")
CHAIN = [91, 105]

print("=" * 78)
print("M32/91 — CU10b：奇 m 樣本外檢")
print("=" * 78)
res = {}
viv = 0
for m in CHAIN:
    n, _deltas, argmins, sec = F.delta_argmins(m)
    S = n
    x = np.array([max(int(t) + 1 for t in argmins[k - 1]) / k for k in range(1, S + 1)], float)
    idx = np.arange(1, S + 1)
    cond = (S - idx) <= x * idx
    reach = int(cond.sum())
    bad = int((cond & (idx < int(np.ceil(S / 2)))).sum())
    viv += bad
    rate = reach / S
    mu = float(np.median(x))
    pred = mu / (1 + mu)
    res[str(m)] = {"S": S, "reach": reach, "rate": rate, "mu_med": mu, "pred": pred,
                   "err": abs(rate - pred), "sec": sec, "viol_half": bad,
                   "x": [round(float(v), 6) for v in x]}
    print(f"  m={m:<4} S {S:<4} reach {reach:<4} rate {rate:.4f}"
          f"｜μ_med {mu:.4f} pred {pred:.4f}（誤 {abs(rate-pred):.4f}）"
          f"｜n<⌈S/2⌉ 違例 {bad}｜{sec}s")

fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    tag = "[PASS] " if cond else ("[FAIL] " if kind == "machine" else "[預言否] ")
    print("  " + tag + name + (f"  {detail}" if detail else ""))


gate("R1 |S| = (m−1)/2", res["91"]["S"] == 45 and res["105"]["S"] == 52,
     str({k: v["S"] for k, v in res.items()}))
gate("R2 x 長度 = |S|", all(len(v["x"]) == v["S"] for v in res.values()), "")
gate("Q1 |rate − μ/(1+μ)| ≤ 0.05", all(v["err"] <= 0.05 for v in res.values()),
     str({k: round(v["err"], 4) for k, v in res.items()}), kind="prediction")
gate("Q2 rate ≤ 0.50", all(v["rate"] <= 0.5 for v in res.values()),
     str({k: round(v["rate"], 4) for k, v in res.items()}), kind="prediction")
gate("Q3 μ_med ∈ [0.60, 0.75]", all(0.60 <= v["mu_med"] <= 0.75 for v in res.values()),
     str({k: round(v["mu_med"], 4) for k, v in res.items()}), kind="prediction")
gate("Q4 reach 不含 n < ⌈|S|/2⌉ 之項（零違例）", viv == 0, f"違例 {viv}", kind="prediction")

res["fail"] = fail
res["viol_total"] = viv
with open(os.path.join(OUT, "91_cu10b_odd.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  FAIL = {fail}")
sys.exit(1 if fail else 0)