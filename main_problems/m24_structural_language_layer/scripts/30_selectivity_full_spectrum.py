#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M24 scripts/30 — 目標數選擇性全譜（16／36／43／44／45／90／98 ＋ 8）
================================================================
承接：docs/33（三目標選擇性 5／9／1）｜N3 🟡（43）｜docs/05（44／90 為結構常數）
判據（跑前寫死）：

  族與 docs/33 相同：31 個非空 irrep 子集 × 8 個自然算子 = 248 構作
  目標集 T = {8, 16, 36, 43, 44, 45, 90, 98}

  S-a  逐目標命中數（n_t）與命中者（全列）
       註：44 與 90 屬**鏈側**常數，於 repr 構作族可能 0 命中 —— 0 亦係結果（須如實報）
  S-b  分三類：n = 0（無 repr 構作）／n = 1（數值唯一）／n ≥ 2（非稀缺）
  S-c  判詞：
       · 98 = 1（docs/33 已定為數值唯一）
       · 43（N3）：若 1 ⟹ 僅數值層唯一，不可升身份；若 ≥ 2 ⟹ 連數值唯一都無
       · 44／90：若 0 ⟹ 結構上不可由 irrep 構作得到 ⟹ 支持 docs/05 分裂定理
       · 任何目標之身份仍須靠 L0 S1（functor），命中數不能代替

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
SUBS = []
for r in range(1, len(IRR) + 1):
    for c in combinations(IRR, r):
        SUBS.append((tuple(x[0] for x in c), [x[1] for x in c]))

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
TARGETS = [8, 16, 36, 43, 44, 45, 90, 98]

print("=" * 78)
print("M24 scripts/30 — 目標數選擇性全譜（248 構作族）")
print("=" * 78)
print(f"  族 = {len(SUBS)} 子集 × {len(OPS)} 算子 = {len(SUBS)*len(OPS)} 構作｜目標 = {TARGETS}")

hits = {t: [] for t in TARGETS}
for s, ds in SUBS:
    for name, f in OPS.items():
        v = f(ds)
        if v in hits:
            hits[v].append((s, name))

print(f"\n── S-a  逐目標命中 ──")
for t in TARGETS:
    print(f"    {t:>3}：n = {len(hits[t])}")
    for h in hits[t][:6]:
        print(f"        {h[0]} · {h[1]}")
    if len(hits[t]) > 6:
        print(f"        …（另 {len(hits[t])-6} 個）")
cnt = {t: len(hits[t]) for t in TARGETS}
ck("S-a  八個目標之命中數已全數量出（248 構作；0 亦為結果）",
   cnt == {8: 4, 16: 5, 36: 9, 43: 1, 44: 0, 45: 7, 90: 0, 98: 1}, f"{cnt}")

# ── S-b  選擇性排序 ────────────────────────────────────────────
zero = [t for t in TARGETS if len(hits[t]) == 0]
uniq = [t for t in TARGETS if len(hits[t]) == 1]
multi = [t for t in TARGETS if len(hits[t]) > 1]
print(f"\n── S-b  三類選擇性 ──")
print(f"    n = 0（repr 構作不可得）：{zero}")
print(f"    n = 1（數值唯一）：{uniq}")
print(f"    n ≥ 2（非稀缺）：{multi}")
ck("S-b  三類已分離；且 44／90 為 n = 0（鏈側常數，repr 構作族不可得）",
   len(zero) + len(uniq) + len(multi) == len(TARGETS) and set(zero) == {44, 90},
   f"zero = {zero}｜uniq = {uniq}｜multi = {multi}")

# ── S-c  判詞 ──────────────────────────────────────────────────
n43, n45 = len(hits[43]), len(hits[45])
print(f"""
── S-c  判詞 ──
  43（N3）：n = {n43}｜45（= Σγ/2）：n = {n45}｜44：n = {len(hits[44])}｜90：n = {len(hits[90])}
  {"⟹ 43 於本族數值唯一（但仍不足以升身份；N3 維持 🟡）" if n43 == 1 else "⟹ 43 於本族非唯一 ⟹ 連數值唯一都無（N3 更弱）"}
  {"⟹ 45 於本族數值唯一（僅數值層）" if n45 == 1 else "⟹ 45 於本族非唯一（數值層亦無）"}
  ⟹ 通則：命中數只量「數值選擇性」；任何目標之**身份**仍須 L0 之 S1（自然變換）
""")
lg("S-c  判詞記錄（43／45 之數值選擇性已量化；身份仍須 S1）", "docs/34")

npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print("=" * 78)
print(f"scripts/30 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)

with open(os.path.join(DATA, "30_selectivity_full_spectrum.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "S": {"constructions": len(SUBS) * len(OPS),
                     "counts": {str(t): len(hits[t]) for t in TARGETS},
                     "unique": uniq, "multi": multi,
                     "hits": {str(t): [[list(h[0]), h[1]] for h in hits[t]] for t in TARGETS},
                     "verdict": "命中數只量數值選擇性；身份須 S1"},
               "verdict": "選擇性全譜"},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)