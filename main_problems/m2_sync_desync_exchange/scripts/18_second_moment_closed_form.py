#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M2 scripts/18 — 二階矩閉式：Σ_{1..43}γ² = 256 = B^B；W_full、λ_min 之有理解

新結果（全部精確，非浮點擬合）：
 A: Σ_{n=0}^{N−1} sin⁴(πn/N) = 3N/8（N=88 ⟹ 33）⟹ Σ_{0..87}γ² = 16·33 = 528
 B: 對稱 γ_{88−n}=γ_n、γ_0=0、γ_44=4 ⟹ 528 = 2Σ_{1..43}γ² + 16 ⟹ **Σ_{1..43}γ² = 256 = 4⁴ = B^B**
 C: Q = Σ_{1..44}γ² = 256 + 16 = 272 = 2^8 + 4²
 D: W_full = (S²−Q) ÷ (2S) = 7828 ÷ 180 = **1957 ÷ 45**（有理，精確）
 E: λ_min = −S ÷ W_full = **−4050 ÷ 1957** = −2.06949412365866…
 F: 1957 = 19 × 103（`19` = f_E 分子）；4050 = 2 × 45²
"""
import json
import os
from fractions import Fraction as F

import mpmath as mp

mp.mp.dps = 60
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT_JSON = os.path.join(ROOT, "data", "18_second_moment_closed_form.json")

B, Nd, N = 4, 44, 88
gam_all = [4 * mp.sin(mp.pi * n / N) ** 2 for n in range(0, N)]
gam = gam_all[1:Nd + 1]                       # n = 1..44
S = mp.fsum(gam)
Q = mp.fsum(g * g for g in gam)
checks = []


def chk(tag, cond, detail=""):
    checks.append((tag, bool(cond), detail))
    print(("[PASS] " if cond else "[FAIL] ") + tag + (" | " + str(detail) if detail else ""))


# A
s4 = mp.fsum(mp.sin(mp.pi * n / N) ** 4 for n in range(0, N))
chk("A_sin4_identity", abs(s4 - mp.mpf(3 * N) / 8) < mp.mpf("1e-50"), "Σsin⁴ = " + mp.nstr(s4, 12))

Q_all = mp.fsum(g * g for g in gam_all)
chk("A2_gamma2_full_ring", abs(Q_all - 528) < mp.mpf("1e-45"), "Σ_{0..87}γ² = " + mp.nstr(Q_all, 12))

# B
half43 = mp.fsum(gam[n] ** 2 for n in range(0, Nd - 1))     # n = 1..43
chk("B_half_second_moment", abs(half43 - 256) < mp.mpf("1e-45"),
    "Σ_{1..43}γ² = " + mp.nstr(half43, 14) + " = B^B = " + str(B ** B))

# C
chk("C_Q_is_272", abs(Q - 272) < mp.mpf("1e-45") and abs(half43 + gam[Nd - 1] ** 2 - 272) < mp.mpf("1e-45"),
    "Q = " + mp.nstr(Q, 12) + " = 256 + γ₄₄²")

# D 有理 W_full
W_exact = F(7828, 180)
chk("D_W_full_rational", W_exact == F(1957, 45) and abs(mp.mpf(W_exact.numerator) / W_exact.denominator - (S * S - Q) / (2 * S)) < mp.mpf("1e-55"),
    "W_full = 1957 ÷ 45 = " + mp.nstr(mp.mpf(1957) / 45, 14))

# E 有理 λ_min
lam_exact = F(-4050, 1957)
chk("E_lambda_min_rational", lam_exact == -F(4050, 1957) and abs(mp.mpf(lam_exact.numerator) / lam_exact.denominator - (-(S) / ((S * S - Q) / (2 * S)))) < mp.mpf("1e-55"),
    "λ_min = −4050 ÷ 1957 = " + mp.nstr(mp.mpf(-4050) / 1957, 16))

# F 因子分解
chk("F_factors", 19 * 103 == 1957 and 2 * 45 * 45 == 4050, "1957 = 19×103；4050 = 2×45²")

# G 對 script 10 之數值（−2.0694941）逐位一致
chk("G_matches_script10", abs(mp.mpf(-4050) / 1957 - mp.mpf("-2.0694941")) < mp.mpf("1e-6"),
    "dev=" + mp.nstr(abs(mp.mpf(-4050) / 1957 - mp.mpf("-2.0694941")), 4))

# H §17 之 δ_min² 一致（A_min − 1889）
chk("H_delta_min_squared", abs((mp.mpf("1889.0001128083") - 1889) - mp.mpf("0.0106211256217") ** 2) < mp.mpf("1e-9"),
    "δ_min² = " + mp.nstr(mp.mpf("0.0106211256217") ** 2, 14))

npass = sum(1 for _, ok, _ in checks if ok)
ntot = len(checks)
print(f"\nALL_PASS = {npass == ntot} ({npass}/{ntot})")

out = {
    "script": "18_second_moment_closed_form",
    "checks": {"n_pass": npass, "n_total": ntot, "n_fail": ntot - npass},
    "sum43_gamma2": mp.nstr(half43, 10),
    "B_pow_B": B ** B,
    "Q": mp.nstr(Q, 10),
    "W_full_exact": "1957/45",
    "W_full_decimal": mp.nstr(mp.mpf(1957) / 45, 16),
    "lambda_min_exact": "-4050/1957",
    "lambda_min_decimal": mp.nstr(mp.mpf(-4050) / 1957, 16),
    "factorization": "1957 = 19×103 ; 4050 = 2×45²",
    "identity": "Σ_{n=0}^{N-1} sin⁴(πn/N) = 3N/8 ⟹ Σ_{0..87}γ² = 528 = 2·256 + 16",
}
with open(OUT_JSON, "w", encoding="utf-8") as f:   # 產物: data/18_second_moment_closed_form.json
    json.dump(out, f, ensure_ascii=False, indent=2)
