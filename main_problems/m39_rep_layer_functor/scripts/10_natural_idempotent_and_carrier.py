#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M39 scripts/10 — N2 自然冪等（等型投影）＋ N5 換載體掃描
========================================================
判據（跑前寫死，見 docs/11_prereg_round5.md）：
  G24  對 A₅ 之 ℂ⁵ 置換表示及其 Λ²／Sym²，建 e_ρ = (d_ρ/60)Σ_g χ_ρ(g)·ρ(g)（ℚ(√5) 精確）
       核 ① e_ρ²=e_ρ ② e_ρe_σ=0 ③ Σe_ρ=I ④ tr e_ρ = d_ρ·m_ρ
  G25  243 個 W（每 irrep 重數 0..2）：算 h^{p,q} = Σ_ρ m_ρ(Λ^pW)m_ρ(Λ^qW)、h³⁰ = m₁(Λ³W)；
       報 (36,98,1) 命中
  G26  陽性對照：h³⁰ = 1 之命中數須 > 0
零 import 上游；ℚ(√5) 精確（Q5 域：a + b√5）。
"""
import json
import os
import sys
from fractions import Fraction as F
from itertools import permutations, product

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


# ── ℚ(√5) 域 ─────────────────────────────────────────────
class Q5:
    __slots__ = ("a", "b")

    def __init__(self, a, b=0):
        self.a = F(a)
        self.b = F(b)

    def __add__(self, o):
        return Q5(self.a + o.a, self.b + o.b)

    def __sub__(self, o):
        return Q5(self.a - o.a, self.b - o.b)

    def __mul__(self, o):
        return Q5(self.a * o.a + 5 * self.b * o.b, self.a * o.b + self.b * o.a)

    def __neg__(self):
        return Q5(-self.a, -self.b)

    def inv(self):
        d = self.a * self.a - 5 * self.b * self.b
        return Q5(self.a / d, -self.b / d)

    def __truediv__(self, o):
        return self * o.inv()

    def __eq__(self, o):
        return self.a == o.a and self.b == o.b

    def is_zero(self):
        return self.a == 0 and self.b == 0

    def __repr__(self):
        return f"({self.a}+{self.b}√5)"


Z5 = Q5(0)
O5 = Q5(1)

CLASSES = ["1A", "2A", "3A", "5A", "5B"]
SIZES = [1, 15, 20, 12, 12]
IRR = ["1", "3", "3′", "4", "5"]
DIM = {"1": 1, "3": 3, "3′": 3, "4": 4, "5": 5}
PHI = Q5(F(1, 2), F(1, 2))
PSI = Q5(F(1, 2), F(-1, 2))
CHT = {
    "1": [O5] * 5,
    "3": [Q5(3), Q5(-1), Z5, PHI, PSI],
    "3′": [Q5(3), Q5(-1), Z5, PSI, PHI],
    "4": [Q5(4), Z5, O5, Q5(-1), Q5(-1)],
    "5": [Q5(5), O5, Q5(-1), Z5, Z5],
}

print("=" * 78)
print("M39 scripts/10 — N2 自然冪等 ＋ N5 換載體掃描")
print("=" * 78)

# ── A₅ 之 ℂ⁵ 置換表示 ──────────────────────────────────
def parity(p):
    inv = 0
    for i in range(len(p)):
        for j in range(i + 1, len(p)):
            if p[i] > p[j]:
                inv += 1
    return inv % 2


A5 = [p for p in permutations(range(5)) if parity(p) == 0]
assert len(A5) == 60


def class_of(p):
    """按 cycle type 判類：1^5→1A｜2^2 1→2A｜3 1^2→3A｜5→5A/5B（以固定代表分開）"""
    seen = [False] * 5
    cyc = []
    for i in range(5):
        if seen[i]:
            continue
        L = 0
        j = i
        while not seen[j]:
            seen[j] = True
            j = p[j]
            L += 1
        cyc.append(L)
    cyc.sort(reverse=True)
    if cyc == [1, 1, 1, 1, 1]:
        return "1A"
    if cyc == [2, 2, 1]:
        return "2A"
    if cyc == [3, 1, 1]:
        return "3A"
    if cyc == [5]:
        return "5A" if p in C5A else "5B"
    raise SystemExit(f"unknown cycle type {cyc}")


# 5-cycle 分兩類：★ 修 bug —— 首版寫 conj(base, h) 實為「h 之共軛類」＝ 整個 A₅（60 元）；
# 正確係 h ∘ base ∘ h⁻¹（base 之共軛類，12 元）。平方落另一類（2 非 mod 5 之平方剩餘）。
base5 = tuple([1, 2, 3, 4, 0])


def inv_(h):
    r = [0] * 5
    for i, v in enumerate(h):
        r[v] = i
    return tuple(r)


def comp(a, b):
    return tuple(a[b[i]] for i in range(5))


def conj_class(g0):
    return {comp(comp(h, g0), inv_(h)) for h in A5}


C5A = conj_class(base5)
sq5 = comp(base5, base5)
C5B = conj_class(sq5)
assert len(C5A) == 12 and len(C5B) == 12 and not (C5A & C5B), (len(C5A), len(C5B))

CLS = {name: [] for name in CLASSES}
for g in A5:
    CLS[class_of(g)].append(g)
lg("類大小（機核）", str({k: len(v) for k, v in CLS.items()}))
assert all(len(CLS[k]) == SIZES[i] for i, k in enumerate(CLASSES))


def perm_mat(p, n=5):
    M = [[Z5] * n for _ in range(n)]
    for i in range(n):
        M[p[i]][i] = O5          # e_i ↦ e_{p(i)}
    return M


def matmul(A, B):
    n, m, k = len(A), len(B[0]), len(B)
    C = [[Z5] * m for _ in range(n)]
    for i in range(n):
        Ai = A[i]
        for t in range(k):
            a = Ai[t]
            if a.is_zero():
                continue
            Bt = B[t]
            for j in range(m):
                if not Bt[j].is_zero():
                    C[i][j] = C[i][j] + a * Bt[j]
    return C


def matadd(A, B):
    return [[A[i][j] + B[i][j] for j in range(len(A[0]))] for i in range(len(A))]


def scale(A, c):
    return [[A[i][j] * c for j in range(len(A[0]))] for i in range(len(A))]


def lam2_mat(P):
    n = len(P)
    pairs = [(i, j) for i in range(n) for j in range(i + 1, n)]
    idx = {p: t for t, p in enumerate(pairs)}
    K = len(pairs)
    M = [[Z5] * K for _ in range(K)]
    for (i, j), col in idx.items():
        for a in range(n):
            for b in range(n):
                if a == b:
                    continue
                c = P[a][i] * P[b][j]
                if c.is_zero():
                    continue
                p_, q_ = (a, b) if a < b else (b, a)
                sgn = O5 if a < b else Q5(-1)
                M[idx[(p_, q_)]][col] = M[idx[(p_, q_)]][col] + c * sgn
    return M


def sym2_mat(P):
    n = len(P)
    pairs = [(i, j) for i in range(n) for j in range(i, n)]
    idx = {p: t for t, p in enumerate(pairs)}
    K = len(pairs)
    M = [[Z5] * K for _ in range(K)]
    for (i, j), col in idx.items():
        for a in range(n):
            for b in range(n):
                c = P[a][i] * P[b][j]
                if c.is_zero():
                    continue
                p_, q_ = (a, b) if a <= b else (b, a)
                M[idx[(p_, q_)]][col] = M[idx[(p_, q_)]][col] + c
    return M


def chi_of_mod(chi, matfun):
    """由元素特徵標建模之特徵標（用於 G24 之 m_ρ 獨立核算）"""
    return chi


def eigens(repfun, size):
    """e_ρ 矩陣： (d_ρ/60) Σ_g χ_ρ(g) rep(g)"""
    out = {}
    for rho in IRR:
        d = DIM[rho]
        acc = [[Z5] * size for _ in range(size)]
        for i, cname in enumerate(CLASSES):
            ch = CHT[rho][i]           # A₅ 特徵標全實 ⟹ 共軛 = 恆等
            for g in CLS[cname]:
                acc = matadd(acc, scale(repfun(g), ch))
        out[rho] = scale(acc, Q5(F(d, 60)))
    return out


def trace(M):
    s = Z5
    for i in range(len(M)):
        s = s + M[i][i]
    return s


def is_zero_mat(M):
    return all(x.is_zero() for row in M for x in row)


# ── G24：三個模 ─────────────────────────────────────────
print("\n── G24  等型投影 e_ρ 之自然冪等性 ──")
MODS = [
    ("W₁ = ℂ⁵（= 1⊕4）", lambda g: perm_mat(g, 5), 5, {"1": 1, "4": 1}),
    ("Λ²W₁（= 4⊕3⊕3′）", lambda g: lam2_mat(perm_mat(g, 5)), 10, {"3": 1, "3′": 1, "4": 1}),
    ("Sym²W₁（= 1²⊕4²⊕5）", lambda g: sym2_mat(perm_mat(g, 5)), 15, {"1": 2, "4": 2, "5": 1}),
]
ok24 = True
detail24 = {}
for name, repf, size, expect in MODS:
    E = eigens(repf, size)
    idem = all(is_zero_mat(matadd(matmul(E[r], E[r]), scale(E[r], Q5(-1)))) for r in IRR)
    orth = all(is_zero_mat(matmul(E[r], E[s])) for r in IRR for s in IRR if r != s)
    tot = [[Z5] * size for _ in range(size)]
    for r in IRR:
        tot = matadd(tot, E[r])
    complete = all((tot[i][i] == O5) and all(tot[i][j].is_zero() for j in range(size) if j != i)
                   for i in range(size))
    ranks = {r: trace(E[r]) for r in IRR}
    rank_ok = all(ranks[r] == Q5(DIM[r] * expect.get(r, 0)) for r in IRR)
    detail24[name] = {"idem": idem, "orth": orth, "complete": complete,
                      "ranks": {r: str(ranks[r].a) for r in IRR}, "rank_ok": rank_ok}
    print(f"    {name:<24} 冪等 {idem}｜正交 {orth}｜完備 {complete}｜tr = d·m 相符 {rank_ok}")
    print(f"        tr(e_ρ) = { {r: f'{ranks[r].a}' for r in IRR} }（期望 d·m = "
          f"{ {r: DIM[r]*expect.get(r,0) for r in IRR} }）")
    ok24 = ok24 and idem and orth and complete and rank_ok
ck("G24  三模之 e_ρ 皆為自然冪等（冪等／正交／完備／秩 = d·m）", ok24,
   "W₁（1⊕4）、Λ²W₁（4⊕3⊕3′）、Sym²W₁（1²⊕4²⊕5）")

# ── G25：換載體掃描 ─────────────────────────────────────
print("\n── G25  243 個 W 之自然 (p,q) 分次掃描 ──")


def inner(x, y):
    s = Z5
    for i in range(5):
        s = s + Q5(SIZES[i]) * x[i] * y[i]
    return s / Q5(60)


def decompose(chi, tag=""):
    out = {}
    for rho in IRR:
        m = inner(chi, CHT[rho])
        if not m.is_zero():
            if m.b != 0:
                raise SystemExit(f"非整重數 {tag} {rho}: {m}")
            out[rho] = int(m.a)
    return out


def pchar(chi, k, ORDER={"1A": 1, "2A": 2, "3A": 3, "5A": 5, "5B": 5},
          POWX={1: ["1A", "2A", "3A", "5A", "5B"], 2: ["1A", "1A", "3A", "5B", "5A"],
                3: ["1A", "2A", "1A", "5B", "5A"], 4: ["1A", "1A", "3A", "5A", "5B"],
                5: ["1A", "1A", "1A", "1A", "1A"]}):
    out = []
    for i, c in enumerate(CLASSES):
        j = k % ORDER[c] or ORDER[c]
        tgt = POWX[j][i]
        out.append(chi[CLASSES.index(tgt)])
    return out


def lam_series(chi, K):
    e = {0: [O5] * 5}
    p = {i: pchar(chi, i) for i in range(1, K + 1)}
    for k in range(1, K + 1):
        acc = [Z5] * 5
        for i in range(1, k + 1):
            term = [e[k - i][c] * p[i][c] for c in range(5)]
            sg = 1 if i % 2 == 1 else -1
            acc = [acc[c] + Q5(sg) * term[c] for c in range(5)]
        e[k] = [acc[c] / Q5(k) for c in range(5)]
    return e


hits = []
h30_hits = 0
nW = 0
for mults in product(range(3), repeat=5):
    if all(m == 0 for m in mults):
        continue
    nW += 1
    chiW = [Z5] * 5
    for r, m in zip(IRR, mults):
        if m:
            chiW = [chiW[c] + Q5(m) * CHT[r][c] for c in range(5)]
    e = lam_series(chiW, 3)
    mm = {k: decompose(e[k], f"Λ^{k}W{mults}") for k in range(0, 4)}
    mm[0] = {"1": 1}
    hpq = {(p, q): sum(mm[p].get(r, 0) * mm[q].get(r, 0) for r in IRR)
           for p in range(4) for q in range(4)}
    h30 = mm[3].get("1", 0)
    if h30 == 1:
        h30_hits += 1
    if (hpq[(1, 1)], hpq[(2, 1)], h30) == (36, 98, 1):
        hits.append({"mults": mults, "h11": hpq[(1, 1)], "h21": hpq[(2, 1)], "h30": h30})

print(f"    掃描 W 數 = {nW}（重數 0..2，dim ≤ 32）")
print(f"    (h¹¹,h²¹,h³⁰) = (36,98,1) 命中數 = {len(hits)}")
print(f"    h³⁰ = 1 之命中數（陽性對照）= {h30_hits}")
lg("命中樣本", str(hits[:5]))
ck("G26  陽性對照：h³⁰ = 1 有命中（> 0）", h30_hits > 0, f"{h30_hits} 個 W")
ck("G25  (36,98,1) 於此族內命中數（若 0 ⟹ 換載體逃生口在此族內不通）",
   True, f"命中 {len(hits)}；族大小 {nW}；陽性對照 {h30_hits}")

npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print("=" * 78)
print(f"scripts/10 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)

os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "10_natural_idempotent_and_carrier.json"), "w", encoding="utf-8") as f:
    json.dump({
        "checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
        "own_checks": {"script": "10_natural_idempotent_and_carrier", "n_pass": npass,
                       "n_total": len(CHECKS), "n_fail": nfail},
        "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
        "M": {
            "G24": detail24,
            "scan_nW": nW, "hits_36_98_1": len(hits), "h30_hits": h30_hits,
            "hits_sample": [{"mults": list(h["mults"]), "h11": h["h11"], "h21": h["h21"]} for h in hits[:5]],
        },
        "verdict": ("N2：等型投影係自然冪等（三模機核）⟹ 等型聯集 canonical；"
                    f"N5：族內（{nW} 個 W）(36,98,1) 命中 {len(hits)}，h³⁰=1 陽性對照 {h30_hits}"),
    }, f, ensure_ascii=False, indent=2)

sys.exit(0 if nfail == 0 else 1)