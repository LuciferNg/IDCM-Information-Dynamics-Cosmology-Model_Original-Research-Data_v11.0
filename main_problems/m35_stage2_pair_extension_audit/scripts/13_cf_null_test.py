#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M35 scripts/13 — 自由 C_f 之結構檢定（9! 全枚舉 null ＋ 模集 MC null）
產物: data/13_cf_null_test.json

紀律：零參數係【終態原則】，非【研究綱領】⟹ 准許 9 dof 自由擬合；
但「自然配對」是否比任意配對特別，須以全枚舉 null 判。
統計量（先寫死，先於計算）：T = #{相鄰秩對 : |Δlog₁₀ C_f| < 0.03}

數值紀律：報告值用 mpmath dps=30；null 枚舉用預算表 float（容差 0.03，
雙精度 1e−16 遠細於容差，不影響判定；此點明示，非降級）。
"""
import json
import os
import random
from itertools import permutations
from mpmath import mp, mpf, sin, pi, log10, nstr

mp.dps = 30
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
os.makedirs(OUT, exist_ok=True)

M0 = mpf("27.900915")
gamma = {n: 4 * sin(pi * n / 88) ** 2 for n in range(1, 45)}
MASS = {"u": "2.160", "d": "4.670", "s": "93.40", "c": "1270.0",
        "b": "4180.0", "t": "172760.0", "e": "0.5110", "mu": "105.66", "tau": "1776.86"}
order = sorted(MASS, key=lambda k: mpf(MASS[k]))
m = [mpf(MASS[f]) for f in order]

TOL = 0.03
GA = [None] + [gamma[n] for n in range(1, 45)]      # GA[n] = γ_n，n=1..44
# 預算表（float）：L[i][n] = log10( m_i / (M0·γ_n) )，i=0..8（質量秩），n=1..44
L = [[0.0 if n == 0 else float(log10(m[i] / (M0 * GA[n]))) for n in range(45)] for i in range(9)]
Lex = [[None if n == 0 else log10(m[i] / (M0 * GA[n])) for n in range(45)] for i in range(9)]

def stat(modes):
    return sum(1 for i in range(8) if abs(L[i][modes[i + 1]] - L[i + 1][modes[i + 1]]) < TOL)
# 注意：L[i][n] 已含 (m_i, γ_n)，故相鄰差分 = |L[i][n_i] − L[i+1][n_{i+1}]|

def stat_modes(modes):
    """modes: 9 個模指數（依次對應質量秩 i=0..8）"""
    s = 0
    for i in range(8):
        if abs(L[i][modes[i]] - L[i + 1][modes[i + 1]]) < TOL:
            s += 1
    return s

natural = tuple(range(1, 10))
T_obs = stat_modes(natural)

# ① 全枚舉：模集固定 {1..9}（窮盡「排序」自由度）
hist = {}
ge = 0
count = 0
for perm in permutations(range(1, 10)):
    s = stat_modes(perm)
    count += 1
    hist[s] = hist.get(s, 0) + 1
    if s >= T_obs:
        ge += 1
p_modeset9 = ge / count

# ② 模集自由度：MC 隨機抽 9 個相異模（seed 固定）
random.seed(20261201)
mc_n = 200000
mc_ge = 0
for _ in range(mc_n):
    modes = random.sample(range(1, 45), 9)
    if stat_modes(modes) >= T_obs:
        mc_ge += 1
p_mc = mc_ge / mc_n

cf_exact = {order[i]: m[i] / (M0 * gamma[i + 1]) for i in range(9)}

rep = {
    "statistic": "T = #{i∈1..8 : |Δlog10 C_f| < 0.03}（相鄰質量秩對）",
    "T_observed_natural_pairing": T_obs,
    "enumeration_9factorial": {"n": count, "n_T_ge_obs": ge, "p": p_modeset9},
    "mc_random_modeset": {"samples": mc_n, "n_T_ge_obs": mc_ge, "p": p_mc},
    "histogram_T_modeset9": {str(k): v for k, v in sorted(hist.items())},
    "Cf_natural": {f: nstr(cf_exact[f], 10) for f in order},
    "log10_Cf_natural": {order[i]: nstr(Lex[i][i + 1], 8) for i in range(9)},
    "verdict": ("若 p 不顯著 ⟹ 係數近相等群組係排序／量級假象，不可作結構證據；"
                "若 p 顯著 ⟹ 自然秩配對在此統計量下特別，但仍屬【9 dof 自由擬合】下之觀察，"
                "須另立零參數機制方可升格。"),
}

with open(os.path.join(OUT, "13_cf_null_test.json"), "w", encoding="utf-8") as f:
    json.dump(rep, f, ensure_ascii=False, indent=2)

print("=== scripts/13 — 自由 C_f 結構檢定（9! 全枚舉 ＋ 模集 MC null）===")
print("質量秩：", " < ".join(order))
print(f"T_obs（自然配對 n=1..9）= {T_obs} / 8")
print("\n自然配對 C_f / log10：")
for i, f in enumerate(order):
    print(f"  {f:4s} n={i+1:2d}  C_f={nstr(cf_exact[f],10):>16}  log10={nstr(Lex[i][i+1],7)}")
print(f"\n① 9! 全枚舉（模集固定 1..9）：n={count:,}，T≥obs 者 {ge:,} ⟹ p = {p_modeset9:.6f}")
print(f"② 模集 MC（{mc_n:,} 抽樣）：T≥obs 者 {mc_ge:,} ⟹ p = {p_mc:.6f}")
print("T 直方圖（①）：", {k: hist[k] for k in sorted(hist)})
print(f"判：{rep['verdict']}")
print(f"data -> {os.path.join(OUT,'13_cf_null_test.json')}")