#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""24 — MX11 第二刀：合併是否即 involution 對 σ(k)=m/2−k（預言凍結 docs/22）

H1 merges == #{n : n < σ(n) 且 δ_n = δ_{σ(n)}}
H2 該對率 ∈ [0.30, 0.45]
M1 全值集 δ 復現
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_full as F             # noqa: E402

OUT = os.path.join(HERE, "data")
CH = [60, 88, 90, 96, 108, 120, 128, 132, 156, 176, 180, 192, 210, 224, 240]
KNOWN = {60: 18, 88: 28, 90: 23, 96: 32, 108: 36, 120: 33, 128: 41, 132: 42,
         156: 49, 176: 57, 180: 56, 192: 62, 210: 65, 224: 75, 240: 75}

print("=" * 78)
print("M32/24 — 合併 = involution 對？（σ(k)=m/2−k）")
print("=" * 78)
res = {"table": {}, "gates": []}
for m in CH:
    n, deltas, argmins, sec = F.delta_argmins(m)
    distinct = len(set(deltas))
    merges = n - distinct
    half = m // 2
    inv = 0
    inv_pairs = []
    for k in range(1, n + 1):
        s = half - k
        if 1 <= s <= n and k < s and deltas[k - 1] == deltas[s - 1]:
            inv += 1
            if len(inv_pairs) < 4:
                inv_pairs.append((k, s))
    res["table"][str(m)] = {"S": n, "distinct": distinct, "merges": merges,
                            "involution_merges": inv, "rate": inv / n,
                            "examples": inv_pairs, "seconds": sec}
    print(f"  m = {m:<4} ｜S｜ {n:<3} 合併 {merges:<3}｜involution 對 {inv:<3}"
          f"（率 {inv/n:.3f}）｜例 {inv_pairs}｜差 {merges - inv:+d} [{sec}s]")

fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    res["gates"].append({"name": name, "kind": kind, "pass": bool(cond), "detail": detail})
    tag = ("  [PASS] " if kind == "machine" else ("  [預言中] " if cond else "  [預言否] "))
    print(tag + name + (f"  {detail}" if detail else ""))


t = res["table"]
gate("M1 復現 δ（88⟹28、90⟹23、120⟹33、240⟹75）",
     all(t[str(m)]["distinct"] == KNOWN[m] for m in CH),
     str({m: (t[str(m)]["distinct"], KNOWN[m]) for m in (88, 90, 120, 240)}))
gate("H1 merges == #involution-merge（全鏈）",
     all(t[str(m)]["merges"] == t[str(m)]["involution_merges"] for m in CH),
     str({m: (t[str(m)]["merges"], t[str(m)]["involution_merges"]) for m in CH}),
     kind="prediction")
gate("H2 involution 對率 ∈ [0.30, 0.45]（全鏈）",
     all(0.30 <= t[str(m)]["rate"] <= 0.45 for m in CH),
     str({m: round(t[str(m)]["rate"], 3) for m in CH}), kind="prediction")

print("-" * 78)
print("  ★ involution 對率表")
for m in CH:
    r = t[str(m)]
    print(f"    m {m:<4} ｜S｜ {r['S']:<3} 合併 {r['merges']:<3} inv {r['involution_merges']:<3}"
          f" 差 {r['merges']-r['involution_merges']:+d} 率 {r['rate']:.3f}")
res["gate_fail"] = fail
with open(os.path.join(OUT, "24_involution_merges.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  data/24_involution_merges.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
