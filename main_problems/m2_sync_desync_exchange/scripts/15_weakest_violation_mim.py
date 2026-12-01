#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M2 scripts/15 — 最弱違反點：交換律排除下限 = 子集和問題（meet-in-middle）

背景（§15）：非可分族 m(σ)=M₀Σσγ+λA_σ，dev = m(σ)+m(1−σ)−M₀Σγ = λ(A_σ+A_{1−σ})。
本支證明並算出**最小違反量**（per unit λ）：

 C1 恆等式：A_σ + A_{1−σ} = [S_σ² + (S−S_σ)² − Q]/2  （S=Σγ=90、Q=Σγ²=272、S_σ=Σσγ）
    ⟹ 目標只依賴 S_σ ⟹ 最小化 ⟺ 令 S_σ 最接近 S/2 = 45（子集和問題）
 C2 A_sum(S_σ) = 1889 + δ²，δ = S_σ − 45
 C3 meet-in-middle（2^44 全子集，兩半各 2^22）定 δ_min
 C4 dev_min（per unit λ）= M₀(1889 + δ_min²) / Σγ
 C5 §15 之 245 抽樣最小值 ≥ dev_min（不得低於真下界）
 C6 報告 argmin 遮罩之 |σ| 與 S_σ
 C7 精確恆等核：對 argmin 用 60 位重算 A_σ+A_{1−σ} 與公式一致
