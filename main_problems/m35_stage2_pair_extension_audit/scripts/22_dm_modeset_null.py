#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M35 scripts/22 — 重建 |dm|（O136 docs/25 定理）＋ ★模式集 look-elsewhere
產物: data/22_dm_modeset_null.json

重建（照 O136 scripts/64 / O120 scripts/06 原定義）：
  NC = 88, x = 1..88
  Psi[:,n-1] = sin(nπx/89) 正規化
  V = Psi^T diag(x − x̄) Psi           （位置算子在能量基）
  E_n = γ_n = 4 sin²(nπ/88)
  |dm|(n) = Σ_{m≠n, (m−n) 奇} |V[n,m]|² / (E_n − E_m)

檢定：
  S1 log|dm| 之 std（對 M4 報值 1.536211）
  S2 A₅ 集 [1,2,3,4,5,7,9,11,13] 之 logscore（對 M4 報值 0.5456）
  S3 集內 9! 置換 null（對 M4 報值 p = 2.756e−6）
  S4 ★模式集 look-elsewhere：隨機 9 子集 N=100,000，logscore ≤ A₅ 之比例
      ⟹ 呢個係 M4 明示「conditional on 9-mode set」所未覆蓋之自由度
  S5 LOO：逐點剔除後 rank 相關之穩健性
"""
import json
import math
import os
import random

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
os.makedirs(OUT, exist_ok=True)

NC = 88
XS = list(range(1, NC + 1))
XBAR = sum(XS) / NC

# --- 正規化正弦基 ---
Psi = [[0.0] * NC for _ in range(NC)]      # Psi[i][n-1]
for n in range(1, NC + 1):
    col = [math.sin(n * math.pi * x / (NC + 1)) for x in XS]
    nrm = math.sqrt(sum(c * c for c in col))
    for i in range(NC):
        Psi[i][n - 1] = col[i] / nrm

# --- V = Psi^T diag(x−x̄) Psi ---
V = [[0.0] * NC for _ in range(NC)]
for n in range(NC):
    for m in range(n, NC):
        s = 0.0
        for i in range(NC):
            s += Psi[i][n] * (XS[i] - XBAR) * Psi[i][m]
        V[n][m] = s
        V[m][n] = s

E = [4 * math.sin(n * math.pi / 88) ** 2 for n in range(1, NC + 1)]   # E[n-1] = γ_n

def dm(n):
    """n: 1..88"""
    tot = 0.0
    for m in range(1, NC + 1):
        if m == n or (m - n) % 2 == 0:
            continue
        tot += abs(V[n - 1][m - 1]) ** 2 / (E[n - 1] - E[m - 1])
    return abs(tot)

DM = {n: dm(n) for n in range(1, NC + 1)}

MASS = {"e": 0.510999, "mu": 105.6584, "tau": 1776.86,
        "u": 2.16, "d": 4.67, "s": 93.4, "c": 1270.0, "b": 4180.0, "t": 172690.0}
LM = sorted(math.log(v) for v in MASS.values())      # 升序
LM_STD = (sum((y - sum(LM) / 9) ** 2 for y in LM) / 9) ** 0.5

def logscore(vals):
    v = [abs(x) for x in vals]
    if min(v) <= 0:
        return 9e9
    lv = sorted(math.log(x) for x in v)
    if max(lv) - min(lv) < 1e-14:
        return 9e9
    mx, my = sum(lv) / 9, sum(LM) / 9
    sxy = sum((a - mx) * (b - my) for a, b in zip(lv, LM))
    sxx = sum((a - mx) ** 2 for a in lv)
    syy = sum((b - my) ** 2 for b in LM)
    r = sxy / math.sqrt(sxx * syy)
    return LM_STD * math.sqrt(max(0.0, 1.0 - r * r))

A5 = [1, 2, 3, 4, 5, 7, 9, 11, 13]

# S1
logs = [math.log(DM[n]) for n in range(1, NC + 1)]
mu = sum(logs) / NC
s1_std = (sum((x - mu) ** 2 for x in logs) / (NC - 1)) ** 0.5

# S2
s2 = logscore([DM[n] for n in A5])

# S3 集內 9! 置換 null（質量固定，配對排列）
import itertools
perm_scores = []
for perm in itertools.permutations(range(9)):
    vals = [DM[A5[perm[i]]] for i in range(9)]
    perm_scores.append(logscore(vals))
perm_scores.sort()
s3 = sum(1 for s in perm_scores if s <= s2 + 1e-12) / len(perm_scores)

# S4 模式集 look-elsewhere
random.seed(20261203)
NMC = 100000
ge = 0
samp = []
for _ in range(NMC):
    st = random.sample(range(1, NC + 1), 9)
    s = logscore([DM[n] for n in st])
    samp.append(s)
    if s <= s2:
        ge += 1
s4 = ge / NMC
samp.sort()
med = samp[NMC // 2]

# S5 LOO
loo = []
for k in range(9):
    sub = [A5[i] for i in range(9) if i != k]
    loo.append({"drop_n": A5[k], "logscore8": round(logscore([DM[n] for n in sub]), 6)})

rep = {
    "construction": "V = Psi^T diag(x−x̄) Psi; |dm|(n) = Σ_{m−n odd} |V|²/(E_n−E_m); E_n = 4sin²(nπ/88)",
    "log_dm_std_44modes": round(s1_std, 6),
    "m4_reported_log_dm_std": 1.536211,
    "A5_logscore": round(s2, 6),
    "m4_reported_rms": 0.5456,
    "permutation_p_within_A5": s3,
    "m4_reported_p": 2.756e-06,
    "modeset_lookelsewhere_p": round(s4, 6),
    "modeset_null_median_logscore": round(med, 6),
    "mc_samples": NMC,
    "loo": loo,
    "verdict": ("S1/S2 若與 M4 報值吻合 ⟹ 重建正確。S4 = 模式集 look-elsewhere 之真實 p"
                "（M4 明示其 p 條件於固定模式集）。"),
}
with open(os.path.join(OUT, "22_dm_modeset_null.json"), "w", encoding="utf-8") as f:
    json.dump(rep, f, ensure_ascii=False, indent=2)

print("=== scripts/22 — |dm| 重建 ＋ 模式集 look-elsewhere ===")
print(f"[S1] log|dm| std（44 模）= {s1_std:.6f}   ｜M4 報 1.536211")
print(f"[S2] A₅ 集 logscore = {s2:.6f}          ｜M4 報 0.5456")
print(f"[S3] 集內 9! 置換 p = {s3:.6e}          ｜M4 報 2.756e−06")
print(f"[S4] ★模式集 look-elsewhere：logscore ≤ A₅ 之比例 = {s4:.6f}（N={NMC}）")
print(f"     隨機 9 子集 logscore 中位數 = {med:.6f}")
print("[S5] LOO（剔一點後 8 點 logscore）：")
for r in loo:
    print(f"     剔 n={r['drop_n']:2d} ⟹ {r['logscore8']}")
print(f"判：{rep['verdict']}")
print(f"data -> {os.path.join(OUT,'22_dm_modeset_null.json')}")