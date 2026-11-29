#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""50 — 族密度 G(m,n) 之標度律（凍結 docs/56）

G = N(ε)/ε（a≈1 區）；2D 擬合 ln G = ln G0 + α ln m + β ln n
"""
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
CH = [88, 120, 180, 240]
EPS_MULT = [100, 1000, 10000]
P_LAW, Q_LAW = 2.247, 2.555     # docs/43 定值


def build_upto(m, n):
    vals = np.array([2.0 - 2.0 * np.cos(2.0 * np.pi * k / m) for k in range(1, n + 1)])
    i2 = np.array([(a, b) for a, b in combinations_with_replacement(range(n), 2)])
    s2 = vals[i2[:, 0]] + vals[i2[:, 1]]
    i3 = np.array([(a, b, c) for a, b, c in combinations_with_replacement(range(n), 3)])
    s3 = vals[i3[:, 0]] + vals[i3[:, 1]] + vals[i3[:, 2]]
    return vals, np.sort(s2), np.sort(s3)


def count_within(target, eps, s2, s3):
    tot = 0
    for k in range(s2.size):
        lo = np.searchsorted(s3, target - eps - s2[k], side="left")
        hi = np.searchsorted(s3, target + eps - s2[k], side="right")
        tot += int(hi - lo)
    return tot


print("=" * 78)
print("M32/50 — 族密度 G(m,n) 標度律")
print("=" * 78)
pts = []
res = {"table": {}}
for m in CH:
    n_all, deltas, argmins, sec = F.delta_argmins(m)
    dnum = {}
    for k in range(1, n_all + 1):
        s = mp.mpf(0)
        for t in argmins[k - 1]:
            s += 2 - 2 * mp.cos(2 * mp.pi * (int(t) + 1) / m)
        dnum[k] = abs(s - (2 - 2 * mp.cos(2 * mp.pi * k / m)))
    ns = sorted({max(2, n_all // 10), max(3, 3 * n_all // 10),
                 max(4, 6 * n_all // 10), n_all})
    rows = {}
    for n in ns:
        vals, s2, s3 = build_upto(m, n)
        tgt = float(vals[n - 1])
        d = float(dnum[n])
        Ns, Gs = [], []
        for mult in EPS_MULT:
            eps = mult * d
            N = count_within(tgt, eps, s2, s3)
            Ns.append(N)
            Gs.append(N / eps)
        Gs.sort()
        G = Gs[len(Gs) // 2]
        rows[str(n)] = {"delta": d, "N": Ns, "G": G, "deltaG": d * G,
                        "mono": all(Ns[i] <= Ns[i + 1] for i in range(len(Ns) - 1))}
        pts.append((math.log(m), math.log(n), math.log(G)))
        print(f"  m = {m:<4}｜n = {n:<4}｜δ {d:.2e}｜N {Ns}"
              f"｜G {G:.3e}｜δ·G {d*G:.3e}")
    res["table"][str(m)] = {"S": n_all, "rows": rows}

print("-" * 78)
N = len(pts)
S0 = N
S1 = sum(p[0] for p in pts)
S2 = sum(p[1] for p in pts)
S11 = sum(p[0] ** 2 for p in pts)
S22 = sum(p[1] ** 2 for p in pts)
S12 = sum(p[0] * p[1] for p in pts)
T0 = sum(p[2] for p in pts)
T1 = sum(p[0] * p[2] for p in pts)
T2 = sum(p[1] * p[2] for p in pts)
A = [[S0, S1, S2], [S1, S11, S12], [S2, S12, S22]]
b = [T0, T1, T2]
for i in range(3):
    piv = A[i][i]
    for j in range(i, 3):
        A[i][j] /= piv
    b[i] /= piv
    for k in range(3):
        if k != i and A[k][i] != 0:
            f = A[k][i]
            for j in range(i, 3):
                A[k][j] -= f * A[i][j]
            b[k] -= f * b[i]
c0, c1, c2 = b
alpha, beta = c1, c2
print(f"  2D 擬合：ln G = {c0:.3f} + {alpha:.3f}·ln m + {beta:.3f}·ln n"
      f"⟹ G₀ = {math.exp(c0):.3e}")
print(f"  對照 L61：p = {P_LAW}、q = {Q_LAW}")

fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    res.setdefault("gates", [])
    res["gates"].append({"name": name, "kind": kind, "pass": bool(cond), "detail": detail})
    tag = ("  [PASS] " if kind == "machine" else ("  [預言中] " if cond else "  [預言否] "))
    print(tag + name + (f"  {detail}" if detail else ""))


gate("M1 樣本數 ≥ 10", N >= 10, str(N))
gate("M2 每樣本 N(ε) 單調", all(r["mono"] for m in CH for r in res["table"][str(m)]["rows"].values()),
     str({m: all(r["mono"] for r in res["table"][str(m)]["rows"].values()) for m in CH}))
gate("P1 α ∈ [2.0, 2.5] 且 β ∈ [2.3, 2.8]",
     2.0 <= alpha <= 2.5 and 2.3 <= beta <= 2.8, f"α={alpha:.3f}, β={beta:.3f}", kind="prediction")
dG = [r["deltaG"] for m in CH for r in res["table"][str(m)]["rows"].values()]
gate("P2 δ·G ∈ [0.05, 20] 全部", all(0.05 <= x <= 20 for x in dG),
     f"[{min(dG):.3e}, {max(dG):.3e}]", kind="prediction")
gate("P3 |α−p| ≤ 0.3 且 |β−q| ≤ 0.3",
     abs(alpha - P_LAW) <= 0.3 and abs(beta - Q_LAW) <= 0.3,
     f"Δα={alpha-P_LAW:+.3f}, Δβ={beta-Q_LAW:+.3f}", kind="prediction")

print("-" * 78)
res.update({"alpha": alpha, "beta": beta, "G0": math.exp(c0),
            "deltaG_min": min(dG), "deltaG_max": max(dG), "gate_fail": fail})
with open(os.path.join(OUT, "50_family_density.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1, default=str)
print(f"  data/50_family_density.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
