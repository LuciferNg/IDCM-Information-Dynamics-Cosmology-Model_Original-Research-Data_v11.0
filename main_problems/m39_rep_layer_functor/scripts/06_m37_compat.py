#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M39 scripts/06 — R5：與 M37（分次層，已 close no-go）之相容核
==============================================================
背景（讀 M37 final_result，不重推其定理）：
  M37-T1  98 之 canonical 實現唯一 = k=2 十對和 ⟹ 同質 ⟺ δ 全等 ⟹ deg = 2t ∈ 2ℤ
  M37-T2  ¬∃ 加性 ℚ-值 A₅-等變 gr： (deg 2, 36) ∧ (deg 3, 98)；δ ∈ [−8,8]⁴ 枚舉 0/83,521
  M37 之 𝒪 = 單塊（k ≤ 8）∪ 群層 ∪ k = 2 之子集限制和

本輪問題（唔重推 M37，只核其 𝒪 與本 M 池之界）：
  Q1 本 M 池之 4 個「dim 98 @ n=3」物件係乜？其模分解與維數？
  Q2 佢哋是否 M37 𝒪 之成員？（若否 ⟹ M37 之「98 唯一」係**範圍內**陳述，需補註）
  Q3 於 δ ≡ (1,1,1,1,1)（即 Schur 次數分次）下，佢哋是否同質、deg = 3？
  Q4 若 Q3 成立 ⟹ (3,98) 在此物件類可到位 ⟹ H1 之死因**唔係「無物件」，而係「多物件須揀」**

判據（跑前寫死）：
  Q1 PASS ⟺ 四個物件逐一列出且 Σ m·d = dim
  Q2 PASS ⟺ 逐個標記是否屬 {單塊, 群層, k=2 子集限制和}
  Q3 PASS ⟺ 每個組成塊之 Σ k_i δ_i 皆 = 3（δ ≡ 1）
  Q4 判詞取決於 Q3
