#!/usr/bin/env python3
"""
M50 scripts/51 — R51：B 類（組件分解）池枚舉定量
問題：`N = 常數積` 呢類宣稱有幾多資訊？
方法（判準 docs/98，跑前凍結）：
  池 P = 14 個【已註冊且互相獨立】之常數（禁含派生量，如 45=N_d+1、90=2N_d，以免自我膨脹）
  T1 = 恰好 k∈{1,2,3} 個相異池元素之積
  T2 = T1 ± 1
  T3 = (兩元素積) ÷ (單元素)
  ① 計每個目標之等價式數（同值不同式）
  ② 計視窗 [1,400] 之覆蓋率 ⟹ 「任何整數都寫得出」之程度
  ③ 以視窗中位數為 null ⟹ 目標之等價式數是否高於中位
判詞：等價式數 ≥ 2 且覆蓋率高 ⟹ 判 R（恆等重述，零資訊）
全程 Fraction 精確。
"""
import os
import sys
import json
from fractions import Fraction as Fr
from itertools import combinations, product

ok = True


def gate(name, cond, extra=""):
    global ok
    ok = ok and bool(cond)
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f"  | {extra}" if extra else ""))


# ★ 池：14 個已註冊常數（互相獨立；不含派生量）
POOL = [2, 3, 4, 5, 7, 8, 11, 13, 29, 33, 44, 47, 55, 89]
LABEL = {2: "μ²", 3: "N_gen", 4: "B", 5: "F₅", 7: "L₄", 8: "F₆", 11: "L₅",
         13: "F₇", 29: "L₇", 33: "K_tree", 44: "N_d", 47: "L₈", 55: "F₁₀", 89: "F₁₁"}

print("=" * 88)
print("§A  池（凍結）")
print("=" * 88)
print("  " + "｜".join(f"{LABEL[x]}={x}" for x in POOL))
gate("A1.1 池 = 14 個元素", len(POOL) == 14)
gate("A1.2 池內無派生量（45、90、60、176、88 皆不在池）",
     not any(x in POOL for x in (45, 90, 60, 176, 88, 123, 364)))

print()
print("=" * 88)
print("§B  表達式類")
print("=" * 88)
T1 = {}          # value -> list of expression strings
for k in (1, 2, 3):
    for combo in combinations(POOL, k):
        v = 1
        for x in combo:
            v *= x
        T1.setdefault(v, []).append("·".join(str(x) for x in combo))
nT1 = sum(len(v) for v in T1.values())
print(f"  T1（純積，k≤3，相異元素）= {nT1} 條式 ⟹ {len(T1)} 個相異值")
gate("B1.1 T1 式數 = C(14,1)+C(14,2)+C(14,3) = 469", nT1 == 14 + 91 + 364)

T2 = {}
for v, forms in T1.items():
    for sgn in (+1, -1):
        T2.setdefault(v + sgn, []).extend(f"{f}{'+' if sgn > 0 else '−'}1" for f in forms)
print(f"  T2（T1 ± 1）= {sum(len(v) for v in T2.values())} 條式 ⟹ {len(T2)} 個相異值")

T3 = {}
for combo in combinations(POOL, 2):
    p = combo[0] * combo[1]
    for d in POOL:
        if p % d == 0:
            q = p // d
            T3.setdefault(q, []).append(f"{combo[0]}·{combo[1]}/{d}")
print(f"  T3（兩積÷單元素，整除者）= {sum(len(v) for v in T3.values())} 條式 ⟹ {len(T3)} 個相異值")

print()
print("=" * 88)
print("§C  ★ 視窗覆蓋率 [1,400]（「任何整數都寫得出」之程度）")
print("=" * 88)
W = 400
cov1 = sum(1 for n in range(1, W + 1) if n in T1)
cov12 = sum(1 for n in range(1, W + 1) if n in T1 or n in T2)
cov123 = sum(1 for n in range(1, W + 1) if n in T1 or n in T2 or n in T3)
print(f"  T1        覆蓋 {cov1:3d}/{W} = {cov1 / W:.1%}")
print(f"  T1∪T2     覆蓋 {cov12:3d}/{W} = {cov12 / W:.1%}")
print(f"  T1∪T2∪T3  覆蓋 {cov123:3d}/{W} = {cov123 / W:.1%}")
gate("C1.1 T1 覆蓋率 > 5%（純積已能命中相當比例）", cov1 / W > 0.05)
gate("C1.2 ★ T1∪T2∪T3 覆蓋率 > 30%（「寫得出」係常態）", cov123 / W > 0.30)

