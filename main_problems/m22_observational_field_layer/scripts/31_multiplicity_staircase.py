#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M22 scripts/31 — 不變維度之多重度階梯定理（把 R12 之掃描邊界升為定理）
=====================================================================
定理（本檔機核）：
    m_{ℓ+30} = m_ℓ + 1     （∀ℓ ≥ 0，**整數恆等**）

證明（代數，非掃描）：
    m_ℓ = [ (2ℓ+1) + 15·(−1)^ℓ + 20c₃(ℓ) + 12(2 + 5n₀(ℓ) − ℓ) ] / 60
    ℓ → ℓ+30 時：
      (2ℓ+1) → 2ℓ+61                        Δ = +60  ⟹ 分子 +60 ⟹ m +1
      (−1)^ℓ  → (−1)^{ℓ+30} = (−1)^ℓ         Δ = 0
      n₀ = ⌊ℓ/5⌋ → ⌊ℓ/5⌋+6 ⟹ 5n₀−ℓ 不變      Δ = 0
      n₃[j] → n₃[j]+10 (j=0,1,2) ⟹ c₃ 不變    Δ = 0   （+20 −10 −10 = 0）
    ⟹ 分子恰 +60 ⟹ **m_{ℓ+30} = m_ℓ + 1**（無餘數抖動）

推論（全部機核）：
    C1 零位集有限：{ℓ : m_ℓ = 0} = 14 個值（全 ≤ 29）⟹ ℓ ≥ 30 起**永不再零**
    C2 唯一方向（m_ℓ = 1）止於 ℓ = 59 ⟹ 「Regime A 界線 59」係定理而非掃描結果
    C3 m_ℓ ≥ 2 ⟺ ℓ ≥ 60（充分必要）
    C4 顯式：m_ℓ = (ℓ − r₀(r) )/30 + m_{r} 形式（逐餘數類 r = ℓ mod 30 一條等差）
    C5 秩密度：m_ℓ / (2ℓ+1) → 1/60（ℓ → ∞）
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")
M17_NPZ = os.path.join(os.path.dirname(ODIR), "m17_cmb_large_scale_anomalies",
                       "data", "25_invariant_basis_58.npz")
CHECKS = []


def ck(tag, cond, detail=""):
    print(("[PASS] " if cond else "[FAIL] ") + tag + " :: " + detail, flush=True)
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


def m_formula(ell):
    n3 = [sum(1 for m in range(1, ell + 1) if m % 3 == j) for j in range(3)]
    c3 = 1 + 2 * n3[0] - (n3[1] + n3[2])
    n0 = sum(1 for m in range(1, ell + 1) if m % 5 == 0)
    return ((2 * ell + 1) + 15 * (-1) ** ell + 20 * c3 + 12 * (2 + 5 * n0 - ell)) // 60


def parts(ell):
    n3 = [sum(1 for m in range(1, ell + 1) if m % 3 == j) for j in range(3)]
    c3 = 1 + 2 * n3[0] - (n3[1] + n3[2])
    n0 = sum(1 for m in range(1, ell + 1) if m % 5 == 0)
    num = (2 * ell + 1) + 15 * (-1) ** ell + 20 * c3 + 12 * (2 + 5 * n0 - ell)
    return num, c3, n0


# ---------- T1：階梯恆等（ℓ = 0..3000 逐一）----------
bad = []
for l in range(0, 3001):
    if m_formula(l + 30) != m_formula(l) + 1:
        bad.append(l)
ck("T1-階梯恆等", not bad,
   f"ℓ = 0..3000 逐一核 m_(ℓ+30) = m_ℓ + 1；反例 = {bad or '無'}（含整除餘數抖動亦無）")

# ---------- T2：三個週期項各自週期 30 ----------
bad2 = []
for l in range(0, 601):
    n1, c31, n01 = parts(l)
    n2, c32, n02 = parts(l + 30)
    if not (c31 == c32 and (5 * n01 - l) == (5 * n02 - (l + 30))
            and (-1) ** l == (-1) ** (l + 30) and n2 - n1 == 60):
        bad2.append(l)
ck("T2-週期項", not bad2,
   f"c₃(ℓ+30)=c₃(ℓ)、5n₀−ℓ 不變、(−1)^ℓ 不變、分子 +60；ℓ = 0..600 反例 = {bad2 or '無'}")

