#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M35 scripts/40 — RD1 攻堅：三體算子（|dm|₃）是否承載味信息？（D3 可算 ⟹ 有無內容）
產物: data/40_rd1_three_body.json

預註冊（先寫死，後跑數）：
  統計量 S3 = logscore(log|dm|₃ 在 9 模集) —— 與 scripts/22 之 S2 完全同法（Pearson 殘差 vs log 質量）
  null-1：9! = 362880 置換（集內）
  null-2：隨機 9 子集 N = 100000（模式集 look-elsewhere）
  判準：若 LEE p > 0.05 或 集內 p > 0.05 ⟹ 三體算子無預言內容（與二體 |dm| 同命）
        若兩者皆 < 0.01 ⟹ 三體結構值得續攻（並須立刻做 scheme 穩健性）
構造（全部由已註冊算子）：
  X = diag(x)，x = 1..88；Ψ 為正規化正弦基
  W3[a,b,c] = Σ_x (x − x̄)³ ψ_a(x) ψ_b(x) ψ_c(x)     —— 三點不變量（對稱張量）
  |dm|₃(n) = |Σ_{m≠n} Σ_{k≠n,m} W3[n,m,k]² ／ ((E_n−E_m)(E_n−E_k))|
"""
import itertools
import json
import math
import os
import random

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data")

NC = 88
XS = list(range(1, NC + 1))
XBAR = sum(XS) / NC
NM = 44                                   # 只用鏈扇區 44 模

Psi = [[0.0] * NM for _ in range(NC)]
for a in range(1, NM + 1):
    col = [math.sin(a * math.pi * x / (NC + 1)) for x in XS]
    nrm = math.sqrt(sum(c * c for c in col))
    for i in range(NC):
        Psi[i][a - 1] = col[i] / nrm

E = [4 * math.sin(a * math.pi / 88) ** 2 for a in range(1, NM + 1)]

# 二體（對照）：V = Ψᵀ diag(x−x̄) Ψ
V = [[0.0] * NM for _ in range(NM)]
for a in range(NM):
    for b in range(a, NM):
        s = 0.0
        for i in range(NC):
            s += Psi[i][a] * (XS[i] - XBAR) * Psi[i][b]
        V[a][b] = s
        V[b][a] = s


def dm2(n):
    tot = 0.0
    for m in range(1, NM + 1):
        if m == n or (m - n) % 2 == 0:
            continue
        tot += V[n - 1][m - 1] ** 2 / (E[n - 1] - E[m - 1])
    return abs(tot)


# 三體：W3 只在需要時計（以 n 為第一指標）
def w3_row(n):
    """回傳 W3[n-1][m-1][k-1] 對所有 m,k（對稱化）"""
    ps = [Psi[i][n - 1] for i in range(NC)]
    row = [[0.0] * NM for _ in range(NM)]
    for m in range(NM):
        pm = [Psi[i][m] for i in range(NC)]
        for k in range(m, NM):
            pk = [Psi[i][k] for i in range(NC)]
            s = 0.0
            for i in range(NC):
                s += (XS[i] - XBAR) ** 3 * ps[i] * pm[i] * pk[i]
            row[m][k] = s
            row[k][m] = s
    return row


def dm3(n):
    row = w3_row(n)
    tot = 0.0
    for m in range(1, NM + 1):
        if m == n:
            continue
        dm_ = E[n - 1] - E[m - 1]
        for k in range(1, NM + 1):
            if k == n or k == m:
                continue
            tot += row[m - 1][k - 1] ** 2 / (dm_ * (E[n - 1] - E[k - 1]))
    return abs(tot)


DM2 = {n: dm2(n) for n in range(1, NM + 1)}
DM3 = {n: dm3(n) for n in range(1, NM + 1)}

MASS = {"e": 0.510999, "mu": 105.6584, "tau": 1776.86,
        "u": 2.16, "d": 4.67, "s": 93.4, "c": 1270.0, "b": 4180.0, "t": 172690.0}
LM = sorted(math.log(v) for v in MASS.values())
LM_MU = sum(LM) / 9
LM_SD = (sum((y - LM_MU) ** 2 for y in LM) / 9) ** 0.5


def logscore(vals):
    v = [abs(x) for x in vals]
    if min(v) <= 0:
        return 9e9
    lv = sorted(math.log(x) for x in v)
    if max(lv) - min(lv) < 1e-14:
        return 9e9
    mx = sum(lv) / 9
    sxy = sum((a - mx) * (b - LM_MU) for a, b in zip(lv, LM))
    sxx = sum((a - mx) ** 2 for a in lv)
    syy = sum((b - LM_MU) ** 2 for b in LM)
    r = sxy / math.sqrt(sxx * syy)
    return LM_SD * math.sqrt(max(0.0, 1 - r * r))


A5 = [1, 2, 3, 4, 5, 7, 9, 11, 13]
S3_obs = logscore([DM3[n] for n in A5])
S2_obs = logscore([DM2[n] for n in A5])

# ---- 變體 B：二體算子之三迴路（結構上不同：不用 x³，只用已註冊 V）----
def dm3b(n):
    tot = 0.0
    for m in range(1, NM + 1):
        if m == n:
            continue
        for k in range(1, NM + 1):
            if k == n or k == m:
                continue
            tot += (V[n - 1][m - 1] * V[m - 1][k - 1] * V[k - 1][n - 1]) / (
                (E[n - 1] - E[m - 1]) * (E[n - 1] - E[k - 1]))
    return abs(tot)


DM3B = {n: dm3b(n) for n in range(1, NM + 1)}
S3B_obs = logscore([DM3B[n] for n in A5])

# null-1：集內 9! 置換（變體 A）
perms = list(itertools.permutations(A5))
ge = 0
vals3 = {n: DM3[n] for n in A5}
for p in perms:
    if logscore([vals3[n] for n in p]) <= S3_obs + 1e-15:
        ge += 1
p_perm = ge / len(perms)

# 變體 B 之 9! 置換
geB = 0
valsB = {n: DM3B[n] for n in A5}
for p in perms:
    if logscore([valsB[n] for n in p]) <= S3B_obs + 1e-15:
        geB += 1
p_perm_B = geB / len(perms)

# null-2：隨機 9 子集（變體 A 與 B）
random.seed(20261204)
N = 100000
ge2 = 0
ge2B = 0
for _ in range(N):
    sub = random.sample(range(1, NM + 1), 9)
    if logscore([DM3[n] for n in sub]) <= S3_obs + 1e-15:
        ge2 += 1
    if logscore([DM3B[n] for n in sub]) <= S3B_obs + 1e-15:
        ge2B += 1
p_lee = ge2 / N
p_lee_B = ge2B / N

rep = {
    "statistic": "S3 = logscore(log|dm|₃) on A5 9-mode set（與 scripts/22 S2 同法）",
    "S3_obs_variantA": S3_obs, "p_perm_A": p_perm, "p_lee_A": p_lee,
    "S3_obs_variantB": S3B_obs, "p_perm_B": p_perm_B, "p_lee_B": p_lee_B,
    "S2_obs_two_body": S2_obs,
    "DM3_A5": {str(n): DM3[n] for n in A5},
    "DM2_A5": {str(n): DM2[n] for n in A5},
    "mode_triples_capacity_bits": math.log2(44 * 43 * 42 / 6),
    "site_triples_capacity_bits": math.log2(88 * 87 * 86 / 6),
    "need_bits": 14.0768156,
    "verdict": ("D3（可算）成立：兩變體皆由已註冊算子構成（A：X³ 三點矩；B：V 之三迴路）。"
                "預言側：兩 null 之 p 值見上；若兩變體皆不顯著 ⟹ 三體算子無味信息 ⟹ RD1 判 no-go（內容層）。"),
}
with open(os.path.join(OUT, "40_rd1_three_body.json"), "w", encoding="utf-8") as f:
    json.dump(rep, f, ensure_ascii=False, indent=2)

print("=== scripts/40 — RD1 三體算子 ===")
print(f"變體 A（X³ 三點矩）：S3 = {S3_obs:.6f}｜9! p = {p_perm:.6f}｜LEE p = {p_lee:.6f}")
print(f"變體 B（V 三迴路）  ：S3 = {S3B_obs:.6f}｜9! p = {p_perm_B:.6f}｜LEE p = {p_lee_B:.6f}")
print(f"二體對照 S2 = {S2_obs:.6f}")
print(f"容量：模式三元組 {rep['mode_triples_capacity_bits']:.4f} bit｜位點三元組 {rep['site_triples_capacity_bits']:.4f} bit｜需求 {rep['need_bits']}")
print("DM3(A5) = " + ", ".join(f"{n}:{DM3[n]:.6g}" for n in A5))
print(f"data -> {os.path.join(OUT,'40_rd1_three_body.json')}")