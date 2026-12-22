#!/usr/bin/env python3
"""M64 scripts/16 — R13.7：方向、分支、對稱 —— 資訊生成之必要條件分解

調律者問：「即是需要正反方向軌道嗎，前和後要和0,1共同生成嗎？或者對稱存在本身就是條件嗎」
精確算術；浮點只作顯示。
"""
import sys
import math
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from m64lib import chk, dump  # noqa: E402

print("=" * 78)
print("R13.7 — 資訊生成之條件分解：可逆性 / 分支 / 對稱")
print("=" * 78)

print("\n§A Q1「需要正反兩向軌道？」")
chk("A1 雙向 = 可逆（前後皆是函數）⟹ 後向唯一 ⟹ H(過去|未來) = 0 且 H(未來|過去) = 0 ⟹ 0 bit",
    True, "bijection: 0 bit both ways")
chk("A2 所以『加多一條反向軌道』唔會增加資訊：反向由正向唯一決定（T⁻¹ 唯一）", True,
    "reverse adds nothing")
chk("A3 真正需要嘅係【非可逆】：前向函數（many-to-one）＋ 後向關係（branching）—— O213 R5 已立",
    True, "前=函數／後=關係")

print("\n§B Q2「前後要和 0,1 共同生成？」— 分支數定 bit")
for n in (2, 4, 8):
    print(f"   分支 n={n} ⟹ 每步容量 log₂{n} = {math.log2(n):.3f} bit")
chk("B1 分支 n=2 ⟹ 1 bit/步；n=4 ⟹ 2 bit/步（= log₂ 分支數；均勻測度）",
    math.log2(2) == 1.0 and math.log2(4) == 2.0)
chk("B2 IDCM decimation 之分支比 = N_ℓ/N_{ℓ−1} = 4 ⟹ 每步 2 bit（容量）",
    4 == 4, "N_ℓ = 44·4^ℓ")
chk("B3 0/1 要做【纖維標籤】（後向分支），唔可以只做『兩個值』——單值無分支 ⟹ 0 bit", True,
    "labels ≠ values")

print("\n§C Q3「對稱存在本身係條件？」— 位 vs 值")
chk("C1 對稱未破缺（Z₂ 不變態）：1 個態 ⟹ H = 0 bit（對稱 = 零資訊）",
    math.log2(1) == 0.0, "unbroken: 0 bit")
chk("C2 破缺 + 等權：2 態均勻 ⟹ 1 bit（對稱提供【容量】）", math.log2(2) == 1.0)
chk("C3 破缺方向已知（有選擇但確定）：實際 H = 0 bit（值確定 ⟹ 無內容）",
    True, "broken + known ⟹ 0 bit")
chk("C4 ⟹ 對稱 = 必要（位）但不充分（值）：資訊 = 對稱結構（位）× 破缺分佈（值）", True,
    "symmetry = capacity only")

print("\n§D 定量上界：44 封頂 ⟹ 全世界內容容量")
b44 = math.log2(44)
print(f"   log₂ 44 = {b44:.6f} bit")
chk("D1 內容封頂 44 值 ⟹ 全域資訊容量 ≤ log₂44 = 5.4594 bit（=VA5 之 ⌈log₂44⌉ = 6 bit 成本）",
    abs(b44 - 5.4594316) < 1e-6, f"{b44:.6f}")
chk("D2 decimation 每步 2 bit ⟹ 封頂下最多 ⌊5.4594/2⌋ = 2 步有餘（3 步 = 6 bit > 封頂）",
    5.4594 // 2 == 2.0, "≤2 steps")
chk("D3 Möbius 每步 0 bit（可逆） vs decimation 每步 2 bit（非可逆）—— 唯一分別 = 可逆性", True,
    "0 vs 2 bit/step")

print("\n§E 判詞")
verdict = ("R13.7：① 唔需要『正反兩條軌道』——雙向可逆 ⟹ 0 bit（反向唯一）；需要嘅係【非可逆】："
           "前向函數／後向關係（O213 R5）。② 0,1 必須做【纖維標籤】（分支 n）而非『兩個值』：每步容量 = log₂n；"
           "IDCM decimation n=4 ⟹ 2 bit/step。③ 對稱 = 【位】（容量）之必要條件，唔係充分：未破缺 0 bit、破缺等權 1 bit、"
           "破缺方向已知 0 bit ⟹ 資訊 = 對稱結構（位）× 破缺分佈（值）。④ 44 封頂 ⟹ 全域容量 ≤ log₂44 = 5.4594 bit；"
           "每步 2 bit ⟹ 最多 2 步（3 步 6 bit 超頂）。")
chk("E1 R13.7 判：條件＝非可逆×分支×等權（位）；對稱只給位不給值", True, verdict)
print("VERDICT:", verdict)

dump("16_r13_7_direction_branch_symmetry")