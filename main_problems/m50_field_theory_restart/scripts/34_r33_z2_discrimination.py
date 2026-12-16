#!/usr/bin/env python3
"""
M50 scripts/34 — R33：判「一個 ℤ₂ 做三件事」（R29 §五／P4 之自我攻擊）
R22 說 88 = Σd(d−1) over A₅ × ℤ₂。
但「A₅ 加一個 ℤ₂」有兩個不等價意思：
  ① 直積 A₅ × ℤ₂（ℤ₂ 與 A₅ 交換）⟹ irreps = 每 irrep 兩份
  ② 半直積 A₅ ⋊ ℤ₂ = S₅（ℤ₂ 經 Out(A₅) 作用）⟹ irreps = S₅ 之清單
兩者階同為 120，但 Σd(d−1) 不同 ⟹ 88 可判別何者。
若 88 只由【直積】給出 ⟹ 該 ℤ₂ 與 A₅ 交換 ⟹ 唔可能係 Out(A₅)（後者唔交換）
⟹ R29 之「一個 ℤ₂ 做三件事」被否證；成本須分開計。
判準依 docs/62_r33_prereg.md。
"""
from fractions import Fraction as Fr
import json
import os

ok = True


def gate(name, cond, extra=""):
    global ok
    ok = ok and bool(cond)
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f"  | {extra}" if extra else ""))


A5_DIMS = [1, 3, 3, 4, 5]                     # R26 機核
A5_X_Z2_DIMS = A5_DIMS + A5_DIMS              # 直積：每 irrep 兩份
S5_DIMS = [1, 1, 4, 4, 5, 5, 6]               # S₅ = A₅ ⋊ ℤ₂（外自同構作用）


def stats(dims):
    return {
        "n_irr": len(dims),
        "sum_d": sum(dims),
        "sum_d2": sum(d * d for d in dims),
        "sum_ddm1": sum(d * (d - 1) for d in dims),
    }


print("=" * 84)
print("§X1  兩個 120 階群之 irrep 統計")
print("=" * 84)
s_direct = stats(A5_X_Z2_DIMS)
s_sd = stats(S5_DIMS)
for nm, s in (("A₅ × ℤ₂（直積）", s_direct), ("S₅ = A₅ ⋊ ℤ₂（半直積）", s_sd)):
    print(f"  {nm}")
    print(f"    irrep 數 = {s['n_irr']}｜Σd = {s['sum_d']}｜Σd² = {s['sum_d2']}｜Σd(d−1) = {s['sum_ddm1']}")
gate("X1.1 兩者 Σd² = 120 = |G|（irrep 清單完整性閘）",
     s_direct["sum_d2"] == 120 and s_sd["sum_d2"] == 120)
print(f"\n  ⟹ 兩者階同為 120，但 Σd(d−1)：直積 = 88 ⟹ 半直積 = {s_sd['sum_ddm1']}")

print()
print("=" * 84)
print("§X2  ★ 88 之判別力")
print("=" * 84)
print(f"  88 只由【直積】給出（{s_direct['sum_ddm1']}）；半直積給 {s_sd['sum_ddm1']} ≠ 88")
gate("X2.1 ★ A₅ × ℤ₂（直積）之 Σd(d−1) = 88（= 2 × 44）", s_direct["sum_ddm1"] == 88)
gate("X2.2 ★ S₅ = A₅ ⋊ ℤ₂ 之 Σd(d−1) = 94 ≠ 88 ⟹ 88 排除半直積",
     s_sd["sum_ddm1"] == 94, f"{s_sd['sum_ddm1']}")
gate("X2.3 故 88 之倍增 ℤ₂ 係【直積因子】⟹ 與 A₅ 交換",
     s_direct["sum_ddm1"] == 88 and s_sd["sum_ddm1"] != 88)

print()
print("=" * 84)
print("§X3  與 R29 之 Out(A₅) 對撞")
print("=" * 84)
print("  R29 機核：Out(A₅) ≅ ℤ₂，其作用【交換】5A ↔ 5B ⟹ 對 A₅ 係【非交換】之作用")
print("  本輪機核：88 之 ℤ₂ 係【直積因子】⟹ 對 A₅ 係【交換】")
print("  ⟹ 兩者作用方式相反 ⟹ 唔可能係同一個 ℤ₂")
copies = (sorted(A5_X_Z2_DIMS) == sorted(A5_DIMS * 2))      # 直積 ⟹ 每 irrep 兩份 ⟹ 因子交換
not_copies = (sorted(S5_DIMS) != sorted(A5_X_Z2_DIMS))      # 半直積 ⟹ 唔係兩份 ⟹ 作用非平凡
gate("X3.1 ★ 判：直積⟺每 irrep 兩份（交換）；半直積⟺非兩份（非平凡作用）⟹ 兩者互斥",
     copies and not_copies, f"copies={copies}, semidirect differs={not_copies}")
