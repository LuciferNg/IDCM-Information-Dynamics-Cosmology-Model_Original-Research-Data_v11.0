#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""12 — MX6 第三因子：EQ 集合之相異值數 E(m)（＋與 distinct δ 之關係）

定義：EQ = 五模態和（44 值可重複）之 1,712,304 個值；E(m) = 其【相異】值個數。
計法：float64 求和 → round(1e−9) → unique（安全理由：M14 §19.4 量得相異 EQ 最小距 1.718e−8 ≫ 1e−9；
      float64 求和誤差 ~1e−15）。本量作【解釋變量】，不作判定量。
判準（跑前寫死）：
  G1 m=90 之 E 應與 M14 §19.4 之 815,171 一致（±0 期望；若差 ⟹ 計法不可用）
  G2 C_pairs = 0 之鏈 E 與 C_pairs > 0 之鏈 E 之最小／最大關係（描述）
  G3 δ 對 E 之 Spearman（精確秩）
"""
import itertools
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "data")
PRED = json.load(open(os.path.join(OUT, "07A_structural_predictors.json"), encoding="utf-8"))["table"]
B08 = json.load(open(os.path.join(OUT, "08_blind_test.json"), encoding="utf-8"))
B10 = json.load(open(os.path.join(OUT, "10_czero_extension.json"), encoding="utf-8"))

DELTA = {45: 20, 60: 18, 88: 28, 90: 22, 176: 44, 180: 42}
for m, r in B08["new"].items():
    DELTA[int(m)] = r["distinct"]
for m, r in B10["new"].items():
    DELTA[int(m)] = r["distinct"]

M14_EQ90 = 815_171
N_MODES, K = 44, 5
COMBOS = np.array(list(itertools.combinations_with_replacement(range(N_MODES), K)), dtype=np.int32)


def eq_distinct(m):
    g = np.array([4.0 * np.sin(np.pi * n / m) ** 2 for n in range(1, N_MODES + 1)], dtype=np.float64)
    sums = g[COMBOS].sum(axis=1)
    rounded = np.round(sums, 9)
    vals = np.unique(rounded)
    gaps = np.diff(vals)
    gaps = gaps[gaps > 0]
    return int(vals.size), float(gaps.min()) if gaps.size else 0.0, float(sums.size)


print("=" * 78)
print("M32/12 — 第三因子：相異 EQ 值數 E(m)（1,712,304 個五模態和）")
print("=" * 78)
res = {"table": {}, "gates": []}
fail = 0
chain = sorted(DELTA)
for m in chain:
    E, gmin, tot = eq_distinct(m)
    res["table"][str(m)] = {"E": E, "min_gap": gmin, "n_eq": int(tot),
                            "dim": PRED[str(m)]["dim"], "C_pairs": PRED[str(m)]["C_pairs"],
                            "delta": DELTA[m]}
    print(f"  m = {m:<4} dim {PRED[str(m)]['dim']:<3} C {PRED[str(m)]['C_pairs']:<3} "
          f"⟹ E = {E:>9,}  （相異率 {E / tot:.4f}；最小相異距 {gmin:.3e}）｜δ = {DELTA[m]}")


def gate(name, cond, detail=""):
    global fail
    if not cond:
        fail += 1
    res["gates"].append({"name": name, "pass": bool(cond), "detail": detail})
    print(("  [PASS] " if cond else "  [FAIL] ") + name + (f"  {detail}" if detail else ""))


gate("G1 m=90 之 E 複現 M14 §19.4 815,171", res["table"]["90"]["E"] == M14_EQ90,
     f"got={res['table']['90']['E']:,} want={M14_EQ90:,}")

zero = [m for m in chain if PRED[str(m)]["C_pairs"] == 0]
pos = [m for m in chain if PRED[str(m)]["C_pairs"] > 0]
print("-" * 78)
print(f"  C=0 鏈（{len(zero)}）之 E：")
for m in zero:
    print(f"    m {m:<4} E {res['table'][str(m)]['E']:>9,}  δ {DELTA[m]}")
print(f"  C>0 鏈（{len(pos)}）之 E 範圍：{min(res['table'][str(m)]['E'] for m in pos):,}"
      f" – {max(res['table'][str(m)]['E'] for m in pos):,}")
gate("G2 C=0 之鏈 E 全高於 C>0 之鏈（描述性）",
     min(res["table"][str(m)]["E"] for m in zero) >
     max(res["table"][str(m)]["E"] for m in pos),
     f"C0 min {min(res['table'][str(m)]['E'] for m in zero):,} > "
     f"C>0 max {max(res['table'][str(m)]['E'] for m in pos):,}")

# G3：δ 對 E 之 Spearman（精確秩）
from fractions import Fraction


def avg_ranks(vals):
    order = sorted(range(len(vals)), key=lambda i: vals[i])
    ranks = [Fraction(0)] * len(vals)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and vals[order[j + 1]] == vals[order[i]]:
            j += 1
        r = Fraction(i + j + 2, 2)
        for k in range(i, j + 1):
            ranks[order[k]] = r
        i = j + 1
    return ranks


def spearman(a, b):
    import mpmath as mp
    mp.mp.dps = 40
    xs, ys = avg_ranks(a), avg_ranks(b)
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    dx = sum((x - mx) ** 2 for x in xs)
    dy = sum((y - my) ** 2 for y in ys)
    f = lambda q: mp.mpf(q.numerator) / mp.mpf(q.denominator)
    return f(num) / mp.sqrt(f(dx) * f(dy))


rho_E = spearman([res["table"][str(m)]["E"] for m in chain], [DELTA[m] for m in chain])
rho_C = spearman([-PRED[str(m)]["C_pairs"] for m in chain], [DELTA[m] for m in chain])
rho_dim = spearman([PRED[str(m)]["dim"] for m in chain], [DELTA[m] for m in chain])
print("-" * 78)
print(f"  ρ(δ, E)      = {float(rho_E):+.4f}")
print(f"  ρ(δ, −C)     = {float(rho_C):+.4f}")
print(f"  ρ(δ, dim)    = {float(rho_dim):+.4f}")
gate("G3 報告三個候選變量之排序相關", True,
     f"E {float(rho_E):+.3f}｜−C {float(rho_C):+.3f}｜dim {float(rho_dim):+.3f}")

res["rho"] = {"E": str(rho_E), "negC": str(rho_C), "dim": str(rho_dim)}
res["gate_fail"] = fail
with open(os.path.join(OUT, "12_eq_collision_count.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  data/12_eq_collision_count.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
