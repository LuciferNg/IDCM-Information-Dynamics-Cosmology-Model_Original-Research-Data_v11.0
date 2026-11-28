#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M26 scripts/07 — 可達集之【窮盡】判定：逐比 best dev vs 數據精度（判生判死）

關鍵邏輯升級：
  {λ_i/λ_j : i≠j ∈ 1496 態} 之比值集合 ≡ {γ_b/γ_a·φ^(Δℓ) : a<b, Δℓ∈[−33,33]}（63,382 點）
  ⟹ scripts/01 之 gate② 係【窮盡可達集】，唔係抽樣 ⟹ 逐比 best dev 係【結構下界】，
     同選模律無關（任何指派都只能落在此集內）。

A. 可達集等價性核（抽樣 10⁵ ordered pair 對照聯集池，≤1e−12）
B. 逐比：best dev（可達集下界）vs PDG 1σ／3σ／5σ ⟹ 排除倍數
   判死判準（事前）：dev > 3σ ⟹ 該比【結構上不可承載】（與律無關）
C. 選擇性指標：每個比在 ε 內有幾多 (state-pair) 可承載（ε=1%, 0.1%）
D. 聯合推論：若某比於 3σ 被排除 ⟹ 「8 比全中 3σ」之指派集【空】

執行：/usr/bin/python3 scripts/07_achievability_exhaustive.py
輸出：data/07_achievability.json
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

NRING, ND, KLEVEL = 88, 44, 34
NDL = mp.mpf(583) / 2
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
print("M26 scripts/07 — 可達集窮盡判定：逐比 best dev vs 數據精度")
print(f"script sha256 = {sha}")
print("=" * 96)

# ---------- 態表 ----------
states = []
for l in range(KLEVEL):
    for n in range(1, ND + 1):
        states.append((n, l, float(mp.log(4 * mp.sin(mp.pi * n / NRING) ** 2) + (NDL - l) * mp.log((1 + mp.sqrt(5)) / 2))))
S = np.array([s[2] for s in states])
NS = len(S)
assert NS == 1496

# ---------- A. 可達集等價性 ----------
g_np = np.array([float(4 * mp.sin(mp.pi * n / NRING) ** 2) for n in range(1, ND + 1)])
logg = np.log(g_np)
pairs = [(a, b) for a in range(ND) for b in range(a + 1, ND)]
lr_pairs = np.array([logg[b] - logg[a] for a, b in pairs])
lat = np.sort((lr_pairs[:, None] + np.arange(-33, 34, dtype=np.float64)[None, :] * LOGPHI).ravel())
N_PTS = lat.size

rng = np.random.default_rng(261128)
i_idx = rng.integers(0, NS, 100_000)
j_idx = rng.integers(0, NS, 100_000)
mask = i_idx != j_idx
diff = np.abs(S[i_idx[mask]] - S[j_idx[mask]])
pos = np.searchsorted(lat, diff)
pos = np.clip(pos, 1, N_PTS - 1)
dmin = np.minimum(np.abs(lat[pos] - diff), np.abs(lat[pos - 1] - diff))
print(f"\n[A] 可達集等價性：ordered pair 抽樣 {mask.sum()} 個")
print(f"    （半池 = 只用 +L 之比；R>1 之可達集須含 ±L ⟹ 先量半池偏差）")
print(f"    落半池之 max 距離 = {dmin.max():.3e}")
n_bad = int(np.count_nonzero(dmin > 1e-12))
print(f"    超 1e−12 者 = {n_bad}/{mask.sum()}（{100*n_bad/mask.sum():.2f}%）")

# 完備池 = ±L + Δ·logφ，L ∈ {0} ∪ {log γ_b/γ_a}（L=0 = 同模跨層，前期漏）
L_all = np.concatenate([[0.0], lr_pairs])
DL = np.arange(-33, 34, dtype=np.float64)[None, :] * LOGPHI
lat_full = np.unique(np.concatenate([(L_all[:, None] + DL).ravel(),
                                     (-L_all[:, None] + DL).ravel()]))
