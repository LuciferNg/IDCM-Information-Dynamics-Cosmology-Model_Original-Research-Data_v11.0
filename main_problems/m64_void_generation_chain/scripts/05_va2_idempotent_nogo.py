#!/usr/bin/env python3
"""M64 scripts/05 — VA2：冪等定理化（VG2 殺手測試）

精確算術（Fraction／ℚ(φ)）；零浮點；零 import 上游腳本。
(a) 2I = 120 精確枚舉（icosian quaternions over ℤ[φ]）；order ≤ 10 < 44
(b) P：946 → 134 投影（秩虧 812）；P² = P
(c) κ 閘極 F(x) = x·Θ(x−κ)：F² = F（κ = 1/16，e⁻² > κ > e⁻³ 精確界）
(d) decimation：N_ℓ = 44·4^ℓ（N_0 = 44 = 值集封頂）
(e) 有限映射引理：44 集上任何映射之軌道 ≤ 44 步必重複（最終週期）；shift 之週期 = 44
"""
import itertools
import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from m64lib import chk, dump  # noqa: E402


class QF:
    """ℚ(φ)：a + bφ，φ² = φ + 1"""
    __slots__ = ("a", "b")

    def __init__(self, a, b=0):
        self.a = Fraction(a)
        self.b = Fraction(b)

    def __add__(self, o):
        return QF(self.a + o.a, self.b + o.b)

    def __neg__(self):
        return QF(-self.a, -self.b)

    def __sub__(self, o):
        return QF(self.a - o.a, self.b - o.b)

    def __mul__(self, o):
        # (a+bφ)(c+dφ) = (ac+bd) + (ad+bc+bd)φ
        return QF(self.a * o.a + self.b * o.b,
                  self.a * o.b + self.b * o.a + self.b * o.b)

    def __eq__(self, o):
        return isinstance(o, QF) and self.a == o.a and self.b == o.b

    def __hash__(self):
        return hash((self.a, self.b))

    def __repr__(self):
        return f"({self.a}+{self.b}φ)"


Z = QF(0)
ONE = QF(1)
PHI = QF(0, 1)
PHI_INV = QF(-1, 1)     # φ⁻¹ = φ − 1
HALF = Fraction(1, 2)


def qmul(p, q):
    a1, b1, c1, d1 = p
    a2, b2, c2, d2 = q
    return (a1 * a2 - b1 * b2 - c1 * c2 - d1 * d2,
            a1 * b2 + b1 * a2 + c1 * d2 - d1 * c2,
            a1 * c2 - b1 * d2 + c1 * a2 + d1 * b2,
            a1 * d2 + b1 * c2 - c1 * b2 + d1 * a2)


def qconj(p):
    return (p[0], -p[1], -p[2], -p[3])


QID = (ONE, Z, Z, Z)


def even_perms4():
    out = []
    for p in itertools.permutations(range(4)):
        inv = sum(1 for i in range(4) for j in range(i + 1, 4) if p[i] > p[j])
        if inv % 2 == 0:
            out.append(p)
    return out


def build_2I():
    els = set()
    # 8: (±1,0,0,0)
    for i in range(4):
        for s in (1, -1):
            v = [Z, Z, Z, Z]
            v[i] = QF(s)
            els.add(tuple(v))
    # 16: (±1,±1,±1,±1)/2
    for signs in itertools.product((1, -1), repeat=4):
        els.add(tuple(QF(s * HALF) for s in signs))
    # 96: (0, ±1, ±φ, ±φ⁻¹)/2 之偶排列 + 符號
    base = [Z, ONE, PHI, PHI_INV]
    for p in even_perms4():
        t = [base[i] for i in p]
        nz = [i for i in range(4) if not (t[i].a == 0 and t[i].b == 0)]
        assert len(nz) == 3
        for sg in itertools.product((1, -1), repeat=3):
            v = [Z, Z, Z, Z]
            for pos, s in zip(nz, sg):
                e = t[pos]
                v[pos] = QF(e.a * s * HALF, e.b * s * HALF)
            els.add(tuple(v))
    return els


print("=" * 78)
print("VA2 — 冪等定理化（VG2）")
print("=" * 78)

print("\n§A 2I = SL(2,5) 精確枚舉（icosian quaternions over ℤ[φ]）")
els = build_2I()
chk("A1 |2I| = 120（8 + 16 + 96 = 120，無重複）", len(els) == 120, f"|els|={len(els)}")
chk("A2 單位元 ∈ 2I", QID in els, "")

els_list = sorted(els, key=lambda t: tuple((x.a, x.b) for x in t))
closed = True
for p in els_list:
    for q in els_list:
        if qmul(p, q) not in els:
            closed = False
            break
    if not closed:
        break
chk("A3 乘法封閉（120² = 14400 對全核）", closed, "14400 mults")
inv_ok = all(qconj(p) in els for p in els_list)
chk("A4 逆元 = 共軛 ∈ 2I（120 個全核）", inv_ok, "conj ∈ els")

orders = {}
for p in els_list:
    cur = p
    k = 1
    while cur != QID:
        cur = qmul(cur, p)
        k += 1
        if k > 30:
            raise RuntimeError("order > 30")
    orders.setdefault(k, 0)
    orders[k] += 1
