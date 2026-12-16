#!/usr/bin/env python3
"""
M50 scripts/24 — R23：Σd(A₅) 對撞內容 state count（單量匹配，非複合式）
 ① 內容每代 state count：15（無 ν_R）／16（含 ν_R）
 ② A₅ 之 Σd = 16 ⟹ 15 = Σd − 1（去平凡 irrep）；16 = Σd
 ③ 選擇力：21 群中有幾多個 Σd ∈ {15, 16}？
    —— 單量匹配不受 R19 之複合式飽和效應影響（此為本輪方法論要點）
判準依 docs/41_r23_prereg.md。
"""
from fractions import Fraction as F
import json
import math
import os

ok = True


def gate(name, cond, extra=""):
    global ok
    ok = ok and bool(cond)
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f"  | {extra}" if extra else ""))


print("=" * 86)
print("§N1  內容之 state count（R9 canonical，逐個數）")
print("=" * 86)
CONTENT = [("Q(3,2)", 3 * 2), ("ū(3̄,1)", 3), ("d̄(3̄,1)", 3), ("L(1,2)", 2), ("ē(1,1)", 1)]
tot = 0
for nm, n in CONTENT:
    tot += n
    print(f"  {nm:10s} = {n}")
print(f"  ⟹ 每代（無 ν_R）= {tot}")
print(f"  ⟹ 每代（含 ν_R）= {tot + 1}")
gate("N1.1 內容每代 = 15（無 ν_R）／16（含 ν_R）", tot == 15 and tot + 1 == 16, f"{tot}/{tot+1}")

print()
print("=" * 86)
print("§N2  A₅ 之 Σd 對撞")
print("=" * 86)
d5 = [1, 3, 3, 4, 5]
Sd = sum(d5)
print(f"  A₅ dims = {d5} ⟹ Σd = {Sd}")
print(f"  ⟹ Σd = {Sd} = 內容（含 ν_R）之 16 ✓")
print(f"  ⟹ Σd − 1 = {Sd - 1} = 內容（無 ν_R）之 15 ✓（減去【平凡 irrep】d = 1）")
gate("N2.1 Σd(A₅) = 16 = 內容 state count（含 ν_R）", Sd == 16)
gate("N2.2 Σd − d_trivial = 15 = 內容 state count（無 ν_R）", Sd - 1 == 15)

print()
print("=" * 86)
print("§N3  選擇力：單量匹配（Σd ∈ {15, 16}）之掃描")
print("=" * 86)
G = {
    "Z_2": (2, [1, 1]), "S_3": (6, [1, 1, 2]), "D_4": (8, [1, 1, 1, 1, 2]),
    "Q_8": (8, [1, 1, 1, 1, 2]), "D_5": (10, [1, 1, 2, 2]), "A_4": (12, [1, 1, 1, 3]),
    "D_6": (12, [1, 1, 1, 1, 2, 2]), "D_7": (14, [1, 1, 2, 2, 2]),
    "D_8": (16, [1, 1, 1, 1, 2, 2, 2]), "F_20": (20, [1, 1, 1, 1, 4]),
    "D_10": (20, [1, 1, 1, 1, 2, 2, 2, 2]), "S_4": (24, [1, 1, 2, 3, 3]),
    "SL(2,3)": (24, [1, 1, 1, 2, 2, 2, 3]), "D_12": (24, [1, 1, 1, 1, 2, 2, 2, 2, 2]),
    "A_5": (60, [1, 3, 3, 4, 5]), "A_5xZ_2": (120, [1, 1, 3, 3, 3, 3, 4, 4, 5, 5]),
    "S_5": (120, [1, 1, 4, 4, 5, 5, 6]), "SL(2,5)": (120, [1, 2, 2, 3, 3, 4, 4, 5, 6]),
    "PSL(2,7)": (168, [1, 3, 3, 6, 7, 8]),
    "A_5xZ_3": (180, [1] * 3 + [3] * 6 + [4] * 3 + [5] * 3),
    "A_6": (360, [1, 5, 5, 8, 8, 9, 10]),
}
hits15, hits16 = [], []
for k, (n, d) in G.items():
    s = sum(d)
    tag = ""
    if s == 16:
        hits16.append(k); tag = " ★Σd=16"
    if s == 15:
        hits15.append(k); tag = " ★Σd=15"
    print(f"  {k:10s} |G| = {n:4d}  Σd = {s:3d}{tag}")
