#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M29 timing probe: unpruned vs pruned (3,1) channel throughput on REAL data.

Not a deliverable — measurement only. Uses a random rank window of p79f.
"""
import os, sys, time, json
import numpy as np
from math import comb

sys.path.insert(0, "/home/wsl/idcm_ckpt/M14/data/e8")
import e7chain as C

N = 44
NQ7 = comb(50, 7)
NQ9 = comb(52, 9)
CK = "/home/wsl/idcm_ckpt/M14/data/e8"
G = C.G

SHARDS = []
for k in range(12):
    led = json.load(open(f"{CK}/p79_w{k}.json"))
    SHARDS.append((k, led["RLO"], led["RHI"]))


def load_raw(ranks):
    out = np.zeros(ranks.shape[0])
    r0, r1 = int(ranks[0]), int(ranks[-1]) + 1
    for k, RLO, RHI in SHARDS:
        if RLO <= r0 and r1 <= RHI:
            a = np.load(f"{CK}/p79f_w{k}.npy", mmap_mode="r")
            return np.array(a[r0 - RLO: r1 - RLO], dtype=np.float64)
    raise SystemExit("window spans shards")


def unrank9(r):
    r = np.asarray(r, dtype=np.int64).copy()
    out = np.empty((r.shape[0], 9), dtype=np.int32)
    for j in range(8, -1, -1):
        n = np.arange(0, N + 2, dtype=np.int64)
        cn = np.array([comb(int(x) + j - 1, j + 1) if int(x) + j - 1 >= 0 else 0 for x in n])
        idx = np.searchsorted(cn, r, side="right") - 1
        idx = np.clip(idx, 1, N)
        out[:, j] = idx
        r = r - cn[idx]
    return out


def chunk_apply(M9, phi9, out7, prune):
    m = M9.shape[0]
    ncall = 0
    for rm in __import__("itertools").combinations(range(9), 3):
        keep = [j for j in range(9) if j not in rm]
        A = np.sort(M9[:, list(rm)], axis=1)
        Ssur = M9[:, keep]
        e01 = A[:, 0] == A[:, 1]; e12 = A[:, 1] == A[:, 2]
        al = e01 & e12
        fpA = np.where(al, 6.0, np.where((e01 | e12) & ~al, 2.0, 1.0))
        noA = np.ones(m); mulpos = np.ones(m)
        for j in range(3):
            v = A[:, j]
            cT = (M9 == v[:, None]).sum(1).astype(np.float64)
            cb = np.zeros(m)
            for jj in range(j):
                cb += (A[:, jj] == v)
            noA *= (cT - cb)
            mulpos *= (cT - cb) / (cb + 1.0)
        rkt = C._rank(A)
        for v in range(1, N + 1):
            W = C.WT31[v - 1, rkt].astype(np.float64)
            if prune:
                nz = W != 0
                if not nz.any():
                    continue
                Sh = Ssur[nz]
                cS = (Sh == v).sum(1).astype(np.float64)
                T = np.sort(np.concatenate([Sh, np.full((Sh.shape[0], 1), v, dtype=np.int32)], axis=1), axis=1)
                r = C._rank(T)
                amp = (W[nz] / 90.0) * np.sqrt(noA[nz] * (cS + 1.0)) * phi9[nz] / (fpA[nz] * mulpos[nz])
                np.add.at(out7, r, amp)
                ncall += 1
            else:
                cS = (Ssur == v).sum(1).astype(np.float64)
                T = np.sort(np.concatenate([Ssur, np.full((m, 1), v, dtype=np.int32)], axis=1), axis=1)
                r = C._rank(T)
                amp = (W / 90.0) * np.sqrt(noA * (cS + 1.0)) * phi9 / (fpA * mulpos)
                np.add.at(out7, r, amp)
                ncall += 1
    return ncall


def main():
    m = int(sys.argv[1]) if len(sys.argv) > 1 else 200_000
    r0 = int(sys.argv[2]) if len(sys.argv) > 2 else 1_500_000_000
    r0 -= r0 % m
    t0 = time.time()
    ranks = np.arange(r0, r0 + m, dtype=np.int64)
    M9 = unrank9(ranks)
    rawv = load_raw(ranks)
    E9e = G[M9].sum(1)
    phi9 = rawv / (G[1] - E9e)
    t1 = time.time()
    print(f"inputs m={m} ranks[{r0:,}) unrank+load {t1-t0:.2f}s phi nonzero {(phi9!=0).sum()}/{m}", flush=True)

    res = {}
    for prune in (True, False):
        out7 = np.zeros(NQ7)
        t2 = time.time()
        nc = chunk_apply(M9, phi9, out7, prune)
        dt = time.time() - t2
        res["pruned" if prune else "unpruned"] = dict(sec=dt, calls=nc, norm=float(np.linalg.norm(out7)))
        print(f"{'pruned' if prune else 'unpruned':9s}: {dt:8.2f}s  calls={nc}  {m/dt:,.0f} src/s  ‖out‖={np.linalg.norm(out7):.6e}", flush=True)

    # ETA arithmetic on exact state count
    for k, v in res.items():
        per_block = v["sec"] / m * (1 << 24)
        tot_core = v["sec"] / m * NQ9
        print(f"ETA[{k}]: {per_block/60:8.1f} min / 2^24 block；total {tot_core/86400:8.2f} core-days"
              f" ⟹ 12 cores {tot_core/86400/12:6.2f} d，8 cores {tot_core/86400/8:6.2f} d", flush=True)
    json.dump(res, open("/home/wsl/idcm_ckpt/M29/results/probe_timing.json", "w"), indent=1)


if __name__ == "__main__":
    main()
