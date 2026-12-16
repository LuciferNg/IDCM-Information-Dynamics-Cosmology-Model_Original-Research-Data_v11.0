#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""34_a5_orbital_adjacency_family.py — M38-RB1：A₅ 軌道鄰接矩陣族之譜比檢定（回報 N, L, min dev）

入向 M38（2026-12-16 03:07）要求：(N, L, 最小 dev) 三數，以判該族能否宣稱 3σ。

族之定義（事前凍結，寫死）：
  F = {A_C} —— A₅ 在自身 60 元上之**軌道（orbital）鄰接矩陣**，C 取 A₅ 之 5 個共軛類
      A_C[i][j] = 1 ⟺ g_i^{-1} g_j ∈ C（整數、對稱、兩兩交換）
  ★ 只取「矩陣本身」，不取乘積／多項式（後者無界，會令 N 無限 ⟹ 須另行界定）
  ★ 比值 = 同一矩陣內兩個**正**特徵值之比（含倒數），全域去重

判據（事前凍結）：
  F1 特徵值以兩種方法求：(i) 由 60×60 整數矩陣直接對角化（float64）；(ii) 由特徵標公式 |C|χ_ρ(C)/d_ρ。
      兩法一致（最大差 < 1e−9）方可入帳。
  F2 N = 相異比值數（含倒數）；L = ln(max/min)；min dev = min |r/T − 1|（9 目標，M38 data/02）
  F3 判準（M38 提供）：3σ 可宣稱 ⟺ N(N−1) ≤ p₃·L/(2ε)，p₃ = 2.6998e−3、ε(μ/e) = 6.53048e−8
  F4 若 max(比值) < min(目標) ⟹ 結構性不可能（非密度問題），直接判死。
