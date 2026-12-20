#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M39 scripts/08 — dim 134 之 canonical 對象：36 ⊕ 98 是否典範分裂？
=================================================================
起因：scripts/07 之 G18-c 被自己的池否證 —— 𝒫 內**有** dim 134 之對象（134 = 36 + 98 = h11 + h21）。
本輪問題（寫死）：
  Q1 列出 𝒫 內全部 dim 134 之對象（label、等型重數）
  Q2 對每個此類對象，枚舉其等型分量子集 {S} 使 Σ = 36（⟹ 補集 = 98），報：
       · 存在此類分裂否
       · 若存在，分裂數（唯一？）
  Q3 判詞：
       唯一分裂 ⟹ (36, 98) **可作為單一典範對象之典範分裂**（Π 之數值側成立）
       多重分裂 ⟹ 配對仍須揀（記自由 bit）
       無分裂   ⟹ 134 之出現與 (36,98) 無關（記為巧合，附池密度）
本輪**不改** H2 之判（Π_{2B} 已由 G17 二歧判死）；只判 Π 之「數值側」。
零 import 上游；ℚ(√5) 精確。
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
print("M39 scripts/08 — dim 134 之 canonical 對象：36 ⊕ 98 典範分裂？")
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


def lam_series(chi, K):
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
    h = {0: [ONE] * 5}
    p = {i: pchar(chi, i) for i in range(1, K + 1)}
    for k in range(1, K + 1):
        acc = [Z] * 5
        for i in range(1, k + 1):
            term = [qm(h[k - i][c], p[i][c]) for c in range(5)]
            acc = [qa(acc[c], term[c]) for c in range(5)]
        h[k] = [qd(acc[c], k) for c in range(5)]
    return h


# ── Q1：建池並找 dim 134 ─────────────────────────────────
print("\n── Q1  𝒫 內 dim 134 之對象 ──")
K = 6
objs = []
for r in range(1, 6):
    for S in combinations(IRR, r):
        chiS = chi_of(S)
        e = lam_series(chiS, K)
        h = sym_series(chiS, K)
        for k in range(2, K + 1):
            for kind, ser in (("Λ", e), ("Sym", h)):
                chi = ser[k]
                dim = int(round(qf(chi[0])))
                m = decompose(chi, f"{kind}^{k}{S}")
                base = f"{kind}^{k}({'⊕'.join(S)})"
                if dim == 134:
                    objs.append({"label": base, "kind": "whole", "dim": dim,
                                 "mult": m, "own": tuple(x for x in IRR if m.get(x, 0)),
                                 "iso": {x: DIM[x] * m[x] for x in m}})
                names = [x for x in IRR if m.get(x, 0)]
                for rr in range(1, len(names) + 1):
                    for cc in combinations(names, rr):
                        s = sum(DIM[x] * m[x] for x in cc)
                        if s == 134:
                            objs.append({"label": f"{base}[{'⊕'.join(cc)}]", "kind": "iso-union",
                                         "dim": s, "mult": m, "own": tuple(cc),
                                         "iso": {x: DIM[x] * m[x] for x in m}})

print(f"    dim 134 之對象數 = {len(objs)}")
seen_label = set()
uniq = []
for o in objs:
    if o["label"] in seen_label:
        continue
    seen_label.add(o["label"])
    uniq.append(o)
for o in uniq[:20]:
    print(f"    {o['label']:<34} dim {o['dim']}｜等型重數 {o['mult']}")
if len(uniq) > 20:
    print(f"    …… 另 {len(uniq) - 20} 個")
ck("Q1    dim 134 之 canonical 對象存在", len(uniq) > 0, f"{len(uniq)} 個")

# ── Q2：36 / 98 之等型分裂 ───────────────────────────────
print("\n── Q2  每個 dim-134 對象之 (36, 98) 等型分裂 ──")
results = []
for o in uniq:
    mult = o["mult"]
    names = list(o["own"])          # ★ 對象自身之型集（非 ambient）
    splits = []
    for rr in range(1, len(names)):
        for cc in combinations(names, rr):
            s = sum(DIM[x] * mult[x] for x in cc)
            if s == 36:
                comp = tuple(x for x in names if x not in cc)
                if sum(DIM[x] * mult[x] for x in comp) == 98:
                    splits.append((cc, comp))
    results.append({"label": o["label"], "mult": mult, "splits": splits})
    print(f"    {o['label']:<34} 分裂數 {len(splits)}"
          + (f"：{'／'.join('+'.join(sp[0]) for sp in splits)}" if splits else ""))

n_with = sum(1 for r in results if r["splits"])
n_splits = [len(r["splits"]) for r in results if r["splits"]]
print(f"\n    有分裂之對象 {n_with}／{len(results)}；各分裂數 {n_splits}")
ck("Q2    存在 (36,98) 之等型分裂", n_with > 0, f"{n_with} 個對象有此分裂，分裂數 {n_splits}")
ck("Q2′   分裂唯一（恰 1）⟹ 典範配對；否則須揀",
   bool(n_splits) and all(x == 1 for x in n_splits),
   f"分裂數集 {sorted(set(n_splits))}")

# ── Q3：判詞 ────────────────────────────────────────────
print("\n── Q3  判詞 ──")
if n_with == 0:
    verdict = "134 之出現與 (36,98) 無關（等型層無分裂）⟹ 數值側仍無典範配對"
elif all(x == 1 for x in n_splits) and n_with == len(results):
    verdict = "(36,98) 於每個 dim-134 對象內皆有**唯一**等型分裂 ⟹ 配對 canonical（數值側成立）"
else:
    verdict = f"(36,98) 之分裂存在但非處處唯一（{n_with}/{len(results)}；分裂數 {n_splits}）⟹ 仍須揀"
print(f"    {verdict}")

npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print("=" * 78)
print(f"scripts/08 結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print("=" * 78)

os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "08_dim134_split.json"), "w", encoding="utf-8") as f:
    json.dump({
        "checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
        "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
        "M": {
            "n_objs134": len(uniq),
            "objs": [{"label": o["label"], "mult": o["mult"]} for o in uniq],
            "splits": [{"label": r["label"], "n": len(r["splits"]),
                        "parts": [[list(a), list(b)] for a, b in r["splits"]]} for r in results],
        },
        "verdict": verdict,
    }, f, ensure_ascii=False, indent=2)

sys.exit(0 if nfail == 0 else 1)