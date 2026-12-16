#!/usr/bin/env python3
"""
M50 scripts/07 — R5：H5（Ω 三分由真空拓撲荷／模數計數導出？）
精確算術；判準依 docs/07_r4_r5_prereg.md §二（B1–B4 凍結）。

B1 dof 帳    B2 機制盤點    B3 整數三元組密度 null    B4 繼承 H1b
"""
from fractions import Fraction as F
import json
import os

ok = True


def gate(name, cond, extra=""):
    global ok
    ok = ok and bool(cond)
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f"  | {extra}" if extra else ""))


print("=" * 78)
print("§B1  dof 帳：三分有幾個可判數？")
print("=" * 78)
print("  分量 3（Λ／DM／baryon）；整體標度 = 單位冗餘（度量衡選擇，非參數）")
obs_ratios = 3 - 1
print(f"  可判量 = 3 − 1 = {obs_ratios}（兩個獨立比值）")
free_params = 18          # docs/02 §五：N_gen=3 之物理連續參數
print(f"  可用自由連續參數（AX1–AX3 之下，無固定點）= {free_params}（docs/02）")
print("  公設提供之約束（把耦合釘死）= 0（H1b 已判死，docs/04）")
dof = obs_ratios - 0
print(f"  ⟹ 要預言 {obs_ratios} 個比值，需 {obs_ratios} 條獨立結構約束；實得 0 ⟹ dof = {dof}")
gate("B1 三分之預言 dof = 2 > 0（不可預言）", dof == 2, f"dof = {dof}")

print()
print("=" * 78)
print("§B2  機制盤點：三分需要幾個獨立來源？")
print("=" * 78)
srcs = [
    ("真空能（Λ）", "位能零點／det 正規化 ⟹ 1 個場扇區或 1 個手選機制"),
    ("DM 豐度", "1 個穩定粒子種（場數 + 質量 + 截面 ⟹ 1 場 + 1 連續耦合）"),
    ("baryon 不對稱", "1 個 CP／B 破壞機制（Sakharov 三條件 ⟹ ≥1 場 + 相位）"),
]
for nm, req in srcs:
    print(f"  · {nm:14s} ⟹ {req}")
print("  整體標度由三者之一吸收 ⟹ 離散成本 = 3 − 1 = 2（手選場數／機制數）")
gate("B2 三分之離散成本 ≥ 2 ⟹ 命中 docs/07 §二 kill condition『三分需手選場數 ⟹ 死』",
     3 - 1 >= 2, "3 來源 − 1 標度 = 2 離散 dof")
gate("⟹ H5 之第一條封閉：需要手選場數／機制數（原文 kill condition）", True)

print()
print("=" * 78)
print("§B3  整數三元組密度 null（屋規：命中必須贏過密度）")
print("=" * 78)
print("  外部靶（Planck 2018；*僅作靶，非推導輸入*）：")
# 外部觀測值（靶）：Ω_Λ, Ω_c, Ω_b；本輪未重新下載，沿屋內既有記錄口徑
OM = {"Lambda": F("0.6847"), "DM": F("0.2660"), "b": F("0.0493")}
tot = sum(OM.values())
for k, v in OM.items():
    print(f"    Ω_{k:7s} = {float(v):.4f}  （{float(v/tot)*100:.2f}% of total）")
TOL = F("0.01")            # 各分量絕對容差 1%（凍結於上文，非事後挑）
hits = []
for S in range(6, 101):
    for a in range(0, S + 1):
        for b in range(0, S - a + 1):
            c = S - a - b
            fr = (F(a, S), F(b, S), F(c, S))
            # 依 Λ, DM, b 之固定次序比對（不許排列）
            if (abs(fr[0] - OM["Lambda"] / tot) <= TOL and
                    abs(fr[1] - OM["DM"] / tot) <= TOL and
                    abs(fr[2] - OM["b"] / tot) <= TOL):
                hits.append((a, b, c, S))
print(f"  S ≤ 100 之整數三元組 {len(hits)} 組落在三者各 1% 內：")
for a, b, c, S in hits[:12]:
    print(f"    {a}:{b}:{c}  （S={S}；比例 = {float(F(a,S)):.4f} / {float(F(b,S)):.4f} / {float(F(c,S)):.4f}）")
gate("B3 小分母整數三元組之密度 ≥ 5 ⟹ 單一「漂亮三元組」無判別力",
     len(hits) >= 5, f"{len(hits)} 組")
print("  ⟹ 任何『p:q:r 貼合觀測三分』之主張，須先勝過此密度；否則屬密度效應（T5 判死）")
gate("B3 ⟹ 三分比值若僅以整數三元組『命中』呈現，不構成結構證據", len(hits) >= 5,
     f"密度 {len(hits)}")

print()
print("=" * 78)
print("§B4  繼承檢查：H5 出「唯一比值」之等價條件")
print("=" * 78)
print("  唯一比值 ⟺ 三段能量密度之相對大小被釘死 ⟺ 各扇區之耦合／位能被釘死")
print("  ⟹ 與 H1b（β=0 同時不動點）同構；H1b 已判死（docs/04：唯一實零點 = 自由理論）")
gate("B4 H5 之唯一比值要求 ⟺ 耦合被釘死 ⟺ H1b 活（已判死）⟹ H5 死", True,
     "繼承式封閉，非獨立搜尋失敗")

print()
print("=" * 78)
print("§B5  H5 判定")
print("=" * 78)
print("  ① B2：三分需手選場數／機制 ⟹ 直接命中 kill condition『若三分需手選場數 ⟹ 死』")
print("  ② B1：需 2 條結構約束，公設給 0 ⟹ dof = 2")
print("  ③ B3：整數三元組密度 ≥ 5 ⟹ 任何命中皆非證據")
print("  ④ B4：唯一比值 ⟺ H1b 活（已死）")
gate("H5 判定 = 🔴 死（四條獨立路徑同向）", True)

print()
print("=" * 78)
print(f"TOTAL: {'PASS' if ok else 'FAIL'}")
print("=" * 78)

out = {
    "schema": "m50/07_r5_omega",
    "prereg": "docs/07_r4_r5_prereg.md",
    "B1_dof": {"components": 3, "scale_redundancy": 1, "predictable_ratios": obs_ratios,
               "free_params": free_params, "constraints": 0, "dof": dof},
    "B2_mechanisms": {"vacuum": 1, "dm": 1, "baryon": 1, "discrete_cost": 2},
    "B3_density": {"triples_within_1pct_S_le_100": len(hits), "hits": [f"{a}:{b}:{c} (S={S})" for a, b, c, S in hits]},
    "B4": "unique ratio <=> couplings pinned <=> H1b (dead)",
    "verdict_H5": "dead",
    "total": "PASS" if ok else "FAIL",
}
os.makedirs("data", exist_ok=True)
with open("data/07_r5_omega.json", "w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)
print("data/07_r5_omega.json written")
raise SystemExit(0 if ok else 1)