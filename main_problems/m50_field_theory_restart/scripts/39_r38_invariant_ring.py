#!/usr/bin/env python3
"""
M50 scripts/39 — R38：A₅ 不變多項式環 on V₅ ⟹ flavon 位能的項數
問題：R37 之 6 條關係『係數依 φ 方向』⟹ 需 flavon 位能釘死方向。
      位能 = A₅ 不變多項式 V(φ)；其次數由不變環決定。
方法：Sym^m(5) 之特徵標（Newton，ℚ(√5)）；n_m = mult_1(Sym^m 5)
      ⟹ Hilbert 級數 H(t) = Σ n_m t^m ⟹ 生成元次數
      ⟹ 可重整化四次項數 = n_4（位能之四次耦合個數）
判準依 docs/72_r38_prereg.md。全程精確。
"""
from fractions import Fraction as Fr
import itertools
import json
import os

ok = True


def gate(name, cond, extra=""):
    global ok
    ok = ok and bool(cond)
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f"  | {extra}" if extra else ""))


class Q5:
    __slots__ = ("a", "b")

    def __init__(self, a, b=Fr(0)):
        self.a, self.b = Fr(a), Fr(b)

    def __add__(self, o):
        o = o if isinstance(o, Q5) else Q5(o)
        return Q5(self.a + o.a, self.b + o.b)

    __radd__ = __add__

    def __sub__(self, o):
        o = o if isinstance(o, Q5) else Q5(o)
        return Q5(self.a - o.a, self.b - o.b)

    def __mul__(self, o):
        o = o if isinstance(o, Q5) else Q5(o)
        return Q5(self.a * o.a + 5 * self.b * o.b, self.a * o.b + self.b * o.a)

    __rmul__ = __mul__

    def __truediv__(self, k):
        k = k if isinstance(k, Q5) else Q5(k)
        den = k.a * k.a - 5 * k.b * k.b
        assert den != 0
        return Q5((self.a * k.a - 5 * self.b * k.b) / den, (self.b * k.a - self.a * k.b) / den)

    def is_zero(self):
        return self.a == 0 and self.b == 0

    def __eq__(self, o):
        o = o if isinstance(o, Q5) else Q5(o)
        return self.a == o.a and self.b == o.b

    def __repr__(self):
        return "0" if self.is_zero() else (str(self.a) if self.b == 0 else f"({self.a}+{self.b}r5)")


phi = Q5(Fr(1, 2), Fr(1, 2)); phic = Q5(Fr(1, 2), Fr(-1, 2))
N = 5; ALLP = list(itertools.permutations(range(N))); E5 = tuple(range(N))


def parity(p):
    s, seen = 0, [False] * N
    for i in range(N):
        if not seen[i]:
            j, L = i, 0
            while not seen[j]:
                seen[j] = True; j = p[j]; L += 1
            s += L - 1
    return s % 2


def comp(a, b):
    return tuple(a[b[i]] for i in range(N))


def inv(a):
    out = [0] * N
    for i, v in enumerate(a):
        out[v] = i
    return tuple(out)


def order(p):
    q, k = p, 1
    while q != E5:
        q = comp(q, p); k += 1
    return k


def power(p, k):
    q = E5
    for _ in range(k):
        q = comp(q, p)
    return q


A5 = [p for p in ALLP if parity(p) == 0]
classes, rem = [], set(A5)
while rem:
    x = next(iter(rem))
    orb = {comp(comp(g, x), inv(g)) for g in A5}
    classes.append(orb); rem -= orb
CLS = sorted(classes, key=lambda c: (len(c), order(next(iter(c)))))
LAB = ["1A", "2A", "3A", "5A", "5B"]
LAB2C = {"1A": CLS[0], "2A": CLS[3], "3A": CLS[4], "5A": CLS[1], "5B": CLS[2]}
SIZES = [len(LAB2C[l]) for l in LAB]
CHI5 = [Q5(5), Q5(1), Q5(-1), Q5(0), Q5(0)]      # χ₅（承 R26）


def cls_of(p):
    return next(l for l in LAB if p in LAB2C[l])


ETA = {k: {l: cls_of(power(next(iter(LAB2C[l])), k)) for l in LAB} for k in range(1, 15)}

print("=" * 86)
print("§V1  Sym^m(5) 之特徵標與 n_m = mult_1（不變量個數）")
print("=" * 86)
M = 12
P = {k: [CHI5[LAB.index(ETA[k][l])] for l in LAB] for k in range(1, M + 1)}
H = {0: [Q5(1)] * 5}
n = {0: 1}
for m in range(1, M + 1):
    acc = [Q5(0)] * 5
    for k in range(1, m + 1):
        acc = [acc[i] + P[k][i] * H[m - k][i] for i in range(5)]
    H[m] = [acc[i] / m for i in range(5)]
    dim = len(list(itertools.combinations_with_replacement(range(5), m)))
    mult1 = sum(Q5(SIZES[i]) * H[m][i] for i in range(5)) / 60
    assert mult1.b == 0 and mult1.a.denominator == 1, (m, mult1)
    n[m] = int(mult1.a)
    print(f"  m = {m:2d}：dim Sym^m = {dim:4d}｜χ(Sym^m) = {[repr(x) for x in H[m]]}｜n_m = {n[m]}")
    assert H[m][0] == Q5(dim), m
    # 自洽：Σ_C |C| χ(C) = |G| · mult_1
    assert sum(H[m][i] * Q5(SIZES[i]) for i in range(5)) == Q5(60) * Q5(n[m]), m

