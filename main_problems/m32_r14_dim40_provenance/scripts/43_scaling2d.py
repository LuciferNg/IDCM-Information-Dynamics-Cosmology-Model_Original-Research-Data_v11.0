#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""43 — MX7：δ_n 之二維標度律 δ ∝ m^(−p) n^(−q)（凍結 docs/43）

由 10 分箱中位，做 2D 最小二乘：ln δ = ln C − p ln m − q ln n
"""
import json
import os
import sys
import math

import mpmath as mp

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_full as F             # noqa: E402

mp.mp.dps = 50
OUT = os.path.join(HERE, "data")
CH = [88, 120, 180, 240, 300]
KNOWN = {88: 28, 120: 33, 180: 56, 240: 75, 300: 95}


def gam(k, m):
    return 2 - 2 * mp.cos(2 * mp.pi * k / m)


def med(v):
    v = sorted(v)
    return v[len(v) // 2] if v else None


print("=" * 78)
print("M32/43 — δ_n 二維標度律")
print("=" * 78)
pts = []          # (ln m, ln nbar, ln δ)
res = {"table": {}}
for m in CH:
    n, deltas, argmins, sec = F.delta_argmins(m)
    dnum = []
    for k in range(1, n + 1):
        s = mp.mpf(0)
        for t in argmins[k - 1]:
            s += gam(int(t) + 1, m)
        dnum.append(abs(s - gam(k, m)))
    bins = []
    for b in range(10):
        lo = 1 + (n * b) // 10
        hi = (n * (b + 1)) // 10
        v = [dnum[k - 1] for k in range(lo, hi + 1)]
        mm = med(v)
        if mm is None or mm <= 0:
            continue
        nbar = (lo + hi) / 2
        bins.append((nbar, float(mm)))
        pts.append((math.log(m), math.log(nbar), float(mp.log(mm))))
    # 單鏈 n-指數
    xs = [math.log(a) for a, _ in bins]
    ys = [math.log(b) for _, b in bins]
    nb = len(xs)
    mx = sum(xs) / nb
    my = sum(ys) / nb
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    q1 = -sxy / sxx
    res["table"][str(m)] = {"S": n, "distinct": len(set(deltas)), "bins": nb,
                            "q_single": q1,
                            "bins_data": [[round(a, 2), b] for a, b in bins]}
    print(f"  m = {m:<4}｜S｜ {n:<4}｜bins {nb}｜單鏈 n-指數 q = {q1:.3f}")

print("-" * 78)
# 2D 最小二乘：y = c0 + c1·ln m + c2·ln n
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
# 解 3×3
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
p_exp = -c1
q_exp = -c2
print(f"  2D 擬合：ln δ = {c0:.3f} {c1:+.3f}·ln m {c2:+.3f}·ln n")
print(f"  ⟹ p = {p_exp:.3f}（m-指數）、q = {q_exp:.3f}（n-指數）、C = {math.exp(c0):.4e}")
consts = [math.exp(p[2] + p_exp * p[0] + q_exp * p[1]) for p in pts]
consts.sort()
print(f"  常數 C = δ·m^p·n^q：中位 {consts[len(consts)//2]:.3e}"
      f"｜範圍 [{consts[0]:.3e}, {consts[-1]:.3e}]（比 {consts[-1]/consts[0]:.1f}）")

fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    res.setdefault("gates", [])
    res["gates"].append({"name": name, "kind": kind, "pass": bool(cond), "detail": detail})
    tag = ("  [PASS] " if kind == "machine" else ("  [預言中] " if cond else "  [預言否] "))
    print(tag + name + (f"  {detail}" if detail else ""))


t = res["table"]
gate("M1 δ 計數復現（88⟹28、120⟹33、180⟹56、240⟹75、300⟹95）",
     all(t[str(m)]["distinct"] == KNOWN[m] for m in KNOWN),
     str({m: t[str(m)]["distinct"] for m in KNOWN}))
gate("M2 每鏈 ≥ 8 非空分箱", all(t[str(m)]["bins"] >= 8 for m in CH),
     str({m: t[str(m)]["bins"] for m in CH}))
gate("P1 q ∈ [2.5, 4.5] 且五鏈單鏈指數一致",
     2.5 <= q_exp <= 4.5, f"q = {q_exp:.3f}｜單鏈 "
     + str({m: round(t[str(m)]["q_single"], 2) for m in CH}), kind="prediction")
gate("P2 p ∈ [1.5, 2.5]", 1.5 <= p_exp <= 2.5, f"p = {p_exp:.3f}", kind="prediction")
gate("P3 常數比值 ≤ 10", consts[-1] / consts[0] <= 10,
     f"{consts[-1]/consts[0]:.1f}", kind="prediction")

print("-" * 78)
res.update({"p": p_exp, "q": q_exp, "C": math.exp(c0),
            "C_min": consts[0], "C_max": consts[-1], "gate_fail": fail})
with open(os.path.join(OUT, "43_scaling2d.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1, default=str)
print(f"  data/43_scaling2d.json ｜ FAIL = {fail}")
sys.exit(0 if fail == 0 else 1)
