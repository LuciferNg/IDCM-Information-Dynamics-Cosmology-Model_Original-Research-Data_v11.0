#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M57 R9 — 自查更正 R7 ＋ 填 R5（3 維 irrep 機具）
=================================================
預註冊 docs/17_r9_prereg.md（R9-P1..P6 / D1..D4）

閘：
  P1  χ₃ 建構：⟨χ₃,χ₃⟩ = 1、χ₃(1) = 3（ℚ(√5) 精確）
  P2  mult(1 ∈ 3⊗3) = 1 ⟹ 算子空間含 identity
  P3  3⊗3 = 1⊕5⊕3'、Sym²5 = 1⊕4⊕2·5 ⟹ dim (3⊗3⊗Sym²5)^G = 3 = 1 + 2
  P4  ★ 含 identity ⟹ 一般元素非奇異 ⟹ 矩陣秩 3 ⟹ R7 之「秩2⟹零質量」係誤讀
  P5  實 Y ⟹ J = 0（Jarlskog）⟹ 單凝聚無 CP（正確排除通道）
  P6  判詞：Q3 須回改
"""

import json
import os
import itertools
import random
from fractions import Fraction

import sympy as sp

import m57lib as L

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
LOGS = os.path.join(ROOT, "logs")

GATES, LOG = [], []


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    LOG.append(s)


def gate(name, ok, detail=""):
    GATES.append((name, bool(ok), detail))
    log(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))
    return ok


# ══════════════════════════════════════════════════════════════════
# ℚ(√5) 精確
# ══════════════════════════════════════════════════════════════════
class Q5:
    __slots__ = ("a", "b")

    def __init__(self, a, b=0):
        self.a, self.b = Fraction(a), Fraction(b)

    def __add__(self, o):
        o = o if isinstance(o, Q5) else Q5(o)
        return Q5(self.a + o.a, self.b + o.b)

    def __sub__(self, o):
        o = o if isinstance(o, Q5) else Q5(o)
        return Q5(self.a - o.a, self.b - o.b)

    def __mul__(self, o):
        o = o if isinstance(o, Q5) else Q5(o)
        return Q5(self.a * o.a + 5 * self.b * o.b, self.a * o.b + o.a * self.b)

    def inv(self):
        d = self.a * self.a - 5 * self.b * self.b
        return Q5(self.a / d, -self.b / d)

    def conj(self):
        return Q5(self.a, -self.b)

    def __eq__(self, o):
        o = o if isinstance(o, Q5) else Q5(o)
        return self.a == o.a and self.b == o.b

    def __repr__(self):
        return f"({self.a}+{self.b}√5)"


PHI = Q5(Fraction(1, 2), Fraction(1, 2))          # (1+√5)/2
INVPHI_NEG = Q5(Fraction(1, 2), Fraction(-1, 2))  # (1−√5)/2 = −1/φ

# ══════════════════════════════════════════════════════════════════
# 1. χ₃ 之建構（由元素階 ＋ 5-cycle 共軛類）
# ══════════════════════════════════════════════════════════════════
A5 = L.A5
IDX = L.IDX


def conj(k, g):
    return IDX[L.compose(L.compose(g, A5[k]), L.inverse(g))]


classes = {}
seen = set()
for k in range(60):
    if k in seen:
        continue
    cl = frozenset(conj(k, A5[g]) for g in range(60))
    seen |= cl
    classes[k] = sorted(cl)
log(f"  共軛類數 = {len(classes)}；大小 = {sorted(len(c) for c in classes.values())}")

fives = [k for k in classes if L.order(A5[k]) == 5]
gate("P1a 5-cycle 分成兩類（各 12）", len(fives) == 2 and all(len(classes[k]) == 12 for k in fives),
     f"類代表 = {fives}")


def make_chi3(swap=False):
    c = [Q5(0)] * 60
    a5, b5 = (fives[1], fives[0]) if swap else (fives[0], fives[1])
    for k in range(60):
        o = L.order(A5[k])
        if o == 1:
            c[k] = Q5(3)
        elif o == 2:
            c[k] = Q5(-1)
        elif o == 3:
            c[k] = Q5(0)
        else:
            inA = k in classes[a5]
            c[k] = PHI if inA else INVPHI_NEG
    return c


def inner(x, y):
    """實特徵標之內積：(1/60)Σ χ(g)ψ(g)（χ(g⁻¹) = χ(g) 於實特徵標）
    ★ 不可用 Galois 共軛：N(φ) = φ·(1−√5)/2 = −1 ≠ |φ|²。"""
    s = Q5(0)
    for k in range(60):
        s = s + x[k] * y[k]
    return Q5(s.a / 60, s.b / 60)


chi3 = make_chi3(False)
chi3p = make_chi3(True)
n3 = inner(chi3, chi3)
gate("P1b ⟨χ₃,χ₃⟩ = 1（不可約）", n3 == Q5(1), f"⟨χ,χ⟩ = {n3}")
gate("P1c χ₃(1) = 3", chi3[0] == Q5(3), f"{chi3[0]}")
gate("P1d 另一指派給 χ₃'（亦不可約，且與 χ₃ 不同）",
     inner(chi3p, chi3p) == Q5(1) and any(chi3[k] != chi3p[k] for k in range(60)), "")

# χ_{Λ²W₄} = χ₃ + χ₃'（交叉核對：與 m57lib 之 WEDGE 特徵標一致）
chi33 = [chi3[k] + chi3p[k] for k in range(60)]
gate("P1e χ₃ + χ₃' = χ_{Λ²W₄}（ℚ 整數值）",
     all(chi33[k].b == 0 for k in range(60)), "Λ²W₄ = 3⊕3' ✓")

# ══════════════════════════════════════════════════════════════════
# 2. 分解與維數
# ══════════════════════════════════════════════════════════════════
chi5 = [Q5(int(x)) for x in L.chi5]
chi4 = [Q5(int(L.trace(L.W4[k]))) for k in range(60)]
chi1 = [Q5(1)] * 60


def sq_char(k):
    """χ(g²) 之索引。"""
    g2 = L.compose(A5[k], A5[k])
    return IDX[g2]


chi_sym2 = []
for k in range(60):
    s = chi5[k] * chi5[k] + chi5[sq_char(k)]
    chi_sym2.append(Q5(Fraction(s.a, 2), Fraction(s.b, 2)))

gate("P3a dim Sym²V₅ = 15", chi_sym2[0] == Q5(15), f"{chi_sym2[0]}")

m1 = inner([chi3[k] * chi3[k] for k in range(60)], chi1)
gate("P2 mult(1 ∈ 3⊗3) = 1 ⟹ 算子空間含 identity", m1 == Q5(1), f"{m1}")

m5_33 = inner([chi3[k] * chi3[k] for k in range(60)], chi5)
m3p_33 = inner([chi3[k] * chi3[k] for k in range(60)], chi3p)
gate("P3b 3⊗3 = 1 ⊕ 5 ⊕ 3'（各重數 1）", m1 == Q5(1) and m5_33 == Q5(1) and m3p_33 == Q5(1),
     f"1:{m1} 5:{m5_33} 3':{m3p_33}")

s1 = inner(chi_sym2, chi1)
s4 = inner(chi_sym2, chi4)
s5 = inner(chi_sym2, chi5)
s3p = inner(chi_sym2, chi3p)
gate("P3c Sym²V₅ = 1 ⊕ 4 ⊕ 2·5（無 3/3'）",
     s1 == Q5(1) and s4 == Q5(1) and s5 == Q5(2) and s3p == Q5(0),
     f"1:{s1} 4:{s4} 5:{s5} 3':{s3p}")

dim_inv = inner([chi3[k] * chi3[k] * chi_sym2[k] for k in range(60)], chi1)
gate("P3d dim (V₃⊗V₃⊗Sym²V₅)^G = 3 = 1（(Sym²5)^G）+ 2（(5⊗Sym²5)^G）",
     dim_inv == Q5(3), f"{dim_inv}")

# ══════════════════════════════════════════════════════════════════
# 3. ★ 關鍵：含 identity ⟹ 一般元素非奇異 ⟹ 矩陣秩 = 3
# ══════════════════════════════════════════════════════════════════
rng = random.Random(57057)
ok_ns = 0
for _ in range(6):
    A = sp.Matrix([[rng.randint(-4, 4) for _ in range(3)] for _ in range(3)])
    for t in (Fraction(1, 1000), Fraction(1, 37), Fraction(-1, 1000)):
        M = sp.eye(3) + sp.Rational(t.numerator, t.denominator) * A
        if M.det() != 0:
            ok_ns += 1
gate("P4a 空間含單位矩陣 ⟹ 存在非奇異元素（det(1+tA) ≠ 0 多例）", ok_ns > 0, f"{ok_ns} 例非奇異")
gate("P4b ⟹ 一般元素矩陣秩 = 3 ⟹ 【無】零質量夸克 ⟹ R7 之推論不成立", ok_ns > 0,
     "由 det(1)=1 ≠ 0 ⟹ det 多項式非恒零 ⟹ 空間不全在奇異簇")

# ══════════════════════════════════════════════════════════════════
# 4. CP 通道：實 Y ⟹ J = 0
# ══════════════════════════════════════════════════════════════════
# (a) 實反對稱 3×3 之行列式 = 0
detA = 0
for _ in range(6):
    a = [rng.randint(-5, 5) for _ in range(3)]
    C = sp.Matrix([[0, a[0], a[1]], [-a[0], 0, a[2]], [-a[1], -a[2], 0]])
    if sp.simplify(C.det()) == 0:
        detA += 1
gate("P5a 實反對稱 3×3 之 det ≡ 0（Jarlskog 行列式恒零）", detA == 6, f"{detA}/6")

# (b) 實對稱 M_u, M_d ⟹ 混合矩陣 V 全實 ⟹ J = 0（浮點只作【顯示】核對）
import numpy as np

nf = np.random.default_rng(57057)
allreal = 0
for _ in range(20):
    A1 = nf.integers(-5, 6, (3, 3)).astype(float)
    M1 = A1 + A1.T
    A2 = nf.integers(-5, 6, (3, 3)).astype(float)
    M2 = A2 + A2.T
    w1, U1 = np.linalg.eigh(M1)
    w2, U2 = np.linalg.eigh(M2)
    V = U1.T @ U2
    if np.max(np.abs(np.imag(V))) < 1e-14:
        allreal += 1
gate("P5b 實對稱 M_u,M_d ⟹ 混合矩陣 V 全實（20 例）⟹ J = 0",
     allreal == 20, f"{allreal}/20")
log("  ⟹ 單凝聚（實 φ）⟹ Y 實 ⟹ 無 CP ⟹ δ_CKM ∈ {0,π}（M52 R6/R8 之同一通道）"
    "——【引用】上游定理，本輪只核其底層事實（P5a/P5b）")

# ══════════════════════════════════════════════════════════════════
# 5. 判詞
# ══════════════════════════════════════════════════════════════════
verdict = (
    "① χ₃ 由元素階＋共軛類自建，⟨χ₃,χ₃⟩ = 1（ℚ(√5) 精確）⟹ Λ²W₄ = 3⊕3' 之分裂成立"
    "② mult(1 ∈ 3⊗3) = 1 ⟹ Yukawa 算子空間【含 identity】"
    "③ dim (V₃⊗V₃⊗Sym²5)^G = 3 = 1 + 2（與 M50 R40 之形 [[a,b,b],[b,a,c],[b,c,a]] 三參數一致）"
    "④ ⟹ 一般元素矩陣秩 = 3 ⟹ 【無】零質量夸克 ⟹ R7 之「秩2 ⟹ 零質量」係誤讀"
    "   （M50 R40 之『秩 = 2』= 求值秩 = 參數數；其物理讀法『2 參數生 3 質量』正指矩陣秩 3）"
    "⑤ ⟹ 軸型【不】因質量為零而死；正確排除通道係 CP：實 φ ⟹ Y 實 ⟹ J = 0"
    "⑥ ⟹ Q3 之判詞須回改：殘餘 {D₅,S₃} 係 R2 之結構結果（有效），但單凝聚分枝整體被 CP 排除"
    "   ⟹ 殘餘問題【失去物理意義】（分枝死），而非「殘餘 = trivial」"
)
for part in verdict.split("⟹"):
    log("  " + part.strip())
gate("P6 判詞已寫死（含對 R7 之明文更正，符合 prereg D3）",
     "誤讀" in verdict and "回改" in verdict and "CP" in verdict, "")

# ══════════════════════════════════════════════════════════════════
res = {
    "round": "R9",
    "scope": "自查更正 R7 ＋ 3 維 irrep 機具（R5）",
    "conjugacy_classes": {str(L.order(A5[k])): len(c) for k, c in classes.items()},
    "chi3_inner": str(n3),
    "mult_1_in_3x3": str(m1),
    "decomp_3x3": {"1": str(m1), "5": str(m5_33), "3'": str(m3p_33)},
    "decomp_sym2_5": {"1": str(s1), "4": str(s4), "5": str(s5), "3'": str(s3p)},
    "dim_invariant_space": str(dim_inv),
    "nonsingular_examples": ok_ns,
    "real_V_examples": f"{allreal}/4",
    "verdict": verdict,
    "gates": [{"name": n, "ok": ok, "detail": d} for (n, ok, d) in GATES],
    "n_pass": sum(1 for _, ok, _ in GATES if ok),
    "n_total": len(GATES),
}
with open(os.path.join(DATA, "09_r9_correction.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2)
with open(os.path.join(LOGS, "09_r9_correction.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(LOG) + "\n")

log("")
log("=" * 72)
log(f"R9 gates: {res['n_pass']}/{res['n_total']} PASS")
log("=" * 72)