#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""93 — CU12：argmin 組成剖析（f1 / x / N₁）。凍結 docs/129"""
import json
import os
import sys
from statistics import median

import mpmath as mp

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib_full as F

mp.mp.dps = 40
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "data")
CHAIN = [88, 90, 91, 105, 120, 176, 180, 210, 240]


def gam(k, m):
    return 2 - 2 * mp.cos(2 * mp.pi * k / m)


def gam_inv(y, m):
    if y <= 0:
        return mp.mpf(0)
    return (m / (2 * mp.pi)) * mp.acos(1 - y / 2)


def spearman(a, b):
    n = len(a)
    ra = {v: i for i, v in enumerate(sorted(range(n), key=lambda i: a[i]))}
    rb = {v: i for i, v in enumerate(sorted(range(n), key=lambda i: b[i]))}
    d2 = sum((ra[i] - rb[i]) ** 2 for i in range(n))
    return 1 - 6 * d2 / (n * (n * n - 1))


print("=" * 84)
print("M32/93 — CU12：argmin 組成剖析")
print("=" * 84)
allx, allf1 = [], []
res = {}
for m in CHAIN:
    n, _deltas, argmins, sec = F.delta_argmins(m)
    xs, f1s, n1s, dpred, rho = [], [], [], [], []
    for k in range(1, n + 1):
        idx = sorted((int(t) + 1 for t in argmins[k - 1]), reverse=True)
        gs = [gam(i, m) for i in idx]
        S = sum(gs)
        tn = gam(k, m)
        xs.append(float(idx[0] / k))
        f1s.append(float(gs[0] / S))
        n1s.append(sum(1 for g in gs if g >= mp.mpf("0.1") * tn))
        dpred.append(abs(idx[0] / k - float(gam_inv(gs[0], m) / k)))
        rho.append(float(S / tn))
    allx += xs
    allf1 += f1s
    res[str(m)] = {"S": n, "sec": sec,
                   "x_med": median(xs), "x_mean": sum(xs) / len(xs),
                   "f1_med": median(f1s), "f1_mean": sum(f1s) / len(f1s),
                   "N1_med": median(n1s), "rho_med": median(rho),
                   "spearman": spearman(xs, f1s),
                   "fracA": sum(1 for v in f1s if v >= 0.8) / len(f1s),
                   "fracB": sum(1 for v in f1s if v <= 0.35) / len(f1s),
                   "d_pred_med": median(dpred)}
    r = res[str(m)]
    print(f"  m={m:<4} S {n:<4} x_med {r['x_med']:.4f}｜f1_med {r['f1_med']:.4f}"
          f"｜N₁ {r['N1_med']:.0f}｜ρ {r['rho_med']:.6f}"
          f"｜ρ_s {r['spearman']:+.3f}｜A {r['fracA']:.2f} B {r['fracB']:.2f}"
          f"｜|x−x_pred| {r['d_pred_med']:.4f}")

med_x = median(allx)
med_f1 = median(allf1)
sp_all = spearman(allx, allf1)
fracA_all = sum(1 for v in allf1 if v >= 0.8) / len(allf1)
fracB_all = sum(1 for v in allf1 if v <= 0.35) / len(allf1)
print(f"\n  合併（{len(allx)} 點）：x_med {med_x:.4f}｜f1_med {med_f1:.4f}"
      f"｜ρ_s {sp_all:+.3f}｜A {fracA_all:.3f}｜B {fracB_all:.3f}")
print(f"  端點參考：5^-1/2 = {float(mp.mpf(5) ** mp.mpf('-0.5')):.4f}"
      f"｜5^-1/4 = {float(mp.mpf(5) ** mp.mpf('-0.25')):.4f}｜2/3 = 0.6667｜1 = 1")

fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    tag = "[PASS] " if cond else ("[FAIL] " if kind == "machine" else "[預言否] ")
    print("  " + tag + name + (f"  {detail}" if detail else ""))


gate("M1 九鏈齊", len(res) == len(CHAIN), str(len(res)))
gate("P1 median x ∈ [0.64,0.69]", 0.64 <= med_x <= 0.69, f"{med_x:.4f}", kind="prediction")
gate("P2 median f1 ∈ [0.55,0.75]", 0.55 <= med_f1 <= 0.75, f"{med_f1:.4f}", kind="prediction")
gate("P3 Spearman(x,f1) > 0.7", sp_all > 0.7, f"{sp_all:+.3f}", kind="prediction")
gate("P4 型 A（f1≥0.8）≤ 0.25", fracA_all <= 0.25, f"{fracA_all:.3f}", kind="prediction")
gate("P5 型 B（f1≤0.35）≤ 0.15", fracB_all <= 0.15, f"{fracB_all:.3f}", kind="prediction")
gate("P6 median |x − x_pred(f1)| ≤ 0.05",
     all(v["d_pred_med"] <= 0.05 for v in res.values()),
     str({k: round(v["d_pred_med"], 4) for k, v in res.items()}), kind="prediction")

res["agg"] = {"n_pts": len(allx), "x_med": med_x, "f1_med": med_f1,
              "spearman": sp_all, "fracA": fracA_all, "fracB": fracB_all, "fail": fail}
with open(os.path.join(OUT, "93_cu12_profile.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  FAIL = {fail}")
sys.exit(1 if fail else 0)