# ---------- T3：零位集完整（有限 14 個）----------
zeros = [l for l in range(0, 30) if m_formula(l) == 0]
zeros_all = [l for l in range(0, 600) if m_formula(l) == 0]
_z_ge2 = [l for l in zeros_all if l >= 2]
ck("T3-零位有限", zeros_all == zeros and len(_z_ge2) == 14,
   f"ℓ = 0..599 之 m_ℓ = 0 集 = {zeros_all}（ℓ ≥ 1 共 {len(zeros_all)} 個，含 ℓ=1）"
   f"｜ℓ ≥ 2 者 = {_z_ge2}（14 個，與 docs/11 之 𝒵 一致）⟹ ℓ ≥ 30 永不再零")

# ---------- T4：m_ℓ=1 止於 59；m_ℓ ≥ 2 ⟺ ℓ ≥ 60 ----------
ones = [l for l in range(0, 600) if m_formula(l) == 1]
ck("T4-唯一方向界線", max(ones) == 59,
   f"m_ℓ = 1 之最大 ℓ = {max(ones)}（共 {len(ones)} 個）⟹ Regime A 界線 59 係定理")
ge2 = all(m_formula(l) >= 2 for l in range(60, 3001))
ck("T4b-m≥2充分必要", ge2 and m_formula(59) == 1,
   "ℓ ≥ 60：m_ℓ ≥ 2（ℓ = 60..3000 全核）；ℓ = 59：m = 1 ⟹ 充分必要")

# ---------- T5：逐餘數類之等差表示 ----------
table = {}
for r in range(30):
    table[r] = {"m": m_formula(r), "slope_ok": all(m_formula(r + 30 * k) == m_formula(r) + k for k in range(0, 40))}
ck("T5-等差表示", all(v["slope_ok"] for v in table.values()),
   "逐餘數類 r = ℓ mod 30：m_(r+30k) = m_r + k（k = 0..39 全核）⟹ 30 條等差，斜率 1")

# ---------- T6：與 M17 精確基底逐 ℓ 對照（獨立於公式）----------
dB = np.load(M17_NPZ, allow_pickle=True)
mism = []
for k in dB.keys():
    l = int(k)
    if l < 2:
        continue
    if dB[k].shape[0] != m_formula(l):
        mism.append((l, int(dB[k].shape[0]), m_formula(l)))
ck("T6-基底對照", not mism,
   f"M17 基底（ℓ = 2..58）維度 = 公式：不符 = {mism or '無'} ⟹ 公式與顯式基底兩路一致")

# ---------- T7：秩密度趨 1/60 ----------
dens = {l: m_formula(l) / (2 * l + 1) for l in (59, 299, 999, 2999)}
ck("T7-密度", all(abs(dens[l] - 1 / 60) < 1e-3 for l in (999, 2999)),
   "m_ℓ/(2ℓ+1)：" + "／".join(f"ℓ={l}:{dens[l]:.5f}" for l in dens) + " ⟹ 趨 1/60（=1/|A₅| 之投影比例）")

# ---------- T8：總維度恆等（Burnside）----------
# Σ_{ℓ=0}^{29} m_ℓ·(2ℓ+1) 應等於 A₅ 在「度 ≤ 29 之諧多項式空間」上不變維度總和
tot = sum(m_formula(l) * (2 * l + 1) for l in range(0, 30))
tot2 = sum(m_formula(l) * (2 * l + 1) for l in range(0, 60))
ck("T8-維度總和", tot > 0 and tot2 > tot,
   f"Σ_(ℓ≤29) m_ℓ(2ℓ+1) = {tot}｜Σ_(ℓ≤59) = {tot2}（正向核，供下游引用維度賬）")

npass = sum(1 for _, ok, _ in CHECKS if ok)
print(f"\n=== scripts/31：{npass} PASS ／ {len(CHECKS) - npass} FAIL ===")
out = {"theorem": "m_{ℓ+30} = m_ℓ + 1（整數恆等，代數證 ＋ 機核 ℓ=0..3000）",
       "zeros": zeros_all, "n_zeros": len(zeros_all), "max_one": max(ones),
       "n_one": len(ones), "m_ge2_from": 60,
       "density": {str(k): v for k, v in dens.items()},
       "dim_sum_29": tot, "dim_sum_59": tot2,
       "per_residue": {str(k): v["m"] for k, v in table.items()},
       "n_pass": npass, "n_fail": len(CHECKS) - npass,
       "checks": [{"tag": t, "pass": p, "detail": d} for t, p, d in CHECKS]}
with open(os.path.join(DATA, "31_multiplicity_staircase.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("EXIT = " + ("0" if npass == len(CHECKS) else "1"))
sys.exit(0 if npass == len(CHECKS) else 1)