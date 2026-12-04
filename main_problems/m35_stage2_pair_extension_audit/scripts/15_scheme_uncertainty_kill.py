#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M35 scripts/15 — K1 殺手檢定：質量不確定度（PDG）＋ scheme 敏感度對 T 信號之衝擊
產物: data/15_scheme_uncertainty_kill.json

判準（先寫死）：
  若 p_noise（僅質量不確定度、自然配對）> 0.01 ⟹ T 信號主要係量度誤差產物 ⟹ 作廢
  若 p_comb（隨機配對 ＋ 質量不確定度）> 0.01 ⟹ 同上
相對不確定度取 PDG 級：u 12%、d 5.1%、s 5.4%、c 1.6%、b 0.6%、t 0.17%、輕子 0.02%
"""
import json
import os
import random
from mpmath import mp, mpf, sin, pi, log10

mp.dps = 30
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
os.makedirs(OUT, exist_ok=True)

M0 = mpf("27.900915")
gamma = {n: 4 * sin(pi * n / 88) ** 2 for n in range(1, 45)}
GA = [None] + [gamma[n] for n in range(1, 45)]

MASS = {"u": 2.160, "d": 4.670, "s": 93.40, "c": 1270.0,
        "b": 4180.0, "t": 172760.0, "e": 0.5110, "mu": 105.66, "tau": 1776.86}
REL = {"u": 0.12, "d": 0.051, "s": 0.054, "c": 0.016,
       "b": 0.006, "t": 0.0017, "e": 0.0002, "mu": 0.0002, "tau": 0.0002}
order = sorted(MASS, key=lambda k: MASS[k])       # e<u<d<s<mu<c<tau<b<t
base = [MASS[f] for f in order]
rel = [REL[f] for f in order]

M0f = float(M0)
G = [0.0] + [float(GA[n]) for n in range(1, 45)]
TOL = 0.03

def T_of(modes, masses):
    s = 0
    for i in range(8):
        a = log10(masses[i] / (M0f * G[modes[i]]))
        b = log10(masses[i + 1] / (M0f * G[modes[i + 1]]))
        if abs(a - b) < TOL:
            s += 1
    return s

NAT = list(range(1, 10))
T_obs = T_of(NAT, base)

random.seed(20261201)
N = 20000
ge_noise = 0
ge_comb = 0
Tdist_noise = {}
Tdist_comb = {}
for _ in range(N):
    masses = [max(1e-9, base[i] * (1 + random.gauss(0, rel[i]))) for i in range(9)]
    t1 = T_of(NAT, masses)
    Tdist_noise[t1] = Tdist_noise.get(t1, 0) + 1
    if t1 >= T_obs:
        ge_noise += 1
    modes = random.sample(range(1, 45), 9)
    t2 = T_of(modes, masses)
    Tdist_comb[t2] = Tdist_comb.get(t2, 0) + 1
    if t2 >= T_obs:
        ge_comb += 1

p_noise = ge_noise / N
p_comb = ge_comb / N

# 逐對診斷：|Δlog| 與合併不確定度之比
pairs = []
for i in range(8):
    a = log10(base[i] / (M0f * G[i + 1]))
    b = log10(base[i + 1] / (M0f * G[i + 2]))
    d = abs(a - b)
    sig = ((rel[i] ** 2 + rel[i + 1] ** 2) ** 0.5) / 2.302585   # 相對→dex
    pairs.append({"pair": f"{order[i]}-{order[i+1]}", "delta_dex": round(d, 5),
                  "sigma_dex": round(sig, 5),
                  "delta_over_sigma": round(d / sig, 3) if sig > 0 else None,
                  "within_tol": d < TOL})

rep = {
    "T_obs": T_obs, "tol_dex": TOL, "N": N,
    "p_noise_natural_pairing": round(p_noise, 6),
    "p_comb_perm_plus_noise": round(p_comb, 6),
    "Tdist_noise": {str(k): v for k, v in sorted(Tdist_noise.items())},
    "Tdist_comb": {str(k): v for k, v in sorted(Tdist_comb.items())},
    "pair_diagnostics": pairs,
    "verdict": ("見 p_noise／p_comb：若 > 0.01 ⟹ 原 p ≈ 7×10⁻⁴ 係【忽略量度誤差】之產物，信號作廢。"
                "若仍 < 0.01 ⟹ 信號對量度誤差穩健，可續追機制。"),
}
with open(os.path.join(OUT, "15_scheme_uncertainty_kill.json"), "w", encoding="utf-8") as f:
    json.dump(rep, f, ensure_ascii=False, indent=2)

print("=== scripts/15 — K1 殺手檢定：質量不確定度 vs T 信號 ===")
print(f"T_obs（自然配對）= {T_obs}/8，tol = {TOL} dex")
print("\n逐對診斷（Δlog₁₀ vs 合併 1σ）：")
for p in pairs:
    print(f"  {p['pair']:8s} Δ={p['delta_dex']:.5f} dex  σ={p['sigma_dex']:.5f}  "
          f"Δ/σ={p['delta_over_sigma']:>7}  {'✓tol' if p['within_tol'] else ''}")
print(f"\np_noise（自然配對 ＋ PDG 不確定度，N={N:,}）= {p_noise:.6f}")
print(f"p_comb （隨機配對 ＋ 不確定度）           = {p_comb:.6f}")
print("T 分佈（noise）：", {k: Tdist_noise[k] for k in sorted(Tdist_noise)})
print("T 分佈（comb） ：", {k: Tdist_comb[k] for k in sorted(Tdist_comb)})
print(f"\n判：{rep['verdict']}")
print(f"data -> {os.path.join(OUT,'15_scheme_uncertainty_kill.json')}")