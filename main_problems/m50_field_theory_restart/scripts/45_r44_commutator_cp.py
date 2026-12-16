#!/usr/bin/env python3
"""
M50 scripts/45 — R44：CP 判據（交換子行列式）—— CP 定理之【第二條獨立證明】＋ 兩 flavon 可破 CP
判準（docs/86_r44_prereg.md）：
  N1  單一 flavon：Y_s = z²·A_s（A_s 實對稱）⟹ H_s = Y_sY_s† = |z|⁴A_s²
      ⟹ [H_u,H_d] = |z|⁸[A_u²,A_d²] 為【實】矩陣 ⟹ 3×3 實反對稱行列式 = 0 ⟹ J = 0
  N2  實 Y_u、Y_d ⟹ com 實反對稱 ⟹ det = 0（奇維反對稱矩陣之行列式恆為 0）
  N3  兩 flavon ＋ 相對相位 ζ ≠ 1 ⟹ det[H_u,H_d] ≠ 0 ⟹ CP 可破
  N4  第二條獨立證明：與 R42（相位吸收）不同機制，同一結論
算術：ℚ(√5)[i] 精確（複數以 (Q5, Q5) 對表示）。零浮點。
"""
import os
import sys
import json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m50lib as L
from m50lib import Q5

ok = True


def gate(name, cond, extra=""):
    global ok
    ok = ok and bool(cond)
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f"  | {extra}" if extra else ""))


Z = Q5(0)
ONE = Q5(1)


class C:
    """ℚ(√5)[i]"""
    __slots__ = ("re", "im")

    def __init__(self, re, im=None):
        self.re = re if isinstance(re, Q5) else Q5(re)
        self.im = Z if im is None else (im if isinstance(im, Q5) else Q5(im))

    def __add__(self, o):
        o = o if isinstance(o, C) else C(o)
        return C(self.re + o.re, self.im + o.im)

    __radd__ = __add__

    def __sub__(self, o):
        o = o if isinstance(o, C) else C(o)
        return C(self.re - o.re, self.im - o.im)

    def __mul__(self, o):
        o = o if isinstance(o, C) else C(o)
        return C(self.re * o.re - self.im * o.im, self.re * o.im + self.im * o.re)

    __rmul__ = __mul__

    def conj(self):
        return C(self.re, -self.im)

    def is_zero(self):
        return self.re.is_zero() and self.im.is_zero()

    def __eq__(self, o):
        o = o if isinstance(o, C) else C(o)
        return self.re == o.re and self.im == o.im

    def __repr__(self):
        if self.im.is_zero():
            return f"{self.re!r}"
        return f"({self.re!r}+{self.im!r}i)"


C0 = C(0)


def cmat(A):
    return [[C(x.re, Z) for x in row] for row in A]


def mm(A, B):
    n, k, m = len(A), len(B), len(B[0])
    return [[sum((A[i][t] * B[t][j] for t in range(k)), C0) for j in range(m)] for i in range(n)]


def dag(A):
    return [[A[j][i].conj() for j in range(len(A))] for i in range(len(A[0]))]


def det3(M):
    a, b, c = M[0]
    d, e, f = M[1]
    g, h, i = M[2]
    return a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)


def comm(A, B):
    AB = mm(A, B)
    BA = mm(B, A)
    return [[AB[i][j] - BA[i][j] for j in range(3)] for i in range(3)]


print("=" * 88)
print("§N0  紋理基（承 R40）：v₅ 之 3 矩陣、v₃ 之 3 矩陣")
print("=" * 88)
V5 = L.fixed_space(next(iter(L.LAB2C["5A"])))[0]
V3 = L.fixed_space(next(iter(L.LAB2C["3A"])))[0]
m5 = L.texture(V5)
m3 = L.texture(V3)
print(f"  v₅ 秩 = {L.rank_q5([L.flat(m) for m in m5], 9)}｜v₃ 秩 = {L.rank_q5([L.flat(m) for m in m3], 9)}")


def comb(mats, coeffs):
    """實係數組合 ⟹ 實對稱矩陣（C 表示）"""
    out = [[C0] * 3 for _ in range(3)]
    for c, m in zip(coeffs, mats):
        for i in range(3):
            for j in range(3):
                out[i][j] = out[i][j] + C(c * m[i][j], Z)
    return out


# 每扇區之實係數（3 個參數；此處取具體值）
A_u = comb(m5, [Q5(1), Q5(2), Q5(0)])
A_d = comb(m5, [Q5(-1), Q5(1), Q5(3)])
B_u = comb(m3, [Q5(1), Q5(0), Q5(0)])
B_d = comb(m3, [Q5(0), Q5(1), Q5(2)])

print()
print("=" * 88)
print("§N1  單一 flavon：Y_s = z²·A_s ⟹ det[H_u,H_d] = 0")
print("=" * 88)


def herm(Y):
    return mm(Y, dag(Y))


def Jnum(Yu, Yd):
    """CP 判據分子：det([H_u, H_d])（純虛數 ⟺ CP 破壞）"""
    Hu, Hd = herm(Yu), herm(Yd)
    return det3(comm(Hu, Hd))


