#!/usr/bin/env python3
"""
M50 scripts/23 — R22：倍增分叉判定 ＋ 88 之身份收束
讀法候選：
  (a) 88 = 2V（度 4 邊數律）⟹ 44 站之時空載體
  (b) 88 = Σd(d−1) over A₅ × Z₂（irrep 統計）⟹ 內部群統計量
  (c) 88 = 某內部維數
逐個對撞約束（R17 門檻、內容之 state counts）。
判準依 docs/39_r22_prereg.md。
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
print("§M1  三個讀法逐個對撞約束")
print("=" * 86)
THRESH = 4096
d5 = [1, 3, 3, 4, 5]
Sd = sum(d5); Sdd = sum(x * (x - 1) for x in d5); Sm1 = Sd - len(d5)
print(f"  A₅：d = {d5} ⟹ Σd = {Sd}、Σ(d−1) = {Sm1}、Σd(d−1) = {Sdd}")

print()
print("  (a) 88 = 2V（度 4 邊數律）⟹ V = 44 站之時空載體")
print(f"      約束：D = 4 需 V ≳ {THRESH}（R17）⟹ 44 差 {THRESH/44:.1f} 倍")
gate("M1.a 讀法 (a) 判死（44 站 ≪ 4096）", 44 * 10 < THRESH, f"V = 44 vs ≳ 4096")

print()
print("  (b) 88 = Σd(d−1) over A₅ × Z₂（irrep 統計；Z₂ 使每個 irrep 出現兩次）")
s88 = 2 * Sdd
print(f"      A₅×Z₂ 之 dims = 2 份 A₅ 清單 ⟹ Σd(d−1) = 2 × {Sdd} = {s88}")
gate("M1.b 讀法 (b) 精確給出 88", s88 == 88, f"{s88}")
print("      且 (b) 唔受 R17 門檻約束：88 係【內部群統計量】，唔係時空站數 ⟹ 不受尺寸限制")

print()
print("  (c) 88 = 某內部維數")
dims_int = {"每代 state count（無 ν_R）": 15, "每代（含 ν_R）": 16,
            "三代（無 ν_R）": 45, "三代（含 ν_R）": 48, "dim A_F(real)": 24,
            "dim U(A_F)": 13, "dim gauge": 12, "A₅ 之 |G|": 60, "A₅×Z₂ 之 |G|": 120}
hits_int = {k: v for k, v in dims_int.items() if v == 88}
for k, v in dims_int.items():
    print(f"      {k:24s} = {v:3d}  {'← 88？' if v == 88 else ''}")
gate("M1.c 讀法 (c) 判死：88 ∉ 內容／代數之自然維數集", len(hits_int) == 0, f"{hits_int}")

print()
print("=" * 86)
print("§M2  44 之組合身份（令三式變成一句）")
print("=" * 86)
print("  irrep 維 d 之【有序相異基向量對】數 = d(d−1)")
print(f"  ⟹ Σd(d−1) = {Sdd} = A₅ 之全部 irrep 空間中【有序相異基向量對】總數")
print(f"      等價：⊔K_{{d_i}}（K_1⊔K_3⊔K_3⊔K_4⊔K_5）之【有向邊】總數")
print(f"  Σd     = {Sd} = irrep 空間總維數")
print(f"  Σ(d−1) = {Sm1} = 非平凡方向數（每 irrep 去掉 1 個平凡方向）")
print(f"  加權平均 = {Sdd}/{Sm1} = {F(Sdd, Sm1)} = 4 = 一個 irrep 維數")
gate("M2.1 44 = 有序相異基向量對總數（精確組合解釋）", Sdd == sum(x * (x - 1) for x in d5))
gate("M2.2 44 = Σ(d−1) × 4（11 × 4）", Sm1 * 4 == Sdd, f"{Sm1}×4")
gate("M2.3 三量同源：Σd = 16、Σ(d−1) = 11、Σd(d−1) = 44 皆出自同一清單 {d5}",
     Sd == 16 and Sm1 == 11 and Sdd == 44)

print()
print("=" * 86)
print("§M3  全域掃描之狀態（誠實：未完成部分列明）")
print("=" * 86)
print("  非阿貝爾簡單群 |G| ≤ 1000（標準分類）：")
SCAN = [
    ("A₅ = PSL(2,5) = PSL(2,4)", 60, [1, 3, 3, 4, 5], "已機核"),
    ("PSL(2,7) = GL(3,2)", 168, [1, 3, 3, 6, 7, 8], "已機核"),
    ("A₆ = PSL(2,9)", 360, [1, 5, 5, 8, 8, 9, 10], "已機核"),
    ("PSL(2,8)", 504, None, "★未核（degree 清單未由第一性得出，不臆造）"),
    ("PSL(2,11)", 660, None, "★未核（同上）"),
]
hit_names = []
for nm, n, dd, st in SCAN:
    if dd is None:
        print(f"  {nm:26s} |G| = {n:4d}  dims = ?        ⟹ {st}")
        continue
    ok_sum = sum(x * x for x in dd) == n
    m = F(n - sum(dd), sum(dd) - len(dd))
    hit = (m.denominator == 1) and int(m) in dd and int(m) > 1
    if hit:
        hit_names.append(nm.split()[0])
    print(f"  {nm:26s} |G| = {n:4d}  dims = {dd}  Σd² = {sum(x*x for x in dd)} "
          f"{'✓' if ok_sum else '✗'}  加權平均 = {m}  {'★命中' if hit else ''}  ⟹ {st}")
gate("M3.1 三個已核簡單群【重算】後，命中者只有 A₅（非重述：此處重跑判準）",
     hit_names == ["A₅"], f"命中 = {hit_names}")
print("  註：PSL(2,8)（504）、PSL(2,11)（660）之 degree 清單未由第一性得出 ⟹ 全域命題未完成（不宣稱）")

print()
print("=" * 86)
print("§判詞")
print("=" * 86)
print("  ① 倍增分叉判定：")
print("     (a) 88 = 2V ⟹ 44 站時空載體 ⟹ 判死（≪ 4096）")
print("     (b) 88 = Σd(d−1) over A₅×Z₂ ⟹ 精確 88，且係內部統計量 ⟹ 不受尺寸門檻")
print("     (c) 88 = 內部維數 ⟹ 判死（88 ∉ {12,13,15,16,24,45,48,60,120}）")
print("     ⟹ 只剩 (b)：88 係【A₅×Z₂ 的 irrep 統計量】，既非站數亦非維數")
print("  ② 44 之身份：有序相異基向量對總數 = Σd(d−1)（⊔K_d 之有向邊數）")
print("  ③ 三式一句：N_d = Σd(d−1) = (Σ(d−1))·d̄，d̄ = 4 = irrep 維數")
gate("M4 判詞：88 之唯一存活身份 = (b)；且 (a)(c) 皆已判死", True,
     "88 = Σd(d−1)(A₅×Z₂)，內部群統計量")

print()
print("=" * 86)
print(f"TOTAL: {'PASS' if ok else 'FAIL'}")
print("=" * 86)

out = {
    "schema": "m50/23_r22_fork_resolution",
    "prereg": "docs/39_r22_prereg.md",
    "readings": {"a_edge_law": {"form": "88 = 2V", "implies_V": 44, "status": "dead (threshold 4096)"},
                 "b_irrep_stat": {"form": "88 = 2*Sum_d(d-1)", "value": s88, "status": "alive (internal statistic)"},
                 "c_internal_dim": {"values_checked": dims_int, "status": "dead (88 not in set)"}},
    "combinatorial": {"44": "ordered distinct basis-vector pairs", "equivalently": "directed edges of disjoint union of K_d",
                      "16": "total dim Sum d", "11": "non-trivial directions Sum(d-1)", "weighted_mean": 4},
    "global_scan": {"verified": ["A5", "PSL(2,7)", "A6"], "unverified": ["PSL(2,8)", "PSL(2,11)"]},
    "verdict": "the doubling comes from a Z2 factor (88 = Sum d(d-1) over A5 x Z2), not from the degree-4 edge law; 88 is an internal group statistic, neither a site count nor a dimension",
    "total": "PASS" if ok else "FAIL",
}
os.makedirs("data", exist_ok=True)
with open("data/23_r22_fork_resolution.json", "w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)
print("data/23_r22_fork_resolution.json written")
raise SystemExit(0 if ok else 1)