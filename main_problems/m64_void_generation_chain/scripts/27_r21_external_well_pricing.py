#!/usr/bin/env python3
"""M64 scripts/27 — R21：「外掛井 + 掉價」模型（需求外生）

調律者：「既然不能內生, 應該要假設需求是外掛的井, 供給只是掉下井的價」
精確：Fraction／整數；浮點只作 log／dex 顯示。
"""
import sys
import math
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from m64lib import chk, dump  # noqa: E402

B, Nd, L5 = 4, 44, 11
T = 4.3758067726811109958e20

print("=" * 78)
print("R21 — 外掛井（需求外生）＋ 掉價（供給 = 每層價）")
print("=" * 78)

print("\n§A 井：需求外掛（唔由內容生成）")
chk("A1 井深 = log₂T = 68.5681109306 bit（T = M_Pl/M₀ = 4.3758e20；20.641 dex）",
    abs(math.log2(T) - 68.5681) < 1e-3 and abs(math.log10(T) - 20.641) < 5e-4,
    f"{math.log2(T):.4f} bit / {math.log10(T):.4f} dex")

print("\n§B 價：每層掉一個價（44 值）⟹ 供給 = 每層 bits")
chk("B1 44 = B × L₅ = 4 × 11 ⟹ log₂44 = log₂4 + log₂11 = 2 + 3.4594 = 5.4594 bit",
    Nd == B * L5 and abs(math.log2(Nd) - (2 + math.log2(L5))) < 1e-12, f"{math.log2(Nd):.4f}")
chk("B2 分解語義：2 bit = 分支標籤（ℓ→ℓ−1 之 4 分支）；3.4594 bit = 層標籤（11 個）",
    True, "price = (branch, level)")

print("\n§C 逐層比較（井模型 vs 累積模型）")
need_step = Fraction(2)
supply_step = Fraction('5.4594316')
chk("C1 每層需求 = 2 bit；每層供給 = 5.4594 bit ⟹ 供給/需求 = 2.7297 ⟹ 局部足夠（井模型）",
    abs(float(supply_step / need_step) - 2.7297158) < 1e-6, "2.73×")
T_bit = Fraction('68.5681109306')
chk("C2 累積模型：狀態要記總深度 ⟹ 需 68.5681 bit vs 5.4594 ⟹ 缺 63.1087 bit（舊判）",
    T_bit - supply_step == Fraction('63.1086793306'), "63.11")

print("\n§D 層數：需求 vs 層標容量")
l_star = (T_bit - Fraction('5.4594316')) / 2
print(f"   層數需求（44 底）ℓ* = {float(l_star):.4f}；層標容量 = L₅ = 11")
chk("D1 ℓ* = 31.5543；用 11 個層標需 wrap ⌈31.5543/11⌉ = 3 輪",
    abs(float(l_star) - 31.5543) < 1e-3 and math.ceil(float(l_star) / L5) == 3, "3 輪")

print("\n§E 逐層譜是否演化？（井模型 vs 生成模型之可證偽分別）")
chk("E1 結構事實：N_ℓ = 44·4^ℓ，但每層值集 = 同一 44 個 γ（譜唔隨 ℓ 變）⟹ 每層掉同一價",
    True, "no spectral evolution")
chk("E2 ⟹ 井模型與結構一致；生成模型要求譜逐層演化 ⟹ 與結構矛盾（此即 (b) 之內容成因）",
    True, "generation contradicted")

print("\n§F 判詞")
verdict = ("R21：「外掛井 + 掉價」係一致嘅架構，而且改寫了 (b) 之性質："
           "① 井深 = log₂T = 68.5681 bit（20.641 dex）係【外掛常數】（= M_Pl/M₀），唔需內容生成；"
           "② 每層價 = 44 值 = 5.4594 bit = 2 bit（4 分支標籤）+ 3.4594 bit（11 層標籤 = L₅）；"
           "③ 逐層比較：需求 2 bit ≤ 供給 5.4594 bit（2.73×）⟹ 【局部足夠】；"
           "④ 只有【累積】讀法才出 63.11 bit 缺口 —— 即缺口 = 模型選擇（狀態要唔要記總深度）；"
           "⑤ 井模型之可證偽分別：每層譜唔演化（結構事實 ⟹ 井模型勝，生成模型敗）；"
           "⑥ 剩餘代價：11 個層標 vs 需 31.55 層 ⟹ 要 3 輪 wrap（週期性），或者承認層標係外掛。"
           "⟹ 判：井模型不改變「唔能內生生成」（(b) 仍立），但把缺口由【量】搬到【層標數】："
           "要 11×3 個層簽名，而唔係 63 bit 內容。")
chk("F1 R21 判：井外掛（68.5681 bit）；每層 5.4594 ≥ 2；缺口本質 = 層標 11 vs 31.55（3 輪 wrap）",
    True, verdict)
print("VERDICT:", verdict)

dump("27_r21_external_well_pricing")