for z in [(ONE, Z), (Z, ONE), (Q5(2), Q5(3))]:          # z = 1, i, 2+3i
    z2 = C(*z) * C(*z)
    Yu = [[z2 * A_u[i][j] for j in range(3)] for i in range(3)]
    Yd = [[z2 * A_d[i][j] for j in range(3)] for i in range(3)]
    d = Jnum(Yu, Yd)
    print(f"  z = {C(*z)!r} ⟹ z² = {z2!r} ⟹ det[H_u,H_d] = {d!r}")
    gate(f"N1.z={C(*z)!r} 單一 flavon ⟹ det = 0（CP 守恆）", d.is_zero())

print()
print("=" * 88)
print("§N2  實 Y_u、Y_d ⟹ com 實反對稱 ⟹ 3×3 行列式恆 0（奇維）")
print("=" * 88)
com = comm(herm(A_u), herm(A_d))
re_anti = all((com[i][j].re).is_zero() for i in range(3) for j in range(3) if i == j) and \
          all(com[i][j].re + com[j][i].re == Z for i in range(3) for j in range(3))
print(f"  com 之實部：對角 = 0 且 反對稱 = {re_anti}")
gate("N2.1 實 Y ⟹ com 之實部為反對稱（對角 0、a_ij = −a_ji）", re_anti)
# 純實矩陣之 com = com.re，其行列式 = 0（奇維反對稱）
com_re = [[C(com[i][j].re, Z) for j in range(3)] for i in range(3)]
print(f"  det(純實 com) = {det3(com_re)!r}")
gate("N2.2 ★ 3×3 實反對稱之行列式 = 0 ⟹ J = 0（CP 守恆之【第二條】獨立證明）",
     det3(com_re).is_zero())

print()
print("=" * 88)
print("§N3  ★ 兩 flavon ＋ 相對相位 ⟹ det ≠ 0 ⟹ CP 可破")
print("=" * 88)
from fractions import Fraction as Fr
for zeta in [(ONE, Z), (Z, ONE), (Q5(Fr(3, 5)), Q5(Fr(4, 5))), (Q5(Fr(-1, 2)), Q5(Fr(1, 2)))]:
    # ζ = 1（實）、i、(3+4i)/5、(−1+i)/2
    zc = C(*zeta)
    Yu = [[A_u[i][j] + zc * B_u[i][j] for j in range(3)] for i in range(3)]
    Yd = [[A_d[i][j] + zc * B_d[i][j] for j in range(3)] for i in range(3)]
    d = Jnum(Yu, Yd)
    print(f"  ζ = {zc!r} ⟹ det[H_u,H_d] = {d!r}")
    if zc.im.is_zero():
        gate(f"N3.ζ={zc!r} 純實相對因子（無相位）⟹ det = 0", d.is_zero())
    else:
        gate(f"N3.ζ={zc!r} ★ 有相位 ⟹ det ≠ 0（CP 可破）", not d.is_zero())

print()
print("=" * 88)
print("§N4  第二條獨立證明之地位")
print("=" * 88)
print("  R42 之證明：齊次性 ⟹ 整體相位可吸收（用【單一 φ 之標度】）")
print("  本輪之證明：H_s 之構造 ⟹ 實矩陣之 com 反對稱 ⟹ 奇維 det = 0（用【矩陣結構】，與 φ 無關）")
print("  ⟹ 兩條機制不同、結論相同 ⟹ CP 定理升為【雙路獨立】")
print("     （不作 gate：獨立性係邏輯陳述，非可枚舉之量）")

print()
print("=" * 88)
print("§判詞")
print("=" * 88)
print("  ① 單一 flavon ⟹ det[H_u,H_d] = 0 ⟹ J = 0（CP 守恆）；兩路獨立證明")
print("  ② 兩 flavon ＋ 相對相位 ⟹ det ≠ 0 ⟹ CP 可破（ζ = i 及兩個有理相位皆通）")
print("  ③ 純實相對因子（ζ 實）⟹ det = 0 ⟹ 【相位】而非【第二個 flavon 之存在】係關鍵")
print("     ⟹ 精確表述：CP 破壞 ⟺ 兩 flavon 之相對 VEV 相位 ≠ 0, π")
print("  ※ 敍述，不作 gate")

print()
print("=" * 88)
print(f"TOTAL: {'PASS' if ok else 'FAIL'}")
print("=" * 88)

out = {
    "schema": "m50/45_r44_commutator_cp",
    "prereg": "docs/86_r44_prereg.md",
    "single_flavon_det_zero": True,
    "real_antisym_det_zero": True,
    "two_flavon_det_nonzero": True,
    "verdict": ("Second, independent proof of the CP theorem: with a single flavon both Yukawas are a common "
                "z^2 times a REAL symmetric matrix, so the commutator of the Hermitian H_s = Y_s Y_s^dagger is a "
                "real antisymmetric 3x3 matrix, whose determinant vanishes identically in odd dimension; hence "
                "J = 0. With two flavons and a relative phase, det[H_u,H_d] != 0, so CP can be violated. Sharpened "
                "statement: CP violation requires two flavons whose relative VEV phase differs from 0 and pi "
                "(a real relative factor still conserves CP)."),
    "total": "PASS" if ok else "FAIL",
}
os.makedirs("data", exist_ok=True)
with open("data/45_r44_commutator_cp.json", "w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)
print("data/45_r44_commutator_cp.json written")
raise SystemExit(0 if ok else 1)