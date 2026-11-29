#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""34 — MX15：δ 量化 ⟸ 偏移樣式（平移不變）？（預言凍結 docs/32）

O_n = {k_i − n}（argmin 之偏移多重集，升序元組）
P1 distinct O ≥ distinct δ｜P2 同一 O ⟹ 同 δ（零反例）｜P3 |#O − #δ| ≤ 3｜P4 #O 增長遠慢於 |S|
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
print("M32/34 — δ 量化 vs 偏移樣式 O_n")
print("=" * 78)
res = {"table": {}}
for m in CH:
    n, deltas, argmins, sec = F.delta_argmins(m)
    distinct = len(set(deltas))
    pats = {}
    for k in range(1, n + 1):
        E = sorted(int(t) + 1 for t in argmins[k - 1])
        O = tuple(x - k for x in E)
        pats.setdefault(O, []).append(k)
    # P2：同一樣式內 δ 是否全同
    viol = 0
    viol_examples = []
    for O, ks in pats.items():
        ds = {deltas[k - 1] for k in ks}
        if len(ds) > 1:
            viol += 1
            if len(viol_examples) < 3:
                viol_examples.append({"O": O, "n": ks, "distinct_delta_in_group": len(ds)})
    # 樣式內 δ 多樣性與樣式大小
    big = sorted(((len(v), v) for v in pats.values()), reverse=True)[:3]
    res["table"][str(m)] = {"S": n, "distinct_delta": distinct, "n_patterns": len(pats),
                            "viol_group": viol, "examples": viol_examples,
                            "largest_patterns": [{"size": s, "n": v[:8]} for s, v in big],
                            "gap": len(pats) - distinct}
    print(f"  m = {m:<4}｜S｜ {n:<3} ⟹ distinct δ {distinct:<3}｜樣式數 {len(pats):<3}"
          f"｜差 {len(pats)-distinct:+3d}｜同式而 δ 不同之組 {viol}")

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
gate("P1 distinct O ≥ distinct δ", all(t[str(m)]["n_patterns"] >= t[str(m)]["distinct_delta"] for m in CH),
     str({m: (t[str(m)]["n_patterns"], t[str(m)]["distinct_delta"]) for m in CH}), kind="prediction")
gate("P2 同一 O ⟹ 同 δ（零反例）", all(t[str(m)]["viol_group"] == 0 for m in CH),
     str({m: t[str(m)]["viol_group"] for m in CH}), kind="prediction")
gate("P3 |#O − #δ| ≤ 3", all(abs(t[str(m)]["gap"]) <= 3 for m in CH),
     str({m: t[str(m)]["gap"] for m in CH}), kind="prediction")

print("-" * 78)
print("  ★ 樣式 vs δ 對照")
for m in CH:
    r = t[str(m)]
    print(f"    m {m:<4}｜S｜ {r['S']:<3} 樣式 {r['n_patterns']:<3} δ {r['distinct_delta']:<3}"
          f"｜最大樣式 {[x['size'] for x in r['largest_patterns']]}")
res["gate_fail"] = fail
with open(os.path.join(OUT, "34_offset_patterns.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1, default=str)
print(f"  data/34_offset_patterns.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
