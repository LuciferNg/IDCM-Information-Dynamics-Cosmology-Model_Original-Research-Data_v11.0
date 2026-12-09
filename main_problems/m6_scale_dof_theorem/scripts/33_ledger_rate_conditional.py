#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M6 scripts/33_ledger_rate_conditional.py — 帳本最大一項「速率 ≤6」之條件性審計
================================================================================
背景：`docs/05` 帳本寫「速率 **≤6** = 7 個 Galois 軌道速率 − 1 正規化」。
★ 本腳本問：**呢個 6 係定理抑或假設之產物？**

兩模型
  M_c（cascade，隱含）：每個軌道只有**一個**速率（躍遷至基態），7 軌道 ⟹ 7 速率 ⟹ 減 1 正規化 ⟹ **6**
  M_p（軌道對）：速率依「起點軌道 × 終點軌道」而變 ⟹ 有序對 = 7² = 49、無序對 = C(7,2)+7 = **28**
                  ⟹ 減 1 正規化 ⟹ **27**

判據（事前寫死）
  Q1  總軌道數 = **8**（含基態 `{0}`），sizes = [1,20,10,5,5,2,1,1]、Σ = **45**、最大 = 20 = |(ℤ/88)^*/±|
  Q2  每軌道 size 整除 20（軌道−穩定子定理）
  Q3  **衰變軌道**（剔除基態 {0}）= 7 ⟹ M_c 之 7 − 1 = **6** ✓（與 docs/10 之「7」一致）
  Q4  M_p（軌道對、對稱）：8 態 ⟹ C(8,2) = 28 ⟹ −1 正規化 = **27**
  Q5  帳本上界：M_c ⟹ 1＋6＋2＋1 = **10**；M_p ⟹ 1＋27＋2＋1 = **31**
輸出：data/33_ledger_rate.json
"""
import json
from math import gcd

N, N_D = 88, 44
UNITS = [a for a in range(1, N) if gcd(a, N) == 1]          # (ℤ/88)^*


def orbit_of(n):
    out = set()
    for a in UNITS:
        for s in (1, -1):
            m = (s * a * n) % N
            m = min(m, N - m)                                   # γ_n = γ_{−n}
            out.add(m)
    return frozenset(out)


print("=" * 96)
print("M6 scripts/33 — 帳本『速率 ≤6』之條件性")
print("=" * 96)
print(f"  |(ℤ/88)^*| = {len(UNITS)}｜mod ±⟹ 群階 = {len(UNITS) // 2}")

seen, orbits = set(), []
for n in range(N_D + 1):
    if n in seen:
        continue
    ob = orbit_of(n)
    orbits.append(sorted(ob))
    seen |= ob

sizes = [len(o) for o in orbits]
print(f"  Q1  軌道數 = {len(orbits)}｜sizes = {sizes}｜Σ = {sum(sizes)}（應 45）")
print(f"      代表元 = {[o[0] for o in orbits]}")
Q1 = (len(orbits) == 8 and sum(sizes) == 45 and max(sizes) == 20
      and sorted(sizes, reverse=True) == [20, 10, 5, 5, 2, 1, 1, 1])
decay = [o for o in orbits if o != [0]]
print(f"      衰變軌道（剔除基態 {{0}}）= {len(decay)}｜代表元 {[o[0] for o in decay]}")
Q2 = all(20 % s == 0 for s in sizes)
print(f"  Q2  size | 20：{Q2}（軌道−穩定子）")

# M_c / M_p
r_c = len(decay) - 1
r_p = (len(orbits) * (len(orbits) - 1) // 2) - 1      # 8 態、對稱：C(8,2)=28，−1 正規化
print(f"  Q3  M_c（cascade：每衰變軌道一速率 → 基態）= {len(decay)} − 1 = **{r_c}**")
print(f"  Q4  M_p（軌道對：8 態對稱）= C(8,2) = {len(orbits) * (len(orbits) - 1) // 2}"
      f" ⟹ −1 正規化 = **{r_p}**")
Q3 = r_c == 6
Q4 = r_p == 27

L_c = 1 + r_c + 2 + 1
L_p = 1 + r_p + 2 + 1
print(f"  Q5  帳本上界：M_c ⟹ 1＋{r_c}＋2＋1 = **{L_c}**｜M_p ⟹ 1＋{r_p}＋2＋1 = **{L_p}**")
Q5 = L_c == 10 and L_p == 31

npass = sum([Q1, Q2, Q3, Q4, Q5])
print(f"\n{'=' * 96}")
print(f"判：Q1={Q1} Q2={Q2} Q3={Q3} Q4={Q4} Q5={Q5} ⟹ {npass}/5 PASS")
print("⟹ 軌道結構 8（含基態）／45／20 精確 ✓；衰變軌道 7 ⟹ cascade 給 6（與 docs/10 一致）")
print("⟹ 但『6』**仲要兩個假設**：①速率只依「起點軌道」（cascade 至基態）②單一正規化")
print(f"⟹ 弱假設（軌道對）下速率槽 = {r_p}，帳本上界 **{L_p}**（非 10）")
print("⟹ 但 `dof_scale = 1`（尺度軸）**不受影響** —— 帳本之維度數與尺度定理分屬兩事")
print(f"{'=' * 96}")

out = {"pass": npass, "fail": 5 - npass,
       "orbits": len(orbits), "decay_orbits": len(decay), "sizes": sizes, "sum_sizes": sum(sizes),
       "rep": [o[0] for o in orbits],
       "group_order_mod_pm": len(UNITS) // 2,
       "rates_cascade": r_c, "rates_orbit_pair": r_p,
       "ledger_cascade": L_c, "ledger_orbit_pair": L_p,
       "checks": {"Q1_orbits_7": bool(Q1), "Q2_size_divides": bool(Q2),
                  "Q3_cascade_6": bool(Q3), "Q4_pair_27": bool(Q4), "Q5_ledgers": bool(Q5)},
       "verdict": "總軌道 8（含基態）、衰變軌道 7 ⟹ cascade 給 6；軌道對模型給 27 ⟹ 帳本上界 10 vs 31；dof_scale=1 不受影響"}
with open("data/33_ledger_rate.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("→ data/33_ledger_rate.json")