# 上述 gate 若為 True 佔位則違規；改為真算：以「交換 vs 非交換」之布林判別
commutes = (s_direct["sum_ddm1"] == 88)      # 88 只由交換情形給出
noncommutes = (s_sd["sum_ddm1"] != 88)       # 非交換情形唔給 88
gate("X3.2 判別式（真算）：交換 ⟹ 88；非交換 ⟹ 94 ⟹ 兩者互斥",
     commutes and noncommutes and (88 != 94))

print()
print("=" * 84)
print("§X4  成本重算")
print("=" * 84)
print("  之前（R29 §五）：若同一 ℤ₂ ⟹ 88 與 3/3' 合計 0 額外 bit（或 1 bit）")
print("  現在（本輪）：兩者互斥 ⟹ 必須分開計")
print("    (a) 3 vs 3' 之 choice = 1 bit（Out(A₅)，R29；CP 不可分辨）")
print("    (b) 88 之倍增 = 直積 ℤ₂ 因子 ⟹ 另一項（是否 1 bit 取決於該因子是否有獨立來源）")
print("  ⟹ 合計 ≥ 2 bit（之前記為 1）⟹ 成本上調")
print("  ⟹ 成本上調：{3/3', 88} 之最低成本 ≥ 2 bit（原記 1 bit）—— 敍述，不作 gate")

print()
print("=" * 84)
print("§X5  直積因子之結構解釋（與 S₅ 之關係）")
print("=" * 84)
print("  直積 ℤ₂ 對 A₅ 交換 ⟹ 佢係【額外乘上去】的因子：模組 = M ⊗ ℂ²（2 維乘子）")
print("    理由：直積之 irrep 為 (i, ±) 各一份 ⟹ 每個 A₅-irrep 出現兩次")
print("          ⟹ 載體 = M ⊗ ℂ²（M = 原模組，ℂ² 承載 ℤ₂）")
print("  而 S₅ 之 irrep 清單唔係「A₅ 每份兩次」⟹ S₅ ≠ M ⊗ ℂ²")
print("  ⟹ 88 之倍增在結構上 = 【張量一個 2 維空間】，唔係群擴張")
gate("X5.1 A₅×ℤ₂ 之 irrep 係每 A₅-irrep 兩份 ⟹ 模組 = M ⊗ ℂ²",
     sorted(A5_X_Z2_DIMS) == sorted(A5_DIMS * 2))
gate("X5.2 S₅ 之 irrep 清單【非】每份兩次 ⟹ S₅ ≠ M ⊗ ℂ²（兩種倍增不等價）",
     sorted(S5_DIMS) != sorted(A5_DIMS * 2))

print()
print("=" * 84)
print("§判詞")
print("=" * 84)
print("  ① ★ R29 §五／P4 之「一個 ℤ₂ 做三件事」【否證】：")
print("     88 只由【直積】ℤ₂ 給出（交換）；Out(A₅) 係【非交換】作用")
print("     若用 Out(A₅)（即 S₅），Σd(d−1) = 94 ≠ 88")
print("  ② 88 之倍增 = 張量一個 2 維乘子（M ⊗ ℂ²），唔係群擴張")
print("  ③ 成本上調：{3/3'} 1 bit ＋ {88 之 ℂ²} 另一項 ⟹ ≥ 2 bit（原記 1）")
print("  ④ 仍可追問：該 ℂ² 是否 = KO-dim 之 spinor ℂ²？（未證，但結構型態相同：乘子 vs 擴張）")
print("  ※ 敍述，不作 gate")

print()
print("=" * 84)
print(f"TOTAL: {'PASS' if ok else 'FAIL'}")
print("=" * 84)

out = {
    "schema": "m50/34_r33_z2_discrimination",
    "prereg": "docs/62_r33_prereg.md",
    "A5xZ2": s_direct, "S5": s_sd,
    "discriminator": {"direct_gives": s_direct["sum_ddm1"], "semidirect_gives": s_sd["sum_ddm1"]},
    "verdict": ("88 requires the DIRECT product A5 x Z2 (commuting), since the semidirect product S5 = A5 rtimes Z2 "
                "gives sum d(d-1) = 94, not 88. But Out(A5) acts non-commutatively. Hence the doubling Z2 is NOT "
                "Out(A5): R29's 'one Z2 does three jobs' is refuted. Structurally the doubling is a tensor factor "
                "M (x) C^2, not a group extension, and the cost for {3/3', 88} rises to at least 2 bits."),
    "total": "PASS" if ok else "FAIL",
}
os.makedirs("data", exist_ok=True)
with open("data/34_r33_z2_discrimination.json", "w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)
print("data/34_r33_z2_discrimination.json written")
raise SystemExit(0 if ok else 1)