N_FULL = lat_full.size
pos = np.searchsorted(lat_full, diff)
pos = np.clip(pos, 1, N_FULL - 1)
dfull = np.minimum(np.abs(lat_full[pos] - diff), np.abs(lat_full[pos - 1] - diff))
print(f"    完備池（L=0 ＋ ±L，去重）= {N_FULL} 點｜ordered pair 落池 max 距離 = {dfull.max():.3e}"
      f"{'  ✅ 等價（窮盡）' if dfull.max() <= 1e-12 else '  🔴 不等價'}")
assert dfull.max() <= 1e-12, "完備池 ≠ ordered pair 可達集 ⟹ 窮盡性主張不成立"
print(f"    ⟹ {N_FULL} 點 = {NS*(NS-1):,} ordered pair 之相異比值集（完備）")
print(f"    ⟹ 前期 63,382 點係【半池且漏 L=0（同模跨層 φ^Δℓ）】⟹ best dev 須以完備池重報")
lat = lat_full
N_PTS = N_FULL

# ---------- B/C. 逐比 ----------
print("\n[B] 逐比窮盡判定（best dev = 結構下界，與選模律無關）")
print(f"  {'ratio':>9} {'best dev':>11} {'σ_rel':>10} {'dev/1σ':>9} {'dev/3σ':>9}"
      f" {'N(1%)':>6} {'N(0.1%)':>8}  判")
rows = []
n_excl = 0
for h, l in RATIOS:
    R = mp.mpf(MASS[h]) / mp.mpf(MASS[l])
    tgt = float(mp.log(R))
    dev = float(np.abs(lat - tgt).min())
    srel = float(np.hypot(SIG[h], SIG[l]))
    k1 = int(np.count_nonzero(np.abs(lat - tgt) <= 1e-2))
    k01 = int(np.count_nonzero(np.abs(lat - tgt) <= 1e-3))
    excl = dev > 3 * srel
    if excl:
        n_excl += 1
    verdict = f"🔴 結構不可承載（{dev/srel:.1f}σ）" if excl else "🟡 可達（但無選擇性）"
    rows.append({"ratio": f"{h}/{l}", "best_dev": dev, "sigma_rel": srel,
                 "z_vs_sigma": dev / srel, "N_within_1pct": k1, "N_within_0p1pct": k01,
                 "excluded_at_3sigma": bool(excl)})
    print(f"  {h:>4}/{l:<4} {dev:>11.3e} {srel:>10.2e} {dev/srel:>9.1f} {dev/(3*srel):>9.2f}"
          f" {k1:>6} {k01:>8}  {verdict}")

print(f"\n[C] 選擇性：N(1%) = 可承載該比之 state-pair 數（ε=1%）")
sel1 = [r["N_within_1pct"] for r in rows]
print(f"    中位 N(1%) = {int(np.median(sel1))}｜範圍 [{min(sel1)}, {max(sel1)}]"
      f" ⟹ 每個比有 ~{int(np.median(sel1))} 個候選 pair ⟹ 8 比聯合自由度 ≈ 10^{8*np.log10(max(np.median(sel1),2)):.0f}")

print(f"\n[D] 聯合推論：3σ 下被排除之比 = {n_excl}/8")
print("    ⟹ 若 n_excl ≥ 1：「8 比全中 3σ」之指派集【空】（該比無論指派邊個 (n,ℓ) 都唔可達）")

# ---------- 輸出 ----------
out = {"script": "07_achievability_exhaustive.py", "sha256": sha,
       "equivalence_check_max_dist": float(dmin.max()), "N_lattice": int(N_PTS),
       "N_ordered_pairs": int(NS * (NS - 1)),
       "rows": rows, "n_excluded_3sigma": int(n_excl),
       "selectivity_median_N_1pct": int(np.median(sel1))}
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "07_achievability.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1, default=str)
print("\n[OUT] data/07_achievability.json")
print("=" * 96)
sys.exit(0)
