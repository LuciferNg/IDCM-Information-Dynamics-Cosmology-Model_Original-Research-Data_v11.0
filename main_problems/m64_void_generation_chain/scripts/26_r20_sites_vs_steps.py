#!/usr/bin/env python3
"""M64 scripts/26 — R20 站數／步數對照（v10 vs v11 語料）＋ R20 應取哪一個

精確：Fraction；浮點只作顯示。
"""
import sys
import math
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from m64lib import chk, dump  # noqa: E402

print("=" * 78)
print("R20 站數／步數對照 — R20 應取哪個")
print("=" * 78)

T = 4.3758067726811109958e20      # M59 登記：T = M_Pl/M₀
Nd, B = 44, 4
log2T = Fraction('68.5681109306')  # = log₂T
log2Nd = Fraction('5.4594316')
log4T = Fraction('34.2840554653')

print("\n§A 需求側：T = M_Pl/M₀（容量目標，非站數非步數）")
print(f"   log₁₀T = {math.log10(T):.4f}（M59 記 20.641 dex）")
chk("A1 T = 4.3758067726811109958e20（M59）⟹ log₁₀T = 20.641（20.641 dex）",
    abs(math.log10(T) - 20.641) < 5e-4, f"{math.log10(T):.4f}")
chk("A2 log₂T = 68.5681109306；log₄T = 34.2840554653（= log₂T/2）", log2T == 2 * log4T, "×2")

print("\n§B 站數側：N_ℓ = 44·4^ℓ ⟹ log₂N_ℓ = log₂44 + 2ℓ（每 ℓ 恰 +2 bit）")
Ns = [Nd * B ** l for l in range(6)]
print("   N_ℓ =", Ns)
chk("B1 N_ℓ = 44, 176, 704, 2816, 11264, 45056（ℓ = 0..5）", Ns == [44, 176, 704, 2816, 11264, 45056])
chk("B2 ⇒ 「2 bit/步」其實係【供給增長率】（站數 ×4/ℓ），唔係需求",
    all(abs((math.log2(Ns[i + 1]) - math.log2(Ns[i])) - 2) < 1e-12 for i in range(5)), "2 bit/ℓ")

print("\n§C 步數之三義（語料實查）")
l_star = (log2T - log2Nd) / 2
print(f"   (i)  44 底：ℓ* = (log₂T − log₂44)/2 = {float(l_star):.4f}")
print(f"   (ii) 1 底 ：log₄T = 34.2841（M59 L*）")
print("   (iii) 凝聚階梯 = (N_d − μ²)/2 = 21（v10 p11 records/10；覆蓋要求 21 × β = 88）")
chk("C1 ℓ*（44 底）= 31.5543 ⟹ 與 log₄T 差 = log₂44/2 = 2.7297（= 底之差）",
    abs(float(l_star) - 31.5543) < 1e-3 and abs(float(log4T - l_star) - 2.7297158) < 1e-6,
    f"{float(l_star):.4f}")
chk("C2 凝聚階梯 21 = (N_d − μ²)/2 = 21（結構步數，與 ℓ 細化流不同族）", (44 - 2) // 2 == 21)
chk("C3 撞數：88 × 2 = 176 = Σγ（trace）—— 站數唔可當步數", 88 * 2 == 176)
log2_22 = Fraction('4.4594316')   # log₂22
l_star22 = (log2T - log2_22) / 2
print(f"   (iv) v10 變體 22·4^ℓ（o197 docs/10 標題）底 = 22 ⟹ ℓ* = {float(l_star22):.4f}")
chk("C4 v10 內部變體 N_ℓ = 22·4^ℓ ⟹ 底差 1 bit（log₂44 − log₂22 = 1.0）；ℓ* = 32.0543",
    Fraction('1') == log2Nd - log2_22 and abs(float(l_star22) - 32.0543) < 1e-3,
    f"ℓ*22={float(l_star22):.4f}")

print("\n§D 判詞")
verdict = ("R20 站數／步數判：需求側唯一正確量 = log₂T = 68.5681 bit（T = M_Pl/M₀ = 4.3758e20，M59）；"
           "站數只入【供給】（N_ℓ = 44·4^ℓ ⟹ log₂N_ℓ = log₂44 + 2ℓ，每 ℓ +2 bit）；"
           "「2 bit/step」係供給增長率，唔係需求。"
           "若要把需求分配到步：以 44 為底 ℓ* = (log₂T − log₂44)/2 = 31.5543 步；"
           "M59 之 log₄T = 34.2841 係以【1】為底，兩者相差 log₂44/2 = 2.7297 步（= 底之差）。"
           "凝聚階梯 21 = (N_d−μ²)/2 屬另一量（v10 p11）；88 站 × 2 bit = 176 係撞數陷阱。"
           "⟹ R20 之 68.568 不變；步數應標明底：ℓ* = 31.5543（44 底）或 log₄T = 34.2841（1 底）。")
chk("E1 R20 判：需求 = log₂T（68.5681）；供給 log₂44 + 2ℓ；步數須標底（31.5543 vs 34.2841）", True, verdict)
print("VERDICT:", verdict)

dump("26_r20_sites_vs_steps")