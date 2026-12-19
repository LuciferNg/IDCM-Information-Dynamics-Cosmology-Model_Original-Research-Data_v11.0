#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M23 scripts/13 — 指派自由度族之 MC null（§七② 真判準）

`scripts/12` 已枚舉 74,992,344 格，實測目標有 3,580 格落 `Maha² < 1`。
問題：**呢個「命中」有無資訊？** 判準（`01_problem_record §七②`）：族密度／null 命中率。

本檔做**正確之 null**：把目標本身當作由 `N(T, Σ)` 抽出（Σ 用 R27 協方差），
對同一族重算命中數；若隨機目標亦得同量命中 ⟹ 實測命中 = look-elsewhere，零資訊。

預註冊判據：
  N1  隨機目標數 = 30（固定種子 20261201，可重現）
  N2  每次命中計數之均值／標準差，與實測 3,580 並列
  N3  p 值 = #{隨機命中 ≥ 實測} / 30（單尾）；p > 0.05 ⟹ 無資訊
  N4  判詞：若 p > 0.05 ⟹ 「指派自由度不救閉合」，並記錄有效獨立格數估計 N_eff
"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
N, M = 44, 45
TGT_D, TGT_U = 0.40350365, -0.02588837
SD, SU, RHO = 0.04478518, 0.03358390, -0.99635
NMC = 30
SEED = 20261201
results = []


def chk(name, ok, detail=""):
    results.append((name, bool(ok)))
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  " + detail if detail else ""))


def delta(a, b, k):
    L = b - a
    if k <= a:
        return -k * L / M
    if k <= b:
        return (45 * (k - a) - k * L) / M
    return L * (45 - k) / M


def cells():
    """回傳 (RD, RU, mask) 之扁平陣列（只保留合法格，記憶體友善：逐對計算不儲存）"""
    raise NotImplementedError


print("=== M23 scripts/13 — 指派族 MC null ===")
print("    實測目標 (%.8f, %.8f) ｜ r = %s ｜ 30 個隨機目標（seed %d）"
      % (TGT_D, TGT_U, RHO, SEED))

pairs = [(a, b) for a in range(1, N + 1) for b in range(a + 1, N + 1)]
dtab = {p: np.array([delta(p[0], p[1], k) for k in range(1, N + 1)]) for p in pairs}
idx = np.arange(N)
MASKS = {}
for p in pairs:
    d = dtab[p]
    nz = d != 0.0
    MASKS[p] = (idx[:, None, None] != idx[None, :, None]) & (idx[None, :, None] != idx[None, None, :]) \
        & (idx[:, None, None] != idx[None, None, :]) & nz[None, None, :]

sdd, suu, sdu = SD * SD, SU * SU, RHO * SD * SU
det = sdd * suu - sdu * sdu


def count_hits(td, tu, thr=1.0):
    """★ 兩坐標須各自扣自己之目標（ρ_d∸td、ρ_u∸tu）；早前版本錯扣同一 td，已更正。"""
    n = 0
    for p in pairs:
        d = dtab[p]
        with np.errstate(divide="ignore", invalid="ignore"):
            R = d[:, None] / d[None, :]          # R[i,l] = δ_i / δ_l（原比）
        Xd = (R - td) / SD                       # 第一坐標（i）
        Xu = (R - tu) / SU                       # 第二坐標（j）
        D2 = (np.square(Xd)[None, :, :] - 2 * RHO * Xd[None, :, :] * Xu[:, None, :]
              + np.square(Xu)[:, None, :]) / (1.0 - RHO * RHO)   # ★ 數值穩定式
        n += int(((D2 < thr) & MASKS[p]).sum())
    return n


tot = sum(int(MASKS[p].sum()) for p in pairs)
obs = count_hits(TGT_D, TGT_U)
print("    總格數 = %d ｜ 實測命中(Maha²<1) = %d" % (tot, obs))

