#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M26 scripts/00 — R1 閘：樹譜出處／精度／記法裁定（G1–G7）

判準見 docs/01_r1_gate_and_frozen_criteria.md §一（執行前已凍結）。

G1 鏈譜正典：γ_n = 4sin²(πn/88), n=1..44（88-cycle Laplacian 譜）
   必須重現 γ₁ = 0.005095770779492917（M18 重現閘公布值，18 位）＋ Σγ = 90
G2 γ_n + γ_{44−n} = 4：44 點全中（sympy 殘差 0）
G3 M14 §40 之 /90 約定逐位重現（γ₁、γ₄₄、γ₄₄/γ₁、Σγ=88）⟹ 記法漂移
G4 樹譜 μ_m = φ^(583/2 − m)，m = 0..33（34 模）；N_d·L = 44×53/8 = 291.5 精確；
   μ₀/μ₃₃ = φ³³；log₁₀ μ₀ = 60.92
G5 態數 44×34 = 1496（01 記錄「m=0..291 / 12,848」= 誤讀）
G6 乘積譜跨度 = (γ₄₄/γ₁)·φ³³
G7 μ_m = √φ·φ^(291−m) ⟹ 比率中 √φ 相消 ⟹ 質量比 ∈ ℚ(ζ₈₈)⁺·φ^ℤ

