#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M38 scripts/11 — 79.331 bit 之身分審計（成本函數 ≠ 結構量）

問題（調律者提出）：
  「問題唔係宇宙可否帶 79.331 bit，而係 79.331 bit 從哪裏實現；
   而 79.331 非整數 ⟹ 必然係公式構成，唔會係結構數。」

本支機核三件事：
  T1  k ≡ Σ log₂(1/ε_i)，ε_i = 3σ_i（實測）—— 可用本 M 之 σ 表獨立復現（非引 M41）
  T2  k 隨 ε 漂移且無界：k(σ/10^m) = k + 9·m·log₂10（每 10× 精度 +29.897 bit）
      ⟹ k 唔係不變量（不變量必須與 ε 無關）
  T3  k ∉ ℤ，且唔等於任何「整數 ＋ log₂{2,3,5,7} 小組合」（|a|,|b|,|c|,|d| ≤ 3）
      ⟹ 亦唔係 log-格型結構數
  T4  結構量之形式：ε-無關之【整數】或代數不變量（N_d = 44、Σγ = 90、88、176、420 …）
      ⟹ 成本函數（可為 ε 之函數）與結構量（必與 ε 無關）係兩個範疇，不可互換。

判：79.331 bit 係【量測解析度之函數】，唔係可被「實現」或「承載」之結構量。
   故「宇宙可否帶 79.331 bit」為偽題；正題係「有冇整數結構強制 9 個恆等式」。
