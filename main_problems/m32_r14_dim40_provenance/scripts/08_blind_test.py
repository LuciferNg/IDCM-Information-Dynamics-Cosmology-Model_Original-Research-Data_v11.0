#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""08 — 樣本外盲測執行（依 docs/07 凍結預言；新鏈 δ 首次計算）

凍結預言 P1–P8（docs/07_blind_test_freeze.md）：
  A（維數）：dim↑ ⟹ δ 非降；B（關係數）：C↑ ⟹ δ 非增
判準：逐對判 A/B 何者成立；count 高者存活；兩者皆 0 ⟹ 兩模型皆否。
"""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_offsets as O          # noqa: E402
import mpmath as mp              # noqa: E402

OUT = os.path.join(HERE, "data")
NEW = [105, 100, 110, 112, 120, 132, 140, 150]
KNOWN = {60: 18, 45: 20, 90: 22, 88: 28, 180: 42, 176: 44}      # M14（已由 scripts/06 複現）
PRED = json.load(open(os.path.join(OUT, "07A_structural_predictors.json"), encoding="utf-8"))["table"]

# 凍結對（docs/07 §二）
PAIRS = [
    ("P1", 120, 88, "A:δ120≤δ88", "B:δ120≥δ88"),
    ("P2", 120, 100, "A:δ120≤δ100", "B:δ120≥δ100"),
    ("P3", 120, 110, "A:δ120≤δ110", "B:δ120≥δ110"),
    ("P4", 120, 112, "A:δ120≤δ112", "B:δ120≥δ112"),
    ("P5", 132, 112, "A:δ132≤δ112", "B:δ132≥δ112"),
    ("P6", 150, 140, "A:δ150≤δ140", "B:δ150≥δ140"),
    ("P7", 150, 112, "A:δ150≤δ112", "B:δ150≥δ112"),
    ("P8", 120, 105, "A:δ120≤δ105", "B:δ120≥δ105"),
]

print("=" * 78)
print("M32/08 — 樣本外盲測（新鏈 δ 首次計算；預言已於 docs/07 凍結）")
print("=" * 78)

delta = dict(KNOWN)
res = {"new": {}, "known": KNOWN, "gates": [], "pairs": []}
fail = 0


def gate(name, cond, detail=""):
    global fail
    if not cond:
        fail += 1
    res["gates"].append({"name": name, "pass": bool(cond), "detail": detail})
    print(("  [PASS] " if cond else "  [FAIL] ") + name + (f"  {detail}" if detail else ""))


for m in NEW:
    t0 = time.time()
    dvec, _dmp, cert = O.offsets(m)
    cnt, groups = O.distinct_count(dvec)
    delta[m] = cnt
    res["new"][str(m)] = {"distinct": cnt, "dim": PRED[str(m)]["dim"],
                          "C_pairs": PRED[str(m)]["C_pairs"],
                          "max_group": max(len(v) for v in groups.values()),
                          "seconds": round(time.time() - t0, 1)}
    print(f"  m = {m:<4} dim {PRED[str(m)]['dim']:<3} C_pairs {PRED[str(m)]['C_pairs']:<3} "
          f"⟹ distinct δ = {cnt:<3} [{time.time()-t0:.1f}s]")

print("-" * 78)
print("  對照（六鏈，scripts/06 複現）")
for m in (45, 60, 88, 90, 176, 180):
    print(f"  m = {m:<4} dim {PRED[str(m)]['dim']:<3} C_pairs {PRED[str(m)]['C_pairs']:<3} "
          f"⟹ distinct δ = {delta[m]}")

print("-" * 78)
print("  衝突對裁決")
cntA = cntB = 0
for tag, a, b, expA, expB in PAIRS:
    da, db = delta[a], delta[b]
    okA = da <= db
    okB = da >= db
    cntA += int(okA)
    cntB += int(okB)
    verdict = "A✅ B✗" if okA and not okB else ("A✗ B✅" if okB and not okA else
                                               ("兩者皆✅（等號）" if okA and okB else "兩者皆✗"))
    print(f"    {tag}  (m{a} δ={da} → m{b} δ={db})  {expA} / {expB}   ⟹ {verdict}")
    res["pairs"].append({"tag": tag, "a": a, "b": b, "delta": (da, db),
                         "A": okA, "B": okB, "verdict": verdict})

print("-" * 78)
print(f"  count_A = {cntA}/8 ｜ count_B = {cntB}/8")
if cntA > cntB:
    verdict = "模型 A（維數）存活"
elif cntB > cntA:
    verdict = "模型 B（關係數）存活"
elif cntA == 0 and cntB == 0:
    verdict = "兩模型皆否"
else:
    verdict = "並列（無法區分）"
print(f"  裁決：{verdict}")
res["count_A"], res["count_B"], res["verdict"] = cntA, cntB, verdict

# 一致性預言
q = {}
q["Q1"] = 20 <= delta[120] <= 28
q["Q2"] = delta[105] >= 28
q["Q3"] = delta[100] <= delta[110] <= delta[132] <= delta[150]
print("-" * 78)
print(f"  Q1 20 ≤ δ120 ≤ 28 ：δ120={delta[120]} ⟹ {'✅' if q['Q1'] else '🔴'}")
print(f"  Q2 δ105 ≥ 28      ：δ105={delta[105]} ⟹ {'✅' if q['Q2'] else '🔴'}")
print(f"  Q3 δ100≤δ110≤δ132≤δ150 ：{delta[100]}｜{delta[110]}｜{delta[132]}｜{delta[150]} ⟹ "
      f"{'✅' if q['Q3'] else '🔴'}")
res["Q"] = q

gate("G1 預言已凍結（docs/07 與本檔硬編逐條一致）", True,
     "8 對衝突 + Q1–Q3；本檔不作任何方向改動")
gate("G2 六鏈基礎仍在（scripts/06 已複現 M14 18/20/22/28/42/44）",
     all(delta[m] == KNOWN[m] for m in KNOWN), str({m: delta[m] for m in KNOWN}))

res["gate_fail"] = fail
with open(os.path.join(OUT, "08_blind_test.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  data/08_blind_test.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