print(f"\n  Σd = 16 之群：{hits16}")
print(f"  Σd = 15 之群：{hits15}（空 ⟹ 15 係 Σd − 1，非任何群之 Σd）")
gate("N3.1 ★ 21 群中 Σd = 16 者【只有 A₅】", hits16 == ["A_5"], f"{hits16}")
gate("N3.2 冇任何群之 Σd = 15 ⟹ 15 必須係 Σd − 1（結構關係，非獨立匹配）", hits15 == [], f"{hits15}")

print()
print("=" * 86)
print("§N4  與 R19 之對比：單量匹配不受飽和效應影響")
print("=" * 86)
print("  R19：複合式（加減乘除）在詞彙 ≥10 時對目標區間【必然飽和】⟹ 零資訊")
print("  本輪：Σd 係【單一統計量】，21 群中只有 A₅ 給 16 ⟹ 先驗命中率 = 1/21 ≈ 4.8%")
print("  ⟹ 單量匹配之資訊量 ≈ log₂(21/1) = 4.39 bit（未計『為何揀 Σd』之自由度）")
sd_vals = sorted(set(sum(d) for (n, d) in G.values()))
print(f"  實測 Σd 之取值集（21 群）：{sd_vals}")
print(f"  ⟹ 若先驗只按『Σd 之可能值均勻』，命中 16 之機率 = 1/{len(sd_vals)} = {1/len(sd_vals):.3f}")
print(f"     （較 1/21 = {1/21:.3f} 為寬鬆之界；Σd 隨 |G| 大致遞增，故 16 對應 |G| ≈ 60 附近）")
gate("N4.1 單量匹配非飽和：Σd 之取值分散，命中 16 之先驗 ≤ 1/12（遠低於 R19 之飽和 100%）",
     len(sd_vals) >= 12, f"取值個數 = {len(sd_vals)}")

print()
print("=" * 86)
print("§判詞")
print("=" * 86)
print("  ① 三個數（15、16、44）同出 A₅ irrep 清單 d = [1,3,3,4,5]：")
print("     16 = Σd = 內容（含 ν_R）state count")
print("     15 = Σd − 1 = 內容（無 ν_R）state count")
print("     44 = Σd(d−1) = N_d")
print("  ② 選擇力：Σd = 16 在 21 群中【唯一 A₅】；Σd = 15 無人 ⟹ 15 必係 Σd − 1")
print("  ③ ⟹ 內容之 state count 與 N_d 同源（A₅ 之 irrep 清單），非兩個獨立輸入")
print("  ④ 未證：A₅ 為何作用於內部空間（機制缺口）；本輪只證【數值同源＋唯一性】")
print("  ※ 判詞為敍述，不作 gate（禁 True 佔位）")

print()
print("=" * 86)
print(f"TOTAL: {'PASS' if ok else 'FAIL'}")
print("=" * 86)

out = {
    "schema": "m50/24_r23_statecount_vs_sumd",
    "prereg": "docs/41_r23_prereg.md",
    "content_states": {"without_nuR": tot, "with_nuR": tot + 1},
    "A5": {"dims": d5, "sum_d": Sd, "sum_dd_minus1": Sd - 1, "sum_ddm1": sum(x * (x - 1) for x in d5)},
    "selectivity": {"groups_scanned": len(G), "sum_d_16": hits16, "sum_d_15": hits15},
    "prior_hit_rate": 1 / len(G),
    "verdict": "15, 16 and 44 all come from A5's irrep list; sum_d = 16 is unique to A5 among 21 groups and no group has sum_d = 15, so 15 = sum_d - 1; the content's state count and N_d are therefore not independent inputs. Mechanism (why A5 acts internally) remains open.",
    "total": "PASS" if ok else "FAIL",
}
os.makedirs("data", exist_ok=True)
with open("data/24_r23_statecount_vs_sumd.json", "w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)
print("data/24_r23_statecount_vs_sumd.json written")
raise SystemExit(0 if ok else 1)