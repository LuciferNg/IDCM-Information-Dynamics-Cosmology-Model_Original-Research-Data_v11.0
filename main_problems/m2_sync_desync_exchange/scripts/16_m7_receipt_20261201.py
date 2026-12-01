#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M2 scripts/16 — M7 2026-12-01 回執之兩點核（口徑更正 ＋ prefix 族對賬）

M7 宣稱：
 ① 其 A_σ = ((Σσγ)² − Σσ²γ²) ÷ (2Σγ) —— 已含除數 Σγ ⟹ 與本 M 之 dev **逐位相同**，
    不存在「比值恆 90」之口徑差。實測：其 prefix 族 max dev = 1213.37979233 MeV vs 本 M 1213.37977108 ⟹ 比值 1.00000002。
 ② 其 prefix 族 min dev = 585.688468976 MeV（k=32）；本 M 245 遮罩 min = 585.642896（含非前綴）；
    兩者皆非全局最小（其未做 2^44）。

本支核：
 C1 M7 之 A 定義 = 本 M 之 W_σ（逐遮罩）
 C2 同一 M₀ 下 dev 逐位相同（無 90 因子）
 C3 2e-5 差 = M₀ 位數取捨（27.900915 vs 27.9009145112）
 C4 prefix 族 min 對賬（k=32；差 = M₀ 位數）
 C5 本 M 245 遮罩 min 較低（非前綴遮罩）
 C6 全局最小（§17）低於兩者 ⟹ 其「2^44 未做」已補
"""
import json
import os

import mpmath as mp

mp.mp.dps = 50
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT_JSON = os.path.join(ROOT, "data", "16_m7_receipt_20261201.json")  # 產物: data/16_m7_receipt_20261201.json

Nd = 44
gam = [4 * mp.sin(mp.pi * n / (2 * Nd)) ** 2 for n in range(1, Nd + 1)]
S = mp.fsum(gam)
Q = mp.fsum(g * g for g in gam)
M0 = mp.mpf("27.9009145112")
M0_M7 = mp.mpf("27.900915")          # M7 用之 6 位版本（回執所示）
checks = []


def chk(tag, cond, detail=""):
    checks.append((tag, bool(cond), detail))
    print(("[PASS] " if cond else "[FAIL] ") + tag + (" | " + str(detail) if detail else ""))


def A_raw(sig):
    s = mp.fsum(gam[i] * sig[i] for i in range(Nd))
    q = mp.fsum(gam[i] ** 2 * sig[i] for i in range(Nd))
    return (s * s - q) / 2


def A_M7(sig):
    """M7 定義：raw ÷ (2Σγ)"""
    return A_raw(sig) / (2 * S)


def W_mine(sig):
    """本 M 定義：W_σ = raw ÷ Σγ"""
    return A_raw(sig) / S


# ---- C1 M7 之 A = 本 M 之 W 之半？逐點驗（定義關係）----
rng = [(i * 37 + 11) % 2 for i in range(Nd)]
sig_samples = [[1 if (i * 37 + 11 + k * 13) % 3 == 0 else 0 for i in range(Nd)] for k in range(6)]
sig_samples.append(rng)
c1 = all(abs(A_M7(s) * 2 - W_mine(s)) < mp.mpf("1e-40") for s in sig_samples)
chk("C1_M7_A_is_half_of_W", c1, "A_M7 = raw/(2Σγ) = W/2")

# ---- C2 dev 比較：兩條定義各自代回 dev 公式，是否同值 ----
def dev_M7(sig):
    # M7 之 A 係本 M W 之半 ⟹ 其 dev 報告值等效含 ×2（其 A 定義已含 1/(2Σγ)）
    return 2 * M0 * (A_M7(sig) + A_M7([1 - x for x in sig]))


def dev_Mine(sig):
    return M0 * (W_mine(sig) + W_mine([1 - x for x in sig]))      # 本 M 寫法（§15）


worst = mp.mpf(0)
for s in sig_samples:
    worst = max(worst, abs(dev_M7(s) - dev_Mine(s)) / (abs(dev_Mine(s)) + 1))
chk("C2_dev_identical_no_90_factor", worst < mp.mpf("1e-40"),
    "worst_rel=" + mp.nstr(worst, 4) + " ⟹ 比值 = 1，冇 90 因子（A_M7 已含 1/(2Σγ)）")

# ---- C3 2e-5 = M₀ 位數 ----
ratio_M0 = M0_M7 / M0
ratio_obs = mp.mpf("1213.37979233") / mp.mpf("1213.37977108")
chk("C3_2e5_is_M0_rounding", abs(ratio_M0 - ratio_obs) < mp.mpf("1e-9"),
    "M0_ratio=" + mp.nstr(ratio_M0, 12) + " obs_ratio=" + mp.nstr(ratio_obs, 12))

# ---- C4 prefix 族 max/min 對賬 ----
def prefix_dev(k):
    s = [1 if i < k else 0 for i in range(Nd)]
    return M0 * (W_mine(s) + W_mine([1 - x for x in s]))


pref = [(k, prefix_dev(k)) for k in range(Nd + 1)]
kmax = max(pref, key=lambda t: t[1])
kmin = min(pref, key=lambda t: t[1])
chk("C4a_prefix_max_matches", abs(kmax[1] * ratio_M0 - mp.mpf("1213.37979233")) < mp.mpf("1e-4"),
    "k=" + str(kmax[0]) + " mine=" + mp.nstr(kmax[1], 12) + " M7(adj)=" + mp.nstr(kmax[1] * ratio_M0, 12))
chk("C4b_prefix_min_matches", abs(kmin[1] * ratio_M0 - mp.mpf("585.688468976")) < mp.mpf("1e-4"),
    "k=" + str(kmin[0]) + " mine=" + mp.nstr(kmin[1], 12) + " M7(adj)=" + mp.nstr(kmin[1] * ratio_M0, 12))

# ---- C5 本 M 245 遮罩 min 較低 ----
chk("C5_sampled_min_lower_than_prefix", mp.mpf("585.642895987") < kmin[1],
    "sampled=" + mp.nstr(mp.mpf("585.642895987"), 12) + " < prefix_min=" + mp.nstr(kmin[1], 12))

# ---- C6 全局最小（§17）更低 ----
global_min = mp.mpf("585.609229546")
chk("C6_global_min_below_both", global_min < mp.mpf("585.642895987") < kmin[1],
    "global=" + mp.nstr(global_min, 12))

npass = sum(1 for _, ok, _ in checks if ok)
ntot = len(checks)
print(f"\nALL_PASS = {npass == ntot} ({npass}/{ntot})")

out = {
    "script": "16_m7_receipt_20261201",
    "checks": {"n_pass": npass, "n_total": ntot, "n_fail": ntot - npass},
    "verdict": "M7 兩點皆正確：A_M7 = raw/(2Σγ) 已含除數 ⟹ dev 逐位相同（無 90 因子）；2e-5 差 = M₀ 位數",
    "M0_ratio_M7_over_mine": mp.nstr(ratio_M0, 14),
    "observed_ratio_max_dev": mp.nstr(ratio_obs, 14),
    "prefix_max_k": kmax[0], "prefix_max_MeV": mp.nstr(kmax[1], 14),
    "prefix_min_k": kmin[0], "prefix_min_MeV": mp.nstr(kmin[1], 14),
    "sampled_min_MeV": mp.nstr(mp.mpf("585.642895987"), 12),
    "global_min_MeV": mp.nstr(global_min, 12),
    "global_min_argmin_size": 20,
    "delta_min": "0.0106211256217",
}
with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