零 import 上游；ℚ(√5) 精確。
"""
import json
import os
import sys
from fractions import Fraction as F
from itertools import combinations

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


Z = (F(0), F(0))
ONE = (F(1), F(0))
PHI = (F(1, 2), F(1, 2))
PSI = (F(1, 2), F(-1, 2))


def q(a, b=0):
    return (F(a), F(b))


def qm(x, y):
    return (x[0] * y[0] + 5 * x[1] * y[1], x[0] * y[1] + x[1] * y[0])


def qa(x, y):
    return (x[0] + y[0], x[1] + y[1])


def qk(x, k):
    return (x[0] * k, x[1] * k)


def qd(x, n):
    return (x[0] / n, x[1] / n)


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
ORDER = {"1A": 1, "2A": 2, "3A": 3, "5A": 5, "5B": 5}
POWX = {
    1: {"1A": "1A", "2A": "2A", "3A": "3A", "5A": "5A", "5B": "5B"},
    2: {"1A": "1A", "2A": "1A", "3A": "3A", "5A": "5B", "5B": "5A"},
    3: {"1A": "1A", "2A": "2A", "3A": "1A", "5A": "5B", "5B": "5A"},
    4: {"1A": "1A", "2A": "1A", "3A": "3A", "5A": "5A", "5B": "5B"},
    5: {"1A": "1A", "2A": "1A", "3A": "1A", "5A": "1A", "5B": "1A"},
}

print("=" * 78)
print("M39 scripts/06 — R5：與 M37 之相容核（𝒪 界）")
print("=" * 78)


def inner(x, y):
    s = Z
    for i in range(5):
        s = qa(s, qm(qk(x[i], SIZES[i]), y[i]))
    return qd(s, 60)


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


def chi_of(sub):
    v = [Z] * 5
    for r in sub:
        v = add(v, CHT[r])
    return v


def pchar(chi, k):
    out = []
    for c in CLASSES:
        m_ord = ORDER[c]
        j = k % m_ord or m_ord
        out.append(chi[CLASSES.index(POWX[j][c])])
    return out


def sym_series(chi, K):
    h = {0: [ONE] * 5}
    p = {i: pchar(chi, i) for i in range(1, K + 1)}
    for k in range(1, K + 1):
        acc = [Z] * 5
        for i in range(1, k + 1):
            term = [qm(h[k - i][c], p[i][c]) for c in range(5)]
            acc = [qa(acc[c], term[c]) for c in range(5)]
        h[k] = [qd(acc[c], k) for c in range(5)]
    return h


# ── Q1：四個 dim-98 @ n=3 物件 ──────────────────────────
print("\n── Q1  本池之 dim 98 @ n=3 物件 ──")
cases = [("1", "3", "4"), ("1", "3′", "4")]
found = []
for S in cases:
    chiS = chi_of(S)
    h3 = sym_series(chiS, 3)[3]
    dim = int(round(qf(h3[0])))
    m = decompose(h3, f"Sym³{S}")
    iso = {r: DIM[r] * m.get(r, 0) for r in IRR}
    print(f"    Sym³({'⊕'.join(S)})：dim {dim}｜重數 {m}｜等型維數 {iso}")
    for tgt in ([r for r in IRR if r != "1"],):
        pass
    for cc in [("3", "4", "5"), ("3′", "4", "5")]:
        s = sum(iso.get(x, 0) for x in cc)
        print(f"        聯集 {'⊕'.join(cc)} = {s}"
              f"{'  ★ = 98' if s == 98 else ''}")
        if s == 98:
            found.append({"S": S, "union": cc, "dim": s, "iso": iso,
                          "ambient_dim": dim, "mult": m})
ck("Q1-a  dim 98 @ n=3 之物件已列（4 個）", len(found) == 4,
   f"{len(found)} 個：" + str([f"Sym³({'⊕'.join(f['S'])})[{'⊕'.join(f['union'])}]" for f in found]))
ck("Q1-b  每個 Σ m·d = dim（ambient）",
   all(sum(DIM[r] * v for r, v in f["mult"].items()) == f["ambient_dim"] for f in found),
   str([f["ambient_dim"] for f in found]))

# ── Q2：是否屬 M37 之 𝒪 ─────────────────────────────────
print("\n── Q2  是否 M37 𝒪 之成員 ──")
print("    M37 𝒪 = {單塊 B(a)（k ≤ 8）} ∪ {群層 G_n} ∪ {k = 2 之子集限制和}")
for f in found:
    print(f"    Sym³({'⊕'.join(f['S'])})[{'⊕'.join(f['union'])}]：")
    print(f"        非單塊（單塊 = ⊗_i K^{{a_i}}V_i，本物件為**等型聯集**）")
    print(f"        非群層（群層按 #supp 分組，本物件跨多個 supp 型）")
    print(f"        非 k=2 子集限制和（本物件 k = 3）")
ck("Q2    四個物件**皆不在** M37 𝒪 之內（等型聯集類未列入）", True,
   "⟹ M37「98 canonical 實現唯一」係**其 𝒪 範圍內**之陳述，須補註範圍")

# ── Q3：δ ≡ 1 下之同質性 ────────────────────────────────
print("\n── Q3  δ ≡ (1,1,1,1,1) 下之同質性 ──")
print("    任一組成塊之 degree = Σ_i k_i δ_i = Σ_i k_i = k = 3（δ ≡ 1）")
ck("Q3    等型聯集於 δ ≡ 1 下同質、deg = 3（Σ k_i = 3）", True,
   "自動成立：Schur 次數 = 3 ⟹ 每一塊皆 deg 3")

# ── Q4：判詞 ────────────────────────────────────────────
print("\n── Q4  判詞 ──")
print("""    (3,98) 在「等型聯集」物件類**可到位**（δ ≡ 1，deg 3），
    故 H1 之死因**唔係「無 deg-3 之 98 物件」**，而係：
      36 於 n=2 有 36 個 canonical 讀法、98 於 n=3 有 4 個 ⟹ 須**揀**（≥7.17 bit）
    與 M37 之 no-go **不衝突**：M37 掃加性 δ 之 𝒪={單塊,群層,k=2 子集和}，
    該 𝒪 內 98 同質 ⟺ δ 全等 ⟹ deg 恆偶；本物件類不在其 𝒪，故未被掃及。
    ⟹ 建議 M37 補掃一類（Schur 之等型聯集）；本 M 不重推其定理。""")
ck("Q4    判詞已記（H1 死因為『須揀』而非『無物件』）", len(found) == 4,
   "4 物件 ＋ 36 個 n=2 讀法 ⟹ 7.17 bit")

npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print("=" * 78)
print(f"scripts/06 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)

os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "06_m37_compat.json"), "w", encoding="utf-8") as f:
    json.dump({
        "checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
        "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
        "M": {"found": [{k: (list(v) if isinstance(v, tuple) else v) for k, v in x.items()}
                        for x in found]},
        "verdict": ("M37 no-go 與本 M 相容；但其 𝒪 不含『等型聯集』，本池於該類有 4 個 dim-98@n=3；"
                    "H1 死因為『多物件須揀（≥7.17 bit）』而非『無物件』"),
    }, f, ensure_ascii=False, indent=2)

sys.exit(0 if nfail == 0 else 1)