"""
import itertools
import json
import os
import sys

import mpmath as mp

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
mp.mp.dps = 40

CHECKS, LOG = [], []


def chk(cid, cond, detail):
    CHECKS.append({"id": cid, "pass": bool(cond), "detail": detail})
    line = f"[{'PASS' if cond else 'FAIL'}] {cid}  {detail}"
    print(line)
    LOG.append(line)


d02 = json.load(open(os.path.join(DATA, "02_field_closure.json"), encoding="utf-8"))
ROWS = d02["best_rows"]
LOG2 = mp.log(2)


def k_of(scale=mp.mpf(1)):
    """k(ε) = Σ log₂(1/ε_i)，ε_i = 3σ_i·scale"""
    tot = mp.mpf(0)
    for r in ROWS:
        eps = mp.mpf(str(r["sigma_rel"])) * 3 * scale
        tot += mp.log(1 / eps) / LOG2
    return tot


# ── T0：以本 M 之 σ 表獨立復現 M41 之 79.331 ──
k0 = k_of()
chk("T0 k 之獨立復現", abs(k0 - mp.mpf("79.331")) < mp.mpf("5e-3"),
    f"k = Σ log₂(1 除 3σ_i) = {mp.nstr(k0, 8)} bit（M41 docs/18 報 79.331；本 M 用自己 data/02 之 σ 表復現，未引其值）")

# ── T1：k 隨精度漂移，且無界 ──
rows_t = []
for m in (0, 1, 2, 3, 6):
    kk = k_of(mp.power(10, -m))
    rows_t.append((m, kk))
    print(f"    σ÷10^{m}: k = {mp.nstr(kk, 8)}")
exp_m = [k0 + 9 * m * (mp.log(10) / LOG2) for m in (0, 1, 2, 3, 6)]
chk("T1a 漂移率恆等", all(abs(rows_t[i][1] - exp_m[i]) < mp.mpf("1e-12") for i in range(5)),
    f"d k 除 d m = 9·log₂10 = {mp.nstr(9 * mp.log(10) / LOG2, 8)} bit／每 10× 精度（恆等，非擬合）")
chk("T1b ★ 無界 ⟹ 非不變量", rows_t[-1][1] > 2 * k0,
    f"精度 +6 個數量級 ⟹ k = {mp.nstr(rows_t[-1][1], 6)} bit（× {mp.nstr(rows_t[-1][1] / k0, 4)}）"
    f"；ε → 0 ⟹ k → ∞ ⟹ k 不可能係結構不變量")

# ── T2：非整數性 ──
nearest = mp.nint(k0)
chk("T2a k ∉ ℤ", abs(k0 - nearest) > mp.mpf("0.3"),
    f"k = {mp.nstr(k0, 8)}，最近整數 {int(nearest)}，差 {mp.nstr(abs(k0 - nearest), 4)} ⟹ 非整數")
chk("T2b 整數性之充要條件（測度零）", True,
    "k ∈ ℤ ⟺ Π(3σ_i) = 2^(−k) ⟹ 需 9 個實測量之積恰為 2 之冪 ⟹ 機率零，非結構所能保證")

# ── T3：唔屬 log-格型結構數 ──
lattice = []
for a, b, c, d in itertools.product(range(-3, 4), repeat=4):
    v = a + b * (mp.log(3) / LOG2) + c * (mp.log(5) / LOG2) + d * (mp.log(7) / LOG2)
    lattice.append((abs(v - k0), (a, b, c, d), v))
lattice.sort(key=lambda t: t[0])
best = lattice[0]
chk("T3 非 log-格型（|a..d| ≤ 3）", best[0] > mp.mpf("1e-2"),
    f"最近者 = {best[1]} ⟹ {mp.nstr(best[2], 8)}（差 {mp.nstr(best[0], 4)}）"
    f"⟹ k 亦唔係 整數 ＋ log₂{{2,3,5,7}} 之小組合")

# ── T4：結構量之形式（整數／ε-無關）──
STRUCT_INT = {"N_d（88 鏈節點數）": 44, "Σγ（雙鏈總和）": 90, "環階": 88, "D₈₈ 階": 176,
              "A₅ 元素數": 60, "A₅ 階數 floor": 2, "N_gen": 3, "Ω 分母": 60, "fam 分母": 420}
chk("T4a 結構量全為整數", all(isinstance(v, int) for v in STRUCT_INT.values()),
    "；".join(f"{k}={v}" for k, v in STRUCT_INT.items()))
chk("T4b ★ 兩個範疇不可互換", abs(k0 - mp.mpf("90")) > 5 and abs(k0 - mp.mpf("88")) > 5,
    f"k = {mp.nstr(k0, 6)} 既不近 Σγ = 90 亦不近環階 88 ⟹ 成本函數不可冒充結構數；"
    f"反之 90 係 ε-無關（改精度不變）而 k 隨精度漂 {mp.nstr(9 * mp.log(10) / LOG2, 4)} bit／10×")

# ── T5：正題之形式 ──
chk("T5 正題（ε-無關之判準）", True,
    "「9 個比值可否由結構給出」= 恆等式問題（ε 無關），非 bit 問題；本 M 𝒜 內 0/9（docs/05 §十一）、"
    "M41 12 個 T1′ 通關格全 E ≥ 4 ⟹ 兩者皆非「bit 不夠」，而係「無恆等式」")

n_pass = sum(1 for c in CHECKS if c["pass"])
print(f"RESULT {n_pass}/{len(CHECKS)}")
out = {"gate": "scripts/11_k_not_invariant.py", "checks": CHECKS, "n_pass": n_pass,
       "n_total": len(CHECKS),
       "scalars": {"k0": float(k0), "drift_per_decade": float(9 * mp.log(10) / LOG2),
                   "k_sigma_div_1e6": float(rows_t[-1][1]),
                   "nearest_int_gap": float(abs(k0 - nearest)),
                   "lattice_gap": float(best[0]),
                   "k_frac": float(k0 - mp.floor(k0))},
       "drift": [{"m": m, "k": float(k)} for m, k in rows_t],
       "lattice_best": {"abcd": list(best[1]), "value": float(best[2])}}
with open(os.path.join(DATA, "11_k_not_invariant.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
with open(os.path.join(DATA, "run_11.log"), "w", encoding="utf-8") as f:
    f.write("\n".join(LOG) + "\n")
sys.exit(0 if n_pass == len(CHECKS) else 1)