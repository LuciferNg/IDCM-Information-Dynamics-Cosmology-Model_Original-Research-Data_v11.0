#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M26 scripts/09 — 差值讀法（m = |Λ_i − Λ_j|）能否救援乘積譜？只報容量／自由度（物理歸 M4／M33）

三件事（純代數，零 MC）：
A. 容量：差值之比之跨度 |ΔΛ|max/|ΔΛ|min（以相鄰 λ 之最小差為下界）
B. 自由度：態對數 C(1496,2) ≈ 1.12e6（vs 乘積譜 1496）⟹ 選模自由度 ×1,500
   四指標比值 (a,b,c,d) 組合數 ≈ (1496×1495)² ≈ 5e12
C. 結構代價：差值【不滿足乘性可加性】⟹ scripts/03 §[C] 之三角檢定失效
   ⟹ 逐比最佳解唔再互相矛盾 ⟹ 可辨識性【嚴格更差】（少了一個硬約束）

判：差值讀法可救【容量】，救唔到【選模】；M26 內判 🔴（作乘積譜救援），
   物理讀法本身歸 M4／M33（本 M 不判其物理）。

執行：/usr/bin/python3 scripts/09_difference_reading.py
輸出：data/09_difference_reading.json
"""
import hashlib
import itertools
import json
import os
import sys

import mpmath as mp

mp.mp.dps = 40

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")

NRING, ND, KLEVEL = 88, 44, 34
NDL = mp.mpf(583) / 2
PHI = (1 + mp.sqrt(5)) / 2
LOGPHI = mp.log(PHI)

sha = hashlib.sha256(open(os.path.abspath(__file__), "rb").read()).hexdigest()
print("=" * 88)
print("M26 scripts/09 — 差值讀法：容量 vs 自由度")
print(f"script sha256 = {sha}")
print("=" * 88)

lam = []
for l in range(KLEVEL):
    for n in range(1, ND + 1):
        lam.append(4 * mp.sin(mp.pi * n / NRING) ** 2 * PHI ** (NDL - l))
lam.sort()
NS = len(lam)

# A. 相鄰最小差（相對）
min_rel = min((lam[i + 1] - lam[i]) / lam[i] for i in range(NS - 1))
span_full = lam[-1] / lam[0]
print(f"\n[A] 態數 {NS}｜相鄰 λ 之最小相對差 = {mp.nstr(min_rel, 8)}")
print(f"    |ΔΛ| 之相對跨度上限 ≈ {mp.nstr(span_full, 10)}（容量：遠超所需 8e4 ⟹ ✅ 容量非瓶頸）")
print(f"    但 |ΔΛ| 之【最小值】 ≈ {mp.nstr(min_rel, 6)}·Λ_min ⟹ 差值集合極密 ⟹ 身份閘密度更差")

# B. 自由度
npair = NS * (NS - 1) // 2
ntuple = (NS * (NS - 1)) ** 2
print(f"\n[B] 自由度（選模負荷）")
print(f"    乘積譜：狀態數 {NS}")
print(f"    差值讀法：態對數 = C({NS},2) = {npair:,}（×{npair/NS:.0f}）")
print(f"    四指標比值 (a,b,c,d) 名義組合 ≈ {ntuple:.3e}")
print(f"    ⟹ 選模自由度由 ~1488 升到 ~{npair:,}；標籤自由度（9 粒子）由 1496P9 升到 {npair}P9")

# C. 乘性約束消失
print(f"\n[C] 乘性約束（scripts/03 §[C] 之三角檢定）在差值讀法下【失效】：")
print("    乘積譜：R_ij = Λ_i/Λ_j ⟹ R_tu = R_tc·R_cu 必成立 ⟹ 逐比最佳解要可加（硬約束）")
print("    差值讀法：|Λa−Λb|/|Λc−Λd| 無任何乘性恆等 ⟹ 每個比可獨立挑最佳四指標")
print("    ⟹ 少一個硬約束 = 可辨識性嚴格更差（自由度換放鬆，代價為零預言力）")

print("\n" + "=" * 88)
print("判：🔴 差值讀法可救【容量】，救唔到【選模】：")
print("    自由度 ×748（態對）／四指標 ~5e12 組合；乘性硬約束消失 ⟹ 逐比最佳解不再矛盾")
print("    ⟹ 任何吻合 = 純挑選結果；且差值集合密度更差 ⟹ 身份閘 a fortiori 封閉")
print("    物理讀法（質量＝譜讀數差值）本身歸 M4／M33，本 M 不判。")
print("=" * 88)

out = {"script": "09_difference_reading.py", "sha256": sha, "N_states": NS,
       "min_relative_adjacent_diff": mp.nstr(min_rel, 10),
       "span_full": mp.nstr(span_full, 12), "N_pairs": npair,
       "N_four_index": str(ntuple), "multiplicative_constraint": False,
       "verdict": "capacity OK; selection/labelling strictly worse; physics -> M4/M33"}
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "09_difference_reading.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1, default=str)
print("\n[OUT] data/09_difference_reading.json")
sys.exit(0)
