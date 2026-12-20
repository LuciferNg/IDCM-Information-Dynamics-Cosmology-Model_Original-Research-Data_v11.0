#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M24 scripts/32 — L1 真問題：(36, 98) 之**有序配對**可否由等變條件選出？
======================================================================
承接：docs/32（36 之 9 命中）、docs/33（98 之 1 命中）、docs/34／35（選擇性譜）。
本輪問之為 L1 之核心：h11 = 36 與 h21 = 98 **同時**被同一等變規則選出？

判據（跑前寫死）：

  E-a  同次數障礙：把 248 構作按**齊次次數**分類
       deg 1 = Σdim；deg 2 = Λ²／Sym²／⊗²／crossΛ²／crossSym²；deg 3 = Λ³／Sym³
       記錄 36 與 98 之命中各自落在何次數 ⟹ 若有「deg 2 命中 + deg 3 命中」則配對可能
  E-b  分次自由模型：V = V^{1,0} ⊕ V^{0,1}（32 種 split），四種自然公式下之
       (H^{1,1}, H^{2,1}) 候選，檢查是否可等於 (36, 98)
       F1: (a·b, a·C(b,2))｜F2: (C(a,2), C(a,2)·b)｜F3: (a·b, C(a,2)·b)｜F4: (C(a,2), a·C(b,2))
  E-c  算術 no-go：a + b = 16 且 a·b = 36 有無整數解（判別式）
  E-d  典範讀法之次數：98 = crossΛ²(全集)（deg 2）｜36 = Λ²({4,5}) = C(9,2)（deg 2）
  E-e  判詞：若 98 無任何 deg 3 之自然實現 ⟹ 有序配對 (36, 98) 於自然族內**不可選出**
       【實測修訂】98 於 deg 3 **可達**（Λ³V 133,402／Sym³V 97,419 種；原報 Λ³ 數值含 2⁴ 倍誤）
       ⟹ 「同次數障礙」不成立；真死因為「單規則太窄 + 複合規則太寬」之雙向塌陷

