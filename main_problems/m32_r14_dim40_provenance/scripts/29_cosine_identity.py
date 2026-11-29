#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""29 — 恆等改寫：δ_n = 2(4 + cos_n − Σ_{k∈E_n} cos_k)（精確代數，逐位核）

推導：γ_k = 2 − 2cos(2πk/m) ⟹
  δ_n = Σ5 γ − γ_n = (10 − 2Σcos) − (2 − 2cos_n) = 8 − 2Σcos + 2cos_n = 2(4 + cos_n − Σcos)
⟹ δ_n = 0 ⟺ Σ_{k∈E_n} cos(2πk/m) = 4 + cos(2πn/m)
判準：
  M1 逐 n 之 |δ_n − 2(4+cos_n−Σcos)| ≤ 1e−9（全鏈）
  M2 |δ_n| 之量級分佈（報最小／中位／最大）
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_full as F             # noqa: E402

OUT = os.path.join(HERE, "data")
CH = [88, 90, 120, 180, 240]

print("=" * 78)
print("M32/29 — 恆等改寫 δ = 2(4 + cos_n − Σcos)")
print("=" * 78)
res = {"table": {}}
worst_all = 0.0
for m in CH:
    n, deltas, argmins, sec = F.delta_argmins(m)
    # 用 float 重算 δ（獨立於精確向量）：δ_float = EQ_float − γ_n_float
    worst = 0.0
    mags = []
    for k in range(1, n + 1):
        E = [int(t) + 1 for t in argmins[k - 1]]
        eq = sum(2.0 - 2.0 * np.cos(2.0 * np.pi * x / m) for x in E)
        gk = 2.0 - 2.0 * np.cos(2.0 * np.pi * k / m)
        d_float = eq - gk
        rhs = 2.0 * (4.0 + np.cos(2.0 * np.pi * k / m)
                     - sum(np.cos(2.0 * np.pi * x / m) for x in E))
        worst = max(worst, abs(d_float - rhs))
        mags.append(abs(d_float))
    mags.sort()
    worst_all = max(worst_all, worst)
    res["table"][str(m)] = {"S": n, "identity_worst": worst,
                            "abs_delta_min": mags[0], "abs_delta_median": mags[len(mags) // 2],
                            "abs_delta_max": mags[-1], "zero_count": sum(1 for v in mags if v == 0.0)}
    print(f"  m = {m:<4}｜S｜ {n:<3} ⟹ 恆等最大偏差 {worst:.3e}"
          f"｜|δ| 最小 {mags[0]:.3e}｜中位 {mags[len(mags)//2]:.3e}｜最大 {mags[-1]:.3e}")

print("-" * 78)
fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    res.setdefault("gates", []).append({"name": name, "kind": kind, "pass": bool(cond), "detail": detail})
    tag = ("  [PASS] " if kind == "machine" else ("  [預言中] " if cond else "  [預言否] "))
    print(tag + name + (f"  {detail}" if detail else ""))


gate("M1 恆等逐 n 成立（最大偏差 ≤ 1e−9，全鏈）", worst_all <= 1e-9, f"{worst_all:.3e}")
print("  註：γ_k = 2−2cos(2πk/m) ⟹ δ 實為【餘弦和逼近誤差】×2；δ=0 ⟺ Σcos = 4 + cos_n")
res["gate_fail"] = fail
with open(os.path.join(OUT, "29_cosine_identity.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1, default=float)
print(f"  data/29_cosine_identity.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
