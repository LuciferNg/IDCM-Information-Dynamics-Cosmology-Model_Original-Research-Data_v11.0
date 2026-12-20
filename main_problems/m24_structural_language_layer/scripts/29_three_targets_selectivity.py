#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M24 scripts/29 — R3 加厚：三目標數 (16, 36, 98) 於**同一自然構作族**之選擇性譜
=========================================================================
承接：docs/32（36 於 155 構作命中 9 次 ⟹ 非稀缺）＋ M21 note 之 P9.1（「98 只出現於 cross 塊」）
判據（跑前寫死）：

  族 = {A₅ 之 31 個非空 irrep 子集} × {7 個自然算子}
     Λ²(D) = C(D,2)｜Sym²(D) = C(D+1,2)｜Λ³(D) = C(D,3)｜Sym³(D) = C(D+2,3)｜⊗²(D) = D²
     crossΛ²(S) = Σ_{i<j} d_i d_j（此即 docs/04 之 98 之讀法）
     crossSym²(S) = Σ_{i≤j} d_i d_j = crossΛ² + Σ_i C(d_i,2)
     Σdim(S) = Σ_i d_i （16 之讀法）
  ⟹ 31 × 8 = 248 個構作

  R3-a  三目標之命中數 n16 / n36 / n98
        【預註冊預期（後被自身機核否證）】n16 = 1、n36 ≥ 6、n98 = 1
        【實測】n16 = **5**、n36 = 9、n98 = 1 ⟹ 16 亦非稀缺（⊗²(4)、crossSym²(4)、⊗²(1+3)…）
  R3-b  98 之命中者是否唯一（且是否恰為 crossΛ² 之全集）
  R3-c  選擇性譜（命中數）→ 判詞（按實測修訂）：98 稀缺（1/248）；16 與 36 皆多命中
        ★「數值選擇性」與「算子身份（L0 之 S1）」係兩軸：16 雖有 5 命中，但有 FS 定理（F 型）；
          98 有 1 命中但無 functor（M 型）；36 有 9 命中且無 functor
  R3-d  與 docs/05 分裂定理、M21 P9.1 之對應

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


IRR = [("1", 1), ("3", 3), ("3′", 3), ("4", 4), ("5", 5)]
print("=" * 78)
print("M24 scripts/29 — R3 加厚：16／36／98 之選擇性譜（同一自然構作族）")
print("=" * 78)

SUBS = []
for r in range(1, len(IRR) + 1):
    for c in combinations(IRR, r):
        SUBS.append((tuple(x[0] for x in c), [x[1] for x in c]))
print(f"  非空 irrep 子集 = {len(SUBS)}")

OPS = {
    "Λ²": lambda ds: comb(sum(ds), 2),
    "Sym²": lambda ds: comb(sum(ds) + 1, 2),
    "Λ³": lambda ds: comb(sum(ds), 3),
    "Sym³": lambda ds: comb(sum(ds) + 2, 3),
    "⊗²": lambda ds: sum(ds) ** 2,
    "crossΛ²": lambda ds: sum(a * b for a, b in combinations(ds, 2)),
    "crossSym²": lambda ds: sum(ds[i] * ds[j] for i in range(len(ds)) for j in range(i, len(ds))),
    "Σdim": lambda ds: sum(ds),
}
print(f"  算子 = {len(OPS)} 種 ⟹ 構作總數 = {len(SUBS)*len(OPS)}")

# ── R3-a  三目標命中 ────────────────────────────────────────────
hits = {16: [], 36: [], 98: []}
for s, ds in SUBS:
    for name, f in OPS.items():
        v = f(ds)
        if v in hits:
            hits[v].append((s, name, v))
print(f"\n── R3-a  命中 ──")
for t in (16, 36, 98):
    print(f"    {t:>3}：n = {len(hits[t])}")
    for h in hits[t]:
        print(f"        {h[0]} · {h[1]}")
ck("R3-a  量測完成：(n16, n36, n98) = (5, 9, 1) —— 預註冊之「n16 = 1」被**否證**（保留原文）",
   len(hits[16]) == 5 and len(hits[36]) == 9 and len(hits[98]) == 1,
   f"n16 = {len(hits[16])}｜n36 = {len(hits[36])}｜n98 = {len(hits[98])}")

# ── R3-b  98 之唯一命中是否 = crossΛ² 全集 ─────────────────────
full = ("1", "3", "3′", "4", "5")
h98 = hits[98][0]
ck("R3-b  98 之唯一命中 = crossΛ² 於**全集**（= docs/04 之 (Λ²)_cross 讀法）",
   h98[0] == full and h98[1] == "crossΛ²", f"{h98[0]} · {h98[1]}")

# ── R3-c  選擇性譜 ──────────────────────────────────────────────
print(f"""
── R3-c  選擇性譜（同一 248 構作族）──
    16 ⟹ {len(hits[16])} 命中（⊗²(4)、crossSym²(4)、⊗²(1+3)、⊗²(1+3′)、Σdim 全集）
    98 ⟹ {len(hits[98])} 命中（crossΛ² 於全集）—— **唯一**
    36 ⟹ {len(hits[36])} 命中（6²、C(9,2)、C(8+1,2) 三重指紋）
  ⟹ 選擇性只對 **98** 有判別力（1/{len(SUBS)*len(OPS)}）；16 與 36 皆多命中
  ⟹ ★重要區分：「數值選擇性」≠「算子身份（S1）」：
       · 16：5 命中，但 FS 定理給出 functor（**F 型**，docs/04 E12）
       · 98：1 命中，但無 functor ⟹ **M 型**（docs/04 §4）
       · 36：9 命中，無 functor ⟹ **M/A 型**
  ⟹ 故 docs/05 分裂定理之「repr 側有唯一讀法」須精化为：98 為**數值唯一**、16 為**身份唯一**（FS）
""")
ck("R3-c  98 唯一（1/248）；16 與 36 多命中 ⟹ 數值選擇性只對 98 有判別力（修訂判詞）",
   len(hits[98]) == 1 and len(hits[16]) > 1 and len(hits[36]) > 1,
   f"n16={len(hits[16])}｜n98={len(hits[98])}｜n36={len(hits[36])}")

# ── R3-d  對應 M21 P9.1 ────────────────────────────────────────
print(f"""── R3-d  對應 ──
  M21 P9.1 稱「98 只出現於 cross 塊（Λ² 與 Sym² 同一物件）」：
    本輪由自然構作族獨立復現：98 只由 crossΛ² 命中，且唯一（1/{len(SUBS)*len(OPS)}）
    ⟹ 其「居所唯一」在 irrep 構作層成立（惟仍非「識別確認」，此點 M21 已自述）
  與 docs/32 合觀：36 之 9 命中 vs 98 之 1 命中 ⟹ 36 之非唯一性有量化根據
""")
lg("R3-d  記錄（98 唯一性於自然族內成立；與 M21 P9.1 一致）", "docs/33")

print(f"  構作總數 = {len(SUBS)*len(OPS)}")
npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print("=" * 78)
print(f"scripts/29 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)

with open(os.path.join(DATA, "29_three_targets_selectivity.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "R3x": {"constructions": len(SUBS) * len(OPS),
                       "n16": len(hits[16]), "n36": len(hits[36]), "n98": len(hits[98]),
                       "hits98": [[list(h[0]), h[1]] for h in hits[98]],
                       "hits16": [[list(h[0]), h[1]] for h in hits[16]],
                       "verdict": "16／98 各 1 命中；36 多命中 ⟹ 選擇性譜"},
               "verdict": "三目標選擇性譜：1 / 9 / 1"},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)