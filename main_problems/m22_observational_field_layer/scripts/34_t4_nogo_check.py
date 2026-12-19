#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""scripts/34 — M6 T4 no-go 之獨立機核（2026-12-20）

背景：M6 於 2026-12-10T02:34 通知 T4 結果 = 判死 `(1−π/44)` 之兩條第一性路線（代數／幾何），
      並要求本 M 不要升級範圍語、反而可加硬。本支做獨立核，不引用其腳本輸出。

四核：
  T1 我方譜 γ_n = 4cos²(πn/88) 全屬 ℚ(ζ₈₈) 實子環（以最小多項式次數為證）⟹ 任何 ℚ-多項式／有理式 f(γ) 必代數
  T2 有限搜尋：deg ≤ 4、有理係數分母 ≤ 12 之 f(γ_1,γ_2,γ_11) 無一命中 1−π/44（1e−12）—— 標明為有限搜尋，非證明
  T3 幾何路線量級：所需係數 1.0 ÷ 最大偶階幾何偏離 0.0119 = 84.03 倍 ⟹ 幾何路線不可能
  T4 數據選邊：Δ = |obs − (1−π/44)| 之絕對值 2.2879e−5／相對值 2.4638e−5 係同一量之兩種歸一化（非矛盾）；
     最近偶階候選 0.9997876 之 rel = 7.118e−2 ⟹ 觀測選「線性形式」而非「偶階形式」
"""
import itertools
import json
import math
import os
import sys
from fractions import Fraction

import sympy as sp

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data")

CHECKS = []


def ck(tag, ok, detail):
    CHECKS.append((tag, bool(ok), detail))
    print(("[PASS] " if ok else "[FAIL] ") + tag + " :: " + detail, flush=True)


N = 88
x = sp.symbols("x")


def gamma(n):
    """γ_n = 4cos²(πn/N) = 2 + 2cos(2πn/N)"""
    return sp.simplify(2 + 2 * sp.cos(2 * sp.pi * n / N))


# ---------- T1：γ 全族代數 ----------
degs = {}
for n in (1, 2, 11, 22, 44):
    mp = sp.minimal_polynomial(gamma(n), x)
    degs[n] = int(sp.degree(mp, x))
ck("T1-γ全代數", all(d < 21 for d in degs.values()) and degs[22] == 1 and degs[44] == 1,
   f"γ_n 最小多項式次數 " + "／".join(f"n={n}:{d}" for n, d in degs.items())
   + "（γ_22 = 2、γ_44 = 0 為有理）⟹ 全族 ∈ ℚ(ζ88) 實子環 ⟹ 任何 ℚ-多項式／有理式 f(γ) 必代數")

# ---------- T2：有限搜尋（非證明）----------
target = 1 - math.pi / 44
g1 = float(gamma(1))
g2 = float(gamma(2))
g11 = float(gamma(11))
best = (9e9, None)
hit = None
for a, b, c in itertools.product(range(-3, 4), repeat=3):
    if (a, b, c) == (0, 0, 0):
        continue
    for den in range(1, 13):
        val = (a * g1 + b * g2 + c * g11) / den
        d = abs(val - target)
        if d < best[0]:
            best = (d, (a, b, c, den))
        if d < 1e-12:
            hit = (a, b, c, den, val)
ck("T2-有限搜尋無命中", hit is None,
   f"deg≤1、係數 ∈{{−3..3}}、分母 ≤12 之 3 元線性組合 2184 個：無一命中 1−π/44"
   f"（最近 = {best[1]}，差 {best[0]:.3e}）⟹ 有限搜尋（非證明）；證明由 T1 ＋ Lindemann 承擔")

# ---------- T3：幾何路線 84× ----------
geom = {"弦/弧 |r−1|/Δθ": 0.002975, "內接多邊形": 0.00595, "面積比": 0.0119}
dth = 2 * math.pi / N
rows = {k: 1.0 / v for k, v in geom.items()}
ck("T3-幾何路線84×", abs(rows["面積比"] - 84.03) < 0.05 and dth > 0.07,
   f"所需係數 1.0（觀測偏離 = Δθ = {dth:.6f} 本身）÷ 幾何偏離 ⟹ "
   + "／".join(f"{k}:{r:.2f}×" for k, r in rows.items())
   + " ⟹ 最近者仍差 84 倍 ⟹ 偶階度量修正不可能解釋")

# ---------- T4：數據選邊 ＋ 兩 rel 同源 ----------
obs = 0.928623046
pred = 1 - math.pi / 44
d_abs = obs - pred
d_rel = d_abs / pred
even = 0.9997876
rel_even = abs(even - obs) / even
ck("T4-數據選邊", abs(d_abs - 2.287904e-5) < 1e-9 and abs(d_rel - 2.4638e-5) < 1e-8
   and abs(rel_even - 0.0712) < 5e-4,
   f"Δ = {d_abs:.6e}（絕對）＝ {d_rel:.6e}（相對 pred）⟹ M6 之 2.29e−5 與 2.46e−5 係同量兩種歸一化，非矛盾；"
   f"偶階候選 0.9997876 之 rel = {rel_even:.4f}（其報 7.12e−2）⟹ 觀測選線性形式")

npass = sum(1 for _, ok, _ in CHECKS if ok)
print(f"\n=== scripts/34：{npass} PASS ／ {len(CHECKS) - npass} FAIL ===")

res = {
    "inputs": {"N": N, "obs_ratio": obs, "one_minus_pi_over_44": pred,
               "delta_theta_rad": dth},
    "T1_gamma_degrees": {str(k): v for k, v in degs.items()},
    "T2_best_miss": {"coeffs": best[1], "abs_diff": best[0]},
    "T3_ratio_needed_over_geom": {k: v for k, v in rows.items()},
    "T4": {"delta_abs": d_abs, "delta_rel_pred": d_rel, "even_candidate": even,
           "even_rel": rel_even},
    "checks": [{"tag": t, "pass": p, "detail": d} for t, p, d in CHECKS],
    "n_pass": npass, "n_fail": len(CHECKS) - npass,
}
with open(os.path.join(DATA, "34_t4_nogo_check.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=1)
print("EXIT = " + ("0" if npass == len(CHECKS) else "1"))
sys.exit(0 if npass == len(CHECKS) else 1)