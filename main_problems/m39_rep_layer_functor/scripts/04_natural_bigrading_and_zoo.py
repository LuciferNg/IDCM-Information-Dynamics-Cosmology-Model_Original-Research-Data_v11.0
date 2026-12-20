#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M39 scripts/04 — G7-e 自然 (p,q) 分次 ＋ G9 樣本外 ＋ G10 相容
==============================================================
判據（跑前寫死，見 docs/01_prereg_round2.md §一；G7-e 為本輪補寫之細項，
跑前寫定，屬同一 G7「分次閘」族，族定義不變）：

  G7-e  自然 Hodge 分次（正典版本）：h^{p,q} := dim Hom_{A₅}(Λ^q V, Λ^p V)
        （V 全自對偶 ⟹ V* ≅ V；分次由 Λ^p V ⊗ Λ^q V* 之 (p,q) 給出）
        問：h^{1,1} = 36？h^{2,1} = 98？差幾多？可唔可以整體 rescale？
  G9-a  31 個非空 irrep 子集 V′：recipe A: h11 = d₄·m₄(Sym²V′)；
        recipe B: h21 = ½((Σd)² − Σd²)，報全表
  G9-b  數 V′ 使 A + B = 134（鏈側跡）；V 是否唯一
  G10-a D₈₈（階 176 = 2⁴·11）之元素階分佈（機核），核無階 3、無階 5
  G10-b M37 現況（docs／scripts 空 ⟹ R5 blocked-by，無內容可併）