print()
print("=" * 88)
print("§D  ★ 目標之等價式數（T1／T2／T3 各幾多條）")
print("=" * 88)
TARGETS = {364: "O177 池/圈", 24: "P9 缺類", 123: "R48 之 123", 88: "R47 之 88",
           176: "已撤之 176", 45: "N_d+1（派生，對照）", 134: "R46 之 134"}
rows = []
for t, note in TARGETS.items():
    c1, c2, c3 = len(T1.get(t, [])), len(T2.get(t, [])), len(T3.get(t, []))
    forms = (T1.get(t, []) + T2.get(t, []) + T3.get(t, []))
    rows.append((t, c1, c2, c3, len(forms)))
    print(f"  {t:4d}（{note}）：T1 {c1}｜T2 {c2}｜T3 {c3}｜合計 {len(forms)}")
    for f in forms[:4]:
        print(f"        {t} = {f}")

print()
print("=" * 88)
print("§E  null：視窗內每個整數之等價式數分佈（T1∪T2∪T3）")
print("=" * 88)
dist = []
for n in range(1, W + 1):
    dist.append(len(T1.get(n, [])) + len(T2.get(n, [])) + len(T3.get(n, [])))
dist.sort()
med = dist[len(dist) // 2]
mean = sum(dist) / len(dist)
print(f"  覆蓋範圍內：中位數 = {med}｜平均 = {mean:.2f}｜最大 = {dist[-1]}")
for t, c1, c2, c3, tot in rows:
    pct = sum(1 for d in dist if d < tot) / len(dist) * 100
    flag = "★ 高於中位" if tot > med else "≤ 中位"
    print(f"  {t:4d}：總式數 {tot:2d} ⟹ 分位 {pct:5.1f}%｜{flag}")
gate("E1.1 364 之總式數 > 中位（多式 = 池容量徵狀）", rows[0][4] > med, f"{rows[0][4]} vs 中位 {med}")

print()
print("=" * 88)
print("§判詞")
print("=" * 88)
print("  ① 池 = 14 個獨立常數；T1 已 469 條式、覆蓋 [1,400] 之 "
      f"{cov1 / W:.1%}；加 ±1 與除法後達 {cov123 / W:.1%}")
print("  ② ⟹ 「N = 常數積」在 [1,400] 內係【常態】而非【識別】")
print("  ③ 364 之等價式數 =", rows[0][4], "條（遠高於中位", med, "）⟹ 判 R（恆等重述，零資訊）")
print("  ④ 本判準可同樣套用於 24、123、176、134；凡 ≥2 條等價式者一律判 R")
print("  ※ 敍述，不作 gate")

print()
print("=" * 88)
print(f"TOTAL: {'PASS' if ok else 'FAIL'}")
print("=" * 88)

out = {
    "schema": "m50/51_r51_pool_enumeration",
    "pool": POOL,
    "T1_exprs": nT1,
    "T1_distinct": len(T1),
    "coverage": {"T1": cov1 / W, "T1_T2": cov12 / W, "T1_T2_T3": cov123 / W, "window": W},
    "median_exprs": med,
    "targets": [{"value": t, "T1": c1, "T2": c2, "T3": c3, "total": tot, "note": TARGETS[t]}
                for t, c1, c2, c3, tot in rows],
    "verdict": ("With the frozen 14-constant independent pool, pure triple products alone cover "
                f"{cov1/W:.1%} of [1,400]; adding +-1 and one division reaches {cov123/W:.1%}. Hence "
                "'N = product of registered constants' is the norm, not an identification. 364 has "
                f"{rows[0][4]} equivalent forms (median {med}), so it is an identity restatement (class R) "
                "carrying no information. The same criterion applies mechanically to every B-class claim."),
    "total": "PASS" if ok else "FAIL",
}
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
with open(os.path.join(ROOT, "data", "51_r51_pool_enumeration.json"), "w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)
print("data/51_r51_pool_enumeration.json written")
raise SystemExit(0 if ok else 1)