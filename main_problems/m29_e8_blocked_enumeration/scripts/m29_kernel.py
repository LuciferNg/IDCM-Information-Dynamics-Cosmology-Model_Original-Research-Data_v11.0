#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M29 shared kernel: unpruned (3,1) four-wave channel over the 9-mode source space.

Canonical semantics = e7chain.op(na=3, ncre=1) amplitude law:
    amp = (W/90) * sqrt(noA*noC) * phi / (fpA*fpC*mulpos)
with W = chi4(A ∪ C) taken from the frozen tables WT31 / WT13 (built by
e7chain_frozen.build_WT31 / build_WT13).

Two implementations, required BIT-IDENTICAL (gate G8):
  * apply_31_naive   : amplitude bookkeeping recomputed per (rm, j) exactly like e7chain.op
  * apply_31_counts  : same arithmetic, per-chunk multiplicities precomputed (cnt LUT)
Unpruned = all 84 removals x 44 add values are enumerated; the W == 0 entries are
NOT skipped (they contribute +0.0 exactly); no phi == 0 source is skipped.
"""
import itertools
import json
import os

import numpy as np
from math import comb

import e7chain_frozen as C

N = 44
NQ3 = comb(46, 3)
NQ5 = comb(48, 5)
NQ7 = comb(50, 7)
NQ9 = comb(52, 9)
REMS31 = tuple(itertools.combinations(range(9), 3))
KEEP31 = tuple(tuple(j for j in range(9) if j not in rm) for rm in REMS31)
SHARD_DIR = "/home/wsl/idcm_ckpt/M14/data/e8"        # .npy（p79f_w*.npy）
SHARD_JSON = "/home/wsl/idcm_ckpt/M14/results/e8"      # .json（p79_w*.json；重構後 .json→results）

_SHARDS = None


def shards():
    """12 p79f shard boundaries (rank-absolute); asserts exact coverage."""
    global _SHARDS
    if _SHARDS is None:
        out = []
        for k in range(12):
            _jp = f"{SHARD_JSON}/p79_w{k}.json"
            if not os.path.exists(_jp):
                _jp = f"{SHARD_DIR}/p79_w{k}.json"   # 兼容重構前佈局
            with open(_jp) as fh:
                led = json.load(fh)
            out.append((k, int(led["RLO"]), int(led["RHI"])))
        tot = sum(b - a for _, a, b in out)
        if tot != NQ9:
            raise SystemExit(f"FATAL shard coverage {tot:,} != NQ9 {NQ9:,}")
        _SHARDS = out
    return _SHARDS


def shard_file(k):
    return f"{SHARD_DIR}/p79f_w{k}.npy"


def load_raw(ranks):
    """raw = V^{7->9} phi_3^7 on the 9-mode space (float64), contiguous slice fast path."""
    n = ranks.shape[0]
    out = np.zeros(n)
    if n == 0:
        return out
    r0, r1 = int(ranks[0]), int(ranks[-1]) + 1
    contig = (n == 1) or bool(np.all(np.diff(ranks) == 1))
    if contig:
        for k, RLO, RHI in shards():
            if RLO <= r0 and r1 <= RHI:
                a = np.load(shard_file(k), mmap_mode="r")
                v = np.array(a[r0 - RLO: r1 - RLO], dtype=np.float64)
                del a
                return v
    for k, RLO, RHI in shards():
        sel = (ranks >= RLO) & (ranks < RHI)
        if sel.any():
            a = np.load(shard_file(k), mmap_mode="r")
            out[sel] = a[ranks[sel] - RLO]
            del a
    return out


def unrank9(r):
    """combinadic rank -> 9-multiset (ascending values in 1..44), COLEX order."""
    r = np.asarray(r, dtype=np.int64).copy()
    out = np.empty((r.shape[0], 9), dtype=np.int32)
    n = np.arange(0, N + 2, dtype=np.int64)
    for j in range(8, -1, -1):
        cn = np.array([comb(int(x) + j - 1, j + 1) if int(x) + j - 1 >= 0 else 0 for x in n])
        idx = np.clip(np.searchsorted(cn, r, side="right") - 1, 1, N)
        out[:, j] = idx
        r = r - cn[idx]
    return out


def phi9_of(ranks, raw=None):
    M9 = unrank9(ranks)
    rv = load_raw(ranks) if raw is None else raw
    E9e = C.G[M9].sum(1)
    return M9, rv / (C.G[1] - E9e)


def _prep_removal(M9, rm):
    """fpA / noA / mulpos / rank(A) for one removal triple — identical arithmetic
    to e7chain.op(na=3)."""
    m = M9.shape[0]
    A = np.sort(M9[:, list(rm)], axis=1)
    e01 = A[:, 0] == A[:, 1]
    e12 = A[:, 1] == A[:, 2]
    al = e01 & e12
    fpA = np.where(al, 6.0, np.where((e01 | e12) & ~al, 2.0, 1.0))
    noA = np.ones(m)
    mulpos = np.ones(m)
    for j in range(3):
        v = A[:, j]
        cT = (M9 == v[:, None]).sum(1).astype(np.float64)
        cb = np.zeros(m)
        for jj in range(j):
            cb += (A[:, jj] == v)
        noA *= (cT - cb)
        mulpos *= (cT - cb) / (cb + 1.0)
    return A, fpA, noA, mulpos, C._rank(A)


def _prep_removal_counts(M9, rm, cnt):
    """Same quantities via the multiplicity LUT (bit-identical by construction)."""
    m = M9.shape[0]
    A = np.sort(M9[:, list(rm)], axis=1)
    e01 = A[:, 0] == A[:, 1]
    e12 = A[:, 1] == A[:, 2]
    al = e01 & e12
    fpA = np.where(al, 6.0, np.where((e01 | e12) & ~al, 2.0, 1.0))
    noA = np.ones(m)
    mulpos = np.ones(m)
    for j in range(3):
        v = A[:, j]
        cT = cnt[np.arange(m), v - 1]
        cb = np.zeros(m)
        for jj in range(j):
            cb += (A[:, jj] == v)
        noA *= (cT - cb)
        mulpos *= (cT - cb) / (cb + 1.0)
    return A, fpA, noA, mulpos, C._rank(A)


def counts_lut(M9):
    m = M9.shape[0]
    cnt = np.zeros((m, N), dtype=np.float64)
    rows = np.arange(m)
    for j in range(M9.shape[1]):
        np.add.at(cnt, (rows, M9[:, j] - 1), 1.0)
    return cnt


# ---------------------------------------------------------------------------
# rank 分解（獲調律者 2026-11-29 批准之計算路徑替換；輸出逐位相同）
#   T = merge(已升序 Ssur(6), v)，p = #{s_i < v}
#   rank(T) = Σ_{j<p} C(s_j+j−1,j+1) + C(v+p−1,p+1) + Σ_{j≥p} C(s_j+j,j+2)
# ⟹ 每 rm 預算 Pre/Suf（整數）；每 (rm,v) 只剩 6 次比較 + 3 次查表
# ---------------------------------------------------------------------------
def _cvec(n, k):
    n = np.asarray(n)
    return C.NB[np.clip(n, 0, 63), k].astype(np.int64) * (n >= 0)


def rank_prep(Ssur):
    mm = Ssur.shape[0]
    X = np.zeros((6, mm), dtype=np.int64)
    Y = np.zeros((6, mm), dtype=np.int64)
    for j in range(6):
        s = Ssur[:, j].astype(np.int64)
        X[j] = _cvec(s + j - 1, j + 1)
        Y[j] = _cvec(s + j, j + 2)
    Pre = np.zeros((7, mm), dtype=np.int64)
    Suf = np.zeros((7, mm), dtype=np.int64)
    for p in range(1, 7):
        Pre[p] = Pre[p - 1] + X[p - 1]
    for p in range(5, -1, -1):
        Suf[p] = Suf[p + 1] + Y[p]
    return Pre, Suf


def apply_31_rankfast(M9, phi9, out7, WT31=None, cnt=None, unpruned=True):
    """同 apply_31(counts) 之幅度律與累加次序；rank 以整數前綴分解求得（無 sort）。"""
    if WT31 is None:
        WT31 = C.WT31
    m = M9.shape[0]
    if cnt is None:
        cnt = counts_lut(M9)
    idx = np.arange(m)
    paths = 0
    nz_paths = 0
    for irm, rm in enumerate(REMS31):
        A, fpA, noA, mulpos, rkt = _prep_removal_counts(M9, rm, cnt)
        Ssur = M9[:, KEEP31[irm]]
        Pre, Suf = rank_prep(Ssur)
        for v in range(1, N + 1):
            W = WT31[v - 1, rkt].astype(np.float64)
            cS = cnt[:, v - 1] - (A == v).sum(1)
            amp = (W / 90.0) * np.sqrt(noA * (cS + 1.0)) * phi9 / (fpA * mulpos)
            p = (Ssur < v).sum(1)
            term = C.NB[np.clip(v + p - 1, 0, 63), np.clip(p + 1, 0, 11)].astype(np.int64)
            r_all = Pre[p, idx] + Suf[p, idx] + term
            if unpruned:
                np.add.at(out7, r_all, amp)
                paths += m
                nz_paths += int((W != 0).sum())
            else:
                nz = W != 0
                if not nz.any():
                    continue
                np.add.at(out7, r_all[nz], amp[nz])
                paths += int(nz.sum())
                nz_paths += int(nz.sum())
    return paths, nz_paths


def apply_31(M9, phi9, out7, WT31=None, mode="counts", cnt=None, unpruned=True):
    """out7 += V^{9->7} phi9 .  Returns (paths, nonzero_paths).

    mode='counts' uses the multiplicity LUT (requires cnt); mode='naive' mirrors
    e7chain.op exactly. unpruned=False skips W==0 entries (A/B diagnostic only;
    the M29 deliverable is unpruned=True).
    """
    if WT31 is None:
        WT31 = C.WT31
    m = M9.shape[0]
    paths = 0
    nz_paths = 0
    if mode == "counts" and cnt is None:
        cnt = counts_lut(M9)
    for irm, rm in enumerate(REMS31):
        if mode == "counts":
            A, fpA, noA, mulpos, rkt = _prep_removal_counts(M9, rm, cnt)
        else:
            A, fpA, noA, mulpos, rkt = _prep_removal(M9, rm)
        Ssur = M9[:, KEEP31[irm]]
        for v in range(1, N + 1):
            W = WT31[v - 1, rkt].astype(np.float64)
            nzw = W != 0
            if unpruned:
                if mode == "counts":
                    cS = cnt[:, v - 1] - (A == v).sum(1)
                else:
                    cS = (Ssur == v).sum(1).astype(np.float64)
                T = np.sort(np.concatenate([Ssur, np.full((m, 1), v, dtype=np.int32)], axis=1), axis=1)
                r = C._rank(T)
                amp = (W / 90.0) * np.sqrt(noA * (cS + 1.0)) * phi9 / (fpA * mulpos)
                np.add.at(out7, r, amp)
                paths += m
                nz_paths += int(nzw.sum())
            else:
                if not nzw.any():
                    continue
                Sh = Ssur[nzw]
                if mode == "counts":
                    cS = cnt[nzw, v - 1] - (A[nzw] == v).sum(1)
                else:
                    cS = (Sh == v).sum(1).astype(np.float64)
                T = np.sort(np.concatenate([Sh, np.full((Sh.shape[0], 1), v, dtype=np.int32)], axis=1), axis=1)
                r = C._rank(T)
                amp = (W[nzw] / 90.0) * np.sqrt(noA[nzw] * (cS + 1.0)) * phi9[nzw] / (fpA[nzw] * mulpos[nzw])
                np.add.at(out7, r, amp)
                paths += int(nzw.sum())
                nz_paths += int(nzw.sum())
    return paths, nz_paths
