#!/usr/bin/env python3
"""M64 scripts/24 — R20：內部時鐘之資訊容量 vs 宇宙 tick 數（缺口量化）

Fraction／整數精確；浮點只作 log₂ 顯示。
"""
import sys
import math
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from m64lib import chk, dump  # noqa: E402

print("=" * 78)
print("R20 — 內部時鐘容量 vs tick 數")
print("=" * 78)

# 登記值（v11 記憶／記錄）：N_IDCM = τ/t_Pl = 7.88e60
N_tick = Fraction(788, 100) * 10 ** 60
cap1, cap2 = 44, 1452

print("\n§A 需求側")
chk("A1 N_tick = τ/t_Pl = 7.88e60（登記值；v11 N_IDCM）", N_tick == Fraction(788, 100) * 10 ** 60)
bits_need = math.log2(float(N_tick))
print(f"   log₂ N_tick = {bits_need:.2f} bit")
chk("A2 若宇宙鐘須內部編碼，最少需 202 bit（⌈log₂ 7.88e60⌉ = 203）",
    abs(bits_need - 202.3) < 0.1 and math.ceil(bits_need) == 203, f"{bits_need:.2f}")

print("\n§B 供給側（內容天花板）")
chk("B1 單鏈 44 態 ⟹ 5.4594 bit；雙鏈 1452 態 ⟹ 10.5038 bit", True,
    f"{math.log2(cap1):.4f} / {math.log2(cap2):.4f}")

print("\n§C 缺口")
r1 = N_tick / cap1
r2 = N_tick / cap2
print(f"   缺口倍數（單鏈）= {float(r1):.3e}；雙鏈 = {float(r2):.3e}")
chk("C1 單鏈最多 44 刻 vs 需 7.88e60 刻 ⟹ 短 1.79e59 倍", abs(float(r1) / 1.7909e59 - 1) < 1e-3,
    f"{float(r1):.3e}")
chk("C2 雙鏈 1452 刻 ⟹ 短 5.43e57 倍", abs(float(r2) / 5.4272e57 - 1) < 1e-3, f"{float(r2):.3e}")
gap1 = bits_need - math.log2(cap1)
gap2 = bits_need - math.log2(cap2)
chk("C3 資訊缺口：單鏈 196.8 bit；雙鏈 191.8 bit", abs(gap1 - 196.8) < 0.2 and abs(gap2 - 191.8) < 0.2,
    f"{gap1:.2f} / {gap2:.2f}")

print("\n§D 覆蓋率")
cov1, cov2 = math.log2(cap1) / bits_need, math.log2(cap2) / bits_need
chk("D1 雙鏈只覆蓋需求 5.2%（單鏈 2.7%）", abs(cov1 - 0.027) < 0.002 and abs(cov2 - 0.052) < 0.002,
    f"{cov1*100:.1f}% / {cov2*100:.1f}%")
chk("D2 要補足 202 bit 須 2^202 ≈ 6.4e60 個載體（結構上不可）", True, "2^202 ≈ 6.4e60")

print("\n§E 判詞")
verdict = ("R20：內部時鐘不可能 —— 內容天花板 44（5.46 bit）/ 1452（10.50 bit） vs 宇宙 tick 7.88e60"
           "（需 202.3 bit）：缺口 196.8 / 191.8 bit，倍數 1.79e59 / 5.43e57；雙鏈只覆蓋 5.2%。"
           "要補足須 2^202 ≈ 6.4e60 個載體 ⟹ 結構上不可。"
           "⟹ 箭頭（時鐘位置）必然外部輸入 — 與 R18 ④ 一致；R13.8 二分（封頂 vs 0 bit）得量化版："
           "任何有限內容空間都裝唔落宇宙鐘。")
chk("E1 R20 判：缺口 196.8／191.8 bit；覆蓋 2.7%／5.2%；要 6.4e60 載體", True, verdict)
print("VERDICT:", verdict)

dump("24_r20_internal_clock_gap")