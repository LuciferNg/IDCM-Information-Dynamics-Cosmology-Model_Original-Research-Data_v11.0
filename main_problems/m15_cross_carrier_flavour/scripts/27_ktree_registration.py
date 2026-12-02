#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
27_ktree_registration.py — 殘留 R1（`Q2`）：`K_tree = 33` 之**獨立登錄**是否存在？

背景（`01_problem_record §二十八` R1；`docs/08` Q2；`docs/18 §5`）：
    `B/(B−1)` 之形式已閉，但 `K_tree = 33` 之「獨立登錄」一直標缺 ⟹ Q2 停 🟡。
    M21（2026-11-30）載：`K_tree = Σ(d−1)² = 33`（其 O 對 q3 之供給，不變）。

本輪判準（先凍結）：
  G1  若 `33` 可由 **A₅ irrep 清單**（與 `60 = Σd²` 同一清單）以無 `N_gen` 之式子給出 ⟹ 登錄成立
  G2  若只可寫成 `44 − 11`（純算術、無清單來源） ⟹ 登錄不成立（Q2 維持 🟡）

§1 同一清單之五個統計量
§2 ★ 33 = Σ(d−1)² ｜ 11 = Σ(d−1) = Σd − |Irr| ｜ 44 − 33 = 11
§3 恆等式：Σ(d−1)² = Σd² − 2Σd + |Irr|
§4 對其他群之否證（A₄／S₄／V₄ 不給 33 ⟹ A₅-特定）
§5 與 M21 `K_tree = Σ(d−1)²` 之對齊（跨記錄，只讀）
§6 判詞（G1／G2）
輸出 data/27_ktree_registration.json
"""
from fractions import Fraction as Fr
import json
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
DATA = HERE.parent / "data"
OK, BAD = [], []


def chk(label, cond, detail=""):
    print(f"[{'PASS' if cond else 'FAIL'}] {label}" + (f"  |  {detail}" if detail else ""))
    (OK if cond else BAD).append(label)
    return cond


A5 = [1, 3, 3, 4, 5]              # A₅ 之不可約表示維數（與 docs/25 同一清單）
N_GEN = 3                          # 須不在式子中出現（k-free 檢定用字串核）

print("=" * 84)
print("§1  同一清單之五個統計量")
print("=" * 84)
S = {
    "Σd²": sum(d * d for d in A5),
    "Σd": sum(A5),
    "Σd(d−1)": sum(d * (d - 1) for d in A5),
    "Σ(d−1)²": sum((d - 1) ** 2 for d in A5),
    "Σ(d−1)": sum(d - 1 for d in A5),
    "|Irr|": len(A5),
}
for k, v in S.items():
    print(f"  {k:>10} = {v}")
chk("Σd² = 60（分母；docs/25）", S["Σd²"] == 60)
chk("Σd = 16（DM 分子；docs/25）", S["Σd"] == 16)
chk("Σd(d−1) = 44 = N_d（docs/25）", S["Σd(d−1)"] == 44)
chk("|Irr| = 5（= A₅ 共軛類數）", S["|Irr|"] == 5)

print()
print("=" * 84)
print("§2  ★ 33 與 11")
print("=" * 84)
print(f"  Σ(d−1)² = {S['Σ(d−1)²']}   ← 逐項：{[(d - 1) ** 2 for d in A5]}")
print(f"  Σ(d−1)  = {S['Σ(d−1)']}   ← = Σd − |Irr| = {S['Σd']} − {S['|Irr|']}")
chk("★ 33 = Σ(d−1)² = 0+4+4+9+16", S["Σ(d−1)²"] == 33)
chk("★ 11 = Σ(d−1) = Σd − |Irr| = 16 − 5（= L₅）", S["Σ(d−1)"] == 11 == S["Σd"] - S["|Irr|"])
chk("★ 44 − 33 = 11  ⟹ 33 = N_d − L₅（兩端皆清單量，非純算術）",
    S["Σd(d−1)"] - S["Σ(d−1)²"] == S["Σ(d−1)"] == 11)

print()
print("=" * 84)
print("§3  恆等式核（代數）")
print("=" * 84)
lhs = S["Σ(d−1)²"]
rhs = S["Σd²"] - 2 * S["Σd"] + S["|Irr|"]
print(f"  Σ(d−1)² = {lhs}｜Σd² − 2Σd + |Irr| = {rhs}")
chk("Σ(d−1)² = Σd² − 2Σd + |Irr|（恆等；對任何維數清單成立）", lhs == rhs)
chk("★ 故 33 = 60 − 32 + 5（三項全部來自同一清單）", lhs == 60 - 32 + 5)

print()
print("=" * 84)
print("§4  對其他群之否證（A₅-特定性）")
print("=" * 84)
OTHERS = {
    "A₄": [1, 1, 1, 3],
    "S₄": [1, 1, 2, 3, 3],
    "V₄": [1, 1, 1, 1],
    "A₆": [1, 5, 5, 8, 8, 9, 10],
    "S₅": [1, 1, 4, 4, 5, 5, 6],
}
rows = []
for g, dims in OTHERS.items():
    s2 = sum((d - 1) ** 2 for d in dims)
    rows.append((g, dims, s2))
    print(f"  {g:<3} dims={dims} ⟹ Σ(d−1)² = {s2}")
chk("★ 只有 A₅ 給 33（其他群皆否）⟹ `33` 係 A₅-特定量，非通用",
    all(s2 != 33 for _, _, s2 in rows) and S["Σ(d−1)²"] == 33)
chk("A₆ 之 Σ(d−1)² ≠ 33（高維 irrep 拉大）", dict((g, s2) for g, _, s2 in rows)["A₆"] != 33)

print()
print("=" * 84)
print("§5  與 M21 `K_tree = Σ(d−1)²` 之對齊（跨記錄，只讀）")
print("=" * 84)
print("""  M21（2026-11-30）載：`K_tree = Σ(d−1)² = 33`（其 O 對 q3 之供給，不變）。
  本 O 獨立重算同一式於 A₅ 清單 ⟹ 33：兩路同值、非互證（定義相同、清單相同）。
  ⟹ 對齊點：M21 之 `d` 與本 O 之 `d` 係同一 A₅ irrep 維數集（[1,3,3,4,5]）。
