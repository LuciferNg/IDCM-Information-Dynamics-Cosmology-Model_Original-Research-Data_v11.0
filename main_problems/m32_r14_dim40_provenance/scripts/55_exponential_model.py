#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""55 — 指數間距模型（零參數）：形狀 KS ＋ 局部標度（凍結 docs/66）

ξ = δ / pred(L61)；Exp(1) 之精確分位已知 ⟹ 無自由參數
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
C0, P, Q = 2.7415e3, 2.247, 2.555
SHAPE_CH = [88, 120, 180, 240, 91]
SCALE_CH = [88, 180, 240]
NPTS = [0.10, 0.25, 0.50, 0.75, 1.00]
EPS_MULT = [3, 10, 30, 100]

EX = {  # Exp(1) 精確預言
    "q90_q50": math.log(10) / math.log(2),
    "q10_q50": math.log(10 / 9) / math.log(2),
    "sd_log": math.pi / math.sqrt(6),
    "q75_q50": 2.0,
    "q95_q50": math.log(20) / math.log(2),
}


def quant(v, q):
    pos = q * (len(v) - 1)
    i = int(pos)
    fr = pos - i
    return v[i] * (1 - fr) + v[i + 1] * fr if i + 1 < len(v) else v[i]


def ks_exp(z):
    """vs Exp(1)：D 與漸近 p 值"""
    n = len(z)
    zs = sorted(z)
    D = 0.0
    for i, x in enumerate(zs):
        F = 1 - math.exp(-x)
        D = max(D, abs((i + 1) / n - F), abs(F - i / n))
    lam = (math.sqrt(n) + 0.12 + 0.11 / math.sqrt(n)) * D
    s = 0.0
    for k in range(1, 101):
        s += ((-1) ** (k - 1)) * math.exp(-2 * k * k * lam * lam)
    p = max(0.0, min(1.0, 2 * s))
    return D, p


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


print("=" * 78)
print("M32/55 — 指數間距模型（零參數）")
print("=" * 78)
print(f"  Exp(1) 預言：q90/q50 {EX['q90_q50']:.6f}｜q10/q50 {EX['q10_q50']:.6f}"
      f"｜sd(log) {EX['sd_log']:.6f}｜q75/q50 2.000｜q95/q50 {EX['q95_q50']:.6f}")
res = {"shape": {}, "scale": {}}

# ---------- A：形狀（KS vs Exp(1)） ----------
for m in SHAPE_CH:
    n, deltas, argmins, sec = F.delta_argmins(m)
    ys = []
    for k in range(1, n + 1):
        s = mp.mpf(0)
        for t in argmins[k - 1]:
            s += 2 - 2 * mp.cos(2 * mp.pi * (int(t) + 1) / m)
        d = abs(s - (2 - 2 * mp.cos(2 * mp.pi * k / m)))
        ys.append(float(d) / (C0 * m ** (-P) * k ** (-Q)))
    ys.sort()
    md = quant(ys, 0.5)
    z = [y / md for y in ys]
    D, p = ks_exp(z)
    q = {k2: float(quant(z, v)) for k2, v in (("q10", .1), ("q50", .5), ("q75", .75), ("q90", .9), ("q95", .95))}
    r90 = q["q90"] / q["q50"]
    r10 = q["q10"] / q["q50"]
    sd = float(np.std([math.log(x) for x in z], ddof=0))
    res["shape"][str(m)] = {"n": n, "median_y": md, "q": q, "q90_q50": r90, "q10_q50": r10,
                            "sd_log": sd, "KS_D": D, "KS_p": p}
    print(f"  m={m:<4}｜S｜{n:<4} q90/q50 {r90:.3f}（預言 3.322）｜q10/q50 {r10:.3f}（0.152）"
          f"｜sd {sd:.3f}（1.283）｜KS D {D:.3f} p {p:.3f}")

# ---------- B：局部標度（小 ε 窗） ----------
print("-" * 78)
for m in SCALE_CH:
    n_all, deltas, argmins, sec = F.delta_argmins(m)
    dnum = {}
    for k in range(1, n_all + 1):
        s = mp.mpf(0)
        for t in argmins[k - 1]:
            s += 2 - 2 * mp.cos(2 * mp.pi * (int(t) + 1) / m)
        dnum[k] = abs(s - (2 - 2 * mp.cos(2 * mp.pi * k / m)))
    for frac in NPTS:
        nn = max(3, min(n_all, int(round(frac * n_all))))
        vals, s2, s3 = build_upto(m, nn)
        tgt = float(vals[nn - 1])
        d = float(dnum[nn])
        Ns = [count_within(tgt, mult * d, s2, s3) for mult in EPS_MULT]
        Gs = [N / (mult * d) for N, mult in zip(Ns, EPS_MULT)]
        res["scale"][f"{m}_{nn}"] = {"frac": frac, "delta": d, "N": Ns, "G": Gs,
                                     "mono": all(Ns[i] <= Ns[i + 1] for i in range(len(Ns) - 1))}
        print(f"  m={m:<4} n={nn:<4}（{frac:.2f}|S|）δ {d:.3e}｜N {Ns}｜G {[f'{g:.3e}' for g in Gs]}")

