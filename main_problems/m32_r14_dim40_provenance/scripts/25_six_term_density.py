#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""25 — MX12：高支撐通道 vs 6 重關係（3 和相等類）密度（預言凍結 docs/24）

Q3(m)：相異 3 重多重集之和相等之【類】數（支撐 6 關係之獨立方程度）
計法：C(|S|+2,3) 個 3 和 → float 分組（1e−9）→ 組內 ℚ(ζ_m) 精確覆核
"""
import json
import os
import sys
from fractions import Fraction
from itertools import combinations_with_replacement

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_cyclo as C            # noqa: E402
import lib_full as F             # noqa: E402

OUT = os.path.join(HERE, "data")
CH = [60, 88, 90, 108, 120, 132, 176, 180, 210, 240]
HIGH = {60: 2, 88: 0, 90: 56, 108: 2, 120: 64, 132: 1, 176: 0,
        180: 17, 192: 11, 210: 38, 224: 0, 240: 3, 96: 3, 128: 0, 156: 12}
TOL = 1e-9

print("=" * 78)
print("M32/25 — 高支撐通道 vs 3 和相等類（6 重關係）")
print("=" * 78)
res = {"table": {}, "gates": []}
for m in CH:
    n = F.vsize(m)
    vecs = C.power_vectors(m)
    d = C.phi(m)
    vals = np.array([2.0 - 2.0 * np.cos(2.0 * np.pi * k / m) for k in range(1, n + 1)])
    tri = np.array([(a, b, c) for a, b, c in combinations_with_replacement(range(n), 3)])
    s3 = vals[tri[:, 0]] + vals[tri[:, 1]] + vals[tri[:, 2]]
    order = np.argsort(s3, kind="mergesort")
    s3, tri = s3[order], tri[order]
    # 分組（浮點容差）
    groups = []
    cur = [0]
    for i in range(1, s3.size):
        if s3[i] - s3[cur[-1]] <= TOL:
            cur.append(i)
        else:
            groups.append(cur)
            cur = [i]
    groups.append(cur)
    multi = [g for g in groups if len(g) > 1]
    # 組內精確覆核：只計【確實相等】之對
    gvec_cache = {}

    def gv(k):
        if k not in gvec_cache:
            gvec_cache[k] = C.gamma_vec(m, k, vecs)
        return gvec_cache[k]

    def exact_sum(idxs):
        acc = [Fraction(0)] * d
        for t in idxs:
            g = gv(t + 1)
            for j in range(d):
                acc[j] += g[j]
        return tuple(acc)

    classes = 0
    pairs6 = 0
    for g in multi:
        buckets = {}
        for i in g:
            key = exact_sum(tuple(tri[i]))
            buckets.setdefault(key, 0)
            buckets[key] += 1
        for cnt in buckets.values():
            if cnt > 1:
                classes += 1
                pairs6 += cnt * (cnt - 1) // 2
    res["table"][str(m)] = {"S": n, "three_sums": int(tri.shape[0]),
                            "float_groups_multi": len(multi),
                            "q3_classes": classes, "pairs6": pairs6,
                            "q3_over_S": classes / n, "high_pairs": HIGH.get(m)}
    print(f"  m = {m:<4} ｜S｜ {n:<3} 3和 {tri.shape[0]:<7}｜多元素組 {len(multi):<6}"
          f"⟹ 6重關係類 {classes:<6} 對 {pairs6:<7}｜Q3/|S| {classes/n:<7.3f}"
          f"｜高支撐對 {HIGH.get(m)}")

fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    res["gates"].append({"name": name, "kind": kind, "pass": bool(cond), "detail": detail})
    tag = ("  [PASS] " if kind == "machine" else ("  [預言中] " if cond else "  [預言否] "))
    print(tag + name + (f"  {detail}" if detail else ""))


t = res["table"]
gate("M1 3 和分組覆核無矛盾（每鏈 classes ≤ float 多元素組數 × 成員數）",
     all(t[str(m)]["q3_classes"] <= t[str(m)]["float_groups_multi"] * 3 for m in CH),
     str({m: (t[str(m)]["q3_classes"], t[str(m)]["float_groups_multi"]) for m in (88, 90, 120)}))

# Spearman：high/|S| vs Q3/|S|
xs = [t[str(m)]["q3_over_S"] for m in CH]
ys = [(t[str(m)]["high_pairs"] or 0) / t[str(m)]["S"] for m in CH]


def rank(v):
    s = sorted(range(len(v)), key=lambda i: v[i])
    r = [0.0] * len(v)
    i = 0
    while i < len(s):
        j = i
        while j + 1 < len(s) and v[s[j + 1]] == v[s[i]]:
            j += 1
        avg = (i + j) / 2.0 + 1.0
        for k in range(i, j + 1):
            r[s[k]] = avg
        i = j + 1
    return r


rx, ry = rank(xs), rank(ys)
mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
den = (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5
rho = num / den if den else 0.0
print(f"  Spearman ρ(Q3/|S|, 高支撐率) = {rho:+.4f}")
res["spearman"] = rho

gate("Q1 相關：ρ(Q3/|S|, 高支撐率) ≥ 0.60", rho >= 0.60, f"ρ={rho:+.4f}", kind="prediction")
med = sorted(xs)[len(xs) // 2]
gate("Q2 分離：m90／m120／m210 之 Q3/|S| > 1.5 × 中位數",
     all(t[str(m)]["q3_over_S"] > 1.5 * med for m in (90, 120, 210)),
     f"中位數 {med:.3f}｜" + str({m: round(t[str(m)]["q3_over_S"], 3) for m in (90, 120, 210)}),
     kind="prediction")

print("-" * 78)
print("  ★ 對照表")
for m in CH:
    r = t[str(m)]
    print(f"    m {m:<4} ｜S｜ {r['S']:<3} Q3/|S| {r['q3_over_S']:<7.3f}"
          f" 高支撐對 {r['high_pairs']}")
res["gate_fail"] = fail
with open(os.path.join(OUT, "25_six_term_density.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  data/25_six_term_density.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
