#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M26 scripts/05 — 可辨識性曲線 ε★（skill §4b⁗）：格點身份路線最高可達幾多 σ

A. coverage(ε) = 目標域內落任一格點 ±ε 之測度比例（精確聯集長度，非 MC）
   （格點 = {log(γ_b/γ_a) + Δ logφ}，946×67；域 = [ln m_e, ln m_t]）
   反解 ε★(P)：coverage(ε★) = P
   z_max(P) = Φ⁻¹(1 − P)
B. 逐比之「觀測精度 vs ε★」：σ_rel(R) = sqrt(σ_i² + σ_j²)
   P_data = coverage(σ_rel) ⟹ 該比之格點命中最高可達 z；短欠倍數 = σ_rel / ε★(3e−7)

質量 1σ（PDG 2024 "OUR EVALUATION"，CL=90% ÷ 1.645；比值誤差用 quadrature，忽略相關）：
  u 2.16±0.07/1.645｜d 4.70±0.07/1.645｜s 93.5±0.8/1.645｜c 1.2730±0.0028
  b 4.183±0.004｜t 172.69±0.30｜e 0.51099895000±1.5e−13｜μ 105.6583755±2.3e−6｜τ 1776.93±0.09
執行：/usr/bin/python3 scripts/05_identifiability.py
輸出：data/05_identifiability.json
"""
import hashlib
import json
import os
import sys

import mpmath as mp
import numpy as np

mp.mp.dps = 50

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")

NRING, ND, KLEVEL = 88, 44, 34
PHI = (1 + mp.sqrt(5)) / 2
LOGPHI = float(mp.log(PHI))

sha = hashlib.sha256(open(os.path.abspath(__file__), "rb").read()).hexdigest()
print("=" * 96)
print("M26 scripts/05 — 可辨識性曲線 ε★（格點身份路線之 σ 天花板）")
print(f"script sha256 = {sha}")
print("=" * 96)

# ---------- 格點與域 ----------
g_np = np.array([float(4 * mp.sin(mp.pi * n / NRING) ** 2) for n in range(1, ND + 1)])
logg = np.log(g_np)
pairs = [(a, b) for a in range(ND) for b in range(a + 1, ND)]
lr_pairs = np.array([logg[b] - logg[a] for a, b in pairs])
L_ALL = np.concatenate([[0.0], lr_pairs])          # L=0 = 同模跨層（φ^Δℓ）
dls = np.arange(-33, 34, dtype=np.float64)
lat = np.unique(np.concatenate([(L_ALL[:, None] + dls[None, :] * LOGPHI).ravel(),
                                (-L_ALL[:, None] + dls[None, :] * LOGPHI).ravel()]))
N_PTS = lat.size
LO, HI = float(np.log(0.51099895000e-3)), float(np.log(172.69))      # GeV 域
print(f"\n格點 {N_PTS} 點｜域 = [{LO:.4f}, {HI:.4f}]（ln GeV，m_e → m_t）")


def coverage(eps):
    """域內落任一格點 ±eps 之測度比例（精確聯集長度）"""
    lo = np.maximum(lat - eps, LO)
    hi = np.minimum(lat + eps, HI)
    keep = hi > lo
    if not keep.any():
        return 0.0
    iv = np.stack([lo[keep], hi[keep]], axis=1)
    iv = iv[np.argsort(iv[:, 0])]
    total = 0.0
    cur_l, cur_h = iv[0]
    for a, b in iv[1:]:
        if a > cur_h:
            total += cur_h - cur_l
            cur_l, cur_h = a, b
        else:
            cur_h = max(cur_h, b)
    total += cur_h - cur_l
    return total / (HI - LO)


def z_of(p):
    """P(chance) → 單次檢定之等效 z"""
    p = min(max(p, 1e-300), 1 - 1e-16)
    return float(mp.sqrt(2) * mp.erfinv(1 - 2 * p))


# ---------- A. coverage(ε) 與 ε★ ----------
print("\n[A] coverage(ε) 與等效 z")
grid = [1e-12, 1e-10, 1e-9, 1e-8, 1e-7, 1e-6, 1e-5, 1e-4, 1e-3, 1e-2]
cov_rows = []
for e in grid:
    c = coverage(e)
    cov_rows.append({"eps": e, "coverage": c, "z": z_of(c)})
    print(f"  ε = {e:.0e}｜coverage = {c:.6e}｜等效 z = {z_of(c):+.2f}σ")

# 反解 ε★（coverage 對 ε 單調增 ⟹ 二分）
def invert(target, lo=1e-13, hi=1e-1):
    for _ in range(200):
        mid = np.sqrt(lo * hi)
        if coverage(mid) >= target:
            hi = mid
        else:
            lo = mid
    return np.sqrt(lo * hi)


eps_star = {}
for name, target in (("z_3sigma(1e−3)", 1e-3), ("z_5sigma(3e−7)", 3e-7),
                     ("z_1e−5", 1e-5), ("z_1e−2", 1e-2)):
    es = invert(target)
    eps_star[name] = es
    print(f"  ε★({name}) = {es:.6e}")

# ---------- B. 逐比：數據精度 vs ε★ ----------
SIG = {   # 1σ 相對精度（PDG 2024；90% CL ÷ 1.645）
    "u": 0.07 / 1.645 / 2.16, "d": 0.07 / 1.645 / 4.70, "s": 0.8 / 1.645 / 93.5,
    "c": 0.0028 / 1.2730, "b": 0.004 / 4.183, "t": 0.30 / 172.69,
    "e": 1.5e-13 / 0.51099895, "mu": 2.3e-6 / 105.6583755, "tau": 0.09 / 1776.93,
}
RATIOS = [("t", "u"), ("tau", "e"), ("b", "u"), ("c", "u"),
          ("mu", "e"), ("b", "s"), ("tau", "mu"), ("t", "c")]
MASS = {"u": 0.00216, "d": 0.00470, "s": 0.0935, "c": 1.2730, "b": 4.183,
        "t": 172.69, "e": 0.00051099895000, "mu": 0.1056583755, "tau": 1.77693}

print("\n[B] 逐比：觀測精度 → 格點命中可達之最高 z（σ 天花板）")
print(f"  {'ratio':>9} {'σ_rel':>11} {'coverage(σ)':>13} {'z_max':>8} {'短欠(σ/ε★5σ)':>14}  判")
rows = []
for h, l in RATIOS:
    s = float(np.hypot(SIG[h], SIG[l]))
    c = coverage(s)
    zmax = z_of(c)
    short = s / eps_star["z_5sigma(3e−7)"]
    verdict = "5σ 可達" if zmax >= 5 else f"5σ 不可達（上限 {zmax:.1f}σ）"
    rows.append({"ratio": f"{h}/{l}", "sigma_rel": s, "coverage": c, "z_max": zmax,
                 "shortfall": short, "verdict": verdict})
    print(f"  {h:>4}/{l:<4} {s:>11.3e} {c:>13.3e} {zmax:>8.2f} {short:>14.2e}  {verdict}")

n5 = sum(1 for r in rows if r["z_max"] >= 5)
print(f"\n  ⟹ 8 比之中，格點身份路線可達 5σ 者 = {n5}/8")
print(f"  ⟹ 需 ε ≤ {eps_star['z_5sigma(3e−7)']:.2e}（log 空間）；輕子比精度 ~1e−8，夸克比 ~1e−2")

out = {"script": "05_identifiability.py", "sha256": sha, "N_lattice": int(N_PTS),
       "domain": [LO, HI], "coverage_grid": cov_rows, "eps_star": eps_star,
       "per_ratio": rows, "n_5sigma_reachable": n5,
       "sigma_source": "PDG 2024 OUR EVALUATION（CL=90% ÷ 1.645）；比值誤差 quadrature"}
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "05_identifiability.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1, default=str)
print("\n[OUT] data/05_identifiability.json")
print("=" * 96)
sys.exit(0)