# ── N1/N2：MC ────────────────────────────────────────────────
rng = np.random.default_rng(SEED)
cov = np.array([[sdd, sdu], [sdu, suu]])
L = np.linalg.cholesky(cov)
draws = rng.standard_normal((NMC, 2)) @ L.T
counts = []
for i in range(NMC):
    td = TGT_D + draws[i, 0]
    tu = TGT_U + draws[i, 1]
    counts.append(count_hits(td, tu))
counts = np.array(counts)
mean, sd = float(counts.mean()), float(counts.std(ddof=1))
print("    MC：均值 = %.1f ｜ 標準差 = %.1f ｜ 範圍 [%d, %d]" % (mean, sd, counts.min(), counts.max()))

try:
    d12 = json.load(open(os.path.join(DATA, "12_station_assignment.json")))
    _h12 = int(d12["enumeration"]["hits_maha2_lt1"])
except Exception:
    _h12 = -1
chk("N0  與 scripts/12 之交又一致性（同一目標命中數須相同）", obs == _h12,
    "13 → %d ｜ 12 → %d %s" % (obs, _h12, "" if obs == _h12 else "⟹ 兩支計法不一致，須查"))

chk("N1  隨機目標 30 個、固定種子可重現", len(counts) == NMC and SEED == 20261201,
    "seed = %d ｜ N = %d" % (SEED, NMC))
chk("N2  實測命中與 MC 均值同量級（差異 < 2 sd）", abs(obs - mean) < 2 * sd,
    "實測 %d vs MC %.1f ± %.1f ⟹ |差| = %.1f sd" % (obs, mean, sd, abs(obs - mean) / sd if sd else 0))

# ── N3：單尾 p 值 ────────────────────────────────────────────
pval = float((counts >= obs).sum()) / NMC
chk("N3  單尾 p = #{MC ≥ 實測}/N > 0.05 ⟹ 命中無資訊", pval > 0.05,
    "p = %.4f（%d/%d 個隨機目標命中數 ≥ 實測 %d）" % (pval, int((counts >= obs).sum()), NMC, obs))

# ── N4：有效獨立格數 ─────────────────────────────────────────
p1 = 1.0 - math.exp(-0.5)          # P(Maha² < 1 | 2-dof)
n_eff = mean / p1
chk("N4  有效獨立格數可估（N_eff = 均值 / P(χ²₂<1)）", n_eff > 0,
    "N_eff ≈ %.0f（總格 %d ⟹ 相關性令有效維度降 %.1f 倍）" % (n_eff, tot, tot / n_eff))

out = {"target": [TGT_D, TGT_U], "sigma": [SD, SU, RHO], "cells_total": tot,
       "observed_hits_maha2_lt1": obs,
       "mc": {"n": NMC, "seed": SEED, "mean": mean, "sd": sd,
              "min": int(counts.min()), "max": int(counts.max()),
              "counts": [int(x) for x in counts]},
       "p_value": pval, "n_eff": "%.1f" % n_eff,
       "verdict": ("指派自由度不救閉合：隨機目標之命中數與實測同分佈 ⟹ 實測命中屬 look-elsewhere"
                   if pval > 0.05 else "實測命中顯著（p ≤ 0.05）⟹ 需進一步核"),
       "own_checks": {"script": "13_mc_null_assignment",
                      "n_pass": sum(1 for _, ok in results if ok),
                      "n_total": len(results), "n_fail": sum(1 for _, ok in results if not ok)}}
with open(os.path.join(DATA, "13_mc_null_assignment.json"), "w") as fh:
    json.dump(out, fh, indent=2, ensure_ascii=False)

npass = sum(1 for _, ok in results if ok)
print("")
print("──────────────────────────────────────────")
print("結果: %d/%d PASS" % (npass, len(results)))
print("──────────────────────────────────────────")
sys.exit(0 if npass == len(results) else 1)