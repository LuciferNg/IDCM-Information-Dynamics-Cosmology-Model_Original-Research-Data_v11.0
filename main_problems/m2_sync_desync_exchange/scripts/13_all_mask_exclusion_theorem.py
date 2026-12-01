#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M2 scripts/13 — 全遮罩排除定理（M7 2026-11-23 之結構升級，本方獨立核）

M7 docs/31 宣稱：A_σ ≥ 0 且 A_σ = 0 ⟺ |σ| ≤ 1；dev = M₀|λ|(A_σ + A_{1−σ}) = 0 需
兩側各 ≤1 模，但 |σ| + |1−σ| = N_d = 44 ⟹ 不可能 ⟹ λ ≠ 0 對【所有】遮罩皆違反
（不止『非可分族』）。本腳本以本記錄自身代數獨立重核，並給出 45 個代表遮罩之 min/max dev。

判據（全精確，Fraction／mpmath）：
 C1 分解恆等式：Σ_{n<m} σ_nσ_mγ_nγ_m = [(Σσγ)² − Σσ²γ²]/2，逐遮罩與暴力雙迴圈一致
 C2 A_σ ≥ 0；A_σ = 0 ⟺ |σ| ≤ 1（γ_n > 0）
 C3 |σ| + |1−σ| = N_d = 44（逐遮罩恆等）
 C4 dev = M₀|λ|(A_σ + A_{1−σ})；λ≠0 ⟹ dev > 0（由 C2+C3 之矛盾）
 C5 45 代表遮罩（|σ| = 0..44，取前 k 個模）min dev > 0、max dev = M₀·A_full
 C6 max dev 與 §13 之 1213.3798 MeV 一致
 C7 dev = 0 之遮罩數 = 0（在 45 代表 ＋ 200 隨機樣本上）
