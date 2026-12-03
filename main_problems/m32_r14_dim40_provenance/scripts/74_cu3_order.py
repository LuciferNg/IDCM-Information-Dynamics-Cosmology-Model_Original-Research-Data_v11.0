#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""74 — CU3：δ 之次序結構 vs Exp(1)（凍結 docs/97）"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "data")
LN2 = math.log(2.0)


def load_xi():
    out = {}
    for fn in ("62_xi_cache.json", "63_xi_cache.json", "69_xi_cache.json"):
        p = os.path.join(OUT, fn)
        if os.path.exists(p):
            for k, v in json.load(open(p, encoding="utf-8")).items():
                out[int(k)] = np.array(v, float)
    return out


print("=" * 78)
print("M32/74 — CU3：δ 次序結構")
print("=" * 78)
xis = load_xi()
print(f"  ξ 快取鏈：{sorted(xis)}")
res = {}
for m in sorted(xis):
    xi = np.sort(xis[m])
    N = xi.size
    if N < 40:
        print(f"    m={m}：N {N} < 40 ⟹ 跳過")
        continue
    i = np.arange(1, N + 1)
    p = (i - 0.5) / N
    exp_std = np.log(1.0 / (1.0 - p)) / LN2     # Exp(1) 次序統計標準化期望
    dev = np.abs(xi - exp_std)
    W = float(dev.max())
    i_max = int(np.argmax(dev)) + 1
    frac_pos = i_max / N
    R = float((xi[-1] + xi[-2]) / (2.0 * xi[-3]))
    ties = float(N - np.unique(xi).size) / N
    res[str(m)] = {"N": N, "W": W, "argmax_i": i_max, "argmax_frac": frac_pos, "R": R,
                   "ties": ties}
    print(f"    m={m:<4} N {N:<4} W {W:.4f}（最大偏差於 i={i_max}，i/N {frac_pos:.2f}）"
          f"｜R {R:.3f}｜並列 {ties:.3f}")

fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    print(("  [PASS] " if kind == "machine" else ("  [預言中] " if cond else "  [預言否] ")) + name
          + (f"  {detail}" if detail else ""))


vals = list(res.values())
gate("M1 每鏈 N ≥ 40", all(v["N"] >= 40 for v in vals), str({k: v["N"] for k, v in res.items()}))
gate("M2 並列 ≤ 5%", all(v["ties"] <= 0.05 for v in vals),
     str({k: round(v["ties"], 3) for k, v in res.items()}))
gate("P1 W ≤ 0.60", all(v["W"] <= 0.60 for v in vals),
     str({k: round(v["W"], 3) for k, v in res.items()}), kind="prediction")
gate("P2 R ≤ 3.00", all(v["R"] <= 3.00 for v in vals),
     str({k: round(v["R"], 3) for k, v in res.items()}), kind="prediction")
gate("P3 最大偏差於下端（i/N < 0.30，多數鏈）",
     sum(1 for v in vals if v["argmax_frac"] < 0.30) >= math.ceil(len(vals) / 2),
     str({k: round(v["argmax_frac"], 2) for k, v in res.items()}), kind="prediction")

res["fail"] = fail
with open(os.path.join(OUT, "74_cu3_order.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  FAIL = {fail}")
sys.exit(1 if fail else 0)