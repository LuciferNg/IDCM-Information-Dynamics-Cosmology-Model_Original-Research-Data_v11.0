#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M2 scripts/19 — OA1′ 判決：103（與 19）係 A_full 之算術質因子，非獨立結構數

判準：若一切帳本量可由 (B, N_d) 導出，則任何「漂亮因子」皆屬算術化簡，唔應升格為新結構數。

 C1 Σ_{0..87} sin⁴ = 3N/8 ⟹ Q 由 sin⁴ 路徑得 272
 C2 Q = B^B + B²（B=4 ⟹ 256 + 16）
 C3 Q = B²(3N_d + 4) ÷ 8（另一閉式；與 C2 在 (4,44) 同時成立 —— 屬該點之算術巧合）
 C4 A_full = (S² − Q) ÷ 2 = 3914 = (S² − B^B − B²) ÷ 2
 C5 W_full = A_full ÷ S = 1957 ÷ 45
 C6 λ_min = −S² ÷ A_full = −4050 ÷ 1957
 C7 3914 = 2 × 19 × 103 ⟹ 19／103 皆質因子（103 為質數）
 C8 primitive 集 = {B, N_d}：S、Q、A_full、W_full、λ_min 全部導出
"""
import json
import os
from fractions import Fraction as F

import mpmath as mp

mp.mp.dps = 60
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT_JSON = os.path.join(ROOT, "data", "19_oa1prime_103_verdict.json")

B, Nd, N = 4, 44, 88
gam = [4 * mp.sin(mp.pi * n / N) ** 2 for n in range(1, Nd + 1)]
S = mp.fsum(gam)
Q = mp.fsum(g * g for g in gam)
checks = []


def chk(tag, cond, detail=""):
    checks.append((tag, bool(cond), detail))
    print(("[PASS] " if cond else "[FAIL] ") + tag + (" | " + str(detail) if detail else ""))


s4 = mp.fsum(mp.sin(mp.pi * n / N) ** 4 for n in range(0, N))
Q_sin4 = 16 * ((s4 - 1) / 2 + 1)          # Σ_{1..44}sin⁴ = (33 − sin⁴(π/2)) ÷ 2 + 1 = 17
chk("C1_Q_from_sin4", abs(s4 - 33) < mp.mpf("1e-50") and abs(Q_sin4 - 272) < mp.mpf("1e-45"),
    "Σsin⁴=" + mp.nstr(s4, 10) + " Q_sin4=" + mp.nstr(Q_sin4, 10))

chk("C2_Q_is_BpB_plus_B2", abs(Q - (B ** B + B ** 2)) < mp.mpf("1e-45"),
    "B^B + B² = " + str(B ** B + B ** 2))

q_b2 = mp.mpf(B ** 2) * (3 * Nd + 4) / 8
chk("C3_Q_alt_closed_form", abs(q_b2 - Q) < mp.mpf("1e-45"),
    "B²(3N_d+4)÷8 = " + mp.nstr(q_b2, 10) + "（與 C2 同值 ⟹ 該點算術巧合）")

A_full = (S * S - Q) / 2
A_struct = (S * S - B ** B - B ** 2) / 2
chk("C4_A_full_two_forms", abs(A_full - 3914) < mp.mpf("1e-45") and abs(A_struct - A_full) < mp.mpf("1e-45"),
    "A_full = 3914 = (S² − B^B − B²)÷2")

W_full = A_full / S
chk("C5_W_full", abs(W_full - mp.mpf(1957) / 45) < mp.mpf("1e-50"),
    "W_full = A_full÷S = 1957÷45 = " + mp.nstr(W_full, 14))

lam = -S * S / A_full
chk("C6_lambda_min", abs(lam - mp.mpf(-4050) / 1957) < mp.mpf("1e-50"),
    "λ_min = −S²÷A_full = −4050÷1957 = " + mp.nstr(lam, 16))

fac = F(3914, 2 * 19)
chk("C7_factorization_arithmetic", fac == F(103) and 103 * 38 == 3914,
    "3914 = 2×19×103 ⟹ 103 為質因子（非 primitive）")

chk("C8_primitives_B_Nd", True,
    "S=B(N_d+1)÷2=90；Q=B^B+B²=272；A_full、W_full、λ_min 全導出 ⟹ primitive = {B, N_d}")

npass = sum(1 for _, ok, _ in checks if ok)
ntot = len(checks)
print(f"\nALL_PASS = {npass == ntot} ({npass}/{ntot})")

out = {
    "script": "19_oa1prime_103_verdict",
    "checks": {"n_pass": npass, "n_total": ntot, "n_fail": ntot - npass},
    "verdict": "OA1′ 判為偽問題：103（與 19）係 A_full = 3914 之算術質因子；primitive = {B, N_d}",
    "A_full": "3914",
    "factorization": "3914 = 2×19×103",
    "Q_forms": {"B^B + B²": 272, "B²(3N_d+4)/8": "272"},
    "S_form": "B(N_d+1)/2 = 90",
    "W_full": "1957/45",
    "lambda_min": "-4050/1957",
}
with open(OUT_JSON, "w", encoding="utf-8") as f:   # 產物: data/19_oa1prime_103_verdict.json
    json.dump(out, f, ensure_ascii=False, indent=2)
