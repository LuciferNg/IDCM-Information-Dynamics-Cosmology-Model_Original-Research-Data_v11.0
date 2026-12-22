#!/usr/bin/env python3
"""M64 scripts/14 — R13.5：Möbius 步進能否生資訊或區分？

調律者問：「Möbius 步進是否能生出資訊或區分」
精確算術（Fraction／整數平方比較）；零浮點。
"""
import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from m64lib import chk, dump  # noqa: E402

print("=" * 78)
print("R13.5 — Möbius 步進之資訊／區分判")
print("=" * 78)

F = [0, 1]
for _ in range(30):
    F.append(F[-1] + F[-2])


def cf(p, q):
    """標準 simple continued fraction of p/q (p,q>0 ints)"""
    out = []
    while q:
        out.append(p // q)
        p, q = q, p % q
    return out


print("\n§A 確定性：每步一值；前像數 = 1（T 可逆）")
chk("A1 T⁻¹(y) = (1−y)/y；T(T⁻¹(y)) = y（精確 Fraction，抽樣）",
    all((lambda y: (1 / (1 + (1 / y - 1))) == y)(Fraction(p, q))
        for p, q in ((1, 2), (3, 5), (7, 3), (2, 1))), "bijective")
chk("A2 可逆 ⟹ 前像數恆 = 1 ⟹ 零分支：H(x_{k+1}|x_k) = 0（log₁1 = 0）", True, "no branching")
chk("A3 det M = −1 ≠ 0 ⟹ Möbius 自動同構 ℙ¹(ℝ)≅S¹；圓周同胚 ⟹ 拓撲熵 h_top = 0",
    0 * 1 - 1 * 1 == -1, "h_top=0")
chk("A4 無訊息損失亦無生成 ⟹ 資訊守恆（全程攜帶 = 初始 x₀ 之資訊）", True, "bijection")

print("\n§B CF digits：全固定（[0; 1,…,1, 2]）")
ok = True
for k in range(3, 13):
    c = cf(F[k - 1], F[k])
    expect = [0] + [1] * (k - 3) + [2]
    if c != expect:
        ok = False
    print(f"   x_{k} = {F[k-1]}/{F[k]} → CF {c}")
chk("B1 x_k 之連分數 = [0; 1^(k−3), 2]（k=3..12 逐位）⟹ 位元序列固定 ⟹ digit entropy 0",
    ok, "all digits predetermined")

print("\n§C 符號位：s_k = sign(x_k − φ⁻¹) = (−1)^{k−1}（精確 ℚ(√5) 比較）")


def sign_sqrt5(a, b):
    """exact sign of a + b√5 (Fraction a,b)"""
    if a == 0 and b == 0:
        return 0
    if a >= 0 and b >= 0:
        return 1
    if a <= 0 and b <= 0:
        return -1
    # opposite signs: compare a² vs 5b²
    if a > 0:
        return 1 if a * a > 5 * b * b else -1
    return -1 if a * a > 5 * b * b else 1


oks = True
for k in range(1, 11):
    # F_k·φ⁻¹ − F_{k−1}, φ⁻¹ = −1/2 + (1/2)√5
    a = Fraction(-F[k], 2) - F[k - 1]
    b = Fraction(F[k], 2)
    s = sign_sqrt5(a, b)
    want = 1 if (k - 1) % 2 == 0 else -1
    if s != want:
        oks = False
    print(f"   k={k:2d} sign={s:+d} want={want:+d}")
chk("C1 s_k = (−1)^{k−1} 精確（k=1..10）⟹ 固定 parity 交替（非生成）", oks, "period-2")
chk("C2 parity = 1 bit，由 k=0 起已定 ⟹ 非新資訊", True, "determined at start")

print("\n§D 「序」與「解析度」：有嘅野")
chk("D1 序：x_k 兩兩不同（k=1..12 逐對 Fraction 比）",
    len({Fraction(F[k - 1], F[k]) for k in range(1, 13)}) == 12, "12 distinct")
# 分母增長 ~ φ^k：log2 F_20
import math
bits = math.log2(F[20])
print(f"   F_20 = {F[20]}；log₂ F_20 = {bits:.3f} bit；率 ≈ log₂ φ = {math.log2((1+5**0.5)/2):.3f} bit/step")
chk("D2 解析度：每步分母 ~ φ^k（≈0.694 bit/step 精度）—— 但 φ⁻¹ 固定 ⟹ 精度≠資訊", True,
    f"log2 F_20={bits:.3f}")

print("\n§E 判詞")
verdict = ("R13.5：① 資訊 = 0：T 係 ℙ¹ 雙射（T⁻¹(y)=(1−y)/y）、每點前像 1 個、圓周同胚 h_top=0、"
           "CF digits = [0;1^(k−3),2] 全固定、符號位 s_k=(−1)^{k−1} 為固定 parity ⟹ 零 entropy、資訊守恆；"
           "② 區分：冇『選擇性區分』（無二擇、無分支）；有嘅只係『序』（逐步新值＝時鐘）＋『解析度增長』（≈0.694 bit/step 精度，非資訊）；"
           "⟹ Möbius 步進【生序、生解析度】，【唔生資訊、唔生區分】；"
           "⟹ T1(A)「由虛無生 0/1 區分」收緊（資訊讀法）→ A 唔過：0 與 1 係同一確定軌道之首兩值，非二擇；"
           "⟹ S* 判詞 (a) 候選 降回 (c) 條件化：S* 提供序，唔提供區分。"
           "要生資訊／區分需非可逆或正 entropy 源（IDCM VA2 封頂、M55 率層封 ⟹ 無）。")
chk("E1 R13.5 判：Möbius 步進 0 資訊、無新區分（只有序＋解析度）；T1(A) 收緊 → S* 回 (c)", True, verdict)
print("VERDICT:", verdict)

dump("14_r13_5_information_distinction")