"""
import json
import os
from fractions import Fraction as F

import mpmath as mp

mp.mp.dps = 50
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")

B, Nd = 4, 44
N = 2 * Nd
M0 = mp.mpf("27.9009145112")
# γ_n = 4 sin²(πn/88)，以 cos(2πn/88) 精確式表示：γ_n = 2 − 2cos(πn/44)
gam = [2 - 2 * mp.cos(mp.pi * n / Nd) for n in range(1, Nd + 1)]
S = mp.fsum(gam)                       # Σγ = 90
Q = mp.fsum(g * g for g in gam)        # Σγ² = 272

checks = []
out = {"script": "13_all_mask_exclusion_theorem"}


def chk(tag, cond, detail=""):
    checks.append((tag, bool(cond), detail))
    print(("[PASS] " if cond else "[FAIL] ") + tag + (" | " + str(detail) if detail else ""))


def A_brut(sig):
    return mp.fsum(gam[n] * gam[m] * sig[n] * sig[m]
                   for n in range(Nd) for m in range(n + 1, Nd))


def A_closed(sig):
    s1 = mp.fsum(sig[n] * gam[n] for n in range(Nd))
    s2 = mp.fsum(sig[n] * gam[n] ** 2 for n in range(Nd))
    return (s1 * s1 - s2) / 2


# ---- C1 分解恆等式（逐遮罩與暴力雙迴圈一致） ----
c1 = True
c1_dev = mp.mpf(0)
masks = []
for k in range(0, Nd + 1):                       # 45 代表遮罩：前 k 個模
    masks.append([1 if n < k else 0 for n in range(Nd)])
for i in range(200):                             # 200 隨機樣本（固定種子以保確定性）
    seed = 20261 + 7919 * i
    sig = []
    x = seed
    for _ in range(Nd):
        x = (1103515245 * x + 12345) % (2 ** 31)
        sig.append(1 if (x >> 16) & 1 else 0)
    masks.append(sig)
for sig in masks:
    a, b = A_brut(sig), A_closed(sig)
    d = abs(a - b) / (abs(b) + 1)
    c1_dev = max(c1_dev, d)
    if d > mp.mpf("1e-40"):
        c1 = False
chk("C1_closed_form_matches_bruteforce", c1, "max_rel_dev=" + mp.nstr(c1_dev, 4))

# ---- C2 A_σ ≥ 0；A_σ = 0 ⟺ |σ| ≤ 1 ----
c2a = all(A_closed(s) >= 0 for s in masks)
zero_masks = [s for s in masks if A_closed(s) <= mp.mpf("1e-40")]
c2b = all(sum(s) <= 1 for s in zero_masks)
c2c = all(A_closed(s) <= mp.mpf("1e-40") for s in masks if sum(s) <= 1)
chk("C2_A_nonneg_and_zero_iff_one_mode", c2a and c2b and c2c,
    f"zero_masks={len(zero_masks)} max_occ_in_zero={max((sum(s) for s in zero_masks), default=-1)}")

# ---- C3 |σ| + |1−σ| = N_d（恆等） ----
c3 = all(sum(s) + sum(1 - x for x in s) == Nd for s in masks)
chk("C3_mode_count_identity", c3, f"N_d={Nd}")

# ---- C4 dev>0 對 λ≠0（結構矛盾：dev=0 ⟹ 44 ≤ 2） ----
lam = mp.mpf(1)          # λ=1（結構極值；|λ| 只作比例因子）
devs = []
for s in masks:
    a1, a2 = A_closed(s), A_closed([1 - x for x in s])
    # 正規化：W_σ = A_σ/Σγ（§10 之 w 已含 1/2），故 dev = M₀|λ|(A_σ+A_{1−σ})/Σγ
    devs.append(M0 * abs(lam) * (a1 + a2) / S)
min_dev = min(devs)
c4 = min_dev > 0
chk("C4_all_masks_have_nonzero_dev", c4, "min_dev_MeV=" + mp.nstr(min_dev, 8))

# ---- C5 min/max dev over 代表遮罩 ----
rep = masks[:Nd + 1]
rep_dev = [M0 * (A_closed(s) + A_closed([1 - x for x in s])) / S for s in rep]
A_full = A_closed([1] * Nd)
chk("C5_rep_mask_max_equals_M0_Afull", abs(max(rep_dev) - M0 * A_full / S) < mp.mpf("1e-30"),
    "max=" + mp.nstr(max(rep_dev), 10) + " M0*A_full/S=" + mp.nstr(M0 * A_full / S, 10))

# ---- C6 與 §13 違反量 1213.3798 MeV 一致 ----
c6_res = abs(max(rep_dev) - mp.mpf("1213.3798")) / mp.mpf("1213.3798")
chk("C6_max_dev_matches_section13", c6_res < mp.mpf("1e-6"), "rel=" + mp.nstr(c6_res, 4))

# ---- C7 dev = 0 之遮罩數 = 0 ----
n_zero = sum(1 for d in devs if d <= mp.mpf("1e-40"))
chk("C7_no_zero_dev_mask", n_zero == 0, f"zero_dev_masks={n_zero}/{len(devs)}")

npass = sum(1 for _, ok, _ in checks if ok)
ntot = len(checks)
print(f"\nALL_PASS = {npass == ntot} ({npass}/{ntot})")

out.update({
    "checks": {"n_pass": npass, "n_total": ntot, "n_fail": ntot - npass},
    "N_d": Nd, "Sigma_gamma": mp.nstr(S, 12), "Sigma_gamma2": mp.nstr(Q, 12),
    "A_full": mp.nstr(A_full, 12), "W_full": mp.nstr(A_full / S, 12),
    "min_dev_MeV": mp.nstr(min_dev, 12), "max_dev_MeV": mp.nstr(max(rep_dev), 12),
    "normalization": "dev = M0*|lam|*(A_s+A_1-s)/Sigma_gamma; W_s = A_s/Sigma_gamma",
    "max_dev_rel_to_1213.3798": mp.nstr(c6_res, 6),
    "masks_tested": len(masks), "rep_masks": len(rep), "zero_dev_masks": n_zero,
    "theorem": "λ≠0 對所有遮罩皆違反：dev=M0|λ|(A_s+A_1-s)；dev=0 ⟹ |s|≤1 ∧ |1-s|≤1 ⟹ 44≤2 矛盾",
})
OUT_JSON = os.path.join(ROOT, "data", "13_all_mask_exclusion_theorem.json")  # 產物: data/13_all_mask_exclusion_theorem.json
with open(OUT_JSON, "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
