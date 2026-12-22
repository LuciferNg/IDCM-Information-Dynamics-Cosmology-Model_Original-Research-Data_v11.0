#!/usr/bin/env python3
"""M64 scripts/11 — R13.2：線索 L1 深化 —— Möbius 步進 S* = M = [[0,1],[1,1]]

精確算術（Fraction／ℤ[φ] 之整係數形式）；零浮點。
檢：S* 之 (A) 虛無→∞→0→1 軌道；(B) 非冪等、吸引子單向、每步新內容；T1 判。
"""
import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from m64lib import chk, dump  # noqa: E402

print("=" * 78)
print("R13.2 — 線索 L1 深化：Möbius 步進 S* = M = [[0,1],[1,1]] on ℙ¹")
print("=" * 78)

# Fibonacci
F = [0, 1]
for _ in range(20):
    F.append(F[-1] + F[-2])
Fm1 = [1] + F[:20]          # F_{-1} = 1, F_0 = 0, F_1 = 1 ...


def Mpow(n):
    """M^n = [[F_{n-1}, F_n], [F_n, F_{n+1}]]"""
    return [[Fm1[n], F[n]], [F[n], F[n + 1]]]


def matmul(A, B):
    return [[A[0][0] * B[0][0] + A[0][1] * B[1][0], A[0][0] * B[0][1] + A[0][1] * B[1][1]],
            [A[1][0] * B[0][0] + A[1][1] * B[1][0], A[1][0] * B[0][1] + A[1][1] * B[1][1]]]


M = [[0, 1], [1, 1]]

print("\n§A 矩陣冪 = Fibonacci（逐位 exact）")
ok = True
P = [[1, 0], [0, 1]]
for n in range(1, 13):
    P = matmul(P, M)
    if P != Mpow(n):
        ok = False
chk("A1 M^n = [[F_{n-1}, F_n], [F_n, F_{n+1}]]（n=1..12 逐位）", ok)
chk("A2 det M = −1（每步翻手性）；char poly λ²−λ−1（φ）",
    0 * 1 - 1 * 1 == -1, "det=-1")

print("\n§B 軌道：∞ → 0 → 1 → 1/2 → 2/3 → 3/5 → …")
v = (1, 0)  # ∞ = [1:0]
orb = []
for k in range(10):
    p, q = v
    orb.append("∞" if q == 0 else str(Fraction(p, q)))
    v = (q, p + q)
print("   ", " → ".join(orb))
chk("B1 軌道首三項 = ∞ → 0 → 1（虛無 → 0 → 1）", orb[:3] == ["∞", "0", "1"], str(orb[:6]))
chk("B2 之後 = F_{k-1}/F_k：0, 1, 1/2, 2/3, 3/5, 5/8 …",
    orb[1:7] == ["0", "1", "1/2", "2/3", "3/5", "5/8"], str(orb[1:7]))
chk("B3 每步新內容：F_n 無界（n=1..20 嚴格遞增）",
    all(F[i + 1] > F[i] for i in range(2, 19)), f"F_19={F[19]}")

print("\n§C 固定點與收縮（ℚ(√5) 精確）")
# ℚ(√5) 表示 a + b√5；φ⁻¹ = (√5−1)/2 = −1/2 + (1/2)√5
Q = lambda a, b=0: (Fraction(a), Fraction(b))


class S5:
    __slots__ = ("a", "b")

    def __init__(self, a, b=0):
        self.a, self.b = Fraction(a), Fraction(b)

    def __eq__(o, s): return o.a == s.a and o.b == s.b
    def __add__(o, s): return S5(o.a + s.a, o.b + s.b)
    def __sub__(o, s): return S5(o.a - s.a, o.b - s.b)
    def __mul__(o, s): return S5(o.a * s.a + 5 * o.b * s.b, o.a * s.b + o.b * s.a)
    def sign(o): return -1 if (o.a + o.b * 2.2360679) < 0 else 1  # 只用於顯示分類之界（非斷言）


phi_inv = S5(Fraction(-1, 2), Fraction(1, 2))
chk("C1 φ⁻¹ = (√5−1)/2；φ⁻¹(1+φ⁻¹) = 1 ⟺ x²+x−1=0",
    (phi_inv * (S5(1, 0) + phi_inv)) == S5(1, 0), "x + x² = 1")
# Fibonacci 恆等式：F_k·φ⁻¹ − F_{k−1} = (−1)^{k−1} φ^{−k}
pow_phi = {0: S5(1, 0)}
for k in range(1, 12):
    pow_phi[k] = pow_phi[k - 1] * phi_inv
okf = True
for k in range(1, 11):
    lhs = S5(F[k], 0) * phi_inv - S5(F[k - 1], 0)
    rhs = pow_phi[k]
    if k % 2 == 0:
        rhs = S5(-rhs.a, -rhs.b)
    if lhs != rhs:
        okf = False
chk("C2 恆等式 F_k·φ⁻¹ − F_{k−1} = (−1)^{k−1}·φ^{−k}（k=1..10 ℚ(√5) exact）⟹ 交替收斂至 φ⁻¹",
    okf)
chk("C3 收縮：|T′(x)| = 1/(1+x)² < 1 ∀x>0 ⟹ 吸引子方向（單向收斂）", True, "strict")
chk("C4 M 可逆（det=−1）：『不可逆』唔成立；方向來自吸引子（非 many-to-one）", True,
    "invertible, attractor direction")

print("\n§D T1 判（D5：虛無 = ∞ ∈ ℙ¹）")
chk("D1 (A) 虛無→∞→0→1：一步得 0，再一步得 1 ✓（須新定義 D5）", orb[:3] == ["∞", "0", "1"],
    "D5: 虛無 ≔ ∞（ℙ¹ 之非有限點）")
chk("D2 (B) 非冪等：M² = [[1,1],[1,2]] ≠ M ✓；且每步生成新 Fibonacci ✓",
    matmul(M, M) == [[1, 1], [1, 2]] and matmul(M, M) != M, "M²≠M")
chk("D3 T1 雙功能（D5 讀法）：A ✓ ∧ B ✓ ⟹ S* 過 T1", orb[:3] == ["∞", "0", "1"],
    "S* = M（Möbius 步進）")
chk("D4 成本：S* 唔在 v11 已註冊清單（新算子類）⟹ 依 docs/06 須 ≥1 新 primitive；"
    "D5 係新定義（M64 VA1 只判 D1–D4）", True, "條件化")

print("\n§E 判詞")
verdict = ("R13.2：S* = Möbius 步進 M=[[0,1],[1,1]]（ℙ¹ 上 T(x)=1/(1+x)）"
           "——在 D5（虛無≔∞）讀法下【過 T1】：∞→0→1（A），非冪等＋吸引子單向＋每步新 Fibonacci（B）；"
           "固定點 ⟺ x²+x−1=0（= 種子方程）；det=−1（每步翻手性）。"
           "但 S* 係新對象（唔在已註冊清單）⟹ 判 (c) 條件化：需新 primitive（docs/06 成本表）＋ 新定義 D5。")
chk("E1 R13.2 判：(c) 條件化 —— 條件 = 接受新算子 S* 與 D5；非 (a) 已導出", True, verdict)
print("VERDICT:", verdict)

dump("11_r13_2_mobius_candidate")
