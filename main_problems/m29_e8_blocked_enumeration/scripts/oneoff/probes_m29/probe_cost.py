#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""成本剖析：CH=50k 一個內塊之時間分解（sort / rank / add.at / 重數）"""
import time, sys
import numpy as np
sys.path.insert(0, "/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture/main_problems/m29_e8_blocked_enumeration/scripts")
import e7chain_frozen as C
import m29_kernel as K

m = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
r0 = 1_500_000_000
rks = np.arange(r0, r0 + m, dtype=np.int64)
M9, phi = K.phi9_of(rks)
out = np.zeros(K.NQ7)
t_counts = t_sort = t_rank = t_add = t_misc = 0.0
cnt = K.counts_lut(M9)
t_scope_sort = 0
for irm, rm in enumerate(K.REMS31):
    A, fpA, noA, mulpos, rkt = K._prep_removal_counts(M9, rm, cnt)
    Ssur = M9[:, K.KEEP31[irm]]
    for v in range(1, 45):
        t = time.perf_counter()
        W = C.WT31[v - 1, rkt].astype(np.float64)
        cS = cnt[:, v - 1] - (A == v).sum(1)
        amp = (W / 90.0) * np.sqrt(noA * (cS + 1.0)) * phi / (fpA * mulpos)
        t_misc += time.perf_counter() - t
        t = time.perf_counter()
        T = np.sort(np.concatenate([Ssur, np.full((m, 1), v, dtype=np.int32)], axis=1), axis=1)
        t_sort += time.perf_counter() - t
        t = time.perf_counter()
        r = C._rank(T)
        t_rank += time.perf_counter() - t
        t = time.perf_counter()
        np.add.at(out, r, amp)
        t_add += time.perf_counter() - t
tot = t_counts + t_sort + t_rank + t_add + t_misc
print(f"m={m} 總 {tot:.2f}s ⟹ {m/tot:,.0f} src/s")
for nm, v in (("counts_lut", t_counts), ("sort(T)", t_sort), ("rank", t_rank), ("add.at", t_add), ("misc(amp)", t_misc)):
    print(f"  {nm:12s} {v:7.2f}s  {100*v/tot:5.1f}%")
