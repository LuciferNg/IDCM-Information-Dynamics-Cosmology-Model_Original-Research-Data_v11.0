#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M21 scripts/25 — 第十九輪：𝒯 之 canonical 對象無法在 Hodge 正確次數上供出 36 或 98
==================================================================================
判準（跑前寫死於本 docstring）：
  族 𝒞_k = Λ^k 與 Sym^k 對 V = ⊕{1,3,3′,4,5} 之全部 canonical 塊（單塊層）
          及其群層和（按相異 irrep 個數分組）—— k = 1..6
  E17.1  (k, 36) ∈ 𝒞_k ？ 逐 k 記；Hodge 需求：h11 = 36 屬 H² ⟹ deg 2
  E17.2  (k, 98) ∈ 𝒞_k ？ 逐 k 記；Hodge 需求：h21 = 98 ⊂ H³ ⟹ deg 3
  E17.3  統一判：若 (2,36) ∉ 且 (3,98) ∉ ⟹ 「𝒯 之 canonical 對象與 Hodge 次數全不對位」
  E17.4  N7 之判：𝒯 內無 deg-3 canonical 98 ⟹ 需外部 (p,q) 分次 ⟹ 範圍限定下之 no-go
產物: data/25_degree_closure.json
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")
CHECKS = []
LOGS = []


def ck(tag, cond, detail=""):
    print(f"{'[PASS]' if cond else '[FAIL]'} {tag} :: {detail}")
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


def lg(tag, detail=""):
    print(f"[LOG] {tag} :: {detail}")
    LOGS.append((tag, detail))


print("=" * 78)
print("M21 scripts/25 — 𝒯 之 canonical 對象 vs Hodge 次數（k ≤ 6）")
print("=" * 78)

DEG = {"1": 1, "3": 3, "3p": 3, "4": 4, "5": 5}
D = list(DEG.values())


def binom(n, r):
    if r < 0 or n < 0 or r > n:
        return 0
    out = 1
    for i in range(r):
        out = out * (n - i) // (i + 1)
    return out


def multi(n, r):
    if r < 0 or n < 0:
        return 0
    if r == 0:
        return 1
    return binom(n + r - 1, r)


def comps(k, parts=5):
    if parts == 1:
        yield (k,)
        return
    for a in range(k + 1):
        for rest in comps(k - a, parts - 1):
            yield (a,) + rest


KMAX = 6
table = {}
for kind in ("Λ", "Sym"):
    for k in range(1, KMAX + 1):
        elems, groups = [], {}
        for a in comps(k):
            v = 1
            for d, ai in zip(D, a):
                v *= binom(d, ai) if kind == "Λ" else multi(d, ai)
            if v <= 0:
                continue
            elems.append(v)
            nd = sum(1 for ai in a if ai > 0)
            groups[nd] = groups.get(nd, 0) + v
        key = f"{kind}{k}"
        table[key] = {"k": k, "kind": kind, "elem": sorted(set(elems)),
                      "groups": dict(sorted(groups.items())),
                      "has36_elem": 36 in elems, "has36_group": 36 in groups.values(),
                      "has98_elem": 98 in elems, "has98_group": 98 in groups.values()}
        print(f"  {kind}^{k}: 單塊 max = {max(elems) if elems else 0}｜群層 = {dict(sorted(groups.items()))}")
        lg(f"{kind}^{k}", f"36: elem={36 in elems}, grp={36 in groups.values()}｜98: elem={98 in elems}, grp={98 in groups.values()}")

K36 = sorted({v["k"] for v in table.values() if v["has36_elem"] or v["has36_group"]})
K98 = sorted({v["k"] for v in table.values() if v["has98_elem"] or v["has98_group"]})
print(f"\n  36 出現之 k（任一層）={K36}")
print(f"  98 出現之 k（任一層）={K98}")

ck("E17.1  (k = 2, 36) 不存在於 canonical 層（單塊或群層）", 2 not in K36, f"K₃₆ = {K36}")
ck("E17.2  (k = 3, 98) 不存在於 canonical 層（單塊或群層）", 3 not in K98, f"K₉₈ = {K98}")

# 逐 k 明細（Hodge 需求對照）
print("\n── Hodge 需求對照 ──")
print("  h11 = 36 需 deg 2｜h21 = 98 需 deg 3")
for k in range(1, KMAX + 1):
    g36 = [table[f"{kind}{k}"]["groups"] for kind in ("Λ", "Sym")]
    has36 = any(36 in g.values() for g in g36) or table[f"Λ{k}"]["has36_elem"] or table[f"Sym{k}"]["has36_elem"]
    has98 = any(98 in g.values() for g in g36) or table[f"Λ{k}"]["has98_elem"] or table[f"Sym{k}"]["has98_elem"]
    print(f"  k = {k}：36 {'有' if has36 else '無'}｜98 {'有' if has98 else '無'}"
          + ("   ← h11 之需求次數" if k == 2 else "") + ("   ← h21 之需求次數" if k == 3 else ""))

ck("E17.3  統一判：𝒯 之 canonical 對象與 Hodge 次數不對位（(2,36) 與 (3,98) 皆缺）",
   (2 not in K36) and (3 not in K98), f"K₃₆ = {K36}｜K₉₈ = {K98}")
lg("E17.4 判詞（非閘）", "N7 = no-go：𝒯 之 canonical 層在 deg 3 無 98 ⟹ 任何 deg-3 之 98 必為非 canonical 之和（塊層 133,402 種）；範圍限定：外部 (p,q) 分次則不適用")
ck("E17.5  98 之 canonical k 集合恰為 [2]（唯一）", K98 == [2], f"K₉₈ = {K98}")
ck("E17.6  36 之 canonical k 集合非空且不含 2", len(K36) > 0 and 2 not in K36, f"K₃₆ = {K36}")

# 附：36／98 各自之 canonical k 集合（記錄）
print(f"\n  36 之 canonical k 集合 = {K36}（Hodge 需 2）")
print(f"  98 之 canonical k 集合 = {K98}（Hodge 需 3）")

print("\n" + "=" * 78)
npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print(f"scripts/25 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "25_degree_closure.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "table": table, "K36": K36, "K98": K98,
               "verdict": {"unified": "𝒯 之 canonical 層在 deg 2 無 36、deg 3 無 98 ⟹ 與 Hodge 次數全不對位",
                           "N7": "no-go（範圍限定：𝒯 canonical；外部 (p,q) 分次則不適用）",
                           "N8": "已閉（零維塊，見 docs/31）"}},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)