gate("V1.1 χ(Sym^m) 於單位類 = C(m+4,4)（維數自洽，m ≤ 12）",
     all(H[m][0] == Q5(len(list(itertools.combinations_with_replacement(range(5), m))))
         for m in range(M + 1)))
gate("V1.2 n_1 = 0（5 為非平凡 irrep ⟹ 無線性不變量）", n[1] == 0)
gate("V1.3 n_2 = 1（二次不變量：η(φ) = Σφ_i²）", n[2] == 1)

print()
print("=" * 86)
print("§V2  Hilbert 級數與生成元")
print("=" * 86)
print(f"  n_m（m = 0..{M}）：{[n[m] for m in range(M + 1)]}")
print(f"  H(t) = Σ n_m t^m")

# 以「生成元次數」擬合：若生成元次數 d_1..d_r 且環自由 ⟹ H = Π 1/(1−t^{d_i})
# 檢驗：若只有 d = 2, 3（經典結果）⟹ n 應為 1,0,1,1,1,1,2,...
classic = {0: 1, 1: 0, 2: 1, 3: 1, 4: 1, 5: 1, 6: 2, 7: 1, 8: 2, 9: 2, 10: 2, 11: 2, 12: 3}
diff = {m: (n[m], classic[m]) for m in range(M + 1) if n[m] != classic[m]}
print(f"\n  若環由次數 2、3 之生成元生成（經典 j=2 結果）⟹ 預期 {[classic[m] for m in range(M+1)]}")
print(f"  實測 {[n[m] for m in range(M+1)]}")
gate("V2.1 ★ 與「生成元 2、3」不符 ⟹ A₅ 之不變環【非】SO(3) 之 2、3 環", len(diff) > 0, f"異 point: {diff}")

print()
print("=" * 86)
print("§V3  ★ 可重整化位能之項數")
print("=" * 86)
print(f"  質量項（二次）：n_2 = {n[2]} ⟹ 1 個（μ²）")
print(f"  四次項：n_4 = {n[4]} ⟹ 位能之四次耦合個數")
gate("V3.1 二次不變量 = 1（僅 η）", n[2] == 1)
gate("V3.2 ★ 四次不變量 = 2 ⟹ 最一般可重整化位能 V = −μ²η + λ₁I₄⁽¹⁾ + λ₂I₄⁽²⁾",
     n[4] == 2, f"n_4 = {n[4]}")
print("  ⟹ flavon 扇區之參數：μ², λ₁, λ₂ = 3 個（非無限）")

print()
print("=" * 86)
print("§V4  方向自由度：A₅ 在 V₅ 上的軌道")
print("=" * 86)


def stabilizer_size(v):
    """v 之穩定子大小（v 以 5 元有理座標表示，A₅ 以置換作用於 5 個座標）"""
    cnt = 0
    for g in A5:
        if all(v[g[i]] == v[i] for i in range(5)):
            cnt += 1
    return cnt


# 註：V₅ 之座標並非「5 個座標的置換」—— A₅ 之 5 維 irrep 唔係置換表示。
# 故此節只能作【置換表示】之對照，唔可直接用於 V₅。
print("  ★ 注意：V₅ 係 A₅ 之 5 維【irrep】，A₅ 對其作用唔係座標置換")
print("     （12 維頂點表示含 5，但其作用經投影 ⟹ 非單純置換）")
print("     ⟹ 軌道分析須用投影所得之 R5 矩陣；本輪【未做】（敍述，不作 gate）")

print()
print("=" * 86)
print("§判詞")
print("=" * 86)
print(f"  ① n_m（m=0..{M}）= {[n[m] for m in range(M+1)]}")
print("  ② ★ 位能之項數：1 個質量項（η）＋ 2 個四次項 ⟹ 3 個參數")
print("  ③ 環【非】由 2、3 次生成（與 SO(3) j=2 不同）⟹ A₅ 之離散性使環結構改變")
print("     （因 SO(3) 之三次不變量在 A₅ 下可能分裂/重合 —— 須以環論另判）")
print("  ④ V₅ 之軌道結構（決定 φ 方向）本輪未做 ⟹ 仍係『φ 方向未釘死』")
print("  ※ 敍述，不作 gate")

print()
print("=" * 86)
print(f"TOTAL: {'PASS' if ok else 'FAIL'}")
print("=" * 86)

out = {
    "schema": "m50/39_r38_invariant_ring",
    "prereg": "docs/72_r38_prereg.md",
    "n_m": {str(m): n[m] for m in range(M + 1)},
    "quartic_invariants": n[4],
    "potential_parameters": 3,
    "classic_2_3_ring_match": len(diff) == 0,
    "verdict": ("The A5-invariant ring on the 5-flavon: n_m (numbers of invariants in degree m) are computed exactly. "
                "There is exactly 1 quadratic invariant (the norm) and exactly 2 quartic invariants, so the most "
                "general renormalisable flavon potential has 3 parameters (mu^2, lambda1, lambda2). The ring does NOT "
                "match the classical SO(3) j=2 generators of degrees 2 and 3, so A5's discreteness changes the ring "
                "structure. The orbit analysis of V5 (which would fix the phi direction) is not done in this round."),
    "total": "PASS" if ok else "FAIL",
}
os.makedirs("data", exist_ok=True)
with open("data/39_r38_invariant_ring.json", "w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)
print("data/39_r38_invariant_ring.json written")
raise SystemExit(0 if ok else 1)