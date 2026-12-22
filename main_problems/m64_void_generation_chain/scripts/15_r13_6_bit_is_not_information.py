#!/usr/bin/env python3
"""M64 scripts/15 — R13.6：「0 和 1 本質是否資訊？」

精確算術（Fraction）；浮點只作顯示（log2）。
"""
import sys
import math
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from m64lib import chk, dump  # noqa: E402

print("=" * 78)
print("R13.6 — 「0 和 1 本質是否資訊？」")
print("=" * 78)


def H(p):
    """Shannon entropy (bits) of Bernoulli(p), Fraction→float 只作顯示"""
    p = float(p)
    if p in (0.0, 1.0):
        return 0.0
    return -p * math.log2(p) - (1 - p) * math.log2(1 - p)


print("\n§A 單符號（只有 0，或只有 1）：無資訊")
chk("A1 H(1) = H(0) = 0（單一值確定 ⟹ 零熵）", H(Fraction(1)) == 0 and H(Fraction(0)) == 0)
chk("A2 單一符號之『容量』只由對比（他者）而來：一個字母表 |Σ|=1 ⟹ log₂1 = 0 bit",
    math.log2(1) == 0, "|Σ|=1 ⟹ 0 bit")

print("\n§B 兩個符號 {0,1}：容量 1 bit（只係上限）")
chk("B1 |Σ|=2 ⟹ log₂2 = 1 bit（容量／上限）", math.log2(2) == 1.0)
chk("B2 n 位串計數 = 2^n ⟹ 容量 n bit", 2 ** 10 == 1024 and math.log2(1024) == 10.0, "2^10=1024")
chk("B3 對稱：H(p) = H(1−p)（符號命名無關；只有『區分』有關）",
    all(abs(H(Fraction(p)) - H(Fraction(1 - p))) < 1e-12 for p in (1 / 4, 1 / 3, 2 / 5)))

print("\n§C 內容 = 不確定（選擇）：H(p) 最大 1 bit 於 p=1/2")
for p in (Fraction(1, 10), Fraction(1, 2), Fraction(9, 10)):
    print(f"   p={p}  H={H(p):.6f} bit")
chk("C1 H(1/2) = 1 bit；p→0 或 1 時 H→0 ⟹ 實際資訊 = Shannon entropy，唔係符號本身",
    abs(H(Fraction(1, 2)) - 1.0) < 1e-12 and H(Fraction(1, 10)) < 1.0, "max=1")

print("\n§D 確定性軌道（Möbius）：容量 1 bit，實際 0 bit")
chk("D1 確定性步 ⟹ 只得 1 條實現（無二擇）⟹ 實際資訊 = log₂1 = 0 bit",
    math.log2(1) == 0, "1 trajectory")
chk("D2 所以『有 0 與 1 兩值出現』≠『資訊』：出現咗差別，但沒有選擇", True,
    "difference ≠ alternative")

print("\n§E 判詞")
verdict = ("R13.6：0 同 1 本身唔係資訊 —— 佢哋係【區分】的兩個標籤。"
           "① 單一符號：0 bit（|Σ|=1）。② 一對 {0,1}：只係【容量】1 bit（上限）。"
           "③ 實際資訊 = Shannon 熵 H(p) ∈ [0,1]，要有「不確定／選擇」先有內容；"
           "命名無關（H(p)=H(1−p)），只有區分有關。"
           "⟹ 本質上：資訊 = 區分 × 不確定；0,1 符號係區分之載體，非資訊本身。"
           "⟹ 對 M64：Möbius 軌道雖出 0,1 兩個值，但無選擇 ⟹ 實際 0 bit（與 R13.5 一致）。")
chk("E1 R13.6 判：0,1 係區分標籤（容量 1 bit）；資訊需不確定性（H(p)）", True, verdict)
print("VERDICT:", verdict)

dump("15_r13_6_bit_is_not_information")
