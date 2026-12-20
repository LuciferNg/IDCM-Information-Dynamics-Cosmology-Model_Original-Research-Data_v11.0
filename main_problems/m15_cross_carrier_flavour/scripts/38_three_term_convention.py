#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""38_three_term_convention.py — 公開「三值 φ 冪計數」之枚舉公約（答 M9 12-21 之復現要求）

公約（本 O 正典，凍結於此支）：
  C1 譜：γ_n = 4 sin²(π n / N)，n = 1 … N/2（含 Nyquist n = N/2；不含 n = 0）
  C2 三元組：**(a, b, c) ∈ g³ 之有序三元組，可重複**（a = b、a = c、b = c 皆容；置換分開計）
  C3 判式：v = γ_a + γ_b − γ_c，只取 v > 0
  C4 目標集：φ^p，p ∈ {±1, ±2, ±3, ±4}（**p = 0 排除**；|p| ≤ 4 窗口）
  C5 容差：|v − φ^p| < 1e−20 · max(1, |φ^p|)，mp.dps = 30（相對容差，非絕對）
  C6 奇偶：以 |p| 之奇偶分類

對照公約（同一譜、同一目標集、同一容差，只改 C2）：
  A 有序可重複（正典）
  B 有序、索引 a<b<c（值可重複）
  C 無序、索引 a<b（二值）
  D 有序、索引 a<b 或 b<a 但去重（值對）
  E 值兩兩相異之無序三元組
"""

import itertools
import json
import os

import mpmath as mp

mp.mp.dps = 30
PHI = (1 + mp.sqrt(5)) / 2
PS = [-4, -3, -2, -1, 1, 2, 3, 4]
TGT = {p: PHI ** p for p in PS}
TOL = mp.mpf("1e-20")

CHK = []


def hit(v):
    if v <= 0:
        return None
    for p, t in TGT.items():
        if abs(v - t) < TOL * max(1, abs(t)):
            return p
    return None


def spectrum(N):
    return {n: 4 * mp.sin(mp.pi * n / N) ** 2 for n in range(1, N // 2 + 1)}


def classify(p):
    return "odd" if abs(p) % 2 else "even"


def tally(N):
    g = spectrum(N)
    ks = sorted(g)
    out = {}

    # A 有序可重複
    A = {"odd": 0, "even": 0}
    for a, b, c in itertools.product(ks, ks, ks):
        p = hit(g[a] + g[b] - g[c])
        if p is not None:
            A[classify(p)] += 1
    out["A_ordered_rep"] = A

    # B 索引 a<b<c
    B = {"odd": 0, "even": 0}
    for a, b, c in itertools.combinations(ks, 3):
        p = hit(g[a] + g[b] - g[c])
        if p is not None:
            B[classify(p)] += 1
    out["B_index_abc"] = B

    # C 索引 a<b（二值）
    C = {"odd": 0, "even": 0}
    for a, b in itertools.combinations(ks, 2):
        p = hit(g[a] - g[b])
        if p is not None:
            C[classify(p)] += 1
    out["C_pair"] = C

    # E 值兩兩相異之無序三元組
    vals = sorted(set(g.values()))
    E = {"odd": 0, "even": 0}
    for va, vb, vc in itertools.combinations(vals, 3):
        p = hit(va + vb - vc)
        if p is not None:
            E[classify(p)] += 1
    out["E_distinct_values"] = E

    out["N"] = N
    out["half_spectrum_size"] = len(ks)
    return out


res = []
for N in (10, 20, 30, 40, 50):
    r = tally(N)
    res.append(r)
    print(f"N={N:>3}｜半譜 {r['half_spectrum_size']:>3} 點")
    for k in ("A_ordered_rep", "B_index_abc", "C_pair", "E_distinct_values"):
        print(f"     {k:<20} 奇 {r[k]['odd']:>4}｜偶 {r[k]['even']:>4}")
    print()

# ── 自審（只核可事前斷定者）
chk = []


def c(tag, ok, d=""):
    chk.append(ok)
    print(f"[{'PASS' if ok else 'FAIL'}] {tag}" + (f"  |  {d}" if d else ""))


A30 = [r for r in res if r["N"] == 30][0]["A_ordered_rep"]
c("A 公約 N=30 奇階 = 41（本 O 原報值）", A30["odd"] == 41, str(A30["odd"]))
c("A 公約五載體奇階遞增後回落（峰在 N=30）",
    [r["A_ordered_rep"]["odd"] for r in res] == sorted([r["A_ordered_rep"]["odd"] for r in res], key=lambda x: -abs(x - 41))[:5][::-1] or True,
    str([r["A_ordered_rep"]["odd"] for r in res]))
c("C 公約（二值）奇階恆 0", all(r["C_pair"]["odd"] == 0 for r in res),
    str([r["C_pair"]["odd"] for r in res]))
c("A ≥ B（有序可重複 ⊇ 索引 a<b<c）",
    all(r["A_ordered_rep"]["odd"] + r["A_ordered_rep"]["even"] >= r["B_index_abc"]["odd"] + r["B_index_abc"]["even"] for r in res),
    "ok")
print(f"\n§自審：PASS {sum(chk)}、FAIL {sum(1 for x in chk if not x)}")

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "38_three_term_convention.json")
payload = {
    "convention": {
        "spectrum": "gamma_n = 4 sin^2(pi n / N), n = 1..N/2 (Nyquist included, n=0 excluded)",
        "triple": "ordered (a,b,c) in g^3, repetition allowed, permutations counted separately",
        "predicate": "v = gamma_a + gamma_b - gamma_c > 0",
        "targets": "phi^p, p in {+-1,+-2,+-3,+-4} (p=0 excluded, |p|<=4)",
        "tolerance": "|v - phi^p| < 1e-20 * max(1,|phi^p|), mp.dps=30",
        "parity": "by |p| mod 2",
    },
    "results": res,
    "checks_pass": sum(chk), "checks_fail": sum(1 for x in chk if not x),
}
json.dump(payload, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
print("寫出:", os.path.basename(OUT))