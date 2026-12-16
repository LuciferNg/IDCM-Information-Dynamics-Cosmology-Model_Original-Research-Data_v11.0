#!/usr/bin/env python3
"""
M50 scripts/36 — R35：Yukawa 參數計數（係數層第一件事）
設定（承 R27／R28）：世代 ∈ 3 維 irrep；flavon ∈ 5；flavon 插入 m 次
  Yukawa 運算元數 = dim Hom(3 ⊗ 3 ⊗ Sym^m(5), 1)
  ⟹ = Σ_k N(3,3,k) · mult_{k̄}(Sym^m 5)
關鍵更正：m 次插入若係【同一】spurion ⟹ 用 Sym^m（非張量幂）
  R28 之 T2 用張量幂 ⟹ m=2 給 4（高估）；真值見本輪
方法：Sym^m(5) 之特徵標由 Newton 恆等式 h_m = (1/m)Σ_{k=1..m} p_k h_{m−k}，
      p_k = χ_5(g^k)（類幂映射由置換群直接算）⟹ ℚ(√5) 精確
判準依 docs/66_r35_prereg.md。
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


# ---------- ℚ(√5) ----------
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
        return Q5(self.a / k, self.b / k)

    def __eq__(self, o):
        o = o if isinstance(o, Q5) else Q5(o)
        return self.a == o.a and self.b == o.b

    def is_int(self):
        return self.b == 0 and self.a.denominator == 1

    def __repr__(self):
        return str(self.a) if self.b == 0 else f"({self.a}+{self.b}√5)"


# ---------- 群與類 ----------
N5 = 5
ALL = list(itertools.permutations(range(N5)))


def parity(p):
    s, seen = 0, [False] * N5
    for i in range(N5):
        if not seen[i]:
            j, L = i, 0
            while not seen[j]:
                seen[j] = True
                j = p[j]
                L += 1
            s += L - 1
    return s % 2


def comp(a, b):
    return tuple(a[b[i]] for i in range(N5))


def inv(a):
    out = [0] * N5
    for i, v in enumerate(a):
        out[v] = i
    return tuple(out)


def power(p, k):
    e = tuple(range(N5)); q = e
    for _ in range(k):
        q = comp(q, p)
    return q


def order(p):
    e = tuple(range(N5)); q, k = p, 1
    while q != e:
        q = comp(q, p); k += 1
    return k


A5 = [p for p in ALL if parity(p) == 0]
classes = []
rem = set(A5)
while rem:
    x = next(iter(rem))
    orb = {comp(comp(g, x), inv(g)) for g in A5}
    classes.append(orb); rem -= orb
CLS = sorted(classes, key=lambda c: (len(c), order(next(iter(c)))))
LAB = ["1A", "2A", "3A", "5A", "5B"]
LAB2C = {"1A": CLS[0], "2A": CLS[3], "3A": CLS[4], "5A": CLS[1], "5B": CLS[2]}
SIZES = [len(LAB2C[l]) for l in LAB]

# η_k：類之 k 次幂落喺邊個類（用代表元算）
def class_of(p):
    for l in LAB:
        if p in LAB2C[l]:
            return l
    raise ValueError(p)


ETA = {}
for k in range(1, 5):        # 需至 M = 4（Newton 恆等式）
    ETA[k] = {l: class_of(power(next(iter(LAB2C[l])), k)) for l in LAB}
print("=" * 84)
print("§Z1  類之幂映射")
print("=" * 84)
for k in (1, 2, 3):
    print(f"  k = {k}：{ETA[k]}")
gate("Z1.1 η_1 = 恆等；η_2 = 1A→1A, 2A→1A, 3A→3A, 5A→5B, 5B→5A（承 R29）",
     ETA[1] == {l: l for l in LAB} and ETA[2] == {"1A": "1A", "2A": "1A", "3A": "3A", "5A": "5B", "5B": "5A"})

phi = Q5(Fr(1, 2), Fr(1, 2)); phic = Q5(Fr(1, 2), Fr(-1, 2))
IRR = ["1", "3", "3'", "4", "5"]
DIMS = [1, 3, 3, 4, 5]
CHI = {
    "1":  [Q5(1), Q5(1), Q5(1), Q5(1), Q5(1)],
    "3":  [Q5(3), Q5(-1), Q5(0), phi, phic],
    "3'": [Q5(3), Q5(-1), Q5(0), phic, phi],
    "4":  [Q5(4), Q5(0), Q5(1), Q5(-1), Q5(-1)],
    "5":  [Q5(5), Q5(1), Q5(-1), Q5(0), Q5(0)],
}

print()
print("=" * 84)
print("§Z2  Sym^m(5) 之特徵標（Newton 恆等式，ℚ(√5) 精確）")
print("=" * 84)
M = 4
# p_k(g) = χ_5(g^k)
P = {k: [CHI["5"][LAB.index(ETA[k][l])] for l in LAB] for k in range(1, M + 1)}
H = {0: [Q5(1)] * 5}
for m in range(1, M + 1):
    acc = [Q5(0)] * 5
    for k in range(1, m + 1):
        acc = [acc[i] + P[k][i] * H[m - k][i] for i in range(5)]
    H[m] = [acc[i] / m for i in range(5)]
    print(f"  χ[Som^m] m={m}：{[repr(x) for x in H[m]]}")
gate("Z2.1 χ[Sym⁰] = 平凡（全 1）", H[0] == [Q5(1)] * 5)

print()
print("=" * 84)
print("§Z3  Sym^m(5) 之 irrep 分解")
print("=" * 84)
DEC = {}
for m in range(0, M + 1):
    dec = {}
    tot_dim = 0
    for nm in IRR:
        s = Q5(0)
        for idx in range(5):
            s = s + Q5(SIZES[idx]) * H[m][idx] * CHI[nm][idx]
        v = s / 60
        assert v.is_int(), (m, nm, v.a, v.b)
        dec[nm] = int(v.a)
        tot_dim += int(v.a) * DIMS[IRR.index(nm)]
    DEC[m] = dec
    sym_dim = len(list(itertools.combinations_with_replacement(range(5), m)))
    print(f"  Sym^{m}(5)（維數 {sym_dim}）= " + " ⊕ ".join(f"{dec[k]}·{k}" for k in IRR if dec[k])
          + f"　Σ m d = {tot_dim}")
    gate(f"Z3.{m+1} Sym^{m}(5) 之 Σ m_i d_i = {sym_dim}", tot_dim == sym_dim)

print()
print("=" * 84)
print("§Z4  ★ Yukawa 運算元數 n_m = dim Hom(3 ⊗ 3 ⊗ Sym^m(5), 1)")
print("=" * 84)
CONJ = {"1": "1", "3": "3'", "3'": "3", "4": "4", "5": "5"}
N33 = {"1": 1, "3": 1, "5": 1, "3'": 0, "4": 0}   # 3⊗3 = 1⊕3⊕5（R26 機核）
print("  3 ⊗ 3 = 1 ⊕ 3 ⊕ 5（承 R26）⟹ 單態需 Sym^m(5) 含 1、3' 或 5")
rows = []
for m in range(0, M + 1):
    n_m = 0
    detail = []
    for k in IRR:
        if N33[k]:
            mult = DEC[m][CONJ[k]]
            if mult:
                n_m += N33[k] * mult
                detail.append(f"{N33[k]}×{mult}({k}⊗{CONJ[k]})")
    rows.append((m, n_m, detail))
    print(f"  m = {m}：n_{m} = {n_m}" + (f"　（{'＋'.join(detail)}）" if detail else ""))
gate("Z4.1 m = 0 ⟹ n_0 = 1（恆等結構 ⟹ R11 之 no-go）", rows[0][1] == 1)
gate("Z4.2 m = 1 ⟹ n_1 = 1（單次 5-flavon 只給 1 個參數 ⟹ 秩 ≤ 1）", rows[1][1] == 1)
gate("Z4.3 ★ m = 2 ⟹ n_2 = 3（非 R28 之 4 —— 張量幂高估 1 個）", rows[2][1] == 3,
     f"{rows[2][1]} vs R28 之 4")
gate("Z4.4 m = 3 ⟹ n_3 = ?（見輸出）", rows[3][1] > 0, f"{rows[3][1]}")

print()
print("=" * 84)
print("§判詞")
print("=" * 84)
print("  ① 參數階梯（每一費米子扇區，flavon 住 5）：")
for m, n, _ in rows:
    print(f"     m = {m} ⟹ {n} 個獨立 Yukawa 結構")
print("  ② 秩要求（R28）：秩 3 需 m ≥ 2 ⟹ 最省 = m = 2 ⟹ n_2 = 3 個參數／扇區")
print("     對照：一般 3×3 複矩陣 = 9 個複參數 ⟹ A₅ 紋理下有 6 條關係／扇區")
print("  ③ 三扇區（up／down／lepton）⟹ 3 × 3 = 9 個複參數（vs SM 之 27）")
print("  ④ 更正 R28：T2 用【張量幂】⟹ m=2 給 4；正確（同一 spurion）用 Sym ⟹ 3")
print("     ⟹ R28 之秩上限 [0,2,4]（r=5）亦須以 Sym 重算（見備註）")
print("  ※ 敍述，不作 gate")

print()
print("=" * 84)
print(f"TOTAL: {'PASS' if ok else 'FAIL'}")
print("=" * 84)

out = {
    "schema": "m50/36_r35_yukawa_param_count",
    "prereg": "docs/66_r35_prereg.md",
    "eta": {str(k): v for k, v in ETA.items()},
    "sym_decomposition": {str(m): DEC[m] for m in DEC},
    "n_m": {str(m): n for m, n, _ in rows},
    "verdict": ("Using symmetric powers (identical spurions) instead of tensor powers, the number of independent "
                "A5-invariant Yukawa operators with the generation in the 3 and a 5-flavon inserted m times is "
                "n_0 = 1, n_1 = 1, n_2 = 3 (not 4 as R28's tensor-power count gave). Rank 3 requires m >= 2, so the "
                "minimal texture has exactly 3 complex parameters per fermion sector (6 relations among the 9 "
                "entries), i.e. 9 complex parameters for three sectors versus 27 in the SM."),
    "total": "PASS" if ok else "FAIL",
}
os.makedirs("data", exist_ok=True)
with open("data/36_r35_yukawa_param_count.json", "w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)
print("data/36_r35_yukawa_param_count.json written")
raise SystemExit(0 if ok else 1)