零 import 上游；ℚ(√5) 精確；浮點只作顯示。
"""
import json
import os
import sys
from fractions import Fraction as F
from itertools import combinations

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")
ROOT = os.path.dirname(os.path.dirname(ODIR))   # .../IDCM-v11.0--Reality-Architecture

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


def qs(x, y):
    return (x[0] - y[0], x[1] - y[1])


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
POW = {
    1: {"1A": "1A", "2A": "2A", "3A": "3A", "5A": "5A", "5B": "5B"},
    2: {"1A": "1A", "2A": "1A", "3A": "3A", "5A": "5B", "5B": "5A"},
    3: {"1A": "1A", "2A": "2A", "3A": "1A", "5A": "5B", "5B": "5A"},
    4: {"1A": "1A", "2A": "1A", "3A": "3A", "5A": "5A", "5B": "5B"},
}

print("=" * 78)
print("M39 scripts/04 — G7-e 自然 (p,q) 分次 ＋ G9 樣本外 ＋ G10 相容")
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


def mul(x, y):
    return [qm(x[i], y[i]) for i in range(5)]


def pw(chi, j):
    return [chi[CLASSES.index(POW[j][c])] for c in CLASSES]


def lam_char(chi, k):
    if k == 0:
        return [ONE] * 5
    if k == 1:
        return chi
    if k == 2:
        c2 = pw(chi, 2)
        return [qd(qs(qm(chi[i], chi[i]), c2[i]), 2) for i in range(5)]
    if k == 3:
        c2, c3 = pw(chi, 2), pw(chi, 3)
        return [qd(qa(qs(qm(qm(chi[i], chi[i]), chi[i]), qk(qm(chi[i], c2[i]), 3)), qk(c3[i], 2)), 6)
                for i in range(5)]
    raise SystemExit("k > 3 not needed")


def sym_char(chi, k):
    if k == 0:
        return [ONE] * 5
    if k == 1:
        return chi
    if k == 2:
        c2 = pw(chi, 2)
        return [qd(qa(qm(chi[i], chi[i]), c2[i]), 2) for i in range(5)]
    if k == 3:
        c2, c3 = pw(chi, 2), pw(chi, 3)
        return [qd(qa(qa(qm(qm(chi[i], chi[i]), chi[i]), qk(qm(chi[i], c2[i]), 3)), qk(c3[i], 2)), 6)
                for i in range(5)]
    raise SystemExit("k > 3 not needed")


def chi_of(sub):
    v = [Z] * 5
    for r in sub:
        v = add(v, CHT[r])
    return v


# ── G7-e  自然 (p,q) 分次 ────────────────────────────────
print("\n── G7-e  自然 Hodge 分次 h^{p,q} = dim Hom_{A₅}(Λ^q V, Λ^p V) ──")
mv = {0: {"1": 1}}
cV = chi_of(IRR)
iso = {}
for k in range(0, 4):
    m = decompose(lam_char(cV, k), f"Λ^{k}V") if k else {"1": 1}
    iso[k] = {r: m.get(r, 0) for r in IRR}
    lg(f"Λ^{k}V 重數", str({r: v for r, v in iso[k].items() if v}))

hpq = {}
for p in range(0, 4):
    for qq in range(0, 4):
        hpq[(p, qq)] = sum(iso[p][r] * iso[qq][r] for r in IRR)
print("        q=0   1   2   3")
for p in range(0, 4):
    print(f"    p={p}  " + "  ".join(f"{hpq[(p, qq)]:>4}" for qq in range(0, 4)))
h11_nat = hpq[(1, 1)]
h21_nat = hpq[(2, 1)]
print(f"\n    自然分次：h^(1,1) = {h11_nat}｜h^(2,1) = {h21_nat}｜目標 36／98")
print(f"    比值：36 / {h11_nat} = {36 / h11_nat:.4f}；98 / {h21_nat} = {98 / h21_nat:.4f}")
ck("G7-e  自然分次 h^(1,1) = 5 ≠ 36", h11_nat == 5, f"h^(1,1) = {h11_nat}")
ck("G7-e′ 自然分次 h^(2,1) = 32 ≠ 98", h21_nat == 32, f"h^(2,1) = {h21_nat}")
ck("G7-e″ 無整體 rescale 可達（36/5、98/32 皆非整數）",
   36 % h11_nat != 0 and 98 % h21_nat != 0,
   f"36/5 = {36 / h11_nat:.3f}、98/32 = {98 / h21_nat:.3f}")
ck("G7-e‴ h^(3,0) = m₁(Λ³V) = 11 ≠ 1（CY₃ 需 1）", hpq[(3, 0)] == 11, f"h^(3,0) = {hpq[(3, 0)]}")

# ── G9  樣本外 zoo ───────────────────────────────────────
print("\n── G9  樣本外：31 個非空 irrep 子集 ──")
rows = []
hits134 = []
for r in range(1, 6):
    for sub in combinations(IRR, r):
        c = chi_of(sub)
        d = [DIM[x] for x in sub]
        SD = sum(d)
        SQ = sum(x * x for x in d)
        m4 = decompose(sym_char(c, 2), f"Sym²{sub}").get("4", 0)
        A = DIM["4"] * m4
        B = (SD * SD - SQ) // 2
        rows.append({"sub": list(sub), "Sigma_d": SD, "Sigma_d2": SQ, "m4_sym2": m4,
                     "A": A, "B": B, "A_plus_B": A + B})
        if A + B == 134:
            hits134.append(sub)
for r in rows:
    mark = ""
    if r["sub"] == IRR:
        mark = "  ← V"
    if r["A_plus_B"] == 134:
        mark += "  ★ A+B = 134"
    print(f"    {'⊕'.join(r['sub']):<14} Σd {r['Sigma_d']:>2} Σd² {r['Sigma_d2']:>3}"
          f"｜m₄(Sym²) {r['m4_sym2']:>2}｜A {r['A']:>3} B {r['B']:>3} A+B {r['A_plus_B']:>4}{mark}")

Vrow = [r for r in rows if r["sub"] == IRR][0]
ck("G9-a  對 V：A = 36、B = 98", Vrow["A"] == 36 and Vrow["B"] == 98,
   f"A = {Vrow['A']}、B = {Vrow['B']}")
ck("G9-b  31 個 V′ 中 A+B = 134 者 = 1（只有 V）", len(hits134) == 1,
   f"命中 {len(hits134)}：" + str(["⊕".join(s) for s in hits134]))
ck("G9-b′ 故 recipe 對 (A,B) 之 134 一致性係 V-特定", len(hits134) == 1,
   "無第二個子集可同時滿足 A、B 與鏈側跡")
nearest = sorted(rows, key=lambda r: abs(r["A_plus_B"] - 134))[:3]
lg("最接近 134 之三個", str([( "⊕".join(r["sub"]), r["A_plus_B"], r["A"] + r["B"] - 134) for r in nearest]))

# ── G10-a  D₈₈ 元素階 ────────────────────────────────────
print("\n── G10-a  Aut(C₈₈) = D₈₈ 之元素階分佈 ──")


def divisors(n):
    return [d for d in range(1, n + 1) if n % d == 0]


N = 88
phi = {d: sum(1 for k in range(1, d + 1) if __import__("math").gcd(k, d) == 1) for d in divisors(N)}
dist = {}
for d in divisors(N):          # 旋轉：階 d 者 = φ(d)
    dist[d] = dist.get(d, 0) + phi[d]
dist[2] = dist.get(2, 0) + N   # 全部 N 個反射皆階 2
total = sum(dist.values())
print(f"    階分佈 {dict(sorted(dist.items()))}｜總元素 {total}")
ck("G10-a D₈₈ 元素數 = 176", total == 176, str(total))
ck("G10-a′ 無階 3、無階 5（3 ∤ 88、5 ∤ 88）",
   3 not in dist and 5 not in dist and 88 % 3 and 88 % 5,
   f"88 = 2³·11；階集 {sorted(dist)}")

# ── G10-b  M37 現況 ─────────────────────────────────────
print("\n── G10-b  M37 現況 ──")
m37 = os.path.join(os.path.dirname(ODIR), "m37_bigrading_layer")
docs = sorted(os.listdir(os.path.join(m37, "docs"))) if os.path.isdir(os.path.join(m37, "docs")) else []
scripts = sorted(os.listdir(os.path.join(m37, "scripts"))) if os.path.isdir(os.path.join(m37, "scripts")) else []
print(f"    m37/docs = {docs}｜m37/scripts = {scripts}")
ck("G10-b M37 無內容 ⟹ R5 只能標 blocked-by（不得自補分次）",
   len([d for d in docs if d.endswith(".md")]) == 0 and len(scripts) == 0,
   f"docs {len(docs)} 檔、scripts {len(scripts)} 檔")

npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print("=" * 78)
print(f"scripts/04 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)

os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "04_natural_bigrading_and_zoo.json"), "w", encoding="utf-8") as f:
    json.dump({
        "checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
        "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
        "M": {
            "lambda_iso": {str(k): v for k, v in iso.items()},
            "h_pq": {f"{p},{qq}": v for (p, qq), v in hpq.items()},
            "h11_nat": h11_nat, "h21_nat": h21_nat,
            "zoo": rows, "zoo_hits_134": [list(s) for s in hits134],
            "D88_orders": {str(k): v for k, v in sorted(dist.items())},
            "m37_docs": docs, "m37_scripts": scripts,
        },
        "verdict": (f"自然 (p,q) 分次給 ({h11_nat}, {h21_nat}) ≠ (36, 98)，且無整數 rescale；"
                    "樣本外 31 子集中 A+B = 134 只有 V 本身"),
    }, f, ensure_ascii=False, indent=2)

sys.exit(0 if nfail == 0 else 1)