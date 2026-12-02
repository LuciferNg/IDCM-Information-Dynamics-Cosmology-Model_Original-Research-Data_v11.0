#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""56 — CK1 判別：固定窗（ε=10δ）下 m 方向冪律 vs 曲率（凍結 docs/68）"""
import json
import math
import os
import sys
from itertools import combinations_with_replacement

import mpmath as mp
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_full as F             # noqa: E402

mp.mp.dps = 50
OUT = os.path.join(HERE, "data")
CH = [60, 88, 120, 144, 180, 210, 240, 300]
FRACS = [0.25, 0.50, 0.75]
EPS_MULT = [3, 10, 30, 100]


def build_upto(m, n):
    vals = np.array([2.0 - 2.0 * np.cos(2.0 * np.pi * k / m) for k in range(1, n + 1)])
    i2 = np.array([(a, b) for a, b in combinations_with_replacement(range(n), 2)])
    s2 = np.sort(vals[i2[:, 0]] + vals[i2[:, 1]])
    i3 = np.array([(a, b, c) for a, b, c in combinations_with_replacement(range(n), 3)])
    s3 = np.sort(vals[i3[:, 0]] + vals[i3[:, 1]] + vals[i3[:, 2]])
    return vals, s2, s3


def count_within(target, eps, s2, s3):
    tot = 0
    for k in range(s2.size):
        lo = np.searchsorted(s3, target - eps - s2[k], side="left")
        hi = np.searchsorted(s3, target + eps - s2[k], side="right")
        tot += int(hi - lo)
    return tot


def lstsq(A, y):
    coef, *_ = np.linalg.lstsq(A, y, rcond=None)
    pred = A @ coef
    rss = float(((y - pred) ** 2).sum())
    return coef, rss


print("=" * 78)
print("M32/56 — 固定窗判別（H_A 冪律 vs H_B 曲率）")
print("=" * 78)
pts = []
mono_bad = []
for m in CH:
    n_all, deltas, argmins, sec = F.delta_argmins(m)
    dnum = {}
    for k in range(1, n_all + 1):
        s = mp.mpf(0)
        for t in argmins[k - 1]:
            s += 2 - 2 * mp.cos(2 * mp.pi * (int(t) + 1) / m)
        dnum[k] = abs(s - (2 - 2 * mp.cos(2 * mp.pi * k / m)))
    for fr in FRACS:
        nn = max(3, min(n_all, int(round(fr * n_all))))
        vals, s2, s3 = build_upto(m, nn)
        tgt = float(vals[nn - 1])
        d = float(dnum[nn])
        Ns = [count_within(tgt, mult * d, s2, s3) for mult in EPS_MULT]
        if any(Ns[i] > Ns[i + 1] for i in range(len(Ns) - 1)):
            mono_bad.append((m, nn, Ns))
        G = Ns[1] / (10 * d)          # ε = 10δ
        pts.append((m, nn, fr, d, G))
        print(f"  m={m:<4} n={nn:<4}（{fr:.2f}）δ {d:.3e}｜N {Ns}｜logG {math.log(G):.3f}")

Xs1 = np.array([[math.log(m), math.log(n), 1.0] for m, n, fr, d, G in pts])
Xs2 = np.array([[math.log(m), math.log(n), math.log(m) ** 2, 1.0] for m, n, fr, d, G in pts])
yv = np.array([math.log(G) for m, n, fr, d, G in pts])
c1, r1 = lstsq(Xs1, yv)
c2, r2 = lstsq(Xs2, yv)
print("-" * 78)
print(f"  模型一（冪律）：a {c1[0]:+.3f}｜b {c1[1]:+.3f}｜c0 {c1[2]:+.3f}｜RSS {r1:.4f}")
print(f"  模型二（曲率）：a {c2[0]:+.3f}｜b {c2[1]:+.3f}｜c2 {c2[2]:+.4f}｜c0 {c2[3]:+.3f}｜RSS {r2:.4f}")

# 共線性：分半 n 範圍之 a 變動
lo = sorted(pts, key=lambda p: p[1])[: len(pts) // 2]
hi = sorted(pts, key=lambda p: p[1])[len(pts) // 2:]
def ab(sub):
    A = np.array([[math.log(m), math.log(n), 1.0] for m, n, fr, d, G in sub])
    y = np.array([math.log(G) for m, n, fr, d, G in sub])
    return lstsq(A, y)[0][:2]
a_lo, b_lo = ab(lo)
a_hi, b_hi = ab(hi)
print(f"  n 低半：a {a_lo:+.3f} b {b_lo:+.3f}｜n 高半：a {a_hi:+.3f} b {b_hi:+.3f}"
      f"｜Δa {abs(a_hi-a_lo):.3f}｜Δb {abs(b_hi-b_lo):.3f}")

fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    print(("  [PASS] " if kind == "machine" else ("  [預言中] " if cond else "  [預言否] ")) + name
          + (f"  {detail}" if detail else ""))


gate("M1 N(ε) 單調", not mono_bad, str(mono_bad[:3]))
gate("M2 δ_n > 0", all(p[3] > 0 for p in pts), "全部")
gate("P1 |c2| ≤ 0.03 且 RSS 比 ≤ 1.05（H_A）", abs(c2[2]) <= 0.03 and r2 / r1 <= 1.05,
     f"c2 {c2[2]:+.4f}｜RSS 比 {r2/r1:.3f}", kind="prediction")
gate("P2 |c2| ≥ 0.10（H_B）", abs(c2[2]) >= 0.10, f"c2 {c2[2]:+.4f}", kind="prediction")
gate("P3 共線性 Δa,Δb ≤ 0.20", abs(a_hi - a_lo) <= 0.20 and abs(b_hi - b_lo) <= 0.20,
     f"Δa {abs(a_hi-a_lo):.3f}｜Δb {abs(b_hi-b_lo):.3f}", kind="prediction")

res = {"points": [{"m": m, "n": nn, "frac": fr, "delta": d, "G": G} for m, nn, fr, d, G in pts],
       "fit_power": {"a": float(c1[0]), "b": float(c1[1]), "rss": r1},
       "fit_quad": {"a": float(c2[0]), "b": float(c2[1]), "c2": float(c2[2]), "rss": r2},
       "collinearity": {"a_lo": float(a_lo), "b_lo": float(b_lo), "a_hi": float(a_hi), "b_hi": float(b_hi)},
       "mono_bad": mono_bad, "fail": fail}
with open(os.path.join(OUT, "56_fixed_window.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1, default=str)
print(f"  FAIL = {fail}")
sys.exit(1 if fail else 0)