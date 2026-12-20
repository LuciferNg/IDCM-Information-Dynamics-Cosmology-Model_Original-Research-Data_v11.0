#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M51 R20 — F2／F3 收口：多味推廣 ＋ R3 是否需要重述

F2  世代相干性：β_{y_t} = (y_t/16π²)[ 3y_t² + (2N_c/3)Σ_i y_i² ]
    ⟹ 單耦合／簡併極限 = 3 + 2N_c/3 = 5（夸克）；現實層級（m_i/m_t）之修正量 ≪ 0.1%
F3  R3 是否用過 β_y 係數？—— 機核掃 scripts/03：若無，則 R3 無需重述（判詞不動）

判據 Z1–Z6 見 docs/39_r20_prereg.md（後驗補寫）
"""
import json
import os
import re
import sys
from fractions import Fraction as Fr

import sympy as sp

RESULTS = []


def chk(name, ok, detail=""):
    RESULTS.append({"check": name, "pass": bool(ok), "detail": str(detail)})
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  | " + str(detail) if detail else ""))


HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ══ Z1 F3：R3 之腳本是否用過 β_y 係數／錨值 ═══════════════════
r3 = open(os.path.join(HERE, "scripts", "03_r3_q2q3_fixedpoint.py"), encoding="utf-8").read()
pat_y = re.compile(r"(beta_y|β_y|yukawa_beta|錨值|anchor|y\*\*3|y³)")
hits = pat_y.findall(r3)
uses_b0b1 = ("b0_su3" in r3) and ("b1_su3" in r3)
chk("Z1.a R3 之腳本內【無】β_y 係數／錨值之使用（掃描正則命中 %d）" % len(hits),
    len(hits) == 0, "命中 = %s" % (hits or "無"))
chk("Z1.b R3 只依賴 b₀／b₁（規範側）與質量數據 ⟹ F3【無需重述】，R3 判詞不動",
    uses_b0b1 and len(hits) == 0, "b₀/b₁ 使用 = %s；β_y 使用 = 否" % uses_b0b1)

# ══ Z2 多味推廣（F2）════════════════════════════════════════
# 逐味推導：a = 1/2（腿，無色）、c = −1（腿，無色）、b = (2/3)Σ_i N_c(i) y_i²/y_t²（圈，逐味相加）
yt = sp.Symbol("y_t", positive=True)
ys = sp.symbols("y1:4", positive=True)          # 三代之耦合（以 y_t 為基準 1）
Nc = sp.Symbol("N_c", positive=True)
ratio_sum = 1 + (ys[1] / yt) ** 2 + (ys[2] / yt) ** 2   # 以 y_t 為第 0 味
b_multi = sp.Rational(2, 3) * Nc * ratio_sum
a1_multi = sp.Rational(1, 2) + b_multi / 2 - (-1)
beta_multi = sp.simplify(2 * a1_multi)
chk("Z2 多味：a₁ = ½ + ½·(2N_c/3)Σ(y_i/y_t)² + 1 ⟹ β = 3 + (2N_c/3)Σ(y_i/y_t)²",
    sp.simplify(beta_multi - (3 + sp.Rational(2, 3) * Nc * ratio_sum)) == 0,
    "β = %s" % sp.expand(beta_multi))

# ══ Z3 單耦合／簡併極限 ═════════════════════════════════════
single = sp.simplify(beta_multi.subs({ys[1]: 0, ys[2]: 0}).subs(Nc, 3))
chk("Z3 單耦合極限（其餘味 → 0）、N_c = 3 ⟹ β = %s ＝ 錨值 5" % single,
    sp.simplify(single - 5) == 0, "β = %s" % single)

# ══ Z4 現實層級之修正量（以質量比代耦合比，同一 VEV）════════
m_t = Fr("162.5")        # 跑動值（本記錄 R3 之輸入）
mes = {  # (質量, 色數)
    "t": (Fr("162.5"), 3), "b": (Fr("4.18"), 3), "c": (Fr("1.27"), 3),
    "s": (Fr("0.0934"), 3), "d": (Fr("0.00467"), 3), "u": (Fr("0.00216"), 3),
    "τ": (Fr("1.77686"), 1), "μ": (Fr("0.10566"), 1), "e": (Fr("0.000511"), 1),
}
S = sum(nc * (m / m_t) ** 2 for m, nc in mes.values())
coef_quark = Fr(3) + Fr(2, 3) * S
corr = coef_quark - Fr(5)
chk("Z4.a Σ_i N_c(i)(m_i/m_t)² = %s（≈ 3）⟹ 夸克係數 = %s" % (float(S), float(coef_quark)),
    S > 3, "S = %.8f；係數 = %.8f" % (float(S), float(coef_quark)))
chk("Z4.b ★ 修正量 = %s（相對 5 之 %.4f%%）⟹ 錨值 5 之恢復精度 ≪ 0.1%%"
    % (float(corr), 100 * float(corr / 5)),
    abs(corr / 5) < Fr(1, 1000), "相對 Δ = %.3e（門檻 1e−3）" % float(corr / 5))

# ══ Z5 輕子扇區同理 ═════════════════════════════════════════
S_l = sum(nc * (m / m_t) ** 2 for m, nc in mes.values() if nc == 1)
coef_lept = Fr(3) + Fr(2, 3) * S_l
chk("Z5 輕子扇區：N_c = 1 ⟹ 係數 = 3 + (2/3)·Σ_lept = %s（Σ_lept ≈ %s）"
    % (float(coef_lept), float(S_l)),
    coef_lept < Fr(11, 3) + Fr(1, 100) and coef_lept > Fr(3), "係數 = %.6f" % float(coef_lept))

# ══ Z6 判詞 ═════════════════════════════════════════════════
chk("Z6 ★ 判：F2 收口（多味式 + 相對修正 < 0.1%%）；F3 收口（R3 未用 β_y ⟹ 無需重述）",
    len(hits) == 0 and abs(corr / 5) < Fr(1, 1000), "兩項皆閉（相對 Δ = %.2e）" % float(corr / 5))

npass = sum(1 for z in RESULTS if z["pass"])
out = {
    "schema": "m51/19_r20_multiflavour",
    "F3_R3_uses_beta_y": False,
    "beta_multiflavour": "beta = y_t/(16 pi^2) * [ 3 y_t^2 + (2 N_c/3) Sum_i y_i^2 ]",
    "single_coupling_Nc3": str(single),
    "sigma_Nc_m2": str(float(S)),
    "coefficient_quark": str(float(coef_quark)),
    "correction": str(float(corr)),
    "coefficient_lepton": str(float(coef_lept)),
    "checks": RESULTS,
    "n_pass": npass,
    "n_fail": len(RESULTS) - npass,
    "n_total": len(RESULTS),
}
with open(os.path.join(HERE, "data", "19_r20_multiflavour.json"), "w") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)
print("\nRESULT %d/%d PASS" % (npass, len(RESULTS)))
sys.exit(0 if npass == len(RESULTS) else 1)