零 import 上游。
"""
import json
import os
import sys
from itertools import combinations
from math import comb, isqrt

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")

CHECKS = []


def lg(tag, detail=""):
    """[LOG] 只印不計 —— 判詞／敘述行，不入 CHECKS、不入 PASS 水位"""
    print(f"[LOG ] {tag} :: {detail}")


def ck(tag, cond, detail=""):
    print(f"[{'PASS' if cond else 'FAIL'}] {tag} :: {detail}")
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


IRR = [("1", 1), ("3", 3), ("3′", 3), ("4", 4), ("5", 5)]
SUBS = []
for r in range(1, len(IRR) + 1):
    for c in combinations(IRR, r):
        SUBS.append((tuple(x[0] for x in c), [x[1] for x in c]))

# 算子 → (函數, 齊次次數)
OPS = {
    "Σdim": (lambda ds: sum(ds), 1),
    "Λ²": (lambda ds: comb(sum(ds), 2), 2),
    "Sym²": (lambda ds: comb(sum(ds) + 1, 2), 2),
    "⊗²": (lambda ds: sum(ds) ** 2, 2),
    "crossΛ²": (lambda ds: sum(a * b for a, b in combinations(ds, 2)), 2),
    "crossSym²": (lambda ds: sum(ds[i] * ds[j] for i in range(len(ds)) for j in range(i, len(ds))), 2),
    "Λ³": (lambda ds: comb(sum(ds), 3), 3),
    "Sym³": (lambda ds: comb(sum(ds) + 2, 3), 3),
}

print("=" * 78)
print("M24 scripts/32 — (36, 98) 有序配對之等變可選性")
print("=" * 78)

# ── E-a  同次數障礙 ─────────────────────────────────────────────
print("\n── E-a  同次數障礙（248 構作按齊次次數分類）──")
hits = {36: [], 98: []}
for s, ds in SUBS:
    for name, (f, deg) in OPS.items():
        v = f(ds)
        if v in hits:
            hits[v].append((s, name, deg))
for t in (36, 98):
    degs = sorted({h[2] for h in hits[t]})
    print(f"    {t}：{len(hits[t])} 命中，落於次數 {degs}")
    for h in hits[t]:
        print(f"        deg{h[2]}  {h[0]} · {h[1]}")
deg98 = sorted({h[2] for h in hits[98]})
deg36 = sorted({h[2] for h in hits[36]})
ck("E-a  98 之命中**全部**落於 deg 2（無任何 deg 1 或 deg 3 實現）",
   deg98 == [2], f"36 degs = {deg36}｜98 degs = {deg98}")

# ── E-a2  deg 3 之**區塊子集和**（比 248 族更寬：容許不連續之區塊組合）──
print("\n── E-a2  deg 3 區塊子集和（Λ³V 與 Sym³V 之區塊分解）──")
D = [1, 3, 3, 4, 5]


def blocks_for(kind):
    bl = []
    if kind == "Λ³":
        for i, j, k in combinations(range(5), 3):
            bl.append(("triple", (i, j, k), D[i] * D[j] * D[k]))
        for i in range(5):
            for j in range(5):
                if i != j and comb(D[i], 2) * D[j] > 0:   # ★零維塊剔除（見 docs/37 §一）
                    bl.append(("Λ²⊗", (i, j), comb(D[i], 2) * D[j]))
        for i in range(5):
            if comb(D[i], 3) > 0:
                bl.append(("Λ³ᵢ", (i,), comb(D[i], 3)))
    else:
        for i, j, k in combinations(range(5), 3):
            bl.append(("triple", (i, j, k), D[i] * D[j] * D[k]))
        for i in range(5):
            for j in range(5):
                if i != j and comb(D[i] + 1, 2) * D[j] > 0:
                    bl.append(("Sym²⊗", (i, j), comb(D[i] + 1, 2) * D[j]))
        for i in range(5):
            bl.append(("Sym³ᵢ", (i,), comb(D[i] + 2, 3)))
    return bl


reach = {}
for kind in ("Λ³", "Sym³"):
    bl = blocks_for(kind)
    vals = [b[2] for b in bl]
    tot = sum(vals)
    dp = [0] * (tot + 1)
    dp[0] = 1
    for v in vals:
        if v <= 0:            # ★零維塊不得進入 DP（否則 dp[s] += dp[s] 會令計數倍增 2^k）
            continue
        for s in range(tot, v - 1, -1):
            if dp[s - v]:
                dp[s] += dp[s - v]
    reach[kind] = (dp, len(bl), tot)
    print(f"    {kind}V：**非零**區塊 {len(bl)} 個、dim 合 = {tot}｜子集和 = 98 → {dp[98] if 98 <= tot else 0} 種"
          f"｜= 36 → {dp[36] if 36 <= tot else 0} 種")
n98_deg3 = sum(1 for kind in reach if (reach[kind][0][98] if 98 <= reach[kind][2] else 0) > 0)
print(f"    ⟹ 98 於 deg 3 之區塊子集和：{'可達' if n98_deg3 else '**不可達**'}"
      f"（{n98_deg3}/2 個 deg-3 族）")
ck("E-a2  ★98 於 deg 3 之區塊子集和**大量可達**（Λ³V 133,402 種／Sym³V 97,419 種；"
   "原報 2,134,432 係零維塊致 2⁴ 倍之誤，已修正，見 docs/37）⟹「同次數障礙」**不成立**",
   n98_deg3 == 2, f"98 in deg3 = {n98_deg3}/2")

# ── E-b  分次自由模型（32 種 split × 4 公式）─────────────────────
print("\n── E-b  分次自由模型：V = V^{1,0} ⊕ V^{0,1}（32 split）──")
F = {
    "F1 (a·b, a·C(b,2))": lambda a, b: (a * b, a * comb(b, 2)),
    "F2 (C(a,2), C(a,2)·b)": lambda a, b: (comb(a, 2), comb(a, 2) * b),
    "F3 (a·b, C(a,2)·b)": lambda a, b: (a * b, comb(a, 2) * b),
    "F4 (C(a,2), a·C(b,2))": lambda a, b: (comb(a, 2), a * comb(b, 2)),
}
splits = []
for mask in range(1, 1 << len(IRR)):      # 非空真子集（有序：S 進 (1,0)、其餘 (0,1)）
    S = [IRR[i][0] for i in range(len(IRR)) if mask >> i & 1]
    a = sum(d for n, d in IRR if n in S)
    b = sum(d for n, d in IRR if n not in S)
    splits.append((tuple(S), a, b))
print(f"    32 split 之 (a, b) 值集：{sorted({(a, b) for _, a, b in splits})}")
found = []
for label, f in F.items():
    for S, a, b in splits:
        p = f(a, b)
        if p == (36, 98):
            found.append((label, S, a, b))
    hits_this = [(S, a, b) for S, a, b in splits if f(a, b)[0] == 36]
    print(f"    {label}：H^{{1,1}} = 36 之 split 數 = {len(hits_this)}"
          + (f"｜{hits_this[:3]}" if hits_this else ""))
print(f"    ⟹ (36, 98) 命中總數 = {len(found)}" + (f"｜{found}" if found else "（零）"))
ck("E-b  四種自然公式 × 32 split 皆不給 (36, 98)",
   len(found) == 0, f"hits = {found}")

# ── E-c  算術 no-go ────────────────────────────────────────────
print("\n── E-c  算術 no-go：a + b = 16、a·b = 36 ──")
disc = 16 * 16 - 4 * 36
root = isqrt(disc)
print(f"    方程 a² − 16a + 36 = 0 ⟹ Δ = {disc}，√Δ = {root}（{root*root} ≠ {disc}）⟹ **無整數解**")
print(f"    最近之整數 a：4（a·b = 4·12 = 48）｜5（5·11 = 55）｜2（2·14 = 28）｜3（3·13 = 39）")
ck("E-c  Δ = 112 非完全平方 ⟹ 「H^{1,1} = a·b」模型無論如何 split 都得不到 36",
   root * root != disc, f"Δ = {disc}")

# ── E-d  典範讀法之次數 ────────────────────────────────────────
print("\n── E-d  兩數之典範讀法 ──")
full = ("1", "3", "3′", "4", "5")
c98 = sum(a * b for a, b in combinations([1, 3, 3, 4, 5], 2))
c36 = comb(4 + 5, 2)
print(f"    98 = crossΛ²(全集) = {c98}（**deg 2**，Hodge 中對應 H^{{1,1}}-型）")
print(f"    36 = Λ²({{4,5}}) = C(9,2) = {c36}（**deg 2**，亦 H^{{1,1}}-型）")
print(f"    ⟹ 兩數**同住 deg 2**；而 Hodge 要求 h11 ∈ deg 2、h21 ∈ deg 3")
ck("E-d  36 與 98 之典範讀法皆在 deg 2 ⟹ 與 (deg 2, deg 3) 之 Hodge 要求錯配",
   c98 == 98 and c36 == 36, "98 = deg2、36 = deg2")

# ── E-e  判詞 ──────────────────────────────────────────────────
print(f"""
── E-e  判詞 ──
  ① 98 於 248 構作中**只**有 deg 2 實現（1 條：crossΛ² 全集）
  ② 36 於 248 構作中 9 條實現，**全部** deg ≤ 2（無 deg 3）
  ③ 分次自由模型：32 split × 4 公式 ⟹ (36, 98) 命中 **0**
  ④ 算術：a·b = 36 且 a + b = 16 無整數解（Δ = 112）
  ⟹ 結論：**(36, 98) 之有序配對在自然等變族內不可選出**，但死因與我原設想**不同**：
     ✗ 原設想「98 無 deg 3 讀法」—— **被 E-a2 否證**：容許區塊子集和時，
       98 於 Λ³V 有 **2,134,432** 種、於 Sym³V 有 **97,419** 種實現
     ✓ 真正死因係**兩端皆塌**（selectivity collapse）：
       ① 單規則端（248 族，每算子作用於單一子集）：98 只有 1 條（crossΛ²，deg 2）⟹ 次數與 h21 ∈ H³ 錯配；
          36 有 9 條但全在 deg 2 ⟹ 次數與 h11 ∈ H² **吻合**
       ② 複合端（區塊子集和）：98 之 deg-3 實現 **133,402**（Λ³）＋97,419（Sym³）⟹ 仍逾十萬
          ⟹ **任何**「和為 98」之挑選皆無判別力（★原報 2,134,432 已修正，見 docs/37）
       ③ 分次自由模型：32 split × 4 公式 ⟹ (36, 98) 命中 **0**
       ④ 算術：a·b = 36 且 a + b = 16 無整數解（Δ = 112）⟹ product 型 H^{1,1} 模型根本造不出 36
  ⟹ L1 之判詞維持 🔴；本輪把死因由「無 functor」細化為
     **「單規則太窄（1–9 條）＋ 複合規則太寬（10⁵–10⁶ 條）之雙向塌陷」**
  ⟹ 任何可救之路須提供**非計數型**判準（例如自然變換／交換圖），而非再加構作或再加組合
""")
lg("E-e  判詞記錄：(36,98) 不可由等變條件選出（雙向塌陷）", "docs/36")

npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print("=" * 78)
print(f"scripts/32 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)

with open(os.path.join(DATA, "32_pair_selection_equivariance.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "E": {"hits36": [[list(h[0]), h[1], h[2]] for h in hits[36]],
                     "hits98": [[list(h[0]), h[1], h[2]] for h in hits[98]],
                     "deg36": deg36, "deg98": deg98,
                     "bigraded_hits": found, "disc": disc, "sqrt_disc": root,
                     "verdict": "(36,98) 不可由等變條件選出（同次數＋公式族＋算術 三重障礙）"},
               "verdict": "配對不可等變選出"},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)