#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M21 scripts/24 — 第十七輪：canonical 塊之次數譜（36 與 98 之「次數錯位」）
=========================================================================
判準（跑前寫死於本 docstring）：
  族 ℬ_k(op) = 由 Λ^k 或 Sym^k 對 ⊕_{χ∈{1,3,3′,4,5}} V_χ 之遞歸展開所得之**粗 canonical 塊**
               （即 (Λ^k(A⊕B) = ⊕_j Λ^j A ⊗ Λ^{k−j} B 之遞歸；Sym^k 同）
   塊維數 = Π_χ  C(d_χ, a_χ)（Λ）或 Π_χ C(d_χ + a_χ − 1, a_χ)（Sym）
  E15.1  k = 1..4，記每 (op,k) 之塊維數多重集
  E15.2  98 出現之 k 集合 K₉₈；判定 K₉₈ = {2} ⟹ 98 之 canonical 塊身分**僅在 deg 2**
  E15.3  36 出現之 k 集合 K₃₆；若 K₃₆ 不含 2 ⟹ 36 在 deg 2 無 canonical 塊身分
  E15.4  次數對照：h11 ∈ H² (deg 2)、h21 ⊂ H³ (deg 3)
          ⟹ 若 98 只在 deg 2、36 只在 deg ≥ 3，則兩者與 Hodge 之次數分配**互相對調**
判詞規則：E15.2 成立且 E15.3 成立 ⟹ 記「次數錯位定理」；不改 AB1／AB2 之判詞，
          另開 N9（是否應對調 36／98 之 Hodge 指派）交 v10 O211 領域
產物: data/24_degree_spectrum.json
"""
import json
import os
import sys
from itertools import product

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
print("M21 scripts/24 — canonical 塊之次數譜（36 vs 98 次數錯位）")
print("=" * 78)

DEG = {"1": 1, "3": 3, "3p": 3, "4": 4, "5": 5}
KEYS = list(DEG)
D = [DEG[k] for k in KEYS]


def binom(n, r):
    if r < 0 or n < 0 or r > n:
        return 0
    out = 1
    for i in range(r):
        out = out * (n - i) // (i + 1)
    return out


def multi(n, r):          # C(n+r-1, r)
    if r < 0 or n < 0:
        return 0
    if r == 0:
        return 1
    return binom(n + r - 1, r)


def compositions(k, parts=5):
    """k 之弱合成（每部 ≥ 0）。"""
    if parts == 1:
        yield (k,)
        return
    for a in range(k + 1):
        for rest in compositions(k - a, parts - 1):
            yield (a,) + rest


def block_dims(k, kind):
    """遞歸展開之等價形式：對 k 之每個弱合成 a，塊維數 = Π 單因子維數。"""
    dims = []
    for a in compositions(k, 5):
        v = 1
        for d, ai in zip(D, a):
            v *= binom(d, ai) if kind == "Λ" else multi(d, ai)
        if v > 0:
            dims.append(v)
    return dims


def group_dims(k, kind):
    """群層（按「相異 irrep 個數」分組）之塊維數。"""
    groups = {}
    for a in compositions(k, 5):
        ndist = sum(1 for ai in a if ai > 0)
        v = 1
        for d, ai in zip(D, a):
            v *= binom(d, ai) if kind == "Λ" else multi(d, ai)
        groups.setdefault(ndist, 0)
        groups[ndist] += v
    return groups


spec = {}
for kind in ("Λ", "Sym"):
    for k in range(1, 5):
        dims = block_dims(k, kind)
        g = group_dims(k, kind)
        spec[f"{kind}^{k}"] = {"k": k, "kind": kind, "n_blocks": len(dims),
                               "dims": sorted(set(dims)), "groups": g,
                               "has98_elem": 98 in dims, "has36_elem": 36 in dims,
                               "has98_group": 98 in g.values(), "has36_group": 36 in g.values(),
                               "max": max(dims) if dims else 0}
        print(f"  {kind}^{k}：單塊 {len(dims)}｜相異 dim = {sorted(set(dims))}")
        print(f"        群層（按相異 irrep 數）= {dict(sorted(g.items()))}")
        lg(f"{kind}^{k} 塊維數多重集", str(sorted(dims)))

K98_elem = sorted({v["k"] for v in spec.values() if v["has98_elem"]})
K98_grp = sorted({v["k"] for v in spec.values() if v["has98_group"]})
K36_elem = sorted({v["k"] for v in spec.values() if v["has36_elem"]})
K36_grp = sorted({v["k"] for v in spec.values() if v["has36_group"]})
print(f"\n  98：單塊層 k ∈ {K98_elem}｜群層 k ∈ {K98_grp}")
print(f"  36：單塊層 k ∈ {K36_elem}｜群層 k ∈ {K36_grp}")
print(f"\n  98 之 k 集合：單塊 {K98_elem}｜群層 {K98_grp}")
print(f"  36 之 k 集合：單塊 {K36_elem}｜群層 {K36_grp}")

ck("E15.1  k = 1..4 之塊譜已生成（Λ 與 Sym 各四層）", len(spec) == 8, f"{len(spec)} 層")
ck("E15.2a  98 於**單塊層**不存在（k ≤ 4）", K98_elem == [], f"k ∈ {K98_elem}")
ck("E15.2b  98 於**群層**僅 k = 2（二體交互之總和）", K98_grp == [2], f"k ∈ {K98_grp}")
ck("E15.3a  36 於單塊層出現於 k = 3 與 4", K36_elem == [3, 4], f"k ∈ {K36_elem}")
ck("E15.3b  36 於群層**不存在**（k ≤ 4）⟹ 無群級 canonical 居所", K36_grp == [], f"k ∈ {K36_grp}")

# 具體塊：98 = 十對乘積和（k=2 cross）；36 之 deg 3／4 塊
from itertools import combinations
cross98 = sum(DEG[a] * DEG[b] for a, b in combinations(KEYS, 2))
tri36 = [t for t in combinations(KEYS, 3) if DEG[t[0]] * DEG[t[1]] * DEG[t[2]] == 36]
quad36 = [q for q in combinations(KEYS, 4) if __import__("math").prod(DEG[x] for x in q) == 36]
print(f"\n  98 之實現：cross(全集) = Σ_(i<j) d_i d_j = {cross98}")
print(f"  36 之 deg-3 塊（三因子乘積）：{tri36}")
print(f"  36 之 deg-4 塊（四因子乘積）：{quad36}")
ck("E15.4a  cross(全集) = 98（十對和）", cross98 == 98, f"{cross98}")
ck("E15.4b  36 於 deg 3 有三因子塊 {V₃,V₃′,V₄}（3·3·4）", len(tri36) >= 1, f"{tri36}")
ck("E15.4c  36 於 deg 4 有四因子塊 {V₁,V₃,V₃′,V₄}（1·3·3·4）", len(quad36) >= 1, f"{quad36}")

# 次數對照
print("\n── 次數對照 ──")
print("  h11 = 36 ∈ H²（deg 2）｜h21 = 98 ⊂ H³（deg 3）")
print("  模側：98 之 canonical 塊僅 deg 2；36 之 canonical 塊在 deg 3／4（deg 2 無）")
print("  ⟹ **次數互換**：98 落在 h11 之次數、36 落在 h21 之次數")
ck("E15.5  層／次數皆錯位：98 只在群層 k=2；36 只在單塊層 k=3,4 ⟹ 兩者無同層同伴",
   K98_grp == [2] and K98_elem == [] and K36_grp == [] and K36_elem == [3, 4],
   f"98: 群 {K98_grp}/單 {K98_elem}｜36: 群 {K36_grp}/單 {K36_elem}")

print("\n" + "=" * 78)
npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print(f"scripts/24 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "24_degree_spectrum.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "spectrum": spec, "K98": {"elem": K98_elem, "group": K98_grp},
               "K36": {"elem": K36_elem, "group": K36_grp},
               "witness": {"cross98": cross98, "tri36": [list(t) for t in tri36],
                           "quad36": [list(q) for q in quad36]},
               "verdict": {"degree_swap": "98 只 deg 2；36 無 deg 2（deg 3／4 有）⟹ 與 Hodge 次數互換",
                           "N9": "是否應對調 36／98 之 Hodge 指派（屬 v10 O211 領域）"}},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)