執行：/usr/bin/python3 scripts/00_r1_reproduction_gate.py
輸出：data/00_r1_gate.json ＋ stdout log
"""
import json
import math
import os
import sys

import mpmath as mp
import sympy as sp

mp.mp.dps = 60

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")

ND = 44          # 鏈模數 n = 1..44
NRING = 88       # 88-cycle
KLEVEL = 34      # 樹模數 m = 0..33
NDL = sp.Rational(44 * 53, 8)   # N_d·L = 583/2 = 291.5

checks = []


def check(tag, desc, ok, detail=""):
    checks.append({"tag": tag, "desc": desc, "pass": bool(ok), "detail": detail})
    print(f"[{'PASS' if ok else 'FAIL'}] {tag}  {desc}")
    if detail:
        print(f"        {detail}")
    return ok


def gamma(n, nring=NRING):
    """γ_n = 4 sin²(πn/nring) — mpmath 高精度"""
    return 4 * mp.sin(mp.pi * n / nring) ** 2


# ---------------- G1 鏈譜正典 ----------------
g1_val = gamma(1)
G1_PUBLISHED = "0.005095770779492917"
g1_str = mp.nstr(g1_val, 25)
ok_g1 = abs(g1_val - mp.mpf(G1_PUBLISHED)) < mp.mpf("1e-18")
check("G1a", "γ₁ 重現 M18 公布值 0.005095770779492917（≤1e-18）", ok_g1,
      f"γ₁ = {g1_str}")

g44_val = gamma(44)
sum_gamma = mp.fsum([gamma(n) for n in range(1, ND + 1)])
ok_sum = abs(sum_gamma - 90) < mp.mpf("1e-45")
check("G1b", "Σ_{n=1..44} γ_n = 90（≤1e-45）", ok_sum, f"Σγ = {mp.nstr(sum_gamma, 25)}")
check("G1c", "γ₄₄ = 4（Nyquist 模）", abs(g44_val - 4) < mp.mpf("1e-50"),
      f"γ₄₄ = {mp.nstr(g44_val, 25)}")

# Σγ = 90 之純算術身份：Σ_{1..87} = 176（單位根恆等式）；配對 (n, 88−n)
# ⟹ 2·Σ_{1..43} + γ₄₄ = 176 ⟹ Σ_{1..43} = 86 ⟹ Σ_{1..44} = 90
s43 = mp.fsum([gamma(n) for n in range(1, 44)])
check("G1d", "Σ_{1..43} = 86（⟹ Σ_{1..44} = 90 之代數後果）",
      abs(s43 - 86) < mp.mpf("1e-45"), f"Σ_{{1..43}} = {mp.nstr(s43, 20)}")

# ---------------- G2 對偶恆等（符號） ----------------
n = sp.symbols('n', integer=True)
# 用 c = cos(π n / 88) 表示：γ_n = 4 sin²(πn/88) = 2 − 2cos(2πn/88)
# γ_{44−n} = 4 sin²(π(44−n)/88) = 4 cos²(πn/88)
res_expr = sp.simplify(4 * sp.sin(sp.pi * n / 88) ** 2 + 4 * sp.cos(sp.pi * n / 88) ** 2 - 4)
ok_g2_sym = res_expr == 0
check("G2a", "γ_n + γ_{44−n} = 4 之符號恆等（sin²+cos² 恆等）", ok_g2_sym,
      f"simplify(γ_n + γ_{{44−n}} − 4) = {res_expr}")
max_dev = mp.mpf(0)
for nv in range(1, 44):
    d = abs(gamma(nv) + gamma(44 - nv) - 4)
    if d > max_dev:
        max_dev = d
check("G2b", "γ_n + γ_{44−n} = 4：43 個相異 n 全核（≤1e-45）", max_dev < mp.mpf("1e-45"),
      f"max|殘差| = {mp.nstr(max_dev, 8)}")

# ---------------- G3 M14 /90 記法可重現 ----------------
g1_90 = 4 * mp.sin(mp.pi / 90) ** 2
g44_90 = 4 * mp.sin(44 * mp.pi / 90) ** 2
span_90 = g44_90 / g1_90
sum_90 = mp.fsum([4 * mp.sin(nn * mp.pi / 90) ** 2 for nn in range(1, 45)])
ok_g3 = (abs(g1_90 - mp.mpf("0.00487189948035")) < mp.mpf("1e-13")
         and abs(span_90 - mp.mpf("820.035002083")) < mp.mpf("1e-9")
         and abs(sum_90 - 88) < mp.mpf("1e-40"))
check("G3", "M14 §40 /90 約定可重現（γ₁、γ₄₄/γ₁=820.035002083、Σ=88）", ok_g3,
      f"γ₁^(90) = {mp.nstr(g1_90, 16)}｜span = {mp.nstr(span_90, 13)}｜Σ = {mp.nstr(sum_90, 16)}")

span_88 = g44_val / g1_val
check("G3b", "記法漂移量化：span^(88) vs span^(90)",
      abs(span_88 - span_90) > 1,
      f"span^(88) = {mp.nstr(span_88, 16)}｜span^(90) = {mp.nstr(span_90, 16)}"
      f"｜差 = {mp.nstr(100*(span_88/span_90-1), 6)}%")

# ---------------- G4 樹譜 ----------------
ok_ndl = (NDL == sp.Rational(583, 2))
check("G4a", "N_d·L = 44×53/8 = 583/2 = 291.5（精確有理）", ok_ndl,
      f"N_d·L = {NDL} = {float(NDL)}")

phi = (1 + mp.sqrt(5)) / 2


def mu(m, ndl=NDL):
    return phi ** (mp.mpf(ndl.p) / mp.mpf(ndl.q) - m)


mu0 = mu(0)
mu33 = mu(33)
ok_g4b = abs(mu0 / mu33 - phi ** 33) < mp.mpf("1e-40")
check("G4b", "μ₀/μ₃₃ = φ³³（層數 33，模數 34）", ok_g4b,
      f"φ³³ = {mp.nstr(phi**33, 16)}｜比 = {mp.nstr(mu0/mu33, 16)}")

log10_mu0 = mp.log10(mu0)
ok_g4c = abs(log10_mu0 - mp.mpf("60.92")) < mp.mpf("0.005")
check("G4c", "重現 P10 log₁₀ μ₀ = 60.92", ok_g4c,
      f"log₁₀ μ₀ = {mp.nstr(log10_mu0, 12)}")

# ---------------- G5 態數 ----------------
n_states = ND * KLEVEL
check("G5", "態數 = 44 × 34 = 1496（01 §〇③ 「m=0..291 ⟹ 12,848」= 誤讀）",
      n_states == 1496,
      f"44×34 = {n_states}｜誤讀值 44×292 = {44*292}｜291.5 係【指數值】唔係範圍長度")

# ---------------- G6 承載力 ----------------
span_prod = span_88 * phi ** 33
check("G6", "乘積譜跨度 = (γ₄₄/γ₁)·φ³³ ≥ 8e4（T1 前置）",
      span_prod > 8e4,
      f"Λ_max/Λ_min = {mp.nstr(span_prod, 20)}｜要求 ≥ 8e4 = {mp.nstr(mp.mpf(8e4), 6)}"
      f"｜裕度 {mp.nstr(span_prod/8e4, 8)}×")

# ---------------- G7 代數域 ----------------
# 291.5 − m = 291 − m + 1/2 ⟹ μ_m = φ^(1/2) · φ^(291−m)
dev_g7 = mp.mpf(0)
for m in range(0, KLEVEL):
    lhs = mu(m)
    rhs = mp.sqrt(phi) * phi ** (291 - m)
    dev_g7 = max(dev_g7, abs(lhs / rhs - 1))
check("G7", "μ_m ≡ √φ·φ^(291−m) ⟹ 比率中 √φ 相消（質量比 ∈ ℚ(ζ₈₈)⁺·φ^ℤ）",
      dev_g7 < mp.mpf("1e-40"),
      f"max 相對偏差 = {mp.nstr(dev_g7, 8)}（34 模全核）")

# ---------------- 判詞 ----------------
n_fail = sum(1 for c in checks if not c["pass"])
print()
print("=" * 78)
print(f"G1–G7 合計 {len(checks)} 項｜PASS {len(checks)-n_fail}｜FAIL {n_fail}")
print(f"裁定：鏈譜正典 = /88（γ₁ = {mp.nstr(g1_val, 20)}）；樹模數 = 34；態數 = 1496")
print("=" * 78)

os.makedirs(DATA, exist_ok=True)
out = {
    "script": "00_r1_reproduction_gate.py",
    "dps": 60,
    "canon": {"ring": NRING, "n_max": ND, "gamma_1": mp.nstr(g1_val, 25),
              "gamma_44": mp.nstr(g44_val, 25), "sum_gamma": mp.nstr(sum_gamma, 25),
              "span_chain": mp.nstr(span_88, 20)},
    "m14_convention": {"ring": 90, "gamma_1": mp.nstr(g1_90, 20),
                       "span_chain": mp.nstr(span_90, 16), "sum_gamma": mp.nstr(sum_90, 16)},
    "tree": {"N_dL": str(NDL), "levels": KLEVEL, "mu_0": mp.nstr(mu0, 25),
             "mu_33": mp.nstr(mu33, 25), "span_tree": mp.nstr(phi**33, 20)},
    "product": {"states": n_states, "span": mp.nstr(span_prod, 25),
                "margin_over_8e4": mp.nstr(span_prod / 8e4, 12)},
    "checks": checks,
    "n_pass": len(checks) - n_fail,
    "n_fail": n_fail,
}
with open(os.path.join(DATA, "00_r1_gate.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)

sys.exit(1 if n_fail else 0)
