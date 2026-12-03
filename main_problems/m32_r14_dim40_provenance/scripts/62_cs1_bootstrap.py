#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""62 — CS1：左尾反向是否抽樣漲落（bootstrap；凍結 docs/78）"""
import json
import math
import os
import sys

import mpmath as mp
import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HERE, "scripts"))
import lib_full as F             # noqa: E402

mp.mp.dps = 50
OUT = os.path.join(HERE, "data")
C0, P, Q = 2.7415e3, 2.247, 2.555
CH = {180: 90, 240: 120}
NSIM = 10000
SEED = 20261203
EXP = {"q10": 0.152003, "q90": 3.321928}
MIX = {"q10": 0.1451, "q90": 3.7113}


def quant(v, q):
    a = np.sort(np.asarray(v, float))
    return float(np.quantile(a, q))


print("=" * 78)
print("M32/62 — CS1：左尾反向之 bootstrap")
print("=" * 78)
rng = np.random.default_rng(SEED)
CACHE = os.path.join(OUT, "62_xi_cache.json")
xi = {}
if os.path.exists(CACHE):
    _d = json.load(open(CACHE, encoding="utf-8"))
    for k, v in _d.items():
        xi[int(k)] = np.array(v, float)
    print(f"  [cache] 讀入 ξ：{{k: xi[k].size for k in xi}}")
for m, nexpect in CH.items():
    if m in xi and xi[m].size == nexpect:
        print(f"  m={m:<4} [cache] ξ {xi[m].size}")
        continue
    n_all, deltas, argmins, sec = F.delta_argmins(m)
    zs = []
    for k in range(1, n_all + 1):
        s = mp.mpf(0)
        for t in argmins[k - 1]:
            s += 2 - 2 * mp.cos(2 * mp.pi * (int(t) + 1) / m)
        d = float(abs(s - (2 - 2 * mp.cos(2 * mp.pi * k / m))))
        zs.append(d / (C0 * m ** (-P) * k ** (-Q)))
    md = quant(zs, 0.5)
    xi[m] = np.array([z / md for z in zs], float)
    print(f"  m={m:<4} ξ 樣本 {xi[m].size}（預期 {nexpect}）｜"
          f"q10/q50 {quant(xi[m],.1)/quant(xi[m],.5):.4f}｜"
          f"q90/q50 {quant(xi[m],.9)/quant(xi[m],.5):.4f}")

json.dump({str(k): list(map(float, v)) for k, v in xi.items()}, open(CACHE, "w", encoding="utf-8"))
res = {}
for m in CH:
    arr = xi[m]
    n = arr.size
    boot_q10 = np.empty(NSIM)
    boot_q90 = np.empty(NSIM)
    for t in range(NSIM):
        smp = rng.choice(arr, size=n, replace=True)
        md = float(np.median(smp))
        boot_q10[t] = float(np.quantile(smp, .1)) / md
        boot_q90[t] = float(np.quantile(smp, .9)) / md
    q10_obs = quant(arr, .1) / quant(arr, .5)
    q90_obs = quant(arr, .9) / quant(arr, .5)
    c10 = np.percentile(boot_q10, [2.5, 50, 97.5])
    c90 = np.percentile(boot_q90, [2.5, 50, 97.5])
    halfwidth = float((c10[2] - c10[0]) / 2)
    res[m] = {"n": n, "q10_obs": q10_obs, "q10_ci": [float(v) for v in c10],
              "q90_obs": q90_obs, "q90_ci": [float(v) for v in c90], "halfwidth": halfwidth,
              "pct_q10": float(np.mean(boot_q10 <= q10_obs) * 100),
              "pct_q90": float(np.mean(boot_q90 <= q90_obs) * 100)}
    print(f"  m={m:<4} q10/q50 觀 {q10_obs:.4f}｜boot 95% [{c10[0]:.4f}, {c10[2]:.4f}]"
          f"（半寬 {halfwidth:.4f}，百分位 {res[m]['pct_q10']:.1f}）")
    print(f"        q90/q50 觀 {q90_obs:.4f}｜boot 95% [{c90[0]:.4f}, {c90[2]:.4f}]"
          f"（百分位 {res[m]['pct_q90']:.1f}）")