# 局部指數擬合（G 取 ε=10δ 之值）
def fit(keys, xkey):
    pts = []
    for k in keys:
        m2, n2 = k.split("_")
        G = res["scale"][k]["G"][1]
        pts.append((float(n2), float(m2), G))
    ms = sorted({p[1] for p in pts})
    if len(ms) < 2:
        return None
    # β：固定 log n 迴歸；簡化：對同日誌平均
    lnG = {}
    for nn, mm, G in pts:
        lnG.setdefault(mm, []).append((math.log(nn), math.log(G)))
    slopes = []
    for mm in ms:
        arr = lnG[mm]
        if len(arr) >= 2:
            xs = [a for a, _ in arr]
            ys2 = [b for _, b in arr]
            xm, ym = sum(xs) / len(xs), sum(ys2) / len(ys2)
            den = sum((x - xm) ** 2 for x in xs)
            slopes.append(sum((x - xm) * (y - ym) for x, y in zip(xs, ys2)) / den)
    beta = sum(slopes) / len(slopes) if slopes else None
    # α：用 G/median(n^-β) 對 m
    if beta is None:
        return None
    per_m = []
    for mm in ms:
        vals2 = [math.log(G) - beta * math.log(nn) for nn, G in [(float(k.split("_")[1]), res["scale"][k]["G"][1]) for k in keys if float(k.split("_")[0]) == mm]]
        per_m.append((math.log(mm), sum(vals2) / len(vals2)))
    if len(per_m) < 2:
        return None
    xm = sum(a for a, _ in per_m) / len(per_m)
    ym = sum(b for _, b in per_m) / len(per_m)
    den = sum((a - xm) ** 2 for a, _ in per_m)
    alpha = sum((a - xm) * (b - ym) for a, b in per_m) / den
    return alpha, beta


print("-" * 78)
fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    res.setdefault("gates", [])
    res["gates"].append({"name": name, "kind": kind, "pass": bool(cond), "detail": detail})
    tag = ("  [PASS] " if kind == "machine" else ("  [預言中] " if cond else "  [預言否] "))
    print(tag + name + (f"  {detail}" if detail else ""))


gate("M1 N(ε) 單調", all(v["mono"] for v in res["scale"].values()),
     str({k: v["mono"] for k, v in res["scale"].items() if not v["mono"]}) or "全部")
gate("M2 δ_n > 0", all(v["delta"] > 0 for v in res["scale"].values()), "全部")

S = res["shape"]
ok_p1 = [m for m in SHAPE_CH if abs(S[str(m)]["q90_q50"] - EX["q90_q50"]) <= 0.30
         and abs(S[str(m)]["q10_q50"] - EX["q10_q50"]) <= 0.03
         and abs(S[str(m)]["sd_log"] - EX["sd_log"]) <= 0.15]
gate("P1 形狀 = Exp(1)（三鏈以上）", len(ok_p1) >= 3,
     f"合 {len(ok_p1)}/{len(SHAPE_CH)}：{ok_p1}", kind="prediction")
ok_p2 = [m for m in SHAPE_CH if S[str(m)]["KS_p"] > 0.05]
gate("P2 KS(vs Exp1) p>0.05 至少半數", len(ok_p2) >= math.ceil(len(SHAPE_CH) / 2),
     f"{len(ok_p2)}/{len(SHAPE_CH)}：{ok_p2}", kind="prediction")

fitab = fit(list(res["scale"].keys()), "n")
if fitab:
    a_L, b_L = fitab
    res["fit"] = {"alpha_local": a_L, "beta_local": b_L}
    gate("P3a |α_L − p| ≤ 0.20", abs(a_L - P) <= 0.20, f"α_L {a_L:.3f} vs p {P}", kind="prediction")
    gate("P3b |β_L − q| ≤ 0.20", abs(b_L - Q) <= 0.20, f"β_L {b_L:.3f} vs q {Q}", kind="prediction")
else:
    gate("P3 局部擬合可做", False, "點不足", kind="machine")

print("-" * 78)
res["fail"] = fail
with open(os.path.join(OUT, "55_exponential_model.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1, default=str)
print(f"  FAIL = {fail}")
sys.exit(1 if fail else 0)