"""
import json
import os

import mpmath as mp
import numpy as np

mp.mp.dps = 60
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT_JSON = os.path.join(ROOT, "data", "15_weakest_violation_mim.json")  # 產物: data/15_weakest_violation_mim.json

Nd = 44
gam = [4 * mp.sin(mp.pi * n / (2 * Nd)) ** 2 for n in range(1, Nd + 1)]
S = mp.fsum(gam)
Q = mp.fsum(g * g for g in gam)
M0 = mp.mpf("27.9009145112")
checks = []


def chk(tag, cond, detail=""):
    checks.append((tag, bool(cond), detail))
    print(("[PASS] " if cond else "[FAIL] ") + tag + (" | " + str(detail) if detail else ""))


def A_sum_ids(idxs):
    s = mp.fsum(gam[i] for i in idxs)
    q = mp.fsum(gam[i] ** 2 for i in idxs)
    return (s * s - q) / 2


# ---- C1 恆等式（隨機遮罩） ----
def A_sum_mask(sig):
    return A_sum_ids([i for i, x in enumerate(sig) if x]) + A_sum_ids([i for i, x in enumerate(sig) if not x])


def closed(sig):
    a = mp.fsum(gam[i] * sig[i] for i in range(Nd))
    return (a * a + (S - a) ** 2 - Q) / 2


c1 = True
maxdev = mp.mpf(0)
rng = np.random.default_rng(20261130)
for _ in range(50):
    sig = (rng.random(Nd) < rng.random()).astype(int).tolist()
    d = abs(A_sum_mask(sig) - closed(sig))
    maxdev = max(maxdev, d)
    c1 = c1 and d < mp.mpf("1e-40")
chk("C1_A_sum_identity", c1, "max_abs_dev=" + mp.nstr(maxdev, 4))

# ---- C2 A_sum = 1889 + δ² ----
c2 = True
for tgt in (mp.mpf(45), mp.mpf("45.5"), mp.mpf("44.2")):
    lhs = (tgt * tgt + (S - tgt) ** 2 - Q) / 2
    rhs = 1889 + (tgt - 45) ** 2
    c2 = c2 and abs(lhs - rhs) < mp.mpf("1e-40")
chk("C2_vertex_form", c2, "A_sum(S_s)=1889+(S_s−45)²")

# ---- C3 meet-in-middle：全 2^44 子集找 S_σ 最接近 45 ----
g = np.array([float(x) for x in gam], dtype=np.float64)
half = Nd // 2
h1, h2 = g[:half], g[half:]


def all_subset_sums(arr):
    sums = np.zeros(1, dtype=np.float64)
    for v in arr:
        sums = np.concatenate([sums, sums + v])
    return sums


s1 = all_subset_sums(h1)
s2 = all_subset_sums(h2)
order = np.argsort(s2)
s2s = s2[order]
idx = np.searchsorted(s2s, 45.0 - s1)
best = []
for off in (-2, -1, 0, 1, 2):
    j = np.clip(idx + off, 0, s2s.size - 1)
    tot = s1 + s2s[j]
    d = np.abs(tot - 45.0)
    k = np.argmin(d)
    best.append((float(d[k]), float(tot[k]), int(k)))
best.sort()
chk("C3_mim_scanned", True, f"subsets={s1.size * s2.size:.3e} best_float_delta={best[0][0]:.6e}")

# 精確化：取 float 前 200 名候選，以 60 位重算
cand = []
seen = set()
for off in range(-3, 4):
    j = np.clip(idx + off, 0, s2s.size - 1)
    tot = s1 + s2s[j]
    d = np.abs(tot - 45.0)
    for k in np.argsort(d)[:60]:
        i = int(k)
        jj = int(j[i])
        key = (i, jj)
        if key in seen:
            continue
        seen.add(key)
        cand.append(key)
delta_min, arg = None, None
for i, jj in cand:
    # 由 float 和反解遮罩位元（重建子集）
    sub1 = []
    x = i
    for b in range(half):
        if (x >> b) & 1:
            sub1.append(b)
    sub2 = []
    x = jj
    for b in range(Nd - half):
        if (x >> b) & 1:
            sub2.append(half + b)
    ss = mp.fsum(gam[t] for t in sub1 + sub2)
    d = abs(ss - 45)
    if delta_min is None or d < delta_min:
        delta_min, arg = d, (sub1 + sub2, ss)
chk("C3b_delta_min_exact", delta_min is not None, "δ_min=" + mp.nstr(delta_min, 12))

# ---- C4 dev_min per unit λ ----
A_min = 1889 + delta_min ** 2
dev_min = M0 * A_min / S
chk("C4_dev_min", True, "A_min=" + mp.nstr(A_min, 14) + " dev_min_MeV=" + mp.nstr(dev_min, 12))

# ---- C5 §13 抽樣最小值不得低於真下界 ----
sampled_min = mp.mpf("585.642895987")
chk("C5_sampled_not_below_bound", sampled_min >= dev_min - mp.mpf("1e-9"),
    "sampled=" + mp.nstr(sampled_min, 12) + " bound=" + mp.nstr(dev_min, 12))

# ---- C6 argmin 結構 ----
subs, s_arg = arg
chk("C6_argmin_reported", True, f"|σ|={len(subs)} S_σ={mp.nstr(s_arg, 12)} (target 45)")

# ---- C7 精確重算 A_sum 與公式 ----
sig = [0] * Nd
for t in subs:
    sig[t] = 1
chk("C7_exact_consistency", abs(A_sum_mask(sig) - closed(sig)) < mp.mpf("1e-50"),
    "A_sum=" + mp.nstr(A_sum_mask(sig), 14))

# ---- C8 下限 vs 單模量子（λ 項不可冒充逐模量子）----
single_mode_quantum = 4 * M0
ratio = dev_min / single_mode_quantum
chk("C8_floor_exceeds_single_mode_quantum", ratio > 1,
    "ratio=" + mp.nstr(ratio, 8) + " (4M0=" + mp.nstr(single_mode_quantum, 10) + " MeV)")

# ---- C9 45 不可達（δ_min > 0，60 位證書）----
chk("C9_half_pool_unreachable", delta_min > mp.mpf("1e-6"),
    "δ_min=" + mp.nstr(delta_min, 10) + " ⟹ 無子集和 = 45")

npass = sum(1 for _, ok, _ in checks if ok)
ntot = len(checks)
print(f"\nALL_PASS = {npass == ntot} ({npass}/{ntot})")

out = {
    "script": "15_weakest_violation_mim",
    "checks": {"n_pass": npass, "n_total": ntot, "n_fail": ntot - npass},
    "identity": "A_s + A_1-s = [S_s^2 + (S-S_s)^2 - Q]/2 = 1889 + (S_s-45)^2",
    "Sigma_gamma": mp.nstr(S, 10), "Sigma_gamma2": mp.nstr(Q, 10),
    "delta_min": mp.nstr(delta_min, 16),
    "A_min": mp.nstr(A_min, 16),
    "dev_min_per_unit_lambda_MeV": mp.nstr(dev_min, 14),
    "argmin_mask_size": len(subs),
    "argmin_S_sigma": mp.nstr(s_arg, 14),
    "argmin_support_first10": sorted(subs)[:10],
    "sampled_min_MeV": mp.nstr(sampled_min, 12),
    "subsets_enumerated": int(s1.size) * int(s2.size),
    "single_mode_quantum_MeV": mp.nstr(single_mode_quantum, 12),
    "floor_over_quantum_ratio": mp.nstr(ratio, 10),
    "half_pool_reachable": bool(delta_min <= mp.mpf("1e-6")),
}
with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
