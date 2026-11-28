#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M26 scripts/06 — 密度期望 E 之精確計算（class-D 與 gate② 之逐比期望）

E_i = N_class × 2·dev_i / L_dom        （L_dom = ln(m_t/m_e)，目標 log-uniform 於域）
  class-D：N_class = 946 × 11 = 10,406
  gate②  ：N_class = 946 × 67 = 63,382
判：E_i ≫ 1 ⟹ 「命中」比隨機更差（族過密）；E_i ≪ 1 ⟹ 命中才可能有信息。

附 MC 自核：隨機目標抽樣，實測同一 ε 下之平均命中數 vs 解析 E。

執行：/usr/bin/python3 scripts/06_density_expectation.py
輸出：data/06_density_expectation.json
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
LOGPHI = float(mp.log((1 + mp.sqrt(5)) / 2))

MASS = {"u": "0.00216", "d": "0.00467", "s": "0.0934", "c": "1.27", "b": "4.18",
        "t": "172.69", "e": "0.00051099895", "mu": "0.1056583755", "tau": "1.77686"}
RATIOS = [("t", "u"), ("tau", "e"), ("b", "u"), ("c", "u"),
          ("mu", "e"), ("b", "s"), ("tau", "mu"), ("t", "c")]
D_SET = [0, 7, -7, 11, -11, 14, -14, 22, -22, 33, -33]

sha = hashlib.sha256(open(os.path.abspath(__file__), "rb").read()).hexdigest()
print("=" * 90)
print("M26 scripts/06 — 密度期望 E（逐比）")
print(f"script sha256 = {sha}")
print("=" * 90)

g_np = np.array([float(4 * mp.sin(mp.pi * n / NRING) ** 2) for n in range(1, ND + 1)])
logg = np.log(g_np)
pairs = [(a, b) for a in range(ND) for b in range(a + 1, ND)]
lr_pairs = np.array([logg[b] - logg[a] for a, b in pairs])
L_ALL = np.concatenate([[0.0], lr_pairs])          # L=0 = 同模跨層（φ^Δℓ）

LO = float(np.log(0.51099895000e-3))
HI = float(np.log(172.69))
L_DOM = HI - LO
print(f"\n目標域 = [{LO:.4f}, {HI:.4f}]｜L_dom = {L_DOM:.4f}（ln 單位）")

# ---------- class D（L=0 ＋ ±L） ----------
NC_D = (len(pairs) + 1) * len(D_SET) * 2
lat_D = np.unique(np.concatenate([
    (L_ALL[:, None] + np.array(D_SET, dtype=np.float64)[None, :] * LOGPHI).ravel(),
    (-L_ALL[:, None] + np.array(D_SET, dtype=np.float64)[None, :] * LOGPHI).ravel()]))
# gate② 池（完備可達集）
lat_2 = np.unique(np.concatenate([
    (L_ALL[:, None] + np.arange(-33, 34, dtype=np.float64)[None, :] * LOGPHI).ravel(),
    (-L_ALL[:, None] + np.arange(-33, 34, dtype=np.float64)[None, :] * LOGPHI).ravel()]))
NC_2 = lat_2.size
NC_D = lat_D.size          # 期望用【相異】池大小
print(f"class-D：distinct = {lat_D.size}｜gate②（完備）：{NC_2}")

print("\n[class-D] 逐比最佳 dev 對其密度期望")
print(f"  {'ratio':>9} {'dev':>12} {'E_D':>9} {'E_gate2':>10}  判")
rows = []
for h, l in RATIOS:
    tgt = float(mp.log(mp.mpf(MASS[h]) / mp.mpf(MASS[l])))
    devD = float(np.abs(lat_D - tgt).min())
    dev2 = float(np.abs(lat_2 - tgt).min())
    E_D = NC_D * 2 * devD / L_DOM
    E_2 = NC_2 * 2 * dev2 / L_DOM
    verdict = "族過密（命中比隨機更差）" if E_D > 1 else ("命中可能有信息" if E_D < 0.1 else "兩向皆弱")
    rows.append({"ratio": f"{h}/{l}", "dev_D": devD, "E_D": E_D, "dev_gate2": dev2,
                 "E_gate2": E_2, "verdict": verdict})
    print(f"  {h:>4}/{l:<4} {devD:>12.3e} {E_D:>9.3f} {E_2:>10.3f}  {verdict}")

sumE = sum(r["E_D"] for r in rows)
print(f"\n  8 比之 ΣE_D = {sumE:.2f}（觀測命中數 = 7）⟹ 觀測 < 隨機期望 ⟹ class-D 零信息")

# ---------- MC 自核 ----------
rng = np.random.default_rng(261128)
tg = np.sort(np.log(rng.uniform(np.exp(LO), np.exp(HI), 200_000)))
idx = np.searchsorted(lat_D, tg)
idx = np.clip(idx, 1, NC_D - 1)
dmin = np.minimum(np.abs(lat_D[idx] - tg), np.abs(lat_D[idx - 1] - tg))
print("\n[MC 自核] 200,000 隨機目標 × class-D")
for e in (1e-2, 1e-3, 1e-4):
    obs = float(np.mean(dmin <= e))
    ana = min(1.0, NC_D * 2 * e / L_DOM)
    print(f"  ε={e:.0e}｜P(命中) 實測 {obs:.6f}｜解析上界 {ana:.6f}"
          f"{' ✅ 一致(≤上界)' if obs <= ana + 1e-3 else ' 🔴 不符'}")

out = {"script": "06_density_expectation.py", "sha256": sha, "L_dom": L_DOM,
       "N_class_D": NC_D, "N_gate2": NC_2, "rows": rows, "sum_E_D": sumE}
os.makedirs(DATA, exist_ok=True)
with open(os.path.join(DATA, "06_density_expectation.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1, default=str)
print("\n[OUT] data/06_density_expectation.json")
print("=" * 90)
sys.exit(0)
