#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""35 — δ-類 是否 = C2 圖之【團】（clique）？

若每 δ-類內【全部】配對皆滿足 C2（σ(n')∈E_n ∧ σ(n)∈E_{n'}）
⟹ distinct δ = C2 圖之連通分量數 ⟹ 「量化」= C2 圖之聚類結構
判準：
  M1 δ 復現
  C1 每類內之 C2 配對比例 = 100%（零例外）
  C2 distinct δ = C2 圖連通分量數（圖以 C2 為邊）
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_full as F             # noqa: E402

OUT = os.path.join(HERE, "data")
CH = [88, 90, 120, 180, 240]
KNOWN = {88: 28, 90: 23, 120: 33, 180: 56, 240: 75}

print("=" * 78)
print("M32/35 — δ-類 vs C2 圖之團結構")
print("=" * 78)
res = {"table": {}}
for m in CH:
    n, deltas, argmins, sec = F.delta_argmins(m)
    half = m // 2
    E = {k: {int(t) + 1 for t in argmins[k - 1]} for k in range(1, n + 1)}

    def c2(a, b):
        sa, sb = half - a, half - b
        if not (1 <= sa <= n and 1 <= sb <= n):
            return False
        return sb in E[a] and sa in E[b]

    # 每 δ-類內 C2 配對比例
    groups = {}
    for k, dv in enumerate(deltas, start=1):
        groups.setdefault(dv, []).append(k)
    tot_pairs = c2_pairs = 0
    worst = []
    for dv, ks in groups.items():
        if len(ks) < 2:
            continue
        for i in range(len(ks)):
            for j in range(i + 1, len(ks)):
                tot_pairs += 1
                if c2(ks[i], ks[j]):
                    c2_pairs += 1
                elif len(worst) < 3:
                    worst.append((ks[i], ks[j]))
    # C2 圖之連通分量（只計 C2 邊）
    parent = list(range(n + 1))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[rb] = ra

    for a in range(1, n + 1):
        for b in range(a + 1, n + 1):
            if c2(a, b):
                union(a, b)
    comps = len({find(k) for k in range(1, n + 1)})
    distinct = len(set(deltas))
    res["table"][str(m)] = {"S": n, "distinct_delta": distinct, "classes": len(groups),
                            "pairs_in_classes": tot_pairs, "c2_pairs_in_classes": c2_pairs,
                            "c2_graph_components": comps, "non_c2_examples": worst}
    print(f"  m = {m:<4}｜S｜ {n:<3}｜δ {distinct:<3}｜類 {len(groups):<3}"
          f"｜類內配對 {tot_pairs:<3} 其中 C2 {c2_pairs:<3}"
          f"｜C2 圖分量 {comps:<3}｜非 C2 例 {worst}")

print("-" * 78)
fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    res.setdefault("gates", [])
    res["gates"].append({"name": name, "kind": kind, "pass": bool(cond), "detail": detail})
    tag = ("  [PASS] " if kind == "machine" else ("  [預言中] " if cond else "  [預言否] "))
    print(tag + name + (f"  {detail}" if detail else ""))


t = res["table"]
gate("M1 δ 復現（88⟹28、90⟹23、120⟹33、180⟹56、240⟹75）",
     all(t[str(m)]["distinct_delta"] == KNOWN[m] for m in CH),
     str({m: t[str(m)]["distinct_delta"] for m in CH}))
gate("C1 每 δ-類內全部配對皆為 C2（100%）",
     all(t[str(m)]["pairs_in_classes"] == t[str(m)]["c2_pairs_in_classes"] for m in CH),
     str({m: (t[str(m)]["c2_pairs_in_classes"], t[str(m)]["pairs_in_classes"]) for m in CH}),
     kind="prediction")
gate("C2 distinct δ = C2 圖連通分量數",
     all(t[str(m)]["distinct_delta"] == t[str(m)]["c2_graph_components"] for m in CH),
     str({m: (t[str(m)]["distinct_delta"], t[str(m)]["c2_graph_components"]) for m in CH}),
     kind="prediction")

print("-" * 78)
print("  若 C1／C2 成立 ⟹ 量化 = C2 圖之團／分量結構（正面律候選）")
res["gate_fail"] = fail
with open(os.path.join(OUT, "35_c2_clique.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1, default=str)
print(f"  data/35_c2_clique.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
