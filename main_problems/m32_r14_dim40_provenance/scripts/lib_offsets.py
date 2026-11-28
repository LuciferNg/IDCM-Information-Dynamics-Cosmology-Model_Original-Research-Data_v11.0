#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""lib_offsets — δ_n 機械（M14 §十九 定義）之精確重實作

定義（逐字引自 M14 docs/49 §19.2）：
  EQ_j = Σ_{k=1..5} γ_{n_k}（五模態，可重複；取自 γ_n，n=1..44 共 44 值）
  δ_n  = EQ_{jmin} − γ_n，jmin = argmin_j |EQ_j − γ_n|
  distinct δ = 44 個 δ 之相異代數值個數（M14 報 22 @m=90、28 @m=88 …）

本實作兩層（零容差結論）：
  ① 排序層：float64 短列（|EQ−γ_n| < WIN）→ mpmath dps60 精算，argmin ＋ 亞軍間距認證
  ② 判等層：δ_n 之【精確代數向量】在 ℚ(ζ_m) 基下比較 ⟹ 相等判為向量相等，非容差
"""
import itertools
import os
import sys
from fractions import Fraction

import mpmath as mp
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib_cyclo as C

mp.mp.dps = 60
WIN = 1e-6          # 短列窗（實際最小相異 EQ 間距 ~1.7e-8，窗內只會有多個候選）
N_MODES = 44
K_SUM = 5


def gamma_values(m, nmodes=N_MODES):
    """mpmath 值 γ_n = 4sin²(πn/m)，n = 1..nmodes。"""
    return [4 * mp.sin(mp.pi * n / m) ** 2 for n in range(1, nmodes + 1)]


def eq_sums_float(gvals):
    """五模態和之 float64 陣列（可重複組合）。"""
    g = np.asarray([float(x) for x in gvals], dtype=np.float64)
    combos = np.array(list(itertools.combinations_with_replacement(range(len(g)), K_SUM)),
                      dtype=np.int32)
    return combos, g[combos].sum(axis=1)


def offsets(m, nmodes=N_MODES):
    """回傳 (delta_exact_vectors, delta_float, cert)；cert 記錄 argmin 認證資訊。"""
    gv = gamma_values(m, nmodes)
    combos, sums = eq_sums_float(gv)
    order = np.argsort(sums, kind="mergesort")
    sums_sorted = sums[order]
    vecs = C.power_vectors(m)
    gvec = [C.gamma_vec(m, n, vecs) for n in range(1, nmodes + 1)]

    d_exact, d_float, cert = [], [], []
    for i, nval in enumerate(range(1, nmodes + 1)):
        target = float(gv[i])
        lo = np.searchsorted(sums_sorted, target - WIN, side="left")
        hi = np.searchsorted(sums_sorted, target + WIN, side="right")
        cand_idx = order[lo:hi]
        if len(cand_idx) == 0:                      # 理論上不會：窗內必有最近者
            j = int(np.argmin(np.abs(sums - target)))
            cand_idx = np.array([j])
        # mpmath 精算候選
        best = None
        for j in cand_idx:
            idxs = combos[j]
            eq = sum(gv[t] for t in idxs)
            dif = eq - gv[i]
            if best is None or abs(dif) < abs(best[0]):
                best = (dif, tuple(int(t) for t in idxs))
        # 亞軍間距（認證 argmin 唯一）
        dists = sorted(abs(sum(gv[t] for t in combos[j]) - gv[i]) for j in cand_idx)
        gap = (dists[1] - dists[0]) if len(dists) > 1 else mp.mpf(1)
        cert.append({"n": nval, "delta": mp.nstr(best[0], 30), "exponents": best[1],
                     "runner_gap": mp.nstr(gap, 6), "n_candidates": int(len(cand_idx))})
        # 精確向量：Σ γ_{exponents} − γ_n
        vec = [Fraction(0)] * C.phi(m)
        for t in best[1]:
            for k in range(C.phi(m)):
                vec[k] += gvec[t][k]
        for k in range(C.phi(m)):
            vec[k] -= gvec[i][k]
        d_exact.append(tuple(vec))
        d_float.append(best[0])
    return d_exact, d_float, cert


def distinct_count(d_exact):
    groups = {}
    for n, v in enumerate(d_exact, 1):
        groups.setdefault(v, []).append(n)
    return len(groups), groups
