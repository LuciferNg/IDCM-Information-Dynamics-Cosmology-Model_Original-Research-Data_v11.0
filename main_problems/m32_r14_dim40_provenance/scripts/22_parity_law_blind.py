#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""22 — 奇偶律樣本外盲測（預言凍結於 docs/19）

H1 偶 m（|S|≥60）：0.58 ≤ δ/|S| ≤ 0.66
H2 奇 m（|S|≥50）：0.92 ≤ δ/|S| ≤ 0.99
H3 偶 m（|S|≥100）：合併率 ∈ [0.35, 0.40]
M1 機器自檢：m=88 ⟹ δ 28；m=240 ⟹ δ 75
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_full as F             # noqa: E402

OUT = os.path.join(HERE, "data")
EVEN = [96, 108, 128, 156, 192, 224]
ODD = [135, 175]
SELF = [88, 240]
KNOWN = {88: 28, 240: 75}

print("=" * 78)
print("M32/22 — 奇偶律樣本外盲測")
print("=" * 78)
res = {"table": {}, "gates": []}
for m in SELF + EVEN + ODD:
    n, dist, merges, sec = F.delta_distinct(m)
    ratio = dist / n
    res["table"][str(m)] = {"m": m, "parity": "odd" if m % 2 else "even", "S": n,
                            "distinct": dist, "merges": merges,
                            "merge_rate": merges / n, "ratio": ratio, "seconds": sec}
    print(f"  m = {m:<4} {'奇' if m % 2 else '偶'} ｜S｜ {n:<3} ⟹ δ {dist:<3}"
          f"（δ/|S| {ratio:.3f}｜合併率 {merges/n:.3f}）[{sec}s]")

fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    res["gates"].append({"name": name, "kind": kind, "pass": bool(cond), "detail": detail})
    tag = ("  [PASS] " if kind == "machine" else ("  [預言中] " if cond else "  [預言否] "))
    print(tag + name + (f"  {detail}" if detail else ""))


t = res["table"]
gate("M1 自檢：m88 ⟹ δ 28；m240 ⟹ δ 75",
     t["88"]["distinct"] == 28 and t["240"]["distinct"] == 75,
     f"{t['88']['distinct']}／{t['240']['distinct']}")
gate("H1 偶 m（|S|≥60）0.58 ≤ δ/|S| ≤ 0.66",
     all(0.58 <= t[str(m)]["ratio"] <= 0.66 for m in EVEN + [156] if t[str(m)]["S"] >= 60),
     str({m: round(t[str(m)]["ratio"], 3) for m in EVEN}), kind="prediction")
gate("H2 奇 m（|S|≥50）0.92 ≤ δ/|S| ≤ 0.99",
     all(0.92 <= t[str(m)]["ratio"] <= 0.99 for m in ODD),
     str({m: round(t[str(m)]["ratio"], 3) for m in ODD}), kind="prediction")
gate("H3 偶 m（|S|≥100）合併率 ∈ [0.35, 0.40]",
     all(0.35 <= t[str(m)]["merge_rate"] <= 0.40 for m in EVEN if t[str(m)]["S"] >= 100),
     str({m: round(t[str(m)]["merge_rate"], 3) for m in EVEN if t[str(m)]["S"] >= 100}),
     kind="prediction")

print("-" * 78)
print("  ★ 樣本外表（含自檢鏈）")
for m in SELF + EVEN + ODD:
    r = t[str(m)]
    print(f"    m {m:<4} {'奇' if m % 2 else '偶'} ｜S｜ {r['S']:<3} δ {r['distinct']:<3}"
          f" δ/|S| {r['ratio']:.3f} 合併率 {r['merge_rate']:.3f}")
res["gate_fail"] = fail
with open(os.path.join(OUT, "22_parity_law_blind.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  data/22_parity_law_blind.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
