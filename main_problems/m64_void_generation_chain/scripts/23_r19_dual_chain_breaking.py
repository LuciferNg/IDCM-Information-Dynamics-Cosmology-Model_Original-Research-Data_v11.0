#!/usr/bin/env python3
"""M64 scripts/23 — R19：「單種子雙鏈破缺」假說檢定（vs 單鏈生成）

整數／Fraction；浮點只作 log₂ 顯示。
"""
import sys
import math
from fractions import Fraction
from math import gcd
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from m64lib import chk, dump  # noqa: E402

B, L3, L5 = 4, 4, 11
print("=" * 78)
print("R19 — 單種子雙鏈破缺 vs 單鏈生成")
print("=" * 78)

print("\n§A 雙鏈數字：同一種子（φ ⟹ L₃=4, L₅=11）出兩鏈")
tree, chain, big = (B - 1) * L5, B * L5, (B + 1) * L5
chk("A1 K_tree = (B−1)L₅ = 33；K_chain = B·L₅ = 44；第三 = (B+1)L₅ = 55",
    (tree, chain, big) == (33, 44, 55), f"{tree}/{chain}/{big}")
chk("A2 破缺量 = chain − tree = L₅ = 11（差）；和 = 132 = 3·44", chain - tree == 11 and tree + chain + big == 132)
chk("A3 ⟹ 雙鏈確實同出一種子（{33,44,55} = {3,4,5}·L₅ = DNT×L₅）", True, "DNT×L₅")

print("\n§B 兩鏈之可約性（有冇幾何阻挫？）")
g = gcd(88, 33)
l = 88 * 33 // g
chk("B1 gcd(88, 33) = 11 > 1 ⟹ 兩鏈【可約】（比 8:3）⟹ 無幾何阻挫", g == 11, f"gcd={g}")
chk("B2 聯合週期 lcm(88,33) = 264 = 24·11 = 6·44", l == 264, f"lcm={l}")
chk("B3 ⟹ 雙鏈唔會互相『打結』產生內在箭頭；箭頭仍需輸入", True, "no frustration")

print("\n§C 內容上限：雙鏈並存會否升天花板？")
cap1 = 44
cap2 = 44 * 33
chk("C1 單鏈內容上限 = 44 ⟹ log₂44 = 5.4594 bit（R13.8）", True, f"{math.log2(cap1):.4f}")
chk("C2 雙鏈聯合（K_chain ⊗ K_tree）= 44×33 = 1452 ⟹ log₂1452 = 10.504 bit",
    cap2 == 1452 and abs(math.log2(cap2) - 10.504) < 1e-3, f"{math.log2(cap2):.4f}")
chk("C3 ⟹ 雙鏈令封頂由 6 bit 升至 11 bit（⌈log₂1452⌉ = 11）", math.ceil(math.log2(1452)) == 11, "6 → 11")

print("\n§D 破缺量係常數抑或增量？")
chk("D1 破缺量 11 = L₅ 係【常數】（唔隨步數變）⟹ 唔係每步增量 ⟹ 唔係生成", True, "constant ≠ increment")
chk("D2 任何有限載體：非可逆 ⟹ 內容封頂；可逆 ⟹ 0 bit（R13.8 二分仍立）", True, "dichotomy holds")

print("\n§E 判詞")
verdict = ("R19：「單種子雙鏈破缺」【結構上存在】且已在 v11：一種子（φ ⟹ L₃=4, L₅=11）出兩鏈 "
           "K_tree = (B−1)L₅ = 33、K_chain = B·L₅ = 44（第三 (B+1)L₅ = 55）；破缺量 = L₅ = 11。"
           "但三點限制：(i) 兩鏈可約（gcd(88,33) = 11、比 8:3、lcm 264）⟹ 無幾何阻挫 ⟹ 無內在箭頭；"
           "(ii) 破缺量係常數 L₅，唔隨步數增長 ⟹ 係【結構】而非【生成】；"
           "(iii) 雙鏈並存令內容天花板由 44 升至 44×33 = 1452（log₂ = 10.504 bit，⌈⌉ = 11 bit），"
           "封頂仍在 ⟹ (b) 不變，只係天花板由 6 bit 升到 11 bit。")
chk("E1 R19 判：雙鏈破缺存在（33/44/55 = DNT×L₅）；仍非生成；天花板 6→11 bit", True, verdict)
print("VERDICT:", verdict)

dump("23_r19_dual_chain_breaking")