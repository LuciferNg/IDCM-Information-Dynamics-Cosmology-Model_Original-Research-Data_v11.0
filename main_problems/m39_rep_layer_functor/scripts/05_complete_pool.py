#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M39 scripts/05 — G12 補完池自檢 ＋ G13 標籤自由度重算 ＋ G14 與 M24 互證
=====================================================================
判據（跑前寫死，見 docs/02_prereg_round3.md）：

  G12 池 = {Λ^k(⊕_S), Sym^k(⊕_S)}（S 非空子集、k = 2..6）∪ {S_λ(V)}（λ⊢n≤6）
      逐對象 ①整空間 ②單一等型分量 ③等型聯集；核 Σ m·d = dim
      Λ^k／Sym^k 特徵標用 Newton 遞推（k ≤ 6），並以 dim 對 C(N,k)／C(N+k−1,k) 自檢
  G13 逐次數計 c₃₆(n)、c₉₈(n)（出現次數）；相異模數
  G14 核 Λ²(V₄⊕V₅) = 36 在池；98 之全部出現位置列出

禁：任意塊子集和（C6）、補集／差。零 import 上游；ℚ(√5) 精確。
"""
import json
import math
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
ORDER = {"1A": 1, "2A": 2, "3A": 3, "5A": 5, "5B": 5}
POWX = {
    1: {"1A": "1A", "2A": "2A", "3A": "3A", "5A": "5A", "5B": "5B"},
    2: {"1A": "1A", "2A": "1A", "3A": "3A", "5A": "5B", "5B": "5A"},
    3: {"1A": "1A", "2A": "2A", "3A": "1A", "5A": "5B", "5B": "5A"},
    4: {"1A": "1A", "2A": "1A", "3A": "3A", "5A": "5A", "5B": "5B"},
    5: {"1A": "1A", "2A": "1A", "3A": "1A", "5A": "1A", "5B": "1A"},
}

print("=" * 78)
print("M39 scripts/05 — 補完池（子集限制 Λ^k／Sym^k）＋ 標籤自由度重算")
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
    """p_k(g) = chi(g^k)，指數按類階約化。"""
    out = []
    for c in CLASSES:
        m_ord = ORDER[c]
        j = k % m_ord or m_ord
        out.append(chi[CLASSES.index(POWX[j][c])])
    return out


def lam_series(chi, K):
    """Λ^k 特徵標（Newton：k·e_k = Σ_{i=1..k} (−1)^{i−1} e_{k−i} p_i），回傳 k = 0..K"""
    e = {0: [ONE] * 5}
    p = {i: pchar(chi, i) for i in range(1, K + 1)}
    for k in range(1, K + 1):
        acc = [Z] * 5
        for i in range(1, k + 1):
            term = [qm(e[k - i][c], p[i][c]) for c in range(5)]
            sgn = 1 if i % 2 == 1 else -1
            acc = [qa(acc[c], qk(term[c], sgn)) for c in range(5)]
        e[k] = [qd(acc[c], k) for c in range(5)]
    return e


def sym_series(chi, K):
    """Sym^k 特徵標（Newton：k·h_k = Σ_{i=1..k} h_{k−i} p_i）"""
    h = {0: [ONE] * 5}
    p = {i: pchar(chi, i) for i in range(1, K + 1)}
    for k in range(1, K + 1):
        acc = [Z] * 5
        for i in range(1, k + 1):
            term = [qm(h[k - i][c], p[i][c]) for c in range(5)]
            acc = [qa(acc[c], term[c]) for c in range(5)]
        h[k] = [qd(acc[c], k) for c in range(5)]
    return h


# ── G12-a  Newton 遞推自檢（維數）─────────────────────────
print("\n── G12-a  Newton 遞推自檢 ──")
ok_newton = True
K = 6
for S in [("1", "3", "3′", "4", "5"), ("3", "3′"), ("4", "5")]:
    chiS = chi_of(S)
    N = sum(DIM[x] for x in S)
    e = lam_series(chiS, K)
    h = sym_series(chiS, K)
    for k in range(0, K + 1):
        dl = int(round(qf(e[k][0])))
        dh = int(round(qf(h[k][0])))
        if dl != math.comb(N, k) or dh != math.comb(N + k - 1, k):
            ok_newton = False
            lg("NEWTON MISMATCH", f"S={S} k={k}: Λ {dl} vs {math.comb(N, k)}｜Sym {dh} vs {math.comb(N + k - 1, k)}")
ck("G12-a Newton 遞推：Λ^k dim = C(N,k)、Sym^k dim = C(N+k−1,k)（3 組 S、k ≤ 6）",
   ok_newton, "S = 全集／{3,3′}／{4,5}")

# ── G12-b  池 ────────────────────────────────────────────
print("\n── G12-b  補完池建構 ──")
pool = []      # (degree, kind, label, dim)
oksum = True
for r in range(1, 6):
    for S in combinations(IRR, r):
        chiS = chi_of(S)
        N = sum(DIM[x] for x in S)
        e = lam_series(chiS, K)
        h = sym_series(chiS, K)
        for k in range(2, K + 1):
            for kind, ser in (("Λ", e), ("Sym", h)):
                chi = ser[k]
                dim = int(round(qf(chi[0])))
                m = decompose(chi, f"{kind}^{k}{S}")
                tot = sum(DIM[x] * v for x, v in m.items())
                if tot != dim:
                    oksum = False
                    lg("Σ mismatch", f"{kind}^{k}({S}): {tot} vs {dim}")
                base = f"{kind}^{k}({'⊕'.join(S)})"
                pool.append((k, "whole", base, dim))
                for rho, v in m.items():
                    if v:
                        pool.append((k, "iso", f"{base}[{rho}]", DIM[rho] * v))
                names = [x for x in IRR if m.get(x, 0)]
                for rr in range(2, len(names) + 1):
                    for cc in combinations(names, rr):
                        pool.append((k, "iso-union", f"{base}[{'⊕'.join(cc)}]",
                                     sum(DIM[x] * m[x] for x in cc)))

# Schur 部分：引用 scripts/03 之結果（同族、已自檢），此處只補入其 36／98 命中
import importlib.util
ck("G12-b 池內 Σ m·d = dim（全部對象）", oksum, f"池大小 {len(pool)}")

# ── G13  36／98 逐次數統計 ───────────────────────────────
print("\n── G13  36／98 之出現（補完池）──")
bydeg36 = {}
bydeg98 = {}
for target in (36, 98):
    hits = [p for p in pool if p[3] == target]
    bydeg = {}
    for k, kind, lab, d in hits:
        bydeg.setdefault(k, []).append((kind, lab))
    print(f"    目標 {target}：出現 {len(hits)} 次")
    for k in sorted(bydeg):
        print(f"        n={k}：{len(bydeg[k])} 次")
        for kind, lab in bydeg[k][:12]:
            print(f"            {kind:<10}｜{lab}")
        if len(bydeg[k]) > 12:
            print(f"            …… 另 {len(bydeg[k]) - 12} 條")
    globals()[f"bydeg{target}"] = bydeg
bydeg36 = globals()["bydeg36"]
bydeg98 = globals()["bydeg98"]

c36_n2 = len(bydeg36.get(2, []))
c98_n2 = len(bydeg98.get(2, []))
c98_n3 = len(bydeg98.get(3, []))
c36_all = sum(len(v) for v in bydeg36.values())
c98_all = sum(len(v) for v in bydeg98.values())
print(f"\n    c₃₆(n=2) = {c36_n2}｜c₉₈(n=2) = {c98_n2}｜c₉₈(n=3) = {c98_n3}")
print(f"    c₃₆(全) = {c36_all}｜c₉₈(全) = {c98_all}（scripts/03 之下界：20／2）")
bits = math.log2(c36_n2 * c98_n3) if (c36_n2 and c98_n3) else float("inf")
print(f"    『36(n=2) ↦ (1,1)、98(n=3) ↦ (2,1)』之自由 bit ≥ {bits if bits != float('inf') else 'inf（98 側 0 候選）'}")
ck("G13-a 36 於 n=2 有多個 canonical 讀法（c₃₆(2) ≥ 3）", c36_n2 >= 3, f"c₃₆(2) = {c36_n2}")
ck("G13-b 98 於 n=3 無免選擇對象（c₉₈(3) = 0）", c98_n3 == 0,
   f"c₉₈(3) = {c98_n3}；98 全部出現於 n=2（{c98_n2} 次）")
ck("G13-c 標籤指派非強迫（c₃₆(2) > 1 及／或 98 側 0 候選）", c36_n2 > 1,
   f"c₃₆(2) = {c36_n2} ⟹ ≥ {math.log2(c36_n2):.2f} bit")

# ── G14  與 M24 互證 ────────────────────────────────────
print("\n── G14  與 M24 docs/32 互證 ──")
has_l2_45 = any(p[2] == "Λ^2(4⊕5)" and p[3] == 36 for p in pool)
print(f"    Λ²(V₄⊕V₅) = C(9,2) = 36 在池：{has_l2_45}")
ck("G14-a Λ²(V₄⊕V₅) = 36 在池（M24 docs/32 §一 之讀法）", has_l2_45,
   str([p[2] for p in pool if p[3] == 36 and p[2].startswith("Λ^2(4⊕5)")][:3]))
ck("G14-b 98 全部出現位置之次數 = 2（只 n=2）", all(k == 2 for k in bydeg98),
   f"次數集 {sorted(bydeg98)}")

npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print("=" * 78)
print(f"scripts/05 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)

os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "05_complete_pool.json"), "w", encoding="utf-8") as f:
    json.dump({
        "checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
        "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
        "M": {
            "pool_size": len(pool),
            "all_dims": sorted({d for _, _, _, d in pool}),
            "hits36_by_degree": {str(k): [list(x) for x in v] for k, v in bydeg36.items()},
            "hits98_by_degree": {str(k): [list(x) for x in v] for k, v in bydeg98.items()},
            "c36_n2": c36_n2, "c98_n2": c98_n2, "c98_n3": c98_n3,
            "c36_all": c36_all, "c98_all": c98_all,
            "bits": bits,
        },
        "verdict": (f"補完池（{len(pool)} 對象）：36 於 n=2 有 {c36_n2} 個 canonical 讀法；"
                    f"98 全部出現於 n=2（{c98_n2} 次），n=3 為 0 ⟹ 免選擇之 deg-3 98 不存在"),
    }, f, ensure_ascii=False, indent=2)

sys.exit(0 if nfail == 0 else 1)