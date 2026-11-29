#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""27 — argmin 支撐之結構限制：E_n ⊆ [1, n]？（γ 單調 ⟹ 候選降維）

判準（跑前寫死）：
  M1 δ 復現（88⟹28、90⟹23、120⟹33、180⟹56、240⟹75）
  G1 違例計數：E_n 中存在 k > n（即 γ_k > γ_n）之宗數 —— 若 0 ⟹ 支撐上界 = n
  G2 經驗天花板：max_n max(E_n) / |S| 之上界（報值）
  G3 若 G1 成立 ⟹ 合併數 ≈ #{n : σ(n) ≤ max(E_n)}（可達帶）之量化對照
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_full as F             # noqa: E402

OUT = os.path.join(HERE, "data")
CH = [88, 90, 120, 176, 180, 210, 240]
KNOWN = {88: 28, 90: 23, 120: 33, 176: 57, 180: 56, 210: 65, 240: 75}

print("=" * 78)
print("M32/27 — E_n ⊆ [1,n] 之檢定（γ 單調）")
print("=" * 78)
res = {"table": {}}
for m in CH:
    n, deltas, argmins, sec = F.delta_argmins(m)
    distinct = len(set(deltas))
    half = m // 2
    viol = 0
    worst = None
    maxes = []
    reach = 0
    for k in range(1, n + 1):
        E = [int(t) + 1 for t in argmins[k - 1]]
        mx = max(E)
        maxes.append(mx)
        over = [x for x in E if x > k]
        if over:
            viol += 1
            if worst is None or len(over) > len(worst[1]):
                worst = (k, over, E)
        if 1 <= half - k <= mx:
            reach += 1
    merges = n - distinct
    res["table"][str(m)] = {"S": n, "distinct": distinct, "merges": merges,
                            "violations": viol, "worst": worst,
                            "maxE_max": max(maxes), "ceiling": max(maxes) / n,
                            "reach": reach, "merges_over_reach": merges / reach if reach else None}
    print(f"  m = {m:<4} ｜S｜ {n:<3} ⟹ 違例 {viol:>3}/{n}"
          f"｜max(E_n) 天花板 {max(maxes)/n:.3f}（{max(maxes)}/{n}）"
          f"｜可達 {reach} vs 合併 {merges}（比 {merges/reach if reach else 0:.2f}）")
    if worst:
        print(f"      最嚴重：n={worst[0]} E={worst[2]} 超出={worst[1]}")

print("-" * 78)
fail = 0


def gate(name, cond, detail=""):
    global fail
    if not cond:
        fail += 1
    print(("  [PASS] " if cond else "  [FAIL] ") + name + (f"  {detail}" if detail else ""))


t = res["table"]
gate("M1 δ 復現（88⟹28、90⟹23、120⟹33、176⟹57、180⟹56、210⟹65、240⟹75）",
     all(t[str(m)]["distinct"] == KNOWN[m] for m in CH),
     str({m: t[str(m)]["distinct"] for m in CH}))
gate("G1 E_n ⊆ [1,n]（零違例）", all(t[str(m)]["violations"] == 0 for m in CH),
     str({m: t[str(m)]["violations"] for m in CH}))
print("  註：G2 天花板（max(E_n)/|S|）與 G3 合併/可達比見上表；不作通過判（記錄用）")
res["gate_fail"] = fail
with open(os.path.join(OUT, "27_support_bound.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  data/27_support_bound.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