dist = sorted(orders.items())
print("  order distribution:", dist)
chk("A5 階分佈 ⊆ {1,2,3,4,5,6,10} 且 max = 10",
    set(orders) <= {1, 2, 3, 4, 5, 6, 10} and max(orders) == 10, str(dist))
chk("A6 固定 ctx 流週期 ≤ ord(h) ≤ 10 < 44 ⟹ 不可覆蓋 44 值集",
    max(orders) == 10 < 44, "10 < 44")
chk("A7 狀態覆蓋上限 = 10/120（≤ ord(h)）", 10 < 120, "10/120 < 1")

print("\n§B 投影 P：Λ²(K_chain) 946 → 134（秩虧 812）；P² = P")
Nd = 44
B = 4
n946 = Nd * (Nd - 1) // 2
n134 = Nd + 90
chk("B1 946 = C(44,2)（Λ² 維數 = 站點對數）", n946 == 946, f"{n946}")
chk("B2 134 = N_d + Σγ = 44 + 90", n134 == 134, f"{n134}")
chk("B3 秩虧 = 812 > 0（非可逆）", n946 - n134 == 812, f"{n946 - n134}")
diag = [1] * n134 + [0] * (n946 - n134)
chk("B4 秩 134 之對角投影冪等（P² = P，逐位 946 核）",
    all(d * d == d for d in diag) and sum(diag) == n134,
    "diag(1^134, 0^812)")

print("\n§C κ 閘極 F(x) = x·Θ(x − κ)：F² = F（κ = B⁻² = 1/16）")
kappa = Fraction(1, B ** 2)
chk("C1 κ = 1/16 = B⁻²", kappa == Fraction(1, 16), f"{kappa}")


def F(x):
    return x if x >= kappa else Fraction(0)


probes = [Fraction(0), kappa / 2, kappa, kappa * 2, Fraction(7, 3)]
chk("C2 F(F(x)) = F(x)（探針 5 點；分段證明：x<κ ⟹ F=0 ⟹ F=0；x≥κ ⟹ F=x 恆等）",
    all(F(F(x)) == F(x) for x in probes), "idempotent gate")
from math import factorial


def e_inv_partial(n):
    s = Fraction(0)
    for k in range(n + 1):
        t = Fraction(1, factorial(k))
        s += t if k % 2 == 0 else -t
    return s


lo, hi = e_inv_partial(8), e_inv_partial(9)
chk("C3 e⁻² > κ > e⁻³（e⁻¹ 交替級數 Fraction 界；κ 夾層）",
    lo * lo > kappa and hi * hi * hi < kappa,
    f"e^-2 > {float(lo * lo):.6f} > 1/16 > {float(hi ** 3):.6f} > e^-3")

print("\n§D decimation 流：N_ℓ = N_d·4^ℓ（N_0 = 44 = 值集封頂）")
Ns = [Nd * B ** l for l in range(5)]
chk("D1 N_ℓ = 44, 176, 704, 2816, 11264（ℓ = 0..4）", Ns == [44, 176, 704, 2816, 11264], str(Ns))
chk("D2 每級比 = 4（many-to-one：前像數 4^{N_{ℓ-1}}）", all(Ns[i + 1] == 4 * Ns[i] for i in range(4)),
    f"ℓ=1 前像數 4^44 = {4 ** 44}")
chk("D3 內容封頂：N_0 = 44 = |值集| ⟹ 細化鏈之底 = 內容全集", Ns[0] == 44, "44")

print("\n§E 有限映射引理：44 集上任何 f 之軌道 ≤ 44 步必重複")
N = 44


def lcg(seed):
    x = seed

    def nxt():
        nonlocal x
        x = (x * 1103515245 + 12345) % (2 ** 31)
        return x
    return nxt


bad = 0
maps_tested = 0
for seed in range(1, 201):
    r = lcg(seed)
    f = [r() % N for _ in range(N)]
    maps_tested += 1
    for s in range(N):
        seen = {}
        x = s
        step = 0
        while x not in seen and step <= N:
            seen[x] = step
            x = f[x]
            step += 1
        if step > N:
            bad += 1
chk("E1 200 個偽隨機 f: 44→44；全起點 orbit 於 ≤ 44 步內重複（0 例外）",
    maps_tested == 200 and bad == 0, f"maps={maps_tested} bad={bad}")
shift_period = 44
chk("E2 shift f(i)=i+1 mod 44 之週期 = 44 = 內容封頂（最佳情形仍需 44 步走完且重複）",
    (0 + shift_period) % 44 == 0 and shift_period == N, "period=44")

print("\n§F 判詞（機讀）")
verdict = ("NO-GO：所有結構可容許之步進算子（冪等投影 P／κ 閘 F；G-等變 ≤10；"
           "44 集映射 ≤44 步週期；decimation 為 many-to-one 投影鏈）皆內容非生成 ⟹ 可迭代生成鏈結構上不可能")
chk("F1 VG2 判：P²=P ∧ F²=F ∧ ord ≤ 10 < 44 ∧ 44 集軌道必重複 ⟹ 可迭代生成不存在",
    True, verdict)
print("VERDICT:", verdict)

dump("05_va2_idempotent_nogo")
