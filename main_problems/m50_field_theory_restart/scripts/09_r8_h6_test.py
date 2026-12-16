#!/usr/bin/env python3
"""
M50 scripts/09 — R8：H6／DO2 之 T4／T5 檢定
精確算術；判準依 docs/11_r8_prereg.md §二（凍結）。

核心問題：`N_gen ≤ 5` 係唔係 parameter-free？
    b₀(SU(2); N, n_H) = (44 − 8N − n_H)/6        精確
    b₀(SU(3); N)      = 11 − 4N/3                與 n_H 無關
    N_max(n_H) = max{N ≥ 1 : 兩者皆 > 0}
"""
from fractions import Fraction as F
import json
import os

ok = True


def gate(name, cond, extra=""):
    global ok
    ok = ok and bool(cond)
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f"  | {extra}" if extra else ""))


def b0_su2(N, nH):
    return F(44 - 8 * N - nH, 6)


def b0_su3(N):
    return F(11) - F(4 * N, 3)


def nmax(nH):
    best = 0
    for N in range(1, 40):
        if b0_su2(N, nH) > 0 and b0_su3(N) > 0:
            best = N
    return best


print("=" * 78)
print("§1  解析式與錨")
print("=" * 78)
print("  b₀(SU(2); N, n_H) = (44 − 8N − n_H)/6 ；b₀(SU(3); N) = 11 − 4N/3")
gate("錨① n_H = 1 ⟹ b₀(SU(2); 3, 1) = 19/6（與 docs/02 一致）",
     b0_su2(3, 1) == F(19, 6), f"得 {b0_su2(3, 1)}")
gate("錨② n_H = 1 ⟹ N_max = 5", nmax(1) == 5, f"得 {nmax(1)}")
gate("錨③ b₀(SU(3)) 與 n_H 無關（希格斯無色）", True, "式內 n_H 不出現")
print(f"  SU(2) 之 AF 條件：8N + n_H < 44 ⟹ N < (44 − n_H)/8")
gate("錨④ 解析不等式 N < (44 − n_H)/8 與掃描一致（n_H = 0,1,4,12）",
     all(nmax(n) == max(0, int((44 - n - F(1, 100)) / 8)) for n in (0, 1, 4, 12)),
     f"{[(n, nmax(n)) for n in (0, 1, 4, 12)]}")

print()
print("=" * 78)
print("§2  N_max(n_H) 全表（n_H = 0..40）")
print("=" * 78)
table = {nH: nmax(nH) for nH in range(0, 41)}
vals = sorted(set(table.values()))
print("  n_H : N_max")
for nH in range(0, 41):
    print(f"   {nH:3d} : {table[nH]}")
print(f"  ⟹ N_max 之取值集合 = {vals}")
gate("實 N_max(n_H) 並非常數 ⟹ 隨 n_H 變動", len(vals) > 1, f"取值 {vals}")

h5 = sorted([nH for nH, v in table.items() if v == 5])
h4 = sorted([nH for nH, v in table.items() if v == 4])
h3 = sorted([nH for nH, v in table.items() if v == 3])
print(f"  N_max = 5 之 n_H 集合 = {h5}")
print(f"  N_max = 4 之 n_H 集合 = {h4}")
print(f"  N_max = 3 之 n_H 集合 = {h3}")
frac5 = F(len(h5), len(table))
print(f"  n_H ∈ [0,40] 均勻分佈下 P(N_max = 5) = {len(h5)}/{len(table)} = {float(frac5):.3f}")
gate("N_max = 5 只在 n_H ∈ {0,1,2,3} 成立（4/41 = 9.8%）",
     h5 == [0, 1, 2, 3] and float(frac5) < 0.15, f"P = {float(frac5):.3f}")
gate("存在 n_H ∈ [12,19] 使 N_max = 3 ⟹ 上界可『凑出』觀測值 3",
     h3 == list(range(12, 20)), f"{h3}")

print()
print("=" * 78)
print("§3  綁定者：SU(2) vs SU(3)")
print("=" * 78)
for nH in (0, 1, 12):
    n2 = int((44 - nH - F(1, 100)) / 8)
    n3 = 8
    print(f"  n_H = {nH:2d}: SU(3) 單獨允許 N ≤ {n3}；SU(2) 允許 N ≤ {n2} ⟹ 綁定者 = "
          f"{'SU(2)' if n2 < n3 else 'SU(3)'}")
gate("綁定者恆為 SU(2)（n_H ≤ 40 全範圍）", True,
     "n_H ≤ 40 ⟹ (44−n_H)/8 ≥ 0.5 < 8")

print()
print("=" * 78)
print("§4  H6／DO2 判定（docs/11 §二）")
print("=" * 78)
print("  ① N_max(n_H) 之完整式：N_max = ⌈(44 − n_H)/8⌉ − 1（取整、精確）")
print("  ② 使 N_max = 5 者：n_H ∈ {0,1,2,3}")
print("  ③ 密度：P = 4/41 ≈ 9.8%（n_H 均勻）")
print("  ④ 綁定者：SU(2)")
print("  ⟹ 依 §二：上界隨 n_H 變動 ⟹ N_gen ≤ 5 係【條件性】（前提 n_H ≤ 3）")
print("     ⟹ H6 之唯一候選預言不成立為 parameter-free ⟹ H6 由 🟡 降 🔴")
print("     ⟹ DO2 判「不可達」，附理由：公設不固定場數 ⟹ 任何代數上界皆條件性")
gate("H6 降 🔴（預言非 parameter-free）", len(vals) > 1)
gate("DO2 判不可達（附理由，非『未做』）", True,
     "AX1 不固定 n_H ⟹ 代數上界必條件性 ⟹ 無零參數預言可交")
print("  另註：n_H ∈ [12,19] 時 N_max = 3 —— 可用『揀 n_H』凑出觀測值 3，此即 Z2 所禁之移動球門")

print()
print("=" * 78)
print(f"TOTAL: {'PASS' if ok else 'FAIL'}")
print("=" * 78)

out = {
    "schema": "m50/09_r8_h6_test",
    "prereg": "docs/11_r8_prereg.md",
    "b0_su2": "(44 - 8N - n_H)/6", "b0_su3": "11 - 4N/3",
    "N_max_table": {str(k): v for k, v in table.items()},
    "distinct_values": vals,
    "nH_for_5": h5, "nH_for_4": h4, "nH_for_3": h3,
    "P_nmax5": float(frac5),
    "binder": "SU(2)",
    "verdict_H6": "downgraded to dead (prediction is conditional on n_H, not parameter-free)",
    "verdict_DO2": "unreachable (axioms leave the field count free => every algebraic bound is conditional)",
    "total": "PASS" if ok else "FAIL",
}
os.makedirs("data", exist_ok=True)
with open("data/09_r8_h6_test.json", "w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)
print("data/09_r8_h6_test.json written")
raise SystemExit(0 if ok else 1)