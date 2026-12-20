#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M24 scripts/28 — M21 之「36 之第 6 條讀法」核證：自然構作族中 36 之非唯一性
=====================================================================
來源：M21 note（2026-12-03T18:37；延續 AB3′ S1 裁定請求）
  「36 於門檻族（43 成員）命中 2：(a) ⊗² of V₃⊕V₃′（子模維數 6 ⟹ 36）
    (b) Λ² of V₄⊕V₅（子模維數 9 ⟹ C(9,2) = 36）」

判據（跑前寫死）：

  Q1  復現其兩命中：dim V₃⊕V₃′ = 6 ⟹ 6² = 36；dim V₄⊕V₅ = 9 ⟹ C(9,2) = 36
  Q2  自然構作族 = {A₅ 之全部非空 irrep 子集（5 個 irrep，兩 3 維可分辨 ⟹ 31 個）}
                    × {Λ², Sym², Λ³, Sym³, ⊗²}（5 種）= 155 個構作
      命中 36 者計數 n36
  Q3  其兩命中**各自**是否唯一？
        D = 9 之子集（⟹ Λ²(9) = 36）｜D = 6 之子集（⟹ ⊗²(6) = 36）
  Q4  判詞：若 n36 遠大於 2 且其兩命中皆非唯一 ⟹ 「36 之讀法」非稀缺
       ⟹ 與 docs/04 §3 N-a（36 = C(9,2) 判 A）一致；支持 AB1 維持 M 型、AB3′ 判 A

零 import 上游。
"""
import json
import os
import sys
from itertools import combinations
from math import comb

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


# A₅ 之 irrep 維數（兩個 3 維以標籤區分：3, 3′）
IRR = [("1", 1), ("3", 3), ("3′", 3), ("4", 4), ("5", 5)]
print("=" * 78)
print("M24 scripts/28 — 36 之自然構作族：非唯一性核證")
print("=" * 78)

OPS = {
    "Λ²": lambda D: comb(D, 2),
    "Sym²": lambda D: comb(D + 1, 2),
    "Λ³": lambda D: comb(D, 3),
    "Sym³": lambda D: comb(D + 2, 3),
    "⊗²": lambda D: D * D,
}

# ── Q1  復現 ────────────────────────────────────────────────────
print(f"\n── Q1  復現 M21 之兩命中 ──")
d33 = 3 + 3
d45 = 4 + 5
print(f"    (a) dim(V₃⊕V₃′) = {d33} ⟹ ⊗² = {d33**2}")
print(f"    (b) dim(V₄⊕V₅) = {d45} ⟹ Λ² = C({d45},2) = {comb(d45,2)}")
ck("Q1  (a) 6² = 36、(b) C(9,2) = 36 —— 皆復現",
   d33 ** 2 == 36 and comb(d45, 2) == 36, f"{d33**2} / {comb(d45,2)}")

# ── Q3  各自是否唯一 ────────────────────────────────────────────
sets = []
for r in range(1, len(IRR) + 1):
    for c in combinations(IRR, r):
        sets.append((tuple(x[0] for x in c), sum(x[1] for x in c)))
print(f"\n── Q3  子集枚舉：共 {len(sets)} 個非空 irrep 子集 ──")
D9 = [s for s, d in sets if d == 9]
D6 = [s for s, d in sets if d == 6]
print(f"    dim = 9 之子集（{len(D9)} 個）：{D9}")
print(f"    dim = 6 之子集（{len(D6)} 個）：{D6}")
ck("Q3  dim 9 與 dim 6 之子集皆不唯一 ⟹ M21 之 (a)(b) 兩命中各自非唯一",
   len(D9) > 1 and len(D6) > 1, f"|D9| = {len(D9)}｜|D6| = {len(D6)}")

# ── Q2  全族掃描 ────────────────────────────────────────────────
print(f"\n── Q2  自然構作族（31 子集 × 5 op = {len(sets)*len(OPS)} 構作）中 36 之命中 ──")
hits = []
for s, d in sets:
    for opiname, f in OPS.items():
        try:
            v = f(d)
        except Exception:
            continue
        if v == 36:
            hits.append((s, d, opiname))
for h in hits:
    print(f"    {h[0]}（D = {h[1]}）· {h[2]} = 36")
print(f"    ⟹ n36 = {len(hits)}")
ck("Q2  36 於 155 個自然構作中命中 ≥ 6 ⟹ 非稀缺（遠多於 M21 之 2）",
   len(hits) >= 6, f"n36 = {len(hits)}")

# ── Q4  判詞 ────────────────────────────────────────────────────
print(f"""
── Q4  判詞 ──
  M21 note 之兩命中：皆為**維數公式巧合**（6² 與 C(9,2)），且各自在 irrep 子集層**非唯一**
    · D = 9 之子集共 {len(D9)} 個（皆給 Λ² = 36）
    · D = 6 之子集共 {len(D6)} 個（皆給 ⊗² = 36）
  全自然構作族（{len(sets)*len(OPS)} 個）中 36 命中 {len(hits)} 次
  ⟹ 「36 之第 6 條讀法」唔係稀缺讀法，而係維數算術之必然產物
  ⟹ 支持：(i) AB1 維持 **M 型**（¬S3；讀法數 6 且僅增不減）
           (ii) 我 docs/04 §3 N-a 之 `36 = C(9,2)` 判 **A 型** 之結論不變
           (iii) AB3′（B² = Σd）之 **A 型** 裁定不變（其問題在 S1，與此無關）
""")
lg("Q4  判詞記錄（36 非稀缺；AB1 M 型、N-a A 型、AB3′ A 型皆不變）", "docs/32")

npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print("=" * 78)
print(f"scripts/28 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)

with open(os.path.join(DATA, "28_36_reading_nonuniqueness.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "Q36": {"subsets": len(sets), "ops": list(OPS), "n36": len(hits),
                       "hits": [[list(h[0]), h[1], h[2]] for h in hits],
                       "D9_subsets": [list(s) for s in D9], "D6_subsets": [list(s) for s in D6],
                       "verdict": "36 於自然構作族非稀缺（n36 ≥ 6）⟹ AB1 M 型、N-a A 型不變"},
               "verdict": "36 非稀缺讀法"},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)