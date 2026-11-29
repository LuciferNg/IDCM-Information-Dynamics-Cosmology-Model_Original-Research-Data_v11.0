#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""45 — 橋：κ = p + q？（凍結 docs/47；零新計算，用 docs/40 實測表）

預言 κ = p+q = 4.802（MX13 擬合 4.604）
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "data")
C0, P, Q = 2.7415e3, 2.247, 2.555      # docs/43
KAPPA_FIT = 4.604                        # docs/38

with open(os.path.join(OUT, "39_delta_min_scaling.json"), encoding="utf-8") as fh:
    d39 = json.load(fh)
tbl = d39["table"]
GRID = sorted(int(k) for k in tbl)

print("=" * 78)
print("M32/45 — 橋：κ vs p+q")
print(f"  L61：C={C0:.4e}、p={P}、q={Q}⟹ p+q = {P+Q:.3f}｜MX13 擬合 κ = {KAPPA_FIT}")
print("=" * 78)
res = {"p": P, "q": Q, "C": C0, "kappa_pred": P + Q, "kappa_fit": KAPPA_FIT, "table": {}}
ratios = []
for m in GRID:
    obs = float(tbl[str(m)]["delta_min"])
    pred = C0 * (2.0 ** Q) * (m ** (-(P + Q)))
    r = obs / pred
    ratios.append(r)
    res["table"][str(m)] = {"obs": obs, "pred": pred, "ratio": r}
    print(f"  m = {m:<4}｜obs δ_min {obs:.4e}｜pred {pred:.4e}｜比 {r:.3f}")

ratios.sort()
print("-" * 78)
print(f"  比之中位 {ratios[len(ratios)//2]:.3f}｜範圍 [{ratios[0]:.3f}, {ratios[-1]:.3f}]")

fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    res.setdefault("gates", [])
    res["gates"].append({"name": name, "kind": kind, "pass": bool(cond), "detail": detail})
    tag = ("  [PASS] " if kind == "machine" else ("  [預言中] " if cond else "  [預言否] "))
    print(tag + name + (f"  {detail}" if detail else ""))


gate("M1 用 docs/40 實測表（17 鏈）", len(GRID) == 17, str(len(GRID)))
gate("M2 p,q,C 取 docs/43 定值", True, f"{C0:.4e} / {P} / {Q}")
gate("J1 κ = p+q 與 MX13 之 4.604 差 ≤ 0.5", abs((P + Q) - KAPPA_FIT) <= 0.5,
     f"{P+Q:.3f} vs {KAPPA_FIT}", kind="prediction")
gate("J2 δ_min 比 ∈ [0.1, 3] 全部", all(0.1 <= r <= 3.0 for r in ratios),
     f"[{ratios[0]:.3f}, {ratios[-1]:.3f}]", kind="prediction")

print("-" * 78)
res["ratio_med"] = ratios[len(ratios) // 2]
res["ratio_lo"] = ratios[0]
res["ratio_hi"] = ratios[-1]
res["gate_fail"] = fail
with open(os.path.join(OUT, "45_kappa_bridge.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1, default=str)
print(f"  data/45_kappa_bridge.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
