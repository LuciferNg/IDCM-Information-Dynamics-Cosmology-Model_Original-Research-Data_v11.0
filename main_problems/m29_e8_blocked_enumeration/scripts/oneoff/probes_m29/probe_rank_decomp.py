#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""提案評估（只量測）：以「前綴／後綴 rank 分解」取代 sort+rank，是否 (a) 完全同值 (b) 更快

原理：T = merge(已升序 Ssur(6), v) 之 combinadic rank
  rank(T) = Σ_{j<p} C(s_j + j − 1, j+1) + C(v + p − 1, p+1) + Σ_{j≥p} C(s_j + j, j+2),  p = #{s_i < v}
  （C._rank 之定義：T_j 貢獻 C(T_j + j − 1, j+1)，j = 0..6）

⟹ 每個 rm 只需預算 7 個 p 值之前綴 Pre[p]／後綴 Suf[p]（整數，NB 查表）；
   每個 (rm,v) 只剩 6 次比較 + 3 次查表 ⟹ 無 sort、無 7 欄 rank。
"""
import sys, time
import numpy as np
sys.path.insert(0, "/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture/main_problems/m29_e8_blocked_enumeration/scripts")
import e7chain_frozen as C
import m29_kernel as K

NB = C.NB
m = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
r0 = 1_500_000_000
rks = np.arange(r0, r0 + m, dtype=np.int64)
M9, phi = K.phi9_of(rks)
cnt = K.counts_lut(M9)


def C_(n, k):
    """C(n,k)：n 為 int 陣列（n ≥ −1），k 為純量；n<0 ⟹ 0"""
    n = np.asarray(n)
    return NB[np.clip(n, 0, 63), k].astype(np.int64) * (n >= 0)


def prep_rank(Ssur):
    """回傳 Pre (7×m)／Suf (7×m)：Pre[p]=Σ_{j<p} C(s_j+j−1,j+1)；Suf[p]=Σ_{j≥p} C(s_j+j,j+2)"""
    m_ = Ssur.shape[0]
    X = np.zeros((6, m_), dtype=np.int64)
    Y = np.zeros((6, m_), dtype=np.int64)
    for j in range(6):
        s = Ssur[:, j].astype(np.int64)
        X[j] = C_(s + j - 1, j + 1)
        Y[j] = C_(s + j, j + 2)
    Pre = np.zeros((7, m_), dtype=np.int64)
    Suf = np.zeros((7, m_), dtype=np.int64)
    for p in range(1, 7):
        Pre[p] = Pre[p - 1] + X[p - 1]
    Suf[6] = 0
    for p in range(5, -1, -1):
        Suf[p] = Suf[p + 1] + Y[p]
    return Pre, Suf


def run_naive():
    out = np.zeros(K.NQ7)
    t = time.perf_counter()
    for irm, rm in enumerate(K.REMS31):
        A, fpA, noA, mulpos, rkt = K._prep_removal_counts(M9, rm, cnt)
        Ssur = M9[:, K.KEEP31[irm]]
        for v in range(1, 45):
            W = C.WT31[v - 1, rkt].astype(np.float64)
            cS = cnt[:, v - 1] - (A == v).sum(1)
            amp = (W / 90.0) * np.sqrt(noA * (cS + 1.0)) * phi / (fpA * mulpos)
            T = np.sort(np.concatenate([Ssur, np.full((m, 1), v, dtype=np.int32)], axis=1), axis=1)
            r = C._rank(T)
            np.add.at(out, r, amp)
    return out, time.perf_counter() - t


def run_fast():
    out = np.zeros(K.NQ7)
    t = time.perf_counter()
    idx = np.arange(m)
    for irm, rm in enumerate(K.REMS31):
        A, fpA, noA, mulpos, rkt = K._prep_removal_counts(M9, rm, cnt)
        Ssur = M9[:, K.KEEP31[irm]]
        Pre, Suf = prep_rank(Ssur)
        for v in range(1, 45):
            W = C.WT31[v - 1, rkt].astype(np.float64)
            cS = cnt[:, v - 1] - (A == v).sum(1)
            amp = (W / 90.0) * np.sqrt(noA * (cS + 1.0)) * phi / (fpA * mulpos)
            p = (Ssur < v).sum(1)
            term = NB[np.clip(v + p - 1, 0, 63), np.clip(p + 1, 0, 11)].astype(np.int64)
            r = Pre[p, idx] + Suf[p, idx] + term
            np.add.at(out, r, amp)
    return out, time.perf_counter() - t


o1, t1 = run_naive()
o2, t2 = run_fast()
bit = bool(np.array_equal(o1.view(np.uint64), o2.view(np.uint64)))
print(f"m={m}｜sort+rank 版 {t1:.2f}s（{m/t1:,.0f} src/s）｜rank 分解版 {t2:.2f}s（{m/t2:,.0f} src/s）｜加速 {t1/t2:.2f}×")
print(f"逐位相同 = {bit}｜max|Δ| = {np.abs(o1-o2).max():.3e}")
