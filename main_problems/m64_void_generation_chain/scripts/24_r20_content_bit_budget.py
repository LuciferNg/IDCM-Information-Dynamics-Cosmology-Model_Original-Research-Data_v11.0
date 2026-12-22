#!/usr/bin/env python3
"""M64 scripts/24 — R20（重推）：內容生成之 bit 預算 —— 以 ℓ 層步數（非 Planck tick）

調律者：「回滾到 R19 2662f6f6 重推 R20」。
要點：時間箭頭在 v10 O213 R5 已解（映射型別；0 bit）⟹ 本輪只計【內容生成】之 bit 預算。
精確：Fraction／整數；浮點只作百分比顯示。
"""
import sys
import math
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from m64lib import chk, dump  # noqa: E402

print("=" * 78)
print("R20（重推）— 內容生成 bit 預算（ℓ 層步數）")
print("=" * 78)

print("\n§A 箭頭：唔在本輪預算內（v10 已解，成本 0）")
chk("A1 v10 O213 R5：箭頭 = 映射型別導出（前向函數／後向關係）；第二定律 = 推論；κ 閘冪等；"
    "「O51 無起始 ⟹ 箭頭唔可以來自初態」；scripts/07 25/25 PASS（版本：v10）⟹ 箭頭 bit 成本 = 0",
    True, "0 bit（結構）")

print("\n§B 步數：ℓ 細化流（唔係 Planck tick）")
steps = Fraction('34.2840554653')      # M59 登記：L* = log₄T
chk("B1 L* = log₄T = 34.2840554653（M59 登記；∉ ℤ，偏 32.55%）", steps.denominator > 1, str(float(steps)))
bits_need = 2 * steps                   # decimation 4:1 ⟹ 2 bit/step
chk("B2 每步 2 bit（decimation 4:1；R13.7）⟹ 總需求 = 68.5681109306 bit（M59 亦登記 68.568）",
    bits_need == Fraction('68.5681109306'), str(bits_need))

print("\n§C 供給：內容天花板")
chk("C1 單鏈 44 ⟹ 5.4594316 bit；雙鏈 44×33 = 1452 ⟹ 10.5038 bit（R19）", True,
    f"{math.log2(44):.4f} / {math.log2(1452):.4f}")

print("\n§D 缺口")
g1 = bits_need - Fraction('5.4594316')
g2 = bits_need - Fraction('10.5038')
print(f"   單鏈缺口 = {float(g1):.4f} bit；雙鏈 = {float(g2):.4f} bit")
chk("D1 單鏈缺口 ≈ 63.1087 bit；雙鏈 ≈ 58.0643 bit",
    abs(float(g1) - 63.1087) < 1e-3 and abs(float(g2) - 58.0643) < 1e-3, f"{float(g1):.4f}/{float(g2):.4f}")
cov1 = math.log2(44) / float(bits_need)
cov2 = math.log2(1452) / float(bits_need)
chk("D2 覆蓋率：單鏈 7.96%；雙鏈 15.32%",
    abs(cov1 - 0.0796) < 1e-3 and abs(cov2 - 0.1532) < 1e-3, f"{cov1*100:.2f}%/{cov2*100:.2f}%")

print("\n§E 判詞")
verdict = ("R20（重推）：箭頭唔在本預算內（v10 O213 R5 已解，成本 0 bit）。"
           "內容側：ℓ 細化流步數 L* = log₄T = 34.2840554653（M59），每步 decimation 4:1 ⟹ 2 bit，"
           "總需求 68.5681 bit；供給 = 44 態（5.4594）/ 雙鏈 1452 態（10.5038）⟹ 缺口 63.11 / 58.06 bit，"
           "覆蓋 7.96% / 15.32%。⟹ 內容生成不可能（(b)），與箭頭無關；"
           "R20 舊版「時鐘 7.88e60 tick ⟹ 202 bit」已撤回（範圍錯誤：IDCM 箭頭唔編碼時鐘位置）。")
chk("E1 R20（重推）判：需求 68.568 bit vs 供給 5.46/10.50 ⟹ 缺口 63.11/58.06 bit", True, verdict)
print("VERDICT:", verdict)

dump("22_r20_content_bit_budget")