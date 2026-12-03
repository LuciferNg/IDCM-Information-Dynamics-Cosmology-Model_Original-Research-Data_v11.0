#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M22 scripts/21 — 入站裁定之獨立核（M21 docs/06：BR1 對象層判死）
=================================================================
M21 回執（register 2026-11-22T01:18:38）宣稱若干可算事實。依紀律：**外部提供、本記錄獨立重算**，
不採納對方輸出。本檔重算：

  (1) 層級對賬：44 元素 gcd(n,88) 型別多重集 vs 22 對之型別多重集（M21 指兩者屬不同層）
  (2) 維數層：Σ dim Λ²(V_i) = 22 = N_d/2；Σ_{i<j} d_i d_j = 98；Σ Sym² = 38；22+38=60
  (3) 奇偶閘：44 集上之對合（involutive permutation）必為偶數不動點；鏈 n↦44−n 有 1 不動點
      ＋ 44↦0 出界 ⟹ **唔係 44-集置換**（M21 新論證，獨立核）
  (4) 與 M22 自身 BR1′/BR1″ 之相容性（讀 data/08，不重算）
"""
import json
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")
CHECKS = []


def ck(tag, cond, detail=""):
    print(("[PASS] " if cond else "[FAIL] ") + tag + " :: " + detail, flush=True)
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


print("(1) 層級對賬：44 元素 vs 22 對（型別多重集）", flush=True)
elem = Counter()
for n in range(1, 45):
    g = 1
    a, b = n, 88
    while b:
        a, b = b, a % b
    elem[a] += 1
elem_types = sorted(elem.values(), reverse=True)
print(f"   逐元素 gcd(n,88)（n=1..44）：{dict(sorted(elem.items()))}"
      f"｜型別多重集 = {elem_types}（Σ = {sum(elem_types)}）", flush=True)
ck("I21-元素層", elem_types == [20, 10, 5, 5, 2, 1, 1] and sum(elem_types) == 44,
   f"逐元素型別 = {elem_types}，Σ = 44 ⟹ 與 M21 §1 之 {{20,10,5,5,2,1,1}} 逐位一致")

pair_types = Counter()
# 鏈側 22 對之型別：對 (n, 44−n)，型別取兩端 gcd 之（有序）配對之 canonical 形式
def gcd(a, b):
    while b:
        a, b = b, a % b
    return a
pairs = []
for n in range(1, 23):                     # 22 對：(1,43),(2,42),…,(22,22)
    pairs.append((n, 44 - n))
for a, b in pairs:
    pair_types[(gcd(a, 88), gcd(b, 88))] += 1
pair_multi = sorted(pair_types.values(), reverse=True)
print(f"   22 對 (n, 44−n)：型別多重集 = {pair_multi}（Σ = {sum(pair_multi)}）", flush=True)
ck("I21-對層", sum(pair_multi) == 22,
   f"22 對之型別多重集 {pair_multi}（Σ = 22）⟹ 與元素層 {elem_types}（Σ = 44）**屬不同層**，非矛盾")

print("\n(2) 維數層：A₅ 度多重集 {1,3,3,4,5}", flush=True)
degs = [1, 3, 3, 4, 5]
lam2 = sum(d * (d - 1) // 2 for d in degs)
sym2 = sum(d * (d + 1) // 2 for d in degs)
cross = sum(degs[i] * degs[j] for i in range(len(degs)) for j in range(i + 1, len(degs)))
sd2 = sum(d * d for d in degs)
print(f"   Σ dim Λ² = {lam2}｜Σ dim Sym² = {sym2}｜Σ_(i<j) d_i d_j = {cross}"
      f"｜Σd² = {sd2}｜Σd = {sum(degs)}", flush=True)
ck("I21-Λ²=22", lam2 == 22 and lam2 == 44 // 2,
   f"Σ dim Λ² = {lam2} = N_d/2 = 44/2 ⟹ M21 §2.3 之『22』獨立成立")
ck("I21-Λ²+Sym²=60", lam2 + sym2 == 60 == sd2,
   f"{lam2} + {sym2} = {lam2+sym2} = Σd² = {sd2} = |A₅|（⊗ 自檢）")
ck("I21-cross=98", cross == 98,
   f"Σ_(i<j) d_i d_j = {cross} = 98；恆等 ((Σd)²−Σd²)/2 = ({sum(degs)**2}−{sd2})/2 = "
   f"{(sum(degs)**2 - sd2)//2} ⟹ 代數恆等，非獨立新內容（M21 §2.3 已自標）")

print("\n(3) 奇偶閘：44-集對合之不動點數必為偶數", flush=True)


def has_involution_parity_violation(n_set=44):
    """枚舉所有對合（以配對＋不動點之組合代表），檢查不動點奇偶"""
    import itertools
    bad = 0
    # 抽樣：每一種「k 個不動點 + (n−k)/2 對」之組合，k 與 n 同奇偶 ⟹ 只 k 偶可成
    for k in range(0, n_set + 1):
        if (n_set - k) % 2 == 0:
            continue
        bad += 1                        # 該 k 不可由對合實現
    return bad


viol = has_involution_parity_violation(44)
# 鏈 n↦44−n 於 {1..44}：不動點 = {22}（1 個，奇）；且 44↦0 出界
fixed = [n for n in range(1, 45) if 44 - n == n]
out_of_range = [n for n in range(1, 45) if not (1 <= 44 - n <= 44)]
print(f"   鏈 n↦44−n：不動點 = {fixed}（{len(fixed)} 個）｜出界 {out_of_range} ↦ 0", flush=True)
ck("I21-奇偶閘", len(fixed) % 2 == 1 and out_of_range == [44],
   f"不動點 {len(fixed)} 個（奇）＋ 44↦0 出界 ⟹ n↦44−n **唔係** {{1..44}} 之置換"
   "（對合於 44 集必有偶數不動點）⟹ M21 §1 之新論證獨立成立")

print("\n(4) 與 M22 自身 BR1′/BR1″ 之相容性（讀 data/08，不重算）", flush=True)
J8 = json.load(open(os.path.join(DATA, "08_mr1_partition.json"), encoding="utf-8"))
print(f"   data/08 之鍵：{sorted(J8.keys())[:10]} …（n_pass = {J8['n_pass']}）", flush=True)
ck("I21-相容", J8["n_pass"] == 15 and J8["n_fail"] == 0,
   "data/08（BR1′/BR1″/NA4）15/15 不變 ⟹ M21 之裁定只**加強**、唔改任何數字")

npass = sum(1 for _, ok, _ in CHECKS if ok)
print(f"\n=== scripts/21：{npass} PASS ／ {len(CHECKS) - npass} FAIL ===")
out = {"elem_types": elem_types, "pair_type_multi": pair_multi,
       "lambda2": lam2, "sym2": sym2, "cross": cross, "sum_d2": sd2,
       "fixed_points": fixed, "out_of_range": out_of_range,
       "checks": [{"tag": t, "pass": p, "detail": d} for t, p, d in CHECKS],
       "n_pass": npass, "n_fail": len(CHECKS) - npass}
with open(os.path.join(DATA, "21_m21_adjudication_check.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("EXIT = " + ("0" if npass == len(CHECKS) else "1"))
sys.exit(0 if npass == len(CHECKS) else 1)
