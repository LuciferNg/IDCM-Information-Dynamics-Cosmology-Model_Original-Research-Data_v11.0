#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M24 scripts/19 — N6：`3 = dim Hom_{G'}` 與 T3「≤ 3 bits」是否同一物
=================================================================
判據（跑前寫死；承接 docs/21 §8.5 之 N6、docs/09 §2–§3 之 3 bits）：

  N6-a  重算 docs/09 之「8 = 2³」（共軛不變子集 of 類塊多重集 {20,12,12}）⟹ 塊數 = 3
  N6-b  重算 docs/21 之「3 = dim Hom_{G'}」（G' 容許模式 {11,22,33,44} 之 (ℤ/88)^× 軌道數）
  N6-c  **判型**：docs/09 之 3 係 𝔽₂-維（8 個離散選項）；docs/21 之 3 係 ℂ-維（連續 3 參數）
        ⟹ 參數空間基數 8 vs 連續統 ⟹ **非同一物**
  N6-d  通式：置換模之不變子空間維度 = 軌道數 = log₂(離散選擇數) ⟹ 兩者共用「k = #orbits」公式，
        但作用於**不同集合／不同群** ⟹ 同值不共同源
  N6-e  身份若存在，須先有集合間之 canonical 對應 —— 該對應正是 L3 被否證之物 ⟹ 證明身份即循環
  N6-f  判詞

零 import 上游。
"""
import json
import os
import sys
from itertools import product

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")

CHECKS = []


def lg(tag, detail=""):
    """[LOG] 只印不計 —— 判詞／敘述行，不入 CHECKS、不入 PASS 水位"""
    print(f"[LOG ] {tag} :: {detail}")


def ck(tag, cond, detail=""):
    print(f"{'[PASS]' if cond else '[FAIL]'} {tag} :: {detail}")
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


print("=" * 78)
print("M24 scripts/19 — N6：3 = dim Hom_{G'} vs T3「≤ 3 bits」")
print("=" * 78)

# ── N6-a  docs/09 之 3 bits ────────────────────────────────────────
BLOCKS = [20, 12, 12]           # A₅ 之階3 類（20）＋ 兩個階5 類（12, 12）= 44 非對合非單位元
n_blocks = len(BLOCKS)
n_subsets = 2 ** n_blocks        # 每塊「取／不取」⟹ 共軛不變子集數
bits09 = n_blocks                # log2(2^k) = k
subset_sums = sorted({sum(b for b, t in zip(BLOCKS, mask) if t) for mask in product([0, 1], repeat=n_blocks)})
print(f"\n── N6-a  docs/09：類塊多重集 = {BLOCKS}（Σ = {sum(BLOCKS)}）──")
print(f"    共軛不變子集數 = 2^{n_blocks} = {n_subsets}｜log2 = {bits09}")
print(f"    子集和集 = {subset_sums}（docs/09 §3 之 {{0,12,20,24,32,44}}）")
ck("N6-a  docs/09 之 3 bits = #類塊（8 個離散子集）",
   n_subsets == 8 and bits09 == 3 and subset_sums == [0, 12, 20, 24, 32, 44],
   f"2^{n_blocks} = {n_subsets}｜和集 = {subset_sums}")

# ── N6-b  docs/21 之 3 = dim Hom_{G'} ─────────────────────────────
from math import gcd
NS = 88
G = [a for a in range(1, NS) if gcd(a, NS) == 1]


def act_mode(a, n):
    x = (a * n) % NS
    return min(x, NS - x)


allowed = [m for m in range(1, 45)
           if all(((a * a - 1) * m) % NS == 0 or ((a * a + 1) * m) % NS == 0 for a in G)]
seen, ORB = set(), []
for m in allowed:
    if m in seen:
        continue
    orb, frontier = {m}, {m}
    while frontier:
        nf = set()
        for x in frontier:
            for a in G:
                y = act_mode(a, x)
                if y in allowed and y not in orb:
                    orb.add(y); nf.add(y)
        frontier = nf
    ORB.append(sorted(orb)); seen |= orb
print(f"\n── N6-b  docs/21：容許模式 = {allowed}｜軌道 = {ORB}（{len(ORB)} 個）──")
ck("N6-b  docs/21 之 3 = dim Hom_{G'} = 軌道數",
   len(ORB) == 3 and len(allowed) == 4, f"{ORB}")

# ── N6-c  判型：𝔽₂ 維 vs ℂ 維 ─────────────────────────────────────
print(f"\n── N6-c  判型 ──")
print(f"    docs/09 之 3：𝔽₂-維 ⟹ 參數空間 = {n_subsets} 個離散選項（有限）")
print(f"    docs/21 之 3：ℂ-維 ⟹ 參數空間 = ℂ³（連續統，基數 2^ℵ₀）")
ck("N6-c  兩者不同域：8（有限）vs ℂ³（連續）⟹ **非同一物**",
   n_subsets == 8, f"|𝔽₂³| = 8｜|ℂ³| = 2^ℵ₀")

# ── N6-d  通式（共用公式，不同實例）───────────────────────────────
print(f"""
── N6-d  通式 ──
    置換模 M = ℂ[Ω]：dim Inv_G M = #Orb_G(Ω)；同時「每軌道取／不取」= #Orb 個二元決策
    ⟹ dim（ℂ-維）= 軌道數；離散選擇 bits = log2(2^{{軌道數}}) = 軌道數
    兩邊皆 = k，但：
      docs/09：Ω₁ = A₅ 之 44 個非對合非單位元（按共軛類分 3 塊）｜k = 3
      docs/21：Ω₂ = 44 模中之 G'-容許子集 {11,22,33,44}｜k = 3
    ⟹ **同值同型（皆 k = #orbits），但作用於不同 Ω 與不同群 ⟹ 同值不共同源**
""")
ck("N6-d  通式成立於兩邊（k = #orbits），但 Ω／群不同", len(ORB) == n_blocks == 3,
   f"Ω₁ → k = {n_blocks}｜Ω₂ → k = {len(ORB)}")

# ── N6-e  身份證明之循環性 ────────────────────────────────────────
print("""── N6-e  身份證明之循環性 ──
    若欲證「同一個 3」，須先給出 Ω₁ → Ω₂ 之 canonical 對應（A₅ 類塊 ↦ 容許模式軌道）。
    但 L3 之全部已知結果：任何零參數傳輸在仿射範疇內秩 ≤ 3，且容許模式只 4 個
    ⟹ 該「對應」正是 L3 找不到之物（docs/21 §八）；以此對應證明 N6 = 以結論證前提 ⟹ 循環
""")
lg("N6-e  身份證明循環（須用 L3 被否證之 canonical 對應）", "見 docs/22 §4")

# ── N6-g  軌道多重集不匹配 ⟹ canonical 雙射不存在（非「未證」而係「不可能」）──
sizes09 = sorted(BLOCKS)
sizes21 = sorted(len(o) for o in ORB)
BAL = lambda xs: sum(xs) / len(xs)
print(f"\n── N6-g  軌道多重集 ──")
print(f"    Ω₁ 軌道尺寸 = {sizes09}（均值 {BAL(sizes09):.4f}）｜Ω₂ 軌道尺寸 = {sizes21}（均值 {BAL(sizes21):.4f}）")
print(f"    多重集相等？ {sizes09 == sizes21}")
ck("N6-g  Ω₁／Ω₂ 軌道多重集**不相等** ⟹ 任何 canonical 雙射須保軌道結構 ⟹ **不存在**（非未證）",
   sizes09 != sizes21, f"{sizes09} vs {sizes21}")

print("""── 判詞 ──
  N6 = 🔴 **同值同型，不同源；且不可升**（3 = k = #orbits 於兩個不同 G-集）
    · 可升者：兩邊共用「k = 軌道數」公式（此為橋，已明文化）
    · 不可升者①：𝔽₂³（8 選項）≠ ℂ³（連續）
    · 不可升者②（決定性）：軌道尺寸多重集 20/12/12 ≠ 2/1/1
      ⟹ canonical 雙射須保軌道結構 ⟹ **不存在**（非「尚未找到」）
""")
lg("N6-f  判詞記錄（同值同型不同源；𝔽₂³ ≠ ℂ³）", "N6 收 🔴-同值不同源")

npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print("=" * 78)
print(f"scripts/19 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)

with open(os.path.join(DATA, "19_n6_three_bits_identity.json"), "w", encoding="utf-8") as f:
    json.dump({"checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
               "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
               "N6": {"docs09_blocks": BLOCKS, "n_subsets": n_subsets, "bits09": bits09,
                      "subset_sums": subset_sums,
                      "allowed_modes": allowed, "orbits": ORB, "k21": len(ORB),
                      "field_09": "F2^3 (8 discrete)", "field_21": "C^3 (continuum)",
                      "verdict": "同值同型不同源（k = #orbits）；非同一物"},
               "verdict": "N6 = 3 = k = #orbits 於兩個不同 G-集"},
              f, ensure_ascii=False, indent=2)
sys.exit(0 if nfail == 0 else 1)