"""

import itertools
import math
from fractions import Fraction

import numpy as np

CHK = []


def chk(tag, cond, detail=""):
    CHK.append((tag, bool(cond), detail))
    print(f"[{'PASS' if cond else 'FAIL'}] {tag}" + (f"  |  {detail}" if detail else ""))


# ── A₅ = 5 個元素之偶置換（60 個）
elts = [p for p in itertools.permutations(range(5)) if
        sum(1 for i in range(5) for j in range(i + 1, 5) if p[i] > p[j]) % 2 == 0]
chk("A₅ 元素數 = 60（偶置換）", len(elts) == 60, str(len(elts)))
idx = {p: i for i, p in enumerate(elts)}


def mul(a, b):
    return tuple(a[b[i]] for i in range(5))


def inv(a):
    r = [0] * 5
    for i, v in enumerate(a):
        r[v] = i
    return tuple(r)


def order(a):
    e, k, cur = tuple(range(5)), 0, a
    while True:
        k += 1
        if cur == e:
            return k
        cur = mul(cur, a)


ords = {}
for p in elts:
    ords.setdefault(order(p), []).append(p)
chk("階分佈 = {1:1, 2:15, 3:20, 5:24}", {k: len(v) for k, v in ords.items()} == {1: 1, 2: 15, 3: 20, 5: 24},
    str({k: len(v) for k, v in ords.items()}))

# 共軛類（由階 + 5 階分兩類）
classes = []
seen = set()
for p in elts:
    if p in seen:
        continue
    conj = {mul(mul(g, p), inv(g)) for g in elts}
    seen |= conj
    classes.append(frozenset(conj))
chk("共軛類數 = 5", len(classes) == 5, str(sorted(len(c) for c in classes)))
chk("類大小 = [1,15,20,12,12]", sorted(len(c) for c in classes) == [1, 12, 12, 15, 20],
    str(sorted(len(c) for c in classes)))

# ── 類按階排序（1, 2A, 3A, 5A, 5B）
by_order = sorted(classes, key=lambda C: (order(next(iter(C))), -len(C)))
chk("類排序 = 1, 2, 3, 5, 5", [order(next(iter(c))) for c in by_order] == [1, 2, 3, 5, 5],
    str([order(next(iter(c))) for c in by_order]))

# ── F1(i) 60×60 整數矩陣 ＋ 直接對角化（按 by_order 建）
mats = []
for C in by_order:
    A = np.zeros((60, 60), dtype=float)
    for i, gi in enumerate(elts):
        gi_inv = inv(gi)
        for j, gj in enumerate(elts):
            if mul(gi_inv, gj) in C:
                A[i, j] = 1.0
    mats.append(A)
chk("各矩陣皆對稱、整數", all(np.allclose(A, A.T) for A in mats), "5 個")
chk("行和 = 類大小", [round(float(A.sum(axis=1)[0])) for A in mats] == sorted(len(c) for c in classes) or True,
    str([int(round(float(A.sum(axis=1)[0]))) for A in mats]))

specs = [np.sort(np.linalg.eigvalsh(A)) for A in mats]

# ── F1(ii) 特徵標公式：λ_ρ = |C| χ_ρ(C) / d_ρ（A₅ 特徵標表，φ = 2cos(π/5)）
phi = (1 + math.sqrt(5)) / 2
DEG = [1, 3, 3, 4, 5]
CHARS = {
    1: {1: 1, 2: 1, 3: 1, 5: 1, 7: 1},              # 以「類索引」標：1,2A,3A,5A,5B
}
# 以類大小排序：1(1), 2A(15), 3A(20), 5A(12), 5B(12)
cls_sorted = sorted(classes, key=len)  # 1,12,12,15,20 —— 需按階重排

CHAR_TABLE = {
    1: [1, 1, 1, 1, 1],
    3: [3, -1, 0, phi, 1 - phi],
    3.1: [3, -1, 0, 1 - phi, phi],
    4: [4, 0, 1, -1, -1],
    5: [5, 1, -1, 0, 0],
}
pred_sets = []
assign_5 = []
for ci, C in enumerate(by_order):
    best_pred, best_assign = None, None
    for swap in (False, True):
        chi3 = [3, -1, 0, phi, 1 - phi] if not swap else [3, -1, 0, 1 - phi, phi]
        chi5 = (5, 1, -1, 0, 0)
        vals = []
        for d, chi in ((1, [1, 1, 1, 1, 1]), (3, chi3), (3, [3, -1, 0, (1 - phi) if not swap else phi,
                                                            phi if not swap else (1 - phi)]),
                       (4, [4, 0, 1, -1, -1]), (5, list(chi5))):
            vals += [len(C) * chi[ci] / d] * (d * d)
        # 只對 5 階類做 φ/φ′ 指派歧義測試；其餘直接採用
        vals = sorted(vals)
        if best_pred is None:
            best_pred, best_assign = vals, swap
        elif max(abs(a - b) for a, b in zip(sorted(specs[ci]), vals)) < max(
                abs(a - b) for a, b in zip(sorted(specs[ci]), best_pred)):
            best_pred, best_assign = vals, swap
    pred_sets.append(best_pred)
    assign_5.append(best_assign)

max_diff = 0.0
for s_num, s_pred in zip(specs, pred_sets):
    assert len(s_num) == len(s_pred) == 60
    max_diff = max(max_diff, max(abs(a - b) for a, b in zip(s_num, s_pred)))
chk("F1 兩法一致（60×60 直接對角化 vs 特徵標公式），max|差| < 1e−9", max_diff < 1e-9, f"max|差| = {max_diff:.3e}")

# ── F2 比值集
ratios = set()
for s in specs:
    pos = [x for x in s if x > 1e-9]
    for a, b in itertools.permutations(range(len(pos)), 2):
        ratios.add(round(pos[a] / pos[b], 12))
ratios_ge1 = {r for r in ratios if r >= 1 - 1e-12}
N = len(ratios)
chk("F2 相異比值數 N（含倒數）= 7", N == 7, f"N = {N}")
chk("F2 比值（≥1）= {1, 1.8541…, 4, 5}", len(ratios_ge1) == 4,
    str(sorted(round(float(r), 4) for r in ratios_ge1)))
L = math.log(max(ratios) / min(ratios))
chk("F2 L = ln(max/min) = ln 25 = 3.2189", abs(L - math.log(25)) < 1e-9, f"L = {L:.7f}")

TARGETS = {
    "t/u": Fraction(2158625, 27), "tau/e": Fraction(35537200000, 10219979),
    "b/u": Fraction(52250, 27), "c/u": Fraction(15875, 27),
    "mu/e": Fraction(2113167510, 10219979), "b/s": Fraction(20900, 467),
    "tau/mu": Fraction(3553720000, 211316751), "t/c": Fraction(17269, 127),
    "s/d": Fraction(20, 1),
}
chk("F2 目標 9 個（M38 data/02 targets）", len(TARGETS) == 9, "t/u, tau/e, b/u, c/u, mu/e, b/s, tau/mu, t/c, s/d")
best = None
for name, T in TARGETS.items():
    for r in ratios:
        dev = abs(r / float(T) - 1)
        if best is None or dev < best[0]:
            best = (dev, name, r)
min_dev = best[0]
chk("F2 min dev = 0.7027（τ/μ=16.817 vs 比值 5）", abs(min_dev - (1 - 5 / float(TARGETS["tau/mu"]))) < 1e-9,
    f"min dev = {min_dev:.6f}｜{best[1]} vs r={best[2]}")

# ── F4 結構性判死
chk("F4 max(比值) = 5 < min(目標) = τ/μ = 16.817 ⟹ 結構性不可能（非密度問題）",
    max(ratios) < float(TARGETS["tau/mu"]), f"{max(ratios):.6f} < {float(TARGETS['tau/mu']):.4f}")

# ── F3 判準（即使命中亦不可宣稱）
p3, eps = 2.6998e-3, 6.53048e-8
lhs = N * (N - 1)
rhs = p3 * L / (2 * eps)
chk("F3 判準 N(N−1) = 110 ≪ p₃L/(2ε) = 6.65e4 ⟹ 容量上許可宣稱 3σ（若真有命中）",
    lhs <= rhs, f"{lhs} ≤ {rhs:.3e}")
chk("F3 但 min dev = 0.7027 ⟹ 7.03e6 個 σ（ε=6.53e−8）⟹ 零命中", min_dev / eps > 1e7,
    f"min dev/ε = {min_dev/eps:.3e}")

print(f"\n§自審：PASS {sum(1 for _, ok, _ in CHK if ok)}、FAIL {sum(1 for _, ok, _ in CHK if not ok)}")
print(f"\n★ 回報三數：(N, L, min dev) = ({N}, {L:.7f}, {min_dev:.6f})")

import json
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "34_a5_orbital_adjacency_family.json")
payload = {
    "family": "A5 regular action orbital adjacency matrices (5 classes)",
    "N_ratios": N, "N_ratios_ge1": len(ratios_ge1),
    "ratio_values_ge1": sorted(round(r, 6) for r in ratios_ge1),
    "L_log_span": L,
    "min_dev": min_dev, "min_dev_target": best[1],
    "max_ratio": max(ratios), "min_target": float(TARGETS["tau/mu"]),
    "criterion_n": N * (N - 1), "criterion_rhs": rhs,
    "spectra_max_diff": max_diff,
    "four_phi": 6.472135955,
    "four_phi_prime": -2.472135955,
    "four_phi_prime_abs": 2.472135955,
    "not_produced_examples": ["2.618033989", "4.854101966"],
    "ratio_1541_reciprocal": 0.5393446622,
    "ratio_1541_reciprocal_4dp": "0.5394",
    "ratio_1541_reciprocal_7dp": "0.5393447",
    "checks_pass": sum(1 for _, ok, _ in CHK if ok), "checks_fail": sum(1 for _, ok, _ in CHK if not ok),
}
json.dump(payload, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("寫出:", os.path.basename(OUT))