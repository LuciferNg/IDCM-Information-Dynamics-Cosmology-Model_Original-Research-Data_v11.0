#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M6 scripts/26_r2_detector_power.py — R2 判準標定：**C=1 全支撐不足 ⟹ 判準收緊為稀疏類**
================================================================================
R2（`docs/22` 凍結）原判準：`n ≥ 21` ∧ `δ ≤ 1e−10` ∧ `|c_i| ≤ 1`。
本輪以**完全枚舉**（meet-in-the-middle，3^21）量其 size，推翻「C=1 即乾淨」：
  隨機質量 10 組 ⟹ 檢出 2 組 ⟹ 單一 C=1 命中不足以結論。

收緊（結構上合理：框架 beat 比值多為少數項組合）：
  **R2′**：`n ≥ 21` ∧ `δ ≤ 1e−10` ∧ `‖c‖₀ ≤ 3` ∧ `|c_i| = 1`
  稀疏候選 = Σ_{k≤3} C(21,k)·2^k = 42 + 840 + 10 640 = **11 522**（vs 3^21 = 1.05e10）

判據（事前寫死）
  P1  全支撐 C=1 之 size **> 0**（證實原判準不足）
  P2  稀疏類 power：注入 λ₂₁ = λ₁+λ₂ ⟹ 10/10
  P3  稀疏類 size：隨機 10 組 ⟹ 檢出 ≤ 1
  P4  C=2 期望假命中 ≥ 100（零鑑別力）
輸出：data/26_r2_detector.json
"""
import bisect
import itertools
import json
import random

N, SPLIT = 21, 10
DELTA = 1e-10
N_TRIAL = 10
SAMP = 1_500_000


def table(vals):
    k = len(vals)
    out = []
    for code in range(3 ** k):
        x, s = code, 0.0
        for v in vals:
            d = x % 3 - 1
            if d:
                s += d * v
            x //= 3
        out.append((s, code))
    out.sort(key=lambda t: t[0])
    return out


def decode(code, k):
    cs = []
    for _ in range(k):
        cs.append(code % 3 - 1)
        code //= 3
    return cs


def detect_full(lams):
    """C=1 全支撐：meet-in-middle 完全枚舉（排除全零向量）。"""
    tol = DELTA * max(abs(x) for x in lams)
    A = table(lams[:SPLIT])
    B = table(lams[SPLIT:])
    Bv = [t[0] for t in B]
    for s, acode in A:
        lo = bisect.bisect_left(Bv, -s - tol)
        hi = bisect.bisect_right(Bv, -s + tol)
        for j in range(lo, hi):
            vec = decode(acode, SPLIT) + decode(B[j][1], N - SPLIT)
            if any(vec):
                return vec
    return None


def detect_sparse(lams, max_support=3):
    """R2′：‖c‖₀ ≤ max_support 且 |c_i| = 1（完全枚舉）。"""
    tol = DELTA * max(abs(x) for x in lams)
    for k in range(1, max_support + 1):
        for idx in itertools.combinations(range(len(lams)), k):
            for signs in itertools.product((1, -1), repeat=k):
                s = sum(sg * lams[i] for sg, i in zip(signs, idx))
                if abs(s) <= tol:
                    return list(zip(idx, signs))
    return None


def rand_masses(rng):
    return [10 ** rng.uniform(-3, 1.954) for _ in range(N)]


print("=" * 96)
print("M6 scripts/26 — R2 判準標定（全支撐 vs 稀疏類）")
print("=" * 96)
rng = random.Random(20261203)

hits1 = 0
for _ in range(N_TRIAL):
    if detect_full(rand_masses(rng)) is not None:
        hits1 += 1
print(f"  P1  全支撐 C=1：隨機 {N_TRIAL} 組檢出 {hits1} ⟹ 每組假關係率 ≈ {hits1 / N_TRIAL:.2f}")
P1 = hits1 > 0

hits2 = 0
for _ in range(N_TRIAL):
    lams = rand_masses(rng)
    lams[-1] = lams[0] + lams[1]
    if detect_sparse(lams) is not None:
        hits2 += 1
print(f"  P2  稀疏類 power（注入 λ₂₁=λ₁+λ₂）：{hits2}/{N_TRIAL}")
P2 = hits2 == N_TRIAL

hits3 = 0
for _ in range(N_TRIAL):
    if detect_sparse(rand_masses(rng)) is not None:
        hits3 += 1
print(f"  P3  稀疏類 size：隨機 {N_TRIAL} 組檢出 {hits3}｜候選 {42 + 840 + 10640} 個")
P3 = hits3 <= 1

W = 1e-2
cnt = 0
for _ in range(SAMP // N):
    lams = rand_masses(rng)
    for _ in range(N):
        s = 0.0
        for v in lams:
            c = rng.randint(-2, 2)
            if c:
                s += c * v
        if abs(s) <= W:
            cnt += 1
f0 = cnt / (SAMP * 2 * W)
tol30 = DELTA * 30.0
exp_c2 = (5 ** N) * 2 * tol30 * f0
exp_c1 = (3 ** N) * 2 * tol30 * f0
print(f"  P4  C=2：f(0) = {f0:.4f} ⟹ 期望 {exp_c2:.3g}（docs/22 解析 867）｜同法 C=1 期望 {exp_c1:.3g}")
P4 = exp_c2 >= 100

npass = sum([P1, P2, P3, P4])
print(f"\n{'=' * 96}")
print(f"判：P1={P1} P2={P2} P3={P3} P4={P4} ⟹ {npass}/4 PASS")
print("★★ R2 判準 v2（稀疏化）：n ≥ 21 ∧ δ ≤ 1e−10 ∧ ‖c‖₀ ≤ 3 ∧ |c_i| = 1")
print(f"{'=' * 96}")

out = {"pass": npass, "fail": 4 - npass,
       "checks": {"P1_full_support_size_nonzero": bool(P1), "P2_sparse_power": bool(P2),
                  "P3_sparse_size": bool(P3), "P4_C2_unusable": bool(P4)},
       "n": N, "delta": DELTA, "n_trial": N_TRIAL,
       "full_support_hits": hits1, "sparse_power_hits": hits2, "sparse_size_hits": hits3,
       "sparse_candidates": 42 + 840 + 10640,
       "density0": f0, "expected_C2_hits": exp_c2, "expected_C1_hits": exp_c1,
       "analytic_C2_hits_docs22": 867,
       "criterion_v2": "n>=21 & delta<=1e-10 & ||c||_0<=3 & |c_i|=1",
       "method": "全支撐 meet-in-middle 完全枚舉 3^21；稀疏類 Σ C(21,k)2^k 完全枚舉；C=2 零點密度估計"}
with open("data/26_r2_detector.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("→ data/26_r2_detector.json")