# ---- 參數 null：Exp(1) 與混合（σ_G = 0.375），同 n ----
sig = 0.375
par = {}
for m in CH:
    n = res[m]["n"]
    q10e = np.empty(4000); q10m = np.empty(4000)
    for t in range(4000):
        e1 = rng.exponential(1.0, n)
        q10e[t] = np.quantile(e1, .1) / np.median(e1)
        xi_m = np.exp(np.log(rng.exponential(1.0, n)) - rng.normal(0.0, sig, n))
        q10m[t] = np.quantile(xi_m, .1) / np.median(xi_m)
    ce = np.percentile(q10e, [2.5, 97.5])
    cm = np.percentile(q10m, [2.5, 97.5])
    obs = res[m]["q10_obs"]
    par[m] = {"n": n, "Exp1_ci": [float(ce[0]), float(ce[1])], "Mix_ci": [float(cm[0]), float(cm[1])],
              "obs": obs, "in_Exp1": bool(ce[0] <= obs <= ce[1]), "in_Mix": bool(cm[0] <= obs <= cm[1])}
    print(f"  參數 null m={m}：Exp(1) 95% [{ce[0]:.4f}, {ce[1]:.4f}]｜混合 [{cm[0]:.4f}, {cm[1]:.4f}]"
          f"｜觀 {obs:.4f} ⟹ Exp1 {'內' if par[m]['in_Exp1'] else '外'}／混合 {'內' if par[m]['in_Mix'] else '外'}")

fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    print(("  [PASS] " if kind == "machine" else ("  [預言中] " if cond else "  [預言否] ")) + name
          + (f"  {detail}" if detail else ""))


gate("M1 樣本數 180→90、240→120", xi[180].size == 90 and xi[240].size == 120,
     f"{xi[180].size}/{xi[240].size}")
gate("M2 全部 ξ > 0", all((v > 0).all() for v in xi.values()), "全部")
lo, _mid, hi = res[240]["q10_ci"]
gate("P1 m240 0.242 ∈ 自身 CI 且 CI 含 0.152003", lo <= 0.242 <= hi and lo <= EXP["q10"] <= hi,
     f"CI [{lo:.4f}, {hi:.4f}]｜Exp1 0.152003", kind="prediction")
gate("P2 m240 q10 半寬 ≥ 0.05", res[240]["halfwidth"] >= 0.05,
     f"{res[240]['halfwidth']:.4f}", kind="prediction")
lo2, _mid2, hi2 = res[180]["q90_ci"]
gate("P3 m180 3.684 之 CI 含混合預言 3.7113", lo2 <= MIX["q90"] <= hi2,
     f"CI [{lo2:.4f}, {hi2:.4f}]｜混合 3.7113", kind="prediction")

res["param_null"] = {str(k): v for k, v in par.items()}
gate("P1b 參數 null：m240 觀測落於 Exp(1) 之 95% 內",
     par[240]["in_Exp1"], f"Exp1 {[round(x,4) for x in par[240]['Exp1_ci']]}｜觀 {par[240]['obs']:.4f}",
     kind="prediction")
gate("P1c 參數 null：m240 觀測落於混合之 95% 內",
     par[240]["in_Mix"], f"混合 {[round(x,4) for x in par[240]['Mix_ci']]}｜觀 {par[240]['obs']:.4f}",
     kind="prediction")
res["fail"] = fail
with open(os.path.join(OUT, "62_cs1_bootstrap.json"), "w", encoding="utf-8") as fh:
    json.dump({str(k): v for k, v in res.items()}, fh, ensure_ascii=False, indent=1)
print(f"  FAIL = {fail}")
sys.exit(1 if fail else 0)