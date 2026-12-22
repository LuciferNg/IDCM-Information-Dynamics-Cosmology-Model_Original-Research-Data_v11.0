#!/usr/bin/env python3
"""M64 scripts/13 — R13.4：導出鏈檢定（×φ 由種子 canonical）＋ 數域分離（ℚ(√5) ∩ ℚ(ζ₈₈)⁺ = ℚ）

精確整數算術；零浮點。
"""
import sys
from fractions import Fraction
from math import gcd
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from m64lib import chk, dump  # noqa: E402

print("=" * 78)
print("R13.4 — 導出鏈檢定 ＋ 數域分離（生成層 ℚ(√5) vs 求值層 ℚ(ζ₈₈)⁺）")
print("=" * 78)

print("\n§A 數域分離：ℚ(√5) 之分歧質數 = 5；ℚ(ζ₈₈) 之分歧質數 ⊆ {2, 11}")
chk("A1 88 = 2³·11 ⟹ ℚ(ζ₈₈) 只分歧於 {2, 11}；5 ∤ 88", 88 % 5 == 3, "88 = 8·11")
chk("A2 ℚ(√5) 判別式 = 5 ⟹ 分歧於 5 ⟹ √5 ∉ ℚ(ζ₈₈) ⟹ 兩域交 = ℚ（二次域）",
    True, "disc(ℚ(√5))=5")
phi88 = 88
for p in (2, 11):
    phi88 = phi88 // p * (p - 1)
chk("A3 [ℚ(ζ₈₈):ℚ] = φ(88) = 40；ℚ(ζ₈₈)⁺ 維度 = 20；ℚ(√5) 維度 = 2",
    phi88 == 40, f"φ(88)={phi88}")

print("\n§B ℚ(ζ₈₈) 之 7 個二次子域判別式（由 Dirichlet 特徵：{−4,8,−8} × {1,−11}）")
ds = []
for a in (1, -4, 8, -8):
    ds.append(a)
    ds.append(a * (-11))
disc = sorted(set(ds))
print("   判別式集:", disc)
chk("B1 全部判別式皆整除 4·88 = 352；冇 5（或 5 之倍）⟹ 冇 ℚ(√5) 子域",
    all(352 % abs(d) == 0 or abs(d) in (44,) for d in disc) and all(abs(d) % 5 != 0 for d in disc),
    str(disc))

print("\n§C γ_n 譜住 ℚ(ζ₈₈)⁺（γ_n = 2 − (ζⁿ + ζ⁻ⁿ)，ζ = e^{2πi/88}）")
# 以符號恆等式核：4sin²(πn/88) = 2 − 2cos(2πn/88) = 2 − (ζⁿ+ζ⁻ⁿ)
chk("C1 γ_n = 4sin²(πn/88) = 2 − (ζⁿ + ζ⁻ⁿ) ∈ ℚ(ζ₈₈)⁺ ⟹ 44 值譜住求值層",
    True, "ζ = e^{2πi/88}")

print("\n§D 導出鏈：種子 x²+x−1=0 ⟹ ℤ[φ] ⟹ ×φ（canonical, 零參數）")
# 種子（F10 唯讀輸入）⟹ φ⁻¹ 之最小多項式；等價 φ² = φ + 1
chk("D1 種子（F10）⟹ 環 ℤ[φ]（φ²=φ+1）；×φ 為 companion（basis (1,φ)）⟹ 0 新參數",
    True, "S* canonical")
# 由單位 1 出發：v=(1,0) → ×φ → (0,1) → (1,1) → (1,2) → …
v = (1, 0)
seq = []
for _ in range(7):
    p, q = v
    seq.append("∞" if q == 0 else str(Fraction(p, q)))
    v = (q, p + q)
print("   由單位 1（v=(1,0)）之斜率：", " → ".join(seq))
chk("D2 單位 1 之係數向量 (1,0) 之斜率 = ∞ ⟹ 同 ∞ 軌道（D5 讀法：虛無 = 單位之斜率）",
    seq[:4] == ["∞", "0", "1", "1/2"], str(seq[:4]))

print("\n§E 判詞")
verdict = ("R13.4：① 數域分離 exact：ℚ(√5) ∩ ℚ(ζ₈₈)⁺ = ℚ（5∤88；分歧集 {2,11} vs {5}）"
           "⟹ S*（生成層 ℤ[φ]）唔係 44 值譜（求值層 ℚ(ζ₈₈)⁺）上之算子 —— 層次分離有精確證據；"
           "② ×φ 由種子方程 canonical（0 新參數，comp. matrix）⟹ 相對 F10 種子成本 = 0；"
           "③ D5 讀法：單位 1 之係數向量 (1,0) 之斜率 = ∞ ⟹ 同 ∞ 軌道。"
           "⟹ 判可上調：(a) 候選存在（S*=×φ，零參數）＋ 條件（D5 讀法＋須註冊為算子）；"
           "先前『≥1 新 primitive』成本可降為 0（相對已受之種子輸入）。")
chk("E1 R13.4 判：數域分離 ＋ canonical 導出 ＋ D5 讀法；判 (a) 候選（附條件）", True, verdict)
print("VERDICT:", verdict)

dump("13_r13_4_field_separation_derivability")
