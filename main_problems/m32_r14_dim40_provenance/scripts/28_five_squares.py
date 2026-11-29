#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""28 — argmin 是否由「n² 之五平方分解」決定？（預言凍結 docs/27）

P1 多數 n 之 Σ_{E_n} k² = n²（≥ 50%）
P2 |Σk² − n²|/n² 之中位數 ≤ 1e−3
P3 Σk² > n² 之宗數 > Σk² < n²
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_full as F             # noqa: E402

OUT = os.path.join(HERE, "data")
CH = [88, 90, 120, 176, 180, 240]
KNOWN = {88: 28, 90: 23, 120: 33, 176: 57, 180: 56, 240: 75}

print("=" * 78)
print("M32/28 — argmin vs n² 之五平方分解")
print("=" * 78)
res = {"table": {}}
for m in CH:
    n, deltas, argmins, sec = F.delta_argmins(m)
    distinct = len(set(deltas))
    exact = 0
    above = 0
    below = 0
    rels = []
    rows = []
    for k in range(1, n + 1):
        E = [int(t) + 1 for t in argmins[k - 1]]
        s2 = sum(x * x for x in E)
        d2 = s2 - k * k
        rels.append(abs(d2) / (k * k))
        if d2 == 0:
            exact += 1
        elif d2 > 0:
            above += 1
        else:
            below += 1
        if k <= 8 or d2 == 0:
            rows.append({"n": k, "E": E, "sum_sq": s2, "n_sq": k * k, "diff": d2})
    rels.sort()
    med = rels[len(rels) // 2]
    res["table"][str(m)] = {"S": n, "distinct": distinct, "exact": exact,
                            "above": above, "below": below, "median_rel": med,
                            "exact_frac": exact / n, "samples": rows[:12]}
    print(f"  m = {m:<4}｜S｜ {n:<3} ⟹ Σk²=n² 精確 {exact:>3}/{n}（{exact/n:.3f}）"
          f"｜>n² {above:>3}｜<n² {below:>3}｜|差|/n² 中位 {med:.2e}")
    print(f"      樣本（n≤8）：{[ (r['n'], r['E'], r['diff']) for r in rows[:8] ]}")

print("-" * 78)
fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    res["gates"] = res.get("gates", [])
    res["gates"].append({"name": name, "kind": kind, "pass": bool(cond), "detail": detail})
    tag = ("  [PASS] " if kind == "machine" else ("  [預言中] " if cond else "  [預言否] "))
    print(tag + name + (f"  {detail}" if detail else ""))


t = res["table"]
gate("M1 δ 復現（88⟹28、90⟹23、120⟹33、176⟹57、180⟹56、240⟹75）",
     all(t[str(m)]["distinct"] == KNOWN[m] for m in CH),
     str({m: t[str(m)]["distinct"] for m in CH}))
gate("P1 Σk² = n² 之比例 ≥ 50%（各鏈）",
     all(t[str(m)]["exact_frac"] >= 0.50 for m in CH),
     str({m: round(t[str(m)]["exact_frac"], 3) for m in CH}), kind="prediction")
gate("P2 |差|/n² 中位數 ≤ 1e−3（各鏈）",
     all(t[str(m)]["median_rel"] <= 1e-3 for m in CH),
     str({m: f"{t[str(m)]['median_rel']:.2e}" for m in CH}), kind="prediction")
gate("P3 Σk² > n² 之宗數 > Σk² < n²（各鏈）",
     all(t[str(m)]["above"] > t[str(m)]["below"] for m in CH),
     str({m: (t[str(m)]["above"], t[str(m)]["below"]) for m in CH}), kind="prediction")

print("-" * 78)
print("  ★ 五平方分解命中表")
for m in CH:
    r = t[str(m)]
    print(f"    m {m:<4}｜S｜ {r['S']:<3} 精確 {r['exact']:>3}（{r['exact_frac']:.3f}）"
          f" >n² {r['above']:>3} <n² {r['below']:>3}")
res["gate_fail"] = fail
with open(os.path.join(OUT, "28_five_squares.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  data/28_five_squares.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
