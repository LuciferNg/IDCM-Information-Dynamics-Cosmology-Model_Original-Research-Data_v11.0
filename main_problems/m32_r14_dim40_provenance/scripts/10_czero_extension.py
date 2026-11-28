#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""10 — 第二輪盲測：C_pairs = 0 ⟹ δ 幾近上限（預言凍結於 docs/10_czero_freeze.md）

判準：
  R1 四鏈 {165,200,210,240}（全 C_pairs=0）distinct δ ≥ 42
  R2 dim 40 之 m165／m200 ⟹ δ = 44（與 m176 同值）
附帶：記錄 n_candidates（1e−6 窗內候選數）作 MX6 相關掃描之輸入。
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_offsets as O          # noqa: E402

OUT = os.path.join(HERE, "data")
NEW = [165, 200, 210, 240]
PRED = json.load(open(os.path.join(OUT, "07A_structural_predictors.json"), encoding="utf-8"))["table"]

print("=" * 78)
print("M32/10 — 第二輪盲測：C_pairs = 0 之四鏈")
print("=" * 78)
res = {"new": {}, "gates": []}
fail = 0


def gate(name, cond, detail=""):
    global fail
    if not cond:
        fail += 1
    res["gates"].append({"name": name, "pass": bool(cond), "detail": detail})
    print(("  [PASS] " if cond else "  [FAIL] ") + name + (f"  {detail}" if detail else ""))


for m in NEW:
    t0 = time.time()
    dvec, _d, cert = O.offsets(m)
    cnt, groups = O.distinct_count(dvec)
    n_cand = [c["n_candidates"] for c in cert]
    res["new"][str(m)] = {"distinct": cnt, "dim": PRED[str(m)]["dim"],
                          "C_pairs": PRED[str(m)]["C_pairs"],
                          "n_candidates_median": sorted(n_cand)[len(n_cand) // 2],
                          "n_candidates_max": max(n_cand),
                          "seconds": round(time.time() - t0, 1)}
    print(f"  m = {m:<4} dim {PRED[str(m)]['dim']:<3} C_pairs {PRED[str(m)]['C_pairs']:<2} "
          f"⟹ δ = {cnt:<3} ｜ 候選中位 {res['new'][str(m)]['n_candidates_median']} "
          f"最大 {max(n_cand)}  [{time.time()-t0:.1f}s]")

print("-" * 78)
gate("R1 四鏈 δ ≥ 42", all(res["new"][str(m)]["distinct"] >= 42 for m in NEW),
     str({m: res["new"][str(m)]["distinct"] for m in NEW}))
gate("R2 dim40 之 m165／m200 δ = 44",
     res["new"]["165"]["distinct"] == 44 and res["new"]["200"]["distinct"] == 44,
     f"165={res['new']['165']['distinct']} 200={res['new']['200']['distinct']}")

print("-" * 78)
print("  C_pairs = 0 之全體（含既有）")
tab = [(105, 44), (176, 44), (180, 42)] + [(m, res["new"][str(m)]["distinct"]) for m in NEW]
for m, d in tab:
    print(f"    m {m:<4} dim {PRED[str(m)]['dim']:<3} ⟹ δ {d}")

res["gate_fail"] = fail
with open(os.path.join(OUT, "10_czero_extension.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  data/10_czero_extension.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
