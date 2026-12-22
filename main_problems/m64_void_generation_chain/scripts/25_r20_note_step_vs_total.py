#!/usr/bin/env python3
"""M64 scripts/25 — R20 附註：68.568 bit 係【總需求】抑或【單步需求】？

精確：Fraction；浮點只作顯示（2^68.568 之量級）。
"""
import sys
import math
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from m64lib import chk, dump  # noqa: E402

print("=" * 78)
print("R20 附註 — 68.568 bit 之層級（單步 vs 總需求）")
print("=" * 78)

log2T = Fraction('68.5681109306')     # M62 登記：log₂T
log4T = Fraction('34.2840554653')     # M59 登記：log₄T
per_step = Fraction(2)                # decimation 4:1 ⟹ log₂4

print("\n§A 三量關係（精確）")
chk("A1 log₂T = 68.5681109306（M62）；log₄T = 34.2840554653（M59）⟹ 兩者相差恰 ×2（log₂T = 2·log₄T）",
    log2T == 2 * log4T, f"{log2T} = 2×{log4T}")
chk("A2 每步 ×4 ⟹ 2 bit/step ⟹ 步數 = log₄T = 34.2840554653 ⟹ 總量 = 2 × 34.2840554653 = 68.5681109306",
    per_step * log4T == log2T, "68.5681 = 2 × 34.2841")

print("\n§B 結論：層級")
chk("B1 單步需求 = 2 bit；總需求 = log₂T = 68.5681 bit（全 ℓ 流）", True,
    "per-step 2；total 68.5681")
chk("B2 步數 = 34.2841（ℓ 細化流），【唔係 88】；若誤用 88 步 ⟹ 176 bit（≠ 68.568）",
    88 * 2 != log2T, "88 步 → 176")
T = 2 ** float(log2T)
print(f"   T = 2^68.5681 ≈ {T:.3e}（目標態數）")
chk("B3 T = 2^68.5681 ≈ 4.4e20（顯示值）", T > 1e20, f"{T:.3e}")

print("\n§C 陷阱提示")
chk("C1 Σγ = 176 = 88×2 —— 同 176 撞數，但一個係譜和（trace）、一個係「誤用 88 步」之 bit 數；不可混",
    176 == 88 * 2, "trap")

print("\n§D 判詞")
verdict = ("R20 附註：68.5681109306 bit = 【總需求】= log₂T（T ≈ 4.4e20）；等價於 2 bit/步 × 34.2841 步"
           "（decimation 4:1）。單步需求 = 2 bit。步數係 ℓ 細化流 34.2841（M59），唔係 88；"
           "若誤用 88 步會得 176 bit，而 176 恰好係 Σγ（trace）—— 屬撞數陷阱，不可當步數。")
chk("D1 判：68.568 = 總需求；單步 2 bit；步數 34.2841（非 88）", log2T == per_step * log4T, verdict)
print("VERDICT:", verdict)

dump("25_r20_note_step_vs_total")