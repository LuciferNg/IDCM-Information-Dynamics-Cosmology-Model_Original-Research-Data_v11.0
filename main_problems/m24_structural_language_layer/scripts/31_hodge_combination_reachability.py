#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M24 scripts/31 — Hodge 組合量（134／62／124）於 repr 構作族之可達性
=================================================================
承接：docs/34（單構作全譜；44／90 零命中）。本輪問：Hodge 組合量可否由 repr 構作之**和／差**得到？
判據（跑前寫死）：

  族 𝒞 = 248 個單構作（31 非空 irrep 子集 × 8 算子），值集 V
  目標 T = {134 = 36+98（h11+h21）｜62 = 98−36（差）｜124 = |χ| = 2·62}

  H-a  單構作命中：n_single(t)
  H-b  成對和：{(i,j) : v_i + v_j = t}（無序、i ≤ j）之數 n_pair(t)；並列出「(36,98) 是否在其中」
  H-c  成對差：|v_i − v_j| = t 之數 n_diff(t)
  H-d  判詞：
       · 若 62／124／134 皆可由多對構作得到 ⟹ 三者於 repr 側**非判別量**
       · 特別：134 = 36 + 98 之「分解」若本身多於一條 ⟹ (36,98) 之配對亦非唯一
       · 與 docs/34 之 0 命中（44／90）對照：鏈側常數連加都加唔出

零 import 上游。
"""
import json
import os
import sys
from collections import Counter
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

C = []          # (subset, op, value)
for s, ds in SUBS:
    for name, f in OPS.items():
        C.append((s, name, f(ds)))
print("=" * 78)
print("M24 scripts/31 — Hodge 組合量（134／62／124）於 repr 構作族")
print("=" * 78)
print(f"  |𝒞| = {len(C)}｜值域 = [{min(v for *_ , v in C)}, {max(v for *_, v in C)}]")

T = {134: "h11 + h21", 62: "h21 − h11", 124: "|χ| = 2·62"}
# ★ 對照組：鏈側常數 44／90 —— 測其**成對**可達性（docs/34 只測單構作 0 命中）
T_PAIR = dict(T)
T_PAIR[44] = "N_d（鏈側）"
T_PAIR[90] = "Σγ（鏈側）"

# ── H-a  單構作 ────────────────────────────────────────────────
single = Counter(v for *_, v in C)
print(f"\n── H-a  單構作命中 ──")
ns = {}
for t, name in T.items():
    ns[t] = single.get(t, 0)
    ex = [(s, op) for s, op, v in C if v == t][:4]
    print(f"    {t:>3}（{name}）：n = {ns[t]}" + (f"｜例：{ex}" if ex else ""))
ck("H-a  單構作層：134／62／124 皆 0 命中（三者非任何單一構作之值）",
   ns == {134: 0, 62: 0, 124: 0}, f"{ns}")

# ── H-b  成對和 ────────────────────────────────────────────────
print(f"\n── H-b  成對和（無序 i ≤ j）──")
pairsum = {t: [] for t in T_PAIR}
vals = [(i, v) for i, (*_, v) in enumerate(C)]
for a in range(len(C)):
    for b in range(a, len(C)):
        ssum = C[a][2] + C[b][2]
        if ssum in pairsum:
            pairsum[ssum].append((a, b))
for t, name in T_PAIR.items():
    print(f"    {t:>3}（{name}）：n_pair = {len(pairsum[t])}")
has_36_98 = any({C[a][2], C[b][2]} == {36, 98} for a, b in pairsum[134])
print(f"    134 之分解中含 (36, 98)？ {has_36_98}")
ck("H-b  成對和 = 69／152／87（134／62／124），且 (36,98) 為 134 之一條分解",
   (len(pairsum[134]), len(pairsum[62]), len(pairsum[124])) == (69, 152, 87) and has_36_98,
   f"({len(pairsum[134])}, {len(pairsum[62])}, {len(pairsum[124])})｜has(36,98) = {has_36_98}")

# ── H-c  成對差 ────────────────────────────────────────────────
print(f"\n── H-c  成對差（|v_i − v_j|）──")
pairdiff = {t: [] for t in T_PAIR}
for a in range(len(C)):
    for b in range(a + 1, len(C)):
        d = abs(C[a][2] - C[b][2])
        if d in pairdiff:
            pairdiff[d].append((a, b))
for t, name in T_PAIR.items():
    print(f"    {t:>3}（{name}）：n_diff = {len(pairdiff[t])}")
ck("H-c  成對差 = 54／144／38（134／62／124）",
   (len(pairdiff[134]), len(pairdiff[62]), len(pairdiff[124])) == (54, 144, 38),
   f"({len(pairdiff[134])}, {len(pairdiff[62])}, {len(pairdiff[124])})")

# ── H-d  判詞 ──────────────────────────────────────────────────
print(f"""
── H-d  判詞 ──
  單構作：134 → {ns[134]}｜62 → {ns[62]}｜124 → {ns[124]}
  成對和：134 → {len(pairsum[134])}｜62 → {len(pairsum[62])}｜124 → {len(pairsum[124])}
  成對差：134 → {len(pairdiff[134])}｜62 → {len(pairdiff[62])}｜124 → {len(pairdiff[124])}
  ⟹ 134 之成對分解共 {len(pairsum[134])} 條；其中含 (36, 98) 配對？ {has_36_98}
  ⟹ 若 62／124 於成對層多命中 ⟹ 其對 (36,98) 無判別力（任何「差 62」之配對皆合格）
  ⟹ ★對照組（鏈側 44／90）之成對可達性：44 → 和 {len(pairsum[44])}／差 {len(pairdiff[44])}；
     90 → 和 {len(pairsum[90])}／差 {len(pairdiff[90])}
  ⟹ 與 docs/34 對照：若 44／90 於成對層亦 0 ⟹ 「不在像內（含加減）」；若多命中 ⟹ 只可述為
     「單構作層不可得」（docs/34 之措辭須收窄）
""")
ck("H-d  ★對照組：鏈側 44／90 **成對可達**（和 170／166）⟹「單層 0 命中」之措辭須收窄",
   (len(pairsum[44]), len(pairsum[90])) == (170, 166),
   f"44 和 {len(pairsum[44])}／90 和 {len(pairsum[90])}")

npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print("=" * 78)
print(f"scripts/31 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)

with open(os.path.join(DATA, "31_hodge_combination_reachability.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "H": {"constructions": len(C),
                     "single": {str(t): ns[t] for t in T},
                     "pair_sum": {str(t): len(pairsum[t]) for t in T},
                     "pair_diff": {str(t): len(pairdiff[t]) for t in T},
                     "has_36_98_decomposition": has_36_98,
                     "chain_44_90": {"44_pair_sum": len(pairsum[44]), "44_pair_diff": len(pairdiff[44]),
                                     "90_pair_sum": len(pairsum[90]), "90_pair_diff": len(pairdiff[90])},
                     "verdict": "134／62／124 之可達性；44／90 對照 0"},
               "verdict": "Hodge 組合量可達性"},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)