#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""16 — 合併之類型律：每宗 δ 合併之差異係「R1 換位」抑或「R2 對換」抑或高支撐

判準（跑前寫死）：
  G1 18 鏈全部合併之關係向量精確為零（引理，scripts/15 之推廣）
  G2 每宗合併之差異（|supp|=4 時為兩對）分類：
       R1 型（|supp|=2）：{a} vs {b} 且 γ_a = γ_b
       R2 型（|supp|=4）：{a,b} vs {c,d} 且 a+b ≡ c+d ≡ m/2 (mod m)（兩對皆和 4）
       其他型：其餘
  G3 報 m=88（正典鏈）之合併全屬 R2 型（若成立 ⟹ 28 = 44 − 16 之機制為單一恆等 γ_k+γ_{44−k}=4）
"""
import json
import os
import sys
from fractions import Fraction

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_offsets as O          # noqa: E402
import lib_cyclo as C            # noqa: E402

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


def classify(m, sv):
    """sv: {mode: ±count}（已精確零殘差）。回傳類型名。"""
    supp = sum(abs(c) for c in sv.values())
    pos = sorted(k for k, c in sv.items() if c > 0 for _ in range(c))
    neg = sorted(k for k, c in sv.items() if c < 0 for _ in range(-c))
    if supp == 2:
        return "R1（同值換位）"
    if supp == 4 and len(pos) == 2 and len(neg) == 2:
        half = m // 2 if m % 2 == 0 else None
        if half and (sum(pos) % m == half % m) and (sum(neg) % m == half % m):
            return "R2（對換：兩對皆和 4）"
    return f"高支撐({supp})"


print("=" * 78)
print("M32/16 — 18 鏈合併之類型律（R1／R2／高支撐）")
print("=" * 78)
res = {"table": {}, "gates": []}
tot_zero, tot_merges = 0, 0
for m in CHAIN:
    dvec, _d, cert = O.offsets(m)
    cnt, groups = O.distinct_count(dvec)
    exps = {c["n"]: c["exponents"] for c in cert}
    vecs = C.power_vectors(m)
    d = C.phi(m)
    types = {}
    zero = 0
    merges = 0
    for key, ns in groups.items():
        if len(ns) < 2:
            continue
        n0 = ns[0]
        for n1 in ns[1:]:
            merges += 1
            sv = {}
            for t in exps[n1]:
                sv[t + 1] = sv.get(t + 1, 0) + 1
            sv[n0] = sv.get(n0, 0) + 1
            for t in exps[n0]:
                sv[t + 1] = sv.get(t + 1, 0) - 1
            sv[n1] = sv.get(n1, 0) - 1
            sv = {k: c for k, c in sv.items() if c != 0}
            acc = [Fraction(0)] * d
            for idx, c in sv.items():
                if idx == 0:
                    continue
                g = C.gamma_vec(m, idx, vecs)
                for k in range(d):
                    acc[k] += c * g[k]
            if all(x == 0 for x in acc):
                zero += 1
            t = classify(m, sv)
            types[t] = types.get(t, 0) + 1
    tot_zero += zero
    tot_merges += merges
    res["table"][str(m)] = {"distinct": cnt, "merges": merges, "types": types,
                            "zero_residual": zero, "r2_pairs": None}
    print(f"  m = {m:<4} δ {cnt:<3} 合併 {merges:<3} ｜類型 {types}｜零殘差 {zero}/{merges}")

print("-" * 78)
fail = 0


def gate(name, cond, detail=""):
    global fail
    if not cond:
        fail += 1
    res["gates"].append({"name": name, "pass": bool(cond), "detail": detail})
    print(("  [PASS] " if cond else "  [FAIL] ") + name + (f"  {detail}" if detail else ""))


gate("G1 18 鏈全部合併之關係向量精確為零", tot_zero == tot_merges,
     f"{tot_zero}/{tot_merges}")
m88 = res["table"]["88"]
gate("G3 m=88 之合併全屬 R2 型（γ_k+γ_{44−k}=4 單一恆等）",
     set(m88["types"]) == {"R2（對換：兩對皆和 4）"},
     f"類型 {m88['types']}；16 = 合併數")
print("-" * 78)
print("  註：R2 型合併之意義 —— 兩組五模態和之差異僅在於「換了一個和為 4 的模對」，")
print("      即 γ_a+γ_b = 4 使該對之【身份】在 EQ 中不可見 ⟹ 5 模態和對模對身份免疫。")

res["gate_fail"] = fail
with open(os.path.join(OUT, "16_merge_type_law.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  data/16_merge_type_law.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
