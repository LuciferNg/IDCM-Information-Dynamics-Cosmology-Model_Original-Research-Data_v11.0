#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""提案評估（只量測）：以「插入已排序 Ssur」取代 np.sort(7)，是否 (a) 逐位相同 (b) 更快

不使用於 run1；只作方案評估。若獲准，需另開 tag 並全量過閘。
"""
import sys, time
import numpy as np
sys.path.insert(0, "/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture/main_problems/m29_e8_blocked_enumeration/scripts")
import e7chain_frozen as C
import m29_kernel as K

m = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
r0 = 1_500_000_000
rks = np.arange(r0, r0 + m, dtype=np.int64)
M9, phi = K.phi9_of(rks)
cnt = K.counts_lut(M9)


def insert_sorted(Ssur, v):
    mm = Ssur.shape[0]
    p = (Ssur < v).sum(1)
    cols = np.arange(7)
    lt = cols[None, :] < p[:, None]
    eq = cols[None, :] == p[:, None]
    pad = np.concatenate([Ssur, np.zeros((mm, 1), np.int32)], axis=1)          # T_j = Ssur_j
    shf = np.concatenate([np.zeros((mm, 1), np.int32), Ssur[:, :6]], axis=1)   # T_j = Ssur_{j-1}
    return np.where(eq, np.int32(v), np.where(lt, pad, shf))


def run(mode):
    out = np.zeros(K.NQ7)
    t_sort = t_rank = t_add = t_misc = 0.0
    for irm, rm in enumerate(K.REMS31):
        A, fpA, noA, mulpos, rkt = K._prep_removal_counts(M9, rm, cnt)
        Ssur = M9[:, K.KEEP31[irm]]
        t = time.perf_counter(); np.sort(Ssur, axis=1)  # Ssur 已升序（保序）
        for v in range(1, 45):
            t = time.perf_counter()
            W = C.WT31[v - 1, rkt].astype(np.float64)
            cS = cnt[:, v - 1] - (A == v).sum(1)
            amp = (W / 90.0) * np.sqrt(noA * (cS + 1.0)) * phi / (fpA * mulpos)
            t_misc += time.perf_counter() - t
            t = time.perf_counter()
            if mode == "sort":
                T = np.sort(np.concatenate([Ssur, np.full((m, 1), v, dtype=np.int32)], axis=1), axis=1)
            else:
                T = insert_sorted(Ssur, v)
            t_sort += time.perf_counter() - t
            t = time.perf_counter(); r = C._rank(T); t_rank += time.perf_counter() - t
            t = time.perf_counter(); np.add.at(out, r, amp); t_add += time.perf_counter() - t
    return out, t_sort, t_rank, t_add, t_misc


o1, s1, k1, a1, m1 = run("sort")
o2, s2, k2, a2, m2 = run("insert")
T1 = s1 + k1 + a1 + m1
T2 = s2 + k2 + a2 + m2
bit = bool(np.array_equal(o1.view(np.uint64), o2.view(np.uint64)))
print(f"m={m}｜sort 版 {T1:.2f}s（{m/T1:,.0f} src/s）｜insert 版 {T2:.2f}s（{m/T2:,.0f} src/s）｜加速 {T1/T2:.2f}×")
print(f"分解 sort：sort {s1:.2f}/rank {k1:.2f}/add {a1:.2f}/misc {m1:.2f}")
print(f"分解 ins ：insert {s2:.2f}/rank {k2:.2f}/add {a2:.2f}/misc {m2:.2f}")
print(f"逐位相同 = {bit}；max|Δ| = {np.abs(o1-o2).max():.3e}")
