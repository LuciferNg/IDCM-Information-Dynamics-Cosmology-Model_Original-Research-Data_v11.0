#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M26 scripts/11 — 環／層變體下之可達性 ＋ sector 釘層（Δℓ=0）天花板核

目的（應 M34 兩條發還）：
  H1 核：docs/06 §二「τ/μ 結構不可承載 7.3σ」是否 (88,34) 特定？176 環下係唔係 0.3σ？
         μ/e 是否 6 個組合全部排除？
  H2 核：sector 釘層（7/8 比 Δℓ=0 ⟹ 池只 946 γ 比）之 4/8 排除與超界量
         （M34 稱 t/u 超 4.6235 dex、τ/e 超 1.4884、μ/e 532449σ、τ/μ 204σ）

判準（事前寫死）：
  V1 逐比 best dev 相對值，vs PDG 1σ（hypot）⟹ 排除 ⟺ dev > 3σ
  V2 變體：N_ring ∈ {88, 90, 176} × K（層數）∈ {34, 21}；Δℓ ∈ [−(K−1), K−1]
  V3 釘層池 = 946 γ 比（Δℓ=0），只 N=88 / N=176 兩環
  V4 超界量以 ln 計：excess = ln(R / (γ_max/γ_min))（R > 天花板時）

執行：/usr/bin/python3 scripts/11_ring_level_variants.py
輸出：data/11_ring_level_variants.json
"""
import hashlib
import json
import os
import sys

import mpmath as mp
import numpy as np

mp.mp.dps = 40

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")

LOGPHI = float(mp.log((1 + mp.sqrt(5)) / 2))
MASS = {"u": "0.00216", "d": "0.00467", "s": "0.0934", "c": "1.27", "b": "4.18",
        "t": "172.69", "e": "0.00051099895", "mu": "0.1056583755", "tau": "1.77686"}
RATIOS = [("t", "u"), ("tau", "e"), ("b", "u"), ("c", "u"),
          ("mu", "e"), ("b", "s"), ("tau", "mu"), ("t", "c")]
SIG = {"u": 0.07 / 1.645 / 2.16, "d": 0.07 / 1.645 / 4.70, "s": 0.8 / 1.645 / 93.5,
       "c": 0.0028 / 1.2730, "b": 0.004 / 4.183, "t": 0.30 / 172.69,
       "e": 1.5e-13 / 0.51099895, "mu": 2.3e-6 / 105.6583755, "tau": 0.09 / 1776.93}

sha = hashlib.sha256(open(os.path.abspath(__file__), "rb").read()).hexdigest()
print("=" * 96)
print("M26 scripts/11 — 環／層變體可達性 ＋ 釘層天花板（核 M34 H1/H2）")
print(f"script sha256 = {sha}")
print("=" * 96)


def build(N, K):
    ND = N // 2
    g = np.array([float(4 * mp.sin(mp.pi * n / N) ** 2) for n in range(1, ND + 1)])
    logg = np.log(g)
    pairs = [(a, b) for a in range(ND) for b in range(a + 1, ND)]
    L = np.array([logg[b] - logg[a] for a, b in pairs])
    L_all = np.concatenate([[0.0], L])
    d = np.arange(-(K - 1), K, dtype=np.float64) * LOGPHI
    pool = np.unique(np.concatenate([(L_all[:, None] + d[None, :]).ravel(),
                                     (-L_all[:, None] + d[None, :]).ravel()]))
    return g, logg, L, pool


def best_dev(pool, lr):
    return float(np.abs(np.exp(pool - lr) - 1).min())


print("\n[V2] 環 × 層變體：逐比 best dev 與 dev/σ（排除 ⟺ >3σ）")
table = {}
for N in (88, 90, 176):
    for K in (34, 21):
        g, logg, L, pool = build(N, K)
        row = {}
        print(f"\n  ── N={N}, K={K}（池 {pool.size}）")
        print(f"     {'ratio':>9} {'best dev':>12} {'σ_rel':>10} {'dev/3σ':>9}  判")
        for h, l in RATIOS:
            R = mp.mpf(MASS[h]) / mp.mpf(MASS[l])
            lr = float(mp.log(R))
            dev = best_dev(pool, lr)
            s = float(np.hypot(SIG[h], SIG[l]))
            excl = dev > 3 * s
            row[f"{h}/{l}"] = {"dev": dev, "sigma": s, "over_3sigma": dev / (3 * s),
                               "excluded": bool(excl)}
            print(f"     {h:>4}/{l:<4} {dev:>12.4e} {s:>10.3e} {dev/(3*s):>9.2f}  "
                  f"{'🔴 排除' if excl else '🟡 可達'}")
        table[f"N{N}_K{K}"] = row

print("\n[V3] sector 釘層（Δℓ=0，池 = 946 γ 比）：天花板與超界")
pinned = {}
for N in (88, 176):
    g, logg, L, _ = build(N, 34)
    ceiling = (g[-1] / g[0])
    print(f"\n  ── N={N}：γ_max/γ_min = {ceiling:.10f}（ln = {np.log(ceiling):.6f}）")
    print(f"     {'ratio':>9} {'R':>13} {'best dev':>12} {'dev/σ':>12} {'excess ln':>11}  判")
    for h, l in RATIOS:
        R = mp.mpf(MASS[h]) / mp.mpf(MASS[l])
        lr = float(mp.log(R))
        dev = best_dev(L, lr)
        s = float(np.hypot(SIG[h], SIG[l]))
        excess = max(0.0, lr - float(np.log(ceiling)))
        excl = dev > 3 * s
        pinned.setdefault(f"N{N}", {})[f"{h}/{l}"] = {
            "dev": dev, "dev_over_sigma": dev / s, "excess_ln": excess, "excluded": bool(excl)}
        print(f"     {h:>4}/{l:<4} {mp.nstr(R,10):>13} {dev:>12.4e} {dev/s:>12.2f} "
              f"{excess:>11.6f}  {'🔴 排除' if excl else '🟡 可達'}")

print("\n" + "=" * 96)
print("[判]")
for k in ("N88_K34", "N176_K34"):
    r = table[k]
    print(f"  {k}: 排除 {sum(1 for v in r.values() if v['excluded'])}/8"
          f"｜τ/μ dev={r['tau/mu']['dev']:.4e}（{r['tau/mu']['over_3sigma']:.2f}×3σ）"
          f"｜μ/e dev={r['mu/e']['dev']:.4e}（{r['mu/e']['over_3sigma']:.1f}×3σ）")
for k, r in pinned.items():
    print(f"  釘層 {k}: 排除 {sum(1 for v in r.values() if v['excluded'])}/8"
          f"｜t/u excess={r['t/u']['excess_ln']:.4f}｜τ/e excess={r['tau/e']['excess_ln']:.4f}"
          f"｜μ/e {r['mu/e']['dev_over_sigma']:.0f}σ｜τ/μ {r['tau/mu']['dev_over_sigma']:.1f}σ")
print("=" * 96)

out = {"script": "11_ring_level_variants.py", "sha256": sha,
       "variants": table, "pinned": pinned}
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "11_ring_level_variants.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1, default=str)
print("\n[OUT] data/11_ring_level_variants.json")
sys.exit(0)
