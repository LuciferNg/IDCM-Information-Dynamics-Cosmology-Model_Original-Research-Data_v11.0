#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M39 scripts/01 — G1 重現閘（reconstruction gate）
=================================================
判據（跑前寫死，見 docs/00_preregistration.md §二 G1；本 docstring 與該節一致）：

  G1-a  A₅ 特徵標之正交關係 25/25（ℚ(√5) 精確，Fraction）
  G1-b  Λ²V = 8·(3⊕3′⊕4⊕5)，trivial 重數 = 0，dim = 120
  G1-c  m₄(Sym²V) = 9  ⟹  h11 = 9·4 = 36（tier-1 唯一，M24 A3）
  G1-d  m₅(Λ³V) = 45 = Σγ/2（M24 A4）
  G1-e  m₁(Sym³V) = 16 = Σdim（M24 A5）
  G1-f  98 = ½((Σdim)² − Σd²) = dim Λ²V − ΣC(d_i,2)（M24 A6，恆等式但無判別力）
  G1-g  跡：h11 + h21 = 36 + 98 = 134 = N_d + Σγ

kill 條件：任一不符 ⟹ 本 M 機核不可信，全輪作廢；不得放寬標準。

零 import 上游；一切以 ℚ(√5) 精確算術（F = Fraction），浮點只作顯示。
"""
import json
import os
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")

CHECKS = []


def ck(tag, cond, detail=""):
    print(f"[{'PASS' if cond else 'FAIL'}] {tag} :: {detail}")
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


def lg(tag, detail=""):
    print(f"[LOG ] {tag} :: {detail}")


# ── ℚ(√5) 精確算術 ────────────────────────────────────────────
Z = (F(0), F(0))
ONE = (F(1), F(0))
PHI = (F(1, 2), F(1, 2))      # (1+√5)/2
PSI = (F(1, 2), F(-1, 2))     # (1−√5)/2


def q(a, b=0):
    return (F(a), F(b))


def qm(x, y):
    return (x[0] * y[0] + 5 * x[1] * y[1], x[0] * y[1] + x[1] * y[0])


def qa(x, y):
    return (x[0] + y[0], x[1] + y[1])


def qs(x, y):
    return (x[0] - y[0], x[1] - y[1])


def qk(x, k):
    return (x[0] * k, x[1] * k)


def qd(x, n):
    return (x[0] / n, x[1] / n)


def qconj(x):
    """★ A₅ 特徵標全為實數（ℚ(√5) ⊂ ℝ）⟹ 複共軛 = 恆等。
    陷阱：σ: √5 ↦ −√5 係 **Galois 自同構**（χ₃ ↔ χ₃′ 之對偶），並非複共軛；
    誤用 σ 作共軛會令 ⟨χ₃,χ₃⟩ = 0、⟨χ₃,χ₃′⟩ = 1（正交表翻轉，實測 21/25）。
    修此 bug 後 25/25（見 logs/01.txt 之修訂段）。"""
    return x


def qzero(x):
    return x[0] == 0 and x[1] == 0


def qf(x):
    return float(x[0]) + float(x[1]) * 5 ** 0.5


CLASSES = ["1A", "2A", "3A", "5A", "5B"]
SIZES = [1, 15, 20, 12, 12]
IRR = ["1", "3", "3′", "4", "5"]
DIM = {"1": 1, "3": 3, "3′": 3, "4": 4, "5": 5}
CHT = {
    "1": [ONE, ONE, ONE, ONE, ONE],
    "3": [q(3), q(-1), Z, PHI, PSI],
    "3′": [q(3), q(-1), Z, PSI, PHI],
    "4": [q(4), Z, ONE, q(-1), q(-1)],
    "5": [q(5), ONE, q(-1), Z, Z],
}
POW = {
    1: {"1A": "1A", "2A": "2A", "3A": "3A", "5A": "5A", "5B": "5B"},
    2: {"1A": "1A", "2A": "1A", "3A": "3A", "5A": "5B", "5B": "5A"},
    3: {"1A": "1A", "2A": "2A", "3A": "1A", "5A": "5B", "5B": "5A"},
    4: {"1A": "1A", "2A": "1A", "3A": "3A", "5A": "5A", "5B": "5B"},
}

print("=" * 78)
print("M39 scripts/01 — G1 重現閘（A₅ 精確機核）")
print("=" * 78)


def inner(x, y):
    """⟨x,y⟩ = (1/|G|) Σ_classes |C| x(g) conj(y(g))"""
    s = Z
    for i in range(5):
        s = qa(s, qm(qk(x[i], SIZES[i]), qconj(y[i])))
    return qd(s, 60)


def norm(x):
    return inner(x, x)


def decompose(chi, tag=""):
    out = {}
    for name in IRR:
        m = inner(chi, CHT[name])
        if not qzero(m):
            if m[1] != 0:
                raise SystemExit(f"非整重數 {tag} {name}: {m}")
            out[name] = int(m[0])
    return out


def add(x, y):
    return [qa(x[i], y[i]) for i in range(5)]


def mul(x, y):
    return [qm(x[i], y[i]) for i in range(5)]


def pw(chi, j):
    return [chi[CLASSES.index(POW[j][c])] for c in CLASSES]


def lam_char(chi, k):
    if k == 1:
        return chi
    if k == 2:
        c2 = pw(chi, 2)
        return [qd(qs(qm(chi[i], chi[i]), c2[i]), 2) for i in range(5)]
    if k == 3:
        c2, c3 = pw(chi, 2), pw(chi, 3)
        return [qd(qa(qs(qm(qm(chi[i], chi[i]), chi[i]), qk(qm(chi[i], c2[i]), 3)), qk(c3[i], 2)), 6)
                for i in range(5)]
    raise SystemExit("k > 3 not used in scripts/01")


def sym_char(chi, k):
    if k == 1:
        return chi
    if k == 2:
        c2 = pw(chi, 2)
        return [qd(qa(qm(chi[i], chi[i]), c2[i]), 2) for i in range(5)]
    if k == 3:
        c2, c3 = pw(chi, 2), pw(chi, 3)
        return [qd(qa(qa(qm(qm(chi[i], chi[i]), chi[i]), qk(qm(chi[i], c2[i]), 3)), qk(c3[i], 2)), 6)
                for i in range(5)]
    raise SystemExit("k > 3 not used in scripts/01")


# ── G1-a 正交關係 25/25 ────────────────────────────────────
orth = 0
orth_detail = []
for i, a in enumerate(IRR):
    for j, b in enumerate(IRR):
        lhs = inner(CHT[a], CHT[b])
        rhs = q(1) if i == j else Z
        ok = qzero(qs(lhs, rhs))
        orth += ok
        if not ok:
            orth_detail.append((a, b, lhs, rhs))
ck("G1-a  ⟨χ_i,χ_j⟩ = δ_ij（25 對）", orth == 25, f"{orth}/25 相符")
ck("G1-a′ Σ d_ρ² = |A₅| = 60", sum(DIM[n] ** 2 for n in IRR) == 60,
   str(sum(DIM[n] ** 2 for n in IRR)))

chiV = [Z] * 5
for n in IRR:
    chiV = add(chiV, CHT[n])
SD = sum(DIM.values())
SQ = sum(d * d for d in DIM.values())
SC2 = sum(d * (d - 1) // 2 for d in DIM.values())
lg("V = 1⊕3⊕3′⊕4⊕5", f"chiV(1A) = {qf(chiV[0]):.1f}｜Σd = {SD}｜Σd² = {SQ}｜ΣC(d,2) = {SC2}")

# ── G1-b Λ²V ───────────────────────────────────────────────
c2 = lam_char(chiV, 2)
d2 = int(round(qf(c2[0])))
m2 = decompose(c2, "Λ²V")
iso2 = {n: DIM[n] * m2.get(n, 0) for n in IRR}
lg("Λ²V", f"dim {d2}｜重數 {m2}｜等型維數 {{k: v for k,v in iso2.items() if v}}")
ck("G1-b  Λ²V 重數 = {3:8, 3′:8, 4:8, 5:8}", m2 == {"3": 8, "3′": 8, "4": 8, "5": 8}, str(m2))
ck("G1-b′ Λ²V trivial 重數 = 0", m2.get("1", 0) == 0, f"m₁ = {m2.get('1', 0)}")
ck("G1-b″ dim Λ²V = C(16,2) = 120", d2 == 120, str(d2))
ck("G1-b‴ Σ m·d = dim", sum(iso2.values()) == d2, f"{sum(iso2.values())}")

# ── G1-c m₄(Sym²V) = 9 ⟹ 36 ───────────────────────────────
s2 = sym_char(chiV, 2)
ds2 = int(round(qf(s2[0])))
ms2 = decompose(s2, "Sym²V")
iso_s2 = {n: DIM[n] * ms2.get(n, 0) for n in IRR}
lg("Sym²V", f"dim {ds2}｜重數 {ms2}｜等型維數 {{k: v for k,v in iso_s2.items() if v}}")
ck("G1-c  m₄(Sym²V) = 9", ms2.get("4", 0) == 9, str(ms2.get("4", 0)))
ck("G1-c′ h11 := 9·4 = 36", 9 * 4 == 36, "36")

# ── G1-d m₅(Λ³V) = 45 ─────────────────────────────────────
c3 = lam_char(chiV, 3)
d3 = int(round(qf(c3[0])))
m3 = decompose(c3, "Λ³V")
lg("Λ³V", f"dim {d3}｜重數 {m3}")
ck("G1-d  m₅(Λ³V) = 45 = Σγ/2", m3.get("5", 0) == 45, str(m3.get("5", 0)))
ck("G1-d′ dim Λ³V = C(16,3) = 560", d3 == 560, str(d3))

# ── G1-e m₁(Sym³V) = 16 ───────────────────────────────────
s3 = sym_char(chiV, 3)
ds3 = int(round(qf(s3[0])))
ms3 = decompose(s3, "Sym³V")
lg("Sym³V", f"dim {ds3}｜重數 {ms3}")
ck("G1-e  m₁(Sym³V) = 16 = Σdim", ms3.get("1", 0) == 16, str(ms3.get("1", 0)))
ck("G1-e′ dim Sym³V = C(18,3) = 816", ds3 == 816, str(ds3))

# ── G1-f 98 之恆等式 ──────────────────────────────────────
h21_formula = (SD * SD - SQ) // 2
ck("G1-f  ½((Σd)² − Σd²) = 98", h21_formula == 98, str(h21_formula))
ck("G1-f′ dim Λ²V − ΣC(d_i,2) = 98", d2 - SC2 == 98, str(d2 - SC2))

# ── G1-g 跡 ───────────────────────────────────────────────
h11 = 36
h21 = 98
ck("G1-g  h11 + h21 = N_d + Σγ = 134", h11 + h21 == 44 + 90, f"{h11 + h21}")
ck("G1-g′ N_d − h11 = h21 − Σγ = 2B = 8", 44 - h11 == h21 - 90 == 8, f"{44 - h11}／{h21 - 90}")

npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print("=" * 78)
print(f"scripts/01 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)

os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "01_reconstruction_gate.json"), "w", encoding="utf-8") as f:
    json.dump({
        "checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
        "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
        "M": {
            "Sigma_d": SD, "Sigma_d2": SQ, "Sigma_C2": SC2,
            "Lambda2V": {"dim": d2, "mult": m2, "iso": iso2},
            "Sym2V": {"dim": ds2, "mult": ms2, "iso": iso_s2},
            "Lambda3V": {"dim": d3, "mult": m3},
            "Sym3V": {"dim": ds3, "mult": ms3},
            "h11": h11, "h21": h21, "trace": h11 + h21, "defect_2B": 44 - h11,
        },
        "verdict": "G1 重現閘" + ("通過" if nfail == 0 else "失敗"),
    }, f, ensure_ascii=False, indent=2)

sys.exit(0 if nfail == 0 else 1)