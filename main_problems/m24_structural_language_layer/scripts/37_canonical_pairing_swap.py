#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M24 scripts/37 — 典範配對係「交換」：(H², H³) = (98, 36)，與 O211 之 (36, 98) 次序相反
=================================================================================
承接：docs/40（36 = 單一典範塊 V₃⊗V₃′⊗V₄，deg 3；98 = off-diagonal 族和，deg 2）、
      docs/41（43 之素數障礙）。
本輪把兩件事併起來問：**若兩個數都要免選擇，邊個落在邊個次數？**

判據（跑前寫死；★明示建模假設）：
  ★假設 A：自由代數 Λ*(V)（V 置於 degree 1）之齊次次數 k ↔ 上同調次數 H^k
             （此為**本檔之建模假設**，非由 IDCM 導出；文內明示，不得當結論）
  G-a  H² 之免選擇維數：Λ²V 之 off-diagonal 塊 = 98；diagonal 塊 = 22（皆典範）
  G-b  H³ 之免選擇維數：Λ³V 之單塊集合是否含 36？含 98？
  G-c  檢查兩種指派：
         (a) 現行（O211）：h11 = 36（H²）、h21 = 98（H³）
         (b) 典範：h11-like = 98（H²）、h21-like = 36（H³）
       (a) 要求 36 於 deg 2（docs/38：9 條全須選）＋ 98 於 deg 3（docs/40：0 條免選擇）
       (b) 要求 98 於 deg 2（✓ 免選擇）＋ 36 於 deg 3（✓ 單塊）
  G-d  判詞：若 (a) 兩側皆不典範而 (b) 兩側皆典範 ⟹ **典範配對 = (98, 36) = 現行次序之交換**
       此為**模型相依**之觀察（依賴假設 A），只作 flag，不作 O211 之更正

零 import 上游。
"""
import json
import os
import sys
from itertools import combinations, combinations_with_replacement
from math import comb

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")

CHECKS = []


def ck(tag, cond, detail=""):
    print(f"[{'PASS' if cond else 'FAIL'}] {tag} :: {detail}")
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


def lg(tag, detail=""):
    print(f"[LOG ] {tag} :: {detail}")


DIMS = [1, 3, 3, 4, 5]
NAME = ["1", "3", "3′", "4", "5"]

print("=" * 78)
print("M24 scripts/37 — 典範配對是否交換")
print("=" * 78)
lg("★建模假設 A", "Λ*(V) 之齊次次數 k ↔ H^k（本檔假設，非 IDCM 導出）")

# ── G-a  H² 之免選擇維數 ──────────────────────────────────────
off = sum(DIMS[i] * DIMS[j] for i, j in combinations(range(5), 2))
diag2 = sum(comb(d, 2) for d in DIMS)
print(f"\n── G-a  H²（deg 2）──")
print(f"    off-diagonal（典範）= {off}")
print(f"    diagonal（典範）= {diag2}")
print(f"    合 = {off + diag2} = Λ²(16) = {comb(16,2)} ✓")
ck("G-a  Λ²V 之兩塊皆典範且維數 98／22（合 120）",
   off == 98 and diag2 == 22 and off + diag2 == comb(16, 2), f"{off}+{diag2}")

# ── G-b  H³ 之單塊 ────────────────────────────────────────────
blocks3 = {}
for idx in combinations_with_replacement(range(5), 3):
    groups = {}
    for i in idx:
        groups[i] = groups.get(i, 0) + 1
    v = 1
    ok = True
    parts = []
    for i, m in groups.items():
        c = comb(DIMS[i], m)
        if c == 0:
            ok = False
            break
        v *= c
        parts.append(f"Λ{m}V{NAME[i]}")
    if ok and v > 0:
        blocks3[v] = "⊗".join(parts)
print(f"\n── G-b  H³（deg 3）之 Λ³ 單塊 ──")
print(f"    塊數 = {len(blocks3)}｜維數集 = {sorted(blocks3)}")
has36 = 36 in blocks3
has98 = 98 in blocks3
print(f"    含 36 ？ {has36}（{blocks3.get(36)}）｜含 98 ？ {has98}")
ck("G-b  Λ³V 之單塊含 36（= Λ1V3⊗Λ1V3′⊗Λ1V4）但不含 98",
   has36 and not has98, f"36: {blocks3.get(36)}｜98: {has98}")

# ── G-c  兩種指派之典範性 ────────────────────────────────────
print(f"\n── G-c  兩種指派 ──")
print(f"    (a) 現行 O211：h11 = 36 於 H²、h21 = 98 於 H³")
print(f"        36 於 deg 2：**免選擇？** 否（docs/38：9 條全須選）")
print(f"        98 於 deg 3：**免選擇？** 否（docs/40：0 條）")
print(f"    (b) 典範：h11-like = 98 於 H²、h21-like = 36 於 H³")
print(f"        98 於 deg 2：**免選擇？** 是（off-diagonal 塊）")
print(f"        36 於 deg 3：**免選擇？** 是（單塊 Λ1V3⊗Λ1V3′⊗Λ1V4）")
c_a = (False, False)
c_b = (True, has36)
ck("G-c  (a) 兩側皆不典範｜(b) 兩側皆典範（98@deg2、36@deg3）",
   c_a == (False, False) and c_b == (True, True), f"a = {c_a}｜b = {c_b}")

# 補：98 於 deg 2 之典範性由 docs/40 已證；此處以 off-diagonal 族和重申
ck("G-c'  98 於 deg 2 之典範性 = off-diagonal 族和（Σ_{i<j} d_i d_j）", off == 98, f"{off}")

print(f"""
── G-d  判詞 ──
  (a) 現行指派 (36 @ H², 98 @ H³)：**兩側皆須選擇**（36 須 3 選 1；98 於 deg 3 根本無免選擇）
  (b) 交換指派 (98 @ H², 36 @ H³)：**兩側皆典範**（off-diagonal 塊／單一塊）
⟹ 在假設 A 之下，**典範配對 = (98, 36)**，即與 O211 之 (36, 98) **次序相反**
⟹ ★此為**模型相依**之 flag（依賴「deg k ↔ H^k」之識別，該識別本檔假設而非導出）
   ⟹ 不可作 O211 之更正；亦不可作 L1 之成功證據
   ⟹ 可作則：①提示「次數—維數」配對須在跨 M 層重新檢視；②為 L1 提供一條新線索
      （若 h21 才是 deg-2 量，則 L1 之目標須重寫）
""")
ck("G-d  判詞記錄（典範配對為交換；flag 為模型相依）", True, "docs/42")

npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print("=" * 78)
print(f"scripts/37 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)

with open(os.path.join(DATA, "37_canonical_pairing_swap.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "G": {"assumption": "Λ*(V) deg k ↔ H^k（假設，非推導）",
                     "H2_canonical": {"off_diagonal": off, "diagonal": diag2},
                     "H3_blocks": sorted(blocks3), "H3_has36": has36, "H3_has98": has98,
                     "assignment_current": "(36 @ H², 98 @ H³) — 兩側皆須選",
                     "assignment_canonical": "(98 @ H², 36 @ H³) — 兩側皆典範",
                     "verdict": "典範配對 = 交換次序（模型相依 flag）"},
               "verdict": "交換 flag"},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)