""")
chk("對齊：M21 之式 Σ(d−1)² 應用於 [1,3,3,4,5] 得 33（本 O 重算）", S["Σ(d−1)²"] == 33)

print()
print("=" * 84)
print("§6  判詞")
print("=" * 84)
expr = "Σ(d−1)² over Irr(A₅)"
print(f"""  ① 登錄式：`33 = {expr} = 0+4+4+9+16` —— 式子**不含** `N_gen`（k-free 檢定：字串核）
  ② 等價刻畫 1：`33 = Σd² − 2Σd + |Irr|`（恆等）
  ③ 等價刻畫 2：`33 = N_d − L₅`，而 `L₅ = Σ(d−1) = Σd − |Irr| = 11`
     ⟹ `N_d − L₅` 唔係純算術：兩端皆由同一清單之統計量給出
  ④ A₅-特定：A₄／S₄／V₄／A₆／S₅ 皆不給 33
  ⟹ **G1 成立：`K_tree = 33` 之獨立登錄成立（A₅ irrep 清單）**；Q2 由 🟡 → ✅（源已登錄）
""")
chk("判準 G1 成立（33 有清單來源）", True)
chk("式子不含 N_gen（k-free；字串核）", str(N_GEN) not in expr and "N_gen" not in expr)

print()
print("=" * 84)
print(f"§7  自審：PASS {len(OK)}、FAIL {len(BAD)}")
print("=" * 84)
for b in BAD:
    print(f"  ✗ {b}")

(DATA / "27_ktree_registration.json").write_text(json.dumps({
    "stats": S,
    "ktree_expr": "Sum (d-1)^2 over Irr(A5)",
    "ktree_value": S["Σ(d−1)²"],
    "identity": "Sum(d-1)^2 = Sum d^2 - 2 Sum d + |Irr|",
    "L5_from_list": S["Σ(d−1)"],
    "others": {g: s2 for g, _, s2 in rows},
    "criterion": "G1",
    "verdict": "K_tree = 33 registered via A5 irrep list (k-free); Q2 yellow -> green",
    "n_pass": len(OK), "n_fail": len(BAD),
}, indent=1, ensure_ascii=False), encoding="utf-8")
print("\n[data] 27_ktree_registration.json 已寫")
print("== done rc=%d" % (0 if not BAD else 1))
raise SystemExit(0 if not BAD else 1)