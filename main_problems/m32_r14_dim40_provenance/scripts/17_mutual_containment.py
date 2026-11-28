#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""17 — MX7 前鋒：合併之「互相包含」判準（δ_merge ⟺ n'∈E_n ∧ n∈E_{n'}？）

動機：m=88 之例顯示合併對 (9,36) 中 36 ∈ E_9 且 9 ∈ E_36。若此【互相包含】為通則，
則 δ 合併有純組合判準（無需代數），可轉為可預言之陳述。
判準（跑前寫死）：
  G1 18 鏈全部合併對中，互相包含之比例（報告 + 檢定 是否 100%）
  G2 反向：互相包含但【δ 不相同】之對是否存在（若存在 ⟹ 判準非充分）
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_offsets as O          # noqa: E402

OUT = os.path.join(HERE, "data")
PRED = json.load(open(os.path.join(OUT, "07A_structural_predictors.json"), encoding="utf-8"))["table"]
B08 = json.load(open(os.path.join(OUT, "08_blind_test.json"), encoding="utf-8"))
B10 = json.load(open(os.path.join(OUT, "10_czero_extension.json"), encoding="utf-8"))
DELTA = {45: 20, 60: 18, 88: 28, 90: 22, 176: 44, 180: 42}
for m, r in B08["new"].items():
    DELTA[int(m)] = r["distinct"]
for m, r in B10["new"].items():
    DELTA[int(m)] = r["distinct"]
CHAIN = sorted(DELTA)

print("=" * 78)
print("M32/17 — 合併之互相包含判準（δ 合併 ⟺ n'∈E_n ∧ n∈E_{n'}）")
print("=" * 78)
res = {"table": {}}
tot_m, tot_hit, false_pos = 0, 0, 0
for m in CHAIN:
    dvec, _d, cert = O.offsets(m)
    cnt, groups = O.distinct_count(dvec)
    exps = {c["n"]: [t + 1 for t in c["exponents"]] for c in cert}   # 0-based → 模數 n
    merges = 0
    hit = 0
    for key, ns in groups.items():
        if len(ns) < 2:
            continue
        for i in range(len(ns)):
            for j in range(i + 1, len(ns)):
                merges += 1
                a, b = ns[i], ns[j]
                if (b in exps[a]) and (a in exps[b]):
                    hit += 1
    # 反向檢查：互相包含但 δ 不同
    fp = 0
    fp_pairs = []
    for a in range(1, 45):
        for b in range(a + 1, 45):
            if (b in exps[a]) and (a in exps[b]):
                same = any((a in ns and b in ns) for ns in groups.values())
                if not same:
                    fp += 1
                    if len(fp_pairs) < 3:
                        fp_pairs.append((a, b))
    tot_m += merges
    tot_hit += hit
    false_pos += fp
    res["table"][str(m)] = {"distinct": cnt, "merges": merges, "mutual": hit,
                            "mutual_but_different_delta": fp, "fp_examples": fp_pairs}
    print(f"  m = {m:<4} δ {cnt:<3} 合併 {merges:<3} ｜互相包含 {hit}/{merges} ｜"
          f"互相包含但 δ 不同 {fp} 對 {fp_pairs}")

print("-" * 78)
print(f"  合計：合併 {tot_m}｜互相包含 {tot_hit}（{tot_hit/max(tot_m,1):.1%}）｜假陽性 {false_pos}")
res["totals"] = {"merges": tot_m, "mutual": tot_hit, "false_pos": false_pos}
with open(os.path.join(OUT, "17_mutual_containment.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  data/17_mutual_containment.json")
