#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""68 — CU1d：間距比 ⟨r⟩（毋須展開之等級統計；凍結見 docs/86 §四）
Poisson ⟨r⟩ = 0.38629；Wigner/GUE ⟨r⟩ ≈ 0.5996；GOE ≈ 0.5359
"""
import json
import math
import os
import sys
from itertools import combinations_with_replacement

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "data")
CFG = [(180, 20), (180, 30), (240, 20), (240, 30), (300, 15), (300, 25)]
POIS = 0.38629
GUE = 0.5996


def distinct_sums(m, n):
    vals = np.array([2.0 - 2.0 * np.cos(2.0 * np.pi * k / m) for k in range(1, n + 1)])
    u2 = np.unique(np.array([vals[a] + vals[b] for a, b in combinations_with_replacement(range(n), 2)]))
    u3 = np.unique(np.array([vals[a] + vals[b] + vals[c]
                             for a, b, c in combinations_with_replacement(range(n), 3)]))
    out = np.empty(u2.size * u3.size, dtype=np.float64)
    k = 0
    for x in u2:
        out[k:k + u3.size] = x + u3
        k += u3.size
    return np.unique(out)


print("=" * 78)
print("M32/68 — CU1d：間距比 ⟨r⟩（毋須展開）")
print("=" * 78)
res = {}
for m, n in CFG:
    u = distinct_sums(m, n)
    d = np.diff(u)
    d = d[d > 0]
    r = np.minimum(d[:-1], d[1:]) / np.maximum(d[:-1], d[1:])
    r = r[np.isfinite(r)]
    mid = r[(r > 0)] if r.size else r
    mean_r = float(np.mean(mid))
    med_r = float(np.median(mid))
    # 中央 80% 窗（避免邊緣）
    k = r.size // 10
    core = r[k:r.size - k] if r.size > 20 else r
    mean_core = float(np.mean(core))
    res[f"{m}_{n}"] = {"n_distinct": int(u.size), "n_r": int(r.size), "mean_r": mean_r,
                       "median_r": med_r, "mean_r_core": mean_core}
    print(f"  m={m} n={n:<3} 相異 {u.size:<8} ⟨r⟩ {mean_r:.4f}｜中位 {med_r:.4f}"
          f"｜中央 ⟨r⟩ {mean_core:.4f}")

vals = [v["mean_r_core"] for v in res.values()]
print("-" * 78)
print(f"  Poisson ⟨r⟩ = {POIS:.5f}｜GUE ⟨r⟩ = {GUE:.5f}")
print(f"  跨配置：min {min(vals):.4f}｜max {max(vals):.4f}｜平均 {np.mean(vals):.4f}")

fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    print(("  [PASS] " if kind == "machine" else ("  [預言中] " if cond else "  [預言否] ")) + name
          + (f"  {detail}" if detail else ""))


gate("M1 每配置 r 樣本 ≥ 1e4", all(v["n_r"] >= 1e4 for v in res.values()),
     str({k: v["n_r"] for k, v in res.items()}))
gate("P1 Poisson 型（⟨r⟩ ∈ [0.36, 0.42]，多數配置）",
     sum(1 for v in vals if 0.36 <= v <= 0.42) >= math.ceil(len(vals) / 2),
     f"{sum(1 for v in vals if 0.36 <= v <= 0.42)}/{len(vals)}", kind="prediction")
gate("P2 剛性型（⟨r⟩ ≥ 0.50，多數配置）",
     sum(1 for v in vals if v >= 0.50) >= math.ceil(len(vals) / 2),
     f"{sum(1 for v in vals if v >= 0.50)}/{len(vals)}", kind="prediction")
gate("P3 跨配置變動 ≤ 0.05", (max(vals) - min(vals)) <= 0.05,
     f"{max(vals)-min(vals):.4f}", kind="prediction")

res["poisson"] = POIS
res["gue"] = GUE
res["fail"] = fail
with open(os.path.join(OUT, "68_cu1d_ratio.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  FAIL = {fail}")
sys.exit(1 if fail else 0)