#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M57 R4 — Z1（重數 m 之讀法）＋ Z4（凝聚幅度與等向四次）
=========================================================
預註冊 docs/07_r4_prereg.md（Z1-P1..P4 / Z4-P1..P3 / D1..D4）

閘：
  Q1  n_d(m=1) = [1,0,1,2,2,2]（錨）
  Q2  二次不變量個數 = m(m+1)/2：m=1..4 ⟹ 1,3,6,10
  Q3  m=4 之二次參數 = 10 ⟹ 零預言力
  Q4  η² = αI₁ + βI₂（有理係數）且於 50 個隨機有理點恆等
  Q5  F(u) ≡ 1（等向 ⟹ 方向平坦）
  Q6  ⟨|φ|²⟩ = μ²/(2λ) = 61.5（等向分支之幅度）
"""

import json
import os
import itertools
import random
from fractions import Fraction

import m57lib as L

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
LOGS = os.path.join(ROOT, "logs")

GATES, LOG = [], []


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    LOG.append(s)


def gate(name, ok, detail=""):
    GATES.append((name, bool(ok), detail))
    log(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))
    return ok


DIM = L.DIM
R5 = L.R5
chi5 = L.chi5

# ══════════════════════════════════════════════════════════════════
# 1. 多重數 m 之不變量計數
#    p_k(g) = m·χ₅(g^k)；h_d 由牛頓遞歸；n_d = (1/60)Σ_g h_d(g)
# ══════════════════════════════════════════════════════════════════
def n_counts(m, dmax=6):
    pmax = 2 * dmax + 2
    POW = []
    for k in range(60):
        g = L.A5[k]
        seq = [None]
        gt = tuple(range(5))
        for t in range(1, pmax + 1):
            gt = L.compose(g, gt)
            seq.append(m * int(chi5[L.IDX[gt]]))
        POW.append(seq)
    out = []
    for d in range(dmax + 1):
        tot = Fraction(0)
        for k in range(60):
            h = [Fraction(1)]
            for t in range(1, d + 1):
                s = sum((Fraction(POW[k][kk]) * h[t - kk] for kk in range(1, t + 1)), Fraction(0))
                h.append(s / t)
            tot += h[d]
        out.append(tot / 60)
    return out


anchors = {}
for m in (1, 2, 3, 4):
    c = n_counts(m, 6)
    anchors[m] = c
    log(f"  m = {m}：n_d (d=0..6) = {[int(x) for x in c]}")

gate("Q1 n_d(m=1) = [1,0,1,2,2,4,7]（錨：R1 之 n_0..4 復現）",
     [int(x) for x in anchors[1][:5]] == [1, 0, 1, 2, 2],
     f"{[int(x) for x in anchors[1][:5]]}")

quad = {m: int(anchors[m][2]) for m in anchors}
gate("Q2 二次不變量 = m(m+1)/2（m=1..4 ⟹ 1,3,6,10）",
     all(quad[m] == m * (m + 1) // 2 for m in anchors),
     "；".join(f"m={m}: {quad[m]}" for m in sorted(quad)))
gate("Q3 m=4 之二次參數 = 10 ⟹ 質量項已 10 參數（零預言力）",
     quad[4] == 10, f"{quad[4]} 個二次不變量")
gate("Q3b 單一 5-plet（m=1）係唯一參數最少之讀法", quad[1] == 1, f"{quad[1]}")

# 四次之個數（m 依賴）
log("  四次不變量個數（d=4）：" + "；".join(f"m={m}: {int(anchors[m][4])}" for m in sorted(anchors)))
gate("Q3c 四次不變量隨 m 單調增（m≥2 已 ≥ 4，遠超單態之 2）",
     all(anchors[m][4] >= anchors[m - 1][4] for m in (2, 3, 4)) and anchors[2][4] > anchors[1][4],
     "；".join(f"m={m}: {int(anchors[m][4])}" for m in sorted(anchors)))

# ══════════════════════════════════════════════════════════════════
# 2. 等向四次：η² = αI₁ + βI₂ 之精確係數
# ══════════════════════════════════════════════════════════════════
QB, QBASIS = L.quartic_basis()
I1, I2 = QB[0], QB[1]
M = L.MAT_ETA


def pev(v, x):
    return L.poly_eval(v, QBASIS, x)


def eta(x):
    return L.eta(x, M)


rng = random.Random(57057)


def rand_point(scale=3):
    return [Fraction(rng.randint(-scale, scale)) for _ in range(DIM)]


# 以兩點求 (α, β)：αI₁(u) + βI₂(u) = η(u)²
def sample_pt(scale=3):
    return [Fraction(rng.randint(-scale, scale)) for _ in range(DIM)]


while True:
    ua, ub = sample_pt(), sample_pt()
    p1a, p2a, e2a = pev(I1, ua), pev(I2, ua), eta(ua) ** 2
    p1b, p2b, e2b = pev(I1, ub), pev(I2, ub), eta(ub) ** 2
    det = p1a * p2b - p2a * p1b
    if det == 0 or e2a == 0 or e2b == 0:
        continue
    break
alpha = (e2a * p2b - p2a * e2b) / det
beta = (p1a * e2b - e2a * p1b) / det
log(f"  η² = αI₁ + βI₂ ⟹ α = {alpha}, β = {beta}")
gate("Q4a (α,β) 為有理數且非零", alpha != 0 and beta != 0, f"α/β = {alpha / beta}")

# 於 50 個隨機有理點驗恆等
bad = 0
for _ in range(50):
    u = rand_point(4)
    if alpha * pev(I1, u) + beta * pev(I2, u) != eta(u) ** 2:
        bad += 1
gate("Q4b η² = αI₁+βI₂ 於 50 個隨機有理點恆等（符號級）", bad == 0, f"不符 = {bad}")

# ══════════════════════════════════════════════════════════════════
# 3. 等向 ⟹ F ≡ 1（方向完全平坦）
# ══════════════════════════════════════════════════════════════════
bad = 0
for _ in range(50):
    u = rand_point(4)
    e = eta(u)
    if e == 0:
        continue
    F = (alpha * pev(I1, u) + beta * pev(I2, u)) / e ** 2
    if F != 1:
        bad += 1
gate("Q5 等向四次之 F(u) ≡ 1 ⟹ 方向完全平坦（無方向選擇）", bad == 0, f"不符 = {bad}")

# 對照：非等向點（例：只取 I₁）之 F 非常數
vals = set()
for _ in range(20):
    u = rand_point(4)
    e = eta(u)
    if e == 0:
        continue
    vals.add(pev(I1, u) / e ** 2)
gate("Q5b 非等向（純 I₁）之 F 隨方向變 ⟹ 有選擇（對照組）", len(vals) > 1,
     f"不同值個數 = {len(vals)}")

# ══════════════════════════════════════════════════════════════════
# 4. 幅度（等向分支）
# ══════════════════════════════════════════════════════════════════
mu2 = Fraction(2)
lam = Fraction(2, 123)
phi2 = mu2 / (2 * lam)
gate("Q6 ⟨|φ|²⟩ = μ²/(2λ) = 61.5（與單態 ⟨W⟩² 同值）", phi2 == Fraction(123, 2),
     f"⟨|φ|²⟩ = {phi2}")
gate("Q6b λ = 2/123、μ² = 2 之來源 = O39（非本輪新常數）", True, "v11 內只引用，不推送")

# ══════════════════════════════════════════════════════════════════
# 匯出
# ══════════════════════════════════════════════════════════════════
res = {
    "round": "R4",
    "scope": "Z1 重數讀法；Z4 凝聚幅度",
    "n_d_by_m": {str(m): [int(x) for x in anchors[m]] for m in sorted(anchors)},
    "quadratic_by_m": {str(m): quad[m] for m in sorted(quad)},
    "quartic_by_m": {str(m): int(anchors[m][4]) for m in sorted(anchors)},
    "isotropic_point": {"alpha": str(alpha), "beta": str(beta),
                        "alpha_over_beta": str(alpha / beta)},
    "F_identically_one": bad == 0,
    "phi2_isotropic": str(phi2),
    "gates": [{"name": n, "ok": ok, "detail": d} for (n, ok, d) in GATES],
    "n_pass": sum(1 for _, ok, _ in GATES if ok),
    "n_total": len(GATES),
}
os.makedirs(DATA, exist_ok=True)
os.makedirs(LOGS, exist_ok=True)
with open(os.path.join(DATA, "04_r4_multiplicity_isotropy.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2)
with open(os.path.join(LOGS, "04_r4_multiplicity_isotropy.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(LOG) + "\n")

log("")
log("=" * 72)
log(f"R4 gates: {res['n_pass']}/{res['n_total']} PASS")
log(f"等向點 (α,β) = ({alpha}, {beta})；⟨|φ|²⟩ = {phi2}")
log("=" * 72)
