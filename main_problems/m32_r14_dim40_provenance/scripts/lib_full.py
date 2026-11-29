#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""lib_full.py — 全值集 δ 之共用機械（兩指針法；scripts/21,22 共用）

方法：5 重多重集之任何一和 = （某 2 重和）+（某 3 重和）（多重集允許重複 ⟹ 無互斥約束）
      ⟹ 排序 A2／A3 後以 searchsorted 求近似最近，再收窄窗取全部候選，
         mpmath dps50 認證最近，ℚ(ζ_m) 精確向量判等。
"""
import os
import sys
from fractions import Fraction
from itertools import combinations_with_replacement

import mpmath as mp
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_cyclo as C            # noqa: E402

mp.mp.dps = 50


def vsize(m):
    """值集大小 |S|：偶 m ⟹ m/2；奇 m ⟹ (m−1)/2"""
    return m // 2 if m % 2 == 0 else (m - 1) // 2


def build(m):
    n = vsize(m)
    vals = np.array([2.0 - 2.0 * np.cos(2.0 * np.pi * k / m) for k in range(1, n + 1)])
    i2 = np.array([(a, b) for a, b in combinations_with_replacement(range(n), 2)])
    s2 = vals[i2[:, 0]] + vals[i2[:, 1]]
    o2 = np.argsort(s2)
    s2, i2 = s2[o2], i2[o2]
    i3 = np.array([(a, b, c) for a, b, c in combinations_with_replacement(range(n), 3)])
    s3 = vals[i3[:, 0]] + vals[i3[:, 1]] + vals[i3[:, 2]]
    o3 = np.argsort(s3)
    s3, i3 = s3[o3], i3[o3]
    return n, vals, s2, i2, s3, i3


def nearest_and_candidates(target, s2, i2, s3, i3):
    """近似最近 + 收窄窗候選（指數元組，0-based 值索引）"""
    best = None
    for k in range(s2.size):
        base = target - s2[k]
        j = int(np.searchsorted(s3, base))
        for jj in (j - 1, j):
            if 0 <= jj < s3.size:
                dd = abs(s2[k] + s3[jj] - target)
                if best is None or dd < best:
                    best = dd
    win = best + 1e-9
    out = []
    for k in range(s2.size):
        base = target - s2[k]
        lo = int(np.searchsorted(s3, base - win, side="left"))
        hi = int(np.searchsorted(s3, base + win, side="right"))
        for j in range(lo, hi):
            out.append(tuple(sorted(list(i2[k]) + list(i3[j]))))
    return sorted(set(out))


def delta_argmins(m):
    """回傳 (|S|, deltas_exact, argmins_0based, 用時)；argmins[k−1] 為第 k 個 n 之最近 5 重集"""
    import time
    t0 = time.time()
    n, vals, s2, i2, s3, i3 = build(m)
    vecs = C.power_vectors(m)
    d = C.phi(m)
    gvec = {k: C.gamma_vec(m, k, vecs) for k in range(1, n + 1)}
    deltas = []
    argmins = []
    for k in range(1, n + 1):
        tgt = float(vals[k - 1])
        cands = nearest_and_candidates(tgt, s2, i2, s3, i3)
        best = None
        bestd = None
        for idx in cands:
            s = mp.mpf(0)
            for t in idx:
                s += 2 - 2 * mp.cos(2 * mp.pi * t / m)
            dd = abs(s - (2 - 2 * mp.cos(2 * mp.pi * k / m)))
            if bestd is None or dd < bestd:
                bestd, best = dd, idx
        acc = [Fraction(0)] * d
        for idx in best:
            for j in range(d):
                acc[j] += gvec[idx + 1][j]
        for j in range(d):
            acc[j] -= gvec[k][j]
        deltas.append(tuple(acc))
        argmins.append(tuple(best))
    return n, deltas, argmins, round(time.time() - t0, 1)


def delta_distinct(m):
    """回傳 (|S|, distinct δ, 真合併 = |S| − δ, 用時)"""
    n, deltas, _argmins, sec = delta_argmins(m)
    distinct = len(set(deltas))
    return n, distinct, n - distinct, sec
