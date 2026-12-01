"""M7 scripts/25b — 探針：2^44 子集和之精確最近 45（dps=60 判真）
只做一次獨立掃描，輸出候選之精確 δ；不寫入正式 JSON（正式結果見 scripts/25）。
"""
import os
import numpy as np
from mpmath import mp, mpf, nstr, pi, sin

mp.dps = 60
ND = 44
GAM = [mpf(0)] + [4 * sin(n * pi / 88) ** 2 for n in range(1, ND + 1)]
g = np.array([float(x) for x in GAM[1:]], dtype=np.float32)   # float32 只作粗篩
half = ND // 2


def enum_sums(arr):
    acc = np.zeros(1, dtype=np.float32)
    for v in arr:
        acc = np.concatenate([acc, acc + v])
    return acc


A_s = enum_sums(g[:half])
B_s = enum_sums(g[half:])
B_ord = np.argsort(B_s)
B_sorted = B_s[B_ord]
print("子集和:", A_s.size, B_s.size)

target = 45.0
pos = np.clip(np.searchsorted(B_sorted, target - A_s), 0, B_s.size - 1)
recs = []
for cp in (pos, np.clip(pos - 1, 0, B_s.size - 1)):
    d = np.abs(A_s + B_sorted[cp] - target)
    for k in np.argsort(d)[:3000]:
        recs.append((float(d[k]), int(k), int(B_ord[cp[k]])))
recs.sort(key=lambda t: t[0])


def idx_list(i, base, n):
    return [base + j for j in range(n) if (i >> j) & 1]


best, top = None, []
seen = set()
for _, ka, kb in recs[:3000]:
    key = (ka, kb)
    if key in seen:
        continue
    seen.add(key)
    sel = idx_list(ka, 1, half) + idx_list(kb, half + 1, ND - half)
    S = sum(GAM[n] for n in sel)
    delta = abs(S - 45)
    top.append((delta, len(sel), S, ka, kb))
    if best is None or delta < best[0]:
        best = (delta, len(sel), S, ka, kb)
top.sort(key=lambda t: t[0])
print(f"候選 {len(top)}；精確最佳：δ = {nstr(best[0], 20)}  |σ| = {best[1]}  S = {nstr(best[2], 30)}")
print("前 6 名：")
for d, k, S, ka, kb in top[:6]:
    print(f"   δ = {nstr(d, 18)}  |σ| = {k:2d}  S = {nstr(S, 26)}")
print("M2 自報：δ = 0.0106211256217, |σ| = 20, S = 45.0106211256")
