#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M35 scripts/24 — |dm| 排序律之決定性檢定（規格已由 scripts/23 確認：std_A5 = 1.536211 逐位命中）

內容：
  T1 重現 M4 之 p：A5 實際指派 vs 全部 9! 配對（固定模式集）
  T2 驗證「排序配對 = 最優」是否成立（rearrangement）
  T3 ★模式集 look-elsewhere：以「該集最佳配對之 OLS log-log RMS」為統計量，
     隨機抽 9 子集（N = 100,000）⟹ A5 之真實 p（M4 之 4.5σ 係 conditional on 模式集）
"""
import itertools
import json
import math
import os
import random

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
os.makedirs(OUT, exist_ok=True)

NC = 88
XS = list(range(1, NC + 1))
XBAR = sum(XS) / NC
Psi = [[0.0] * NC for _ in range(NC)]
for n in range(1, NC + 1):
    col = [math.sin(n * math.pi * x / (NC + 1)) for x in XS]
    nr = math.sqrt(sum(c * c for c in col))
    for i in range(NC):
        Psi[i][n - 1] = col[i] / nr
V = [[0.0] * NC for _ in range(NC)]
for n in range(NC):
    for m in range(n, NC):
        s = 0.0
        for i in range(NC):
            s += Psi[i][n] * (XS[i] - XBAR) * Psi[i][m]
        V[n][m] = s
        V[m][n] = s
E = [4 * math.sin(n * math.pi / 88) ** 2 for n in range(1, NC + 1)]

def dm(n):
    t = 0.0
    for m in range(1, NC + 1):
        if m == n or (m - n) % 2 == 0:
            continue
        t += abs(V[n - 1][m - 1]) ** 2 / (E[n - 1] - E[m - 1])
    return abs(t)

DM = {n: dm(n) for n in range(1, NC + 1)}

MASS = {"u": 2.16, "d": 4.67, "s": 93.4, "c": 1270.0, "b": 4180.0, "t": 172690.0,
        "e": 0.510999, "mu": 105.6584, "tau": 1776.86}
# A₅ 實際指派（M14／O137→O233：u→2、d→3、s→4；其餘依 A₅ 集補位）
ASSIGN = {"e": 1, "u": 2, "d": 3, "s": 4, "c": 5, "b": 7, "t": 9, "mu": 11, "tau": 13}
A5SET = sorted(set(ASSIGN.values()))
FERM = list(ASSIGN)                     # 固定次序，供排列用
LOGY = [math.log(MASS[f]) for f in FERM]

def rms_for(modes):
    """modes[i] = 第 i 個費米子所用模；回傳 2-param OLS(log|dm|) 之殘差 RMS（dex）"""
    lx = [math.log(DM[modes[i]]) for i in range(9)]
    mx = sum(lx) / 9
    my = sum(LOGY) / 9
    sxx = sum((a - mx) ** 2 for a in lx)
    if sxx < 1e-18:
        return 9e9
    sxy = sum((a - mx) * (b - my) for a, b in zip(lx, LOGY))
    b1 = sxy / sxx
    b0 = my - b1 * mx
    res = [LOGY[i] - (b0 + b1 * lx[i]) for i in range(9)]
    return math.sqrt(sum(r * r for r in res) / 9)

# T1/T2：A5 集內 9! 全枚舉
obs = [ASSIGN[f] for f in FERM]
r_obs = rms_for(obs)
allr = []
for perm in itertools.permutations(A5SET):
    allr.append((rms_for(list(perm)), perm))
allr.sort()
rank_obs = next(i for i, (r, p) in enumerate(allr) if list(p) == obs)
p_T1 = (rank_obs + 1) / len(allr)
r_best = allr[0][0]
sorted_pair = [None] * 9
order_f = sorted(range(9), key=lambda i: LOGY[i])
order_m = sorted(range(9), key=lambda n: DM[A5SET[n]])
for k in range(9):
    sorted_pair[order_f[k]] = A5SET[order_m[k]]
r_sorted = rms_for(sorted_pair)

# T3：模式集 look-elsewhere（統計量 = 該集最佳配對 RMS；以排序配對近似最優，T2 已驗）
LOGY_SORTED = sorted(LOGY)

def best_for_set(modes_sorted_by_dm):
    """modes_sorted_by_dm: 9 個模，按 |dm| 升序；配對到【質量升序】"""
    lx = [math.log(DM[n]) for n in modes_sorted_by_dm]
    mx, my = sum(lx) / 9, sum(LOGY_SORTED) / 9
    sxx = sum((a - mx) ** 2 for a in lx)
    if sxx < 1e-18:
        return 9e9
    sxy = sum((a - mx) * (b - my) for a, b in zip(lx, LOGY_SORTED))
    b1 = sxy / sxx
    b0 = my - b1 * mx
    return math.sqrt(sum((LOGY_SORTED[i] - b0 - b1 * lx[i]) ** 2 for i in range(9)) / 9)

random.seed(20261203)
NMC = 100000
r_A5_best = best_for_set(sorted(A5SET, key=lambda n: DM[n]))
ge = 0
samp = []
for _ in range(NMC):
    st = random.sample(range(1, NC + 1), 9)
    r = best_for_set(sorted(st, key=lambda n: DM[n]))
    samp.append(r)
    if r <= r_A5_best:
        ge += 1
samp.sort()
p_T3 = ge / NMC

rep = {
    "spec_check": "log|dm| std over A5 = 1.536211（scripts/23 逐位命中 M4 報值）",
    "assignment": ASSIGN,
    "T1_actual_assignment_rms": round(r_obs, 6),
    "T1_rank_among_9fact": rank_obs + 1,
    "T1_p": round(p_T1, 8),
    "T2_sorted_pairing_rms": round(r_sorted, 6),
    "T2_best_rms": round(r_best, 6),
    "T2_sorted_is_optimal": abs(r_sorted - r_best) < 1e-12,
    "T3_A5_best_pairing_rms": round(r_A5_best, 6),
    "T3_null_median": round(samp[NMC // 2], 6),
    "T3_null_5pct": round(samp[int(0.05 * NMC)], 6),
    "T3_p_modeset": round(p_T3, 6),
    "verdict": ("T1 若 ≠ 1/9! ⟹ 實際指派並非集內最優，M4 之 p=2.756e−6 需其原碼方可重現；"
                "T3 = 放開模式集後之真實 p（關鍵：M4 明示其 p 條件於固定模式集）。"),
}
with open(os.path.join(OUT, "24_dm_ordering_decisive.json"), "w", encoding="utf-8") as f:
    json.dump(rep, f, ensure_ascii=False, indent=2)

print("=== scripts/24 — |dm| 排序律決定性檢定 ===")
print(f"指派 = {ASSIGN}")
print(f"[T1] 實際指派 RMS = {r_obs:.6f} dex；9! 中名次 = {rank_obs+1}/{len(allr)}；p = {p_T1:.3e}")
print(f"[T2] 排序配對 RMS = {r_sorted:.6f}；集內最佳 = {r_best:.6f}；排序即最優 = {abs(r_sorted-r_best)<1e-12}")
print(f"[T3] ★A₅ 集最佳配對 RMS = {r_A5_best:.6f}")
print(f"     隨機 9 子集：中位 {samp[NMC//2]:.6f}｜5% 分位 {samp[int(0.05*NMC)]:.6f}")
print(f"     p（模式集 look-elsewhere）= {p_T3:.6f}（N={NMC}）")
print(f"判：{rep['verdict']}")
print(f"data -> {os.path.join(OUT,'24_dm_ordering_decisive.json')}")