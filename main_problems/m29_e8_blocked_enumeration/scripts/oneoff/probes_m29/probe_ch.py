#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""CH 掃描：apply_31(counts, unpruned) 在不同內塊大小之實測吞吐（真數據）"""
import os, sys, time
import numpy as np
sys.path.insert(0, "/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture/main_problems/m29_e8_blocked_enumeration/scripts")
import e7chain_frozen as C
import m29_kernel as K

r0 = 1_500_000_000
N = int(sys.argv[1]) if len(sys.argv) > 1 else 400_000
print("N", N, flush=True)
for CH in (int(x) for x in sys.argv[2].split(",")) if len(sys.argv) > 2 else (25_000, 50_000, 100_000, 200_000):
    ranks = np.arange(r0, r0 + N, dtype=np.int64)
    M9, phi = K.phi9_of(ranks)
    out = np.zeros(K.NQ7)
    t = time.time()
    tot = 0
    for s0 in range(0, N, CH):
        s1 = min(s0 + CH, N)
        cnt = K.counts_lut(M9[s0:s1])
        p, _ = K.apply_31(M9[s0:s1], phi[s0:s1], out, mode="counts", cnt=cnt, unpruned=True)
        tot += p
    dt = time.time() - t
    print(f"CH={CH:7d} {N/dt:8.1f} src/s  paths={tot}  ‖out‖={np.linalg.norm(out):.9e}", flush=True)
