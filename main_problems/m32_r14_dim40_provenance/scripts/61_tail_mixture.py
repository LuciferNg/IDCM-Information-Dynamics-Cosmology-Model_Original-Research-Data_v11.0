#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""61 — CR1：尾部超額 = 率異質性（指數×對數常態混合；凍結 docs/76）"""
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
SHAPE_M = [180, 240]
SEED = 20261203
NSIM = 200000
OBS_RANGE_90Q = (3.428, 4.782)
OBS_RANGE_10Q = (0.138, 0.242)


def quant(v, q):
    v = sorted(v)
    pos = q * (len(v) - 1)
    i = int(pos)
    fr = pos - i
    return v[i] * (1 - fr) + v[i + 1] * fr if i + 1 < len(v) else v[i]


def ks(v, cdf):
    n = len(v)
    zs = sorted(v)
    D = 0.0
    for i, x in enumerate(zs):
        Fv = cdf(x)
        D = max(D, abs((i + 1) / n - Fv), abs(Fv - i / n))
    lam = (math.sqrt(n) + 0.12 + 0.11 / math.sqrt(n)) * D
    s = 0.0
    for k in range(1, 101):
        s += ((-1) ** (k - 1)) * math.exp(-2 * k * k * lam * lam)
    return D, max(0.0, min(1.0, 2 * s))


print("=" * 78)
print("M32/61 — CR1：指數 × 對數常態混合")
print("=" * 78)

# ---- σ_G：由 data/58 之每鏈 10 點量度 ----
pts = []
for line in open(os.path.join(OUT, "58_points.jsonl"), encoding="utf-8"):
    if line.strip():
        r = json.loads(line)
        pts.append((int(r["m"]), int(r["n"]), float(r["G"])))
sigG = {}
for m in sorted({m for m, _, _ in pts}):
    sub = [(n, math.log(G)) for mm, n, G in pts if mm == m]
    if len(sub) < 4:
        continue
    X = np.array([[math.log(n), 1.0] for n, _ in sub])
    y = np.array([v for _, v in sub])
    c, *_ = np.linalg.lstsq(X, y, rcond=None)
    r = y - X @ c
    sigG[m] = float(np.std(r, ddof=2))
print("  σ_G（每鏈 10 點之殘差 sd）：" + "｜".join(f"m{m}:{v:.3f}" for m, v in sigG.items()))
sig_ref = float(np.median(list(sigG.values())))
print(f"  σ_G 中位 = {sig_ref:.3f}（用於形狀預言）")

# ---- 混合分佈之理論分位（模擬，固定 seed） ----
rng = np.random.default_rng(SEED)
E = rng.exponential(1.0, NSIM)
eta = rng.normal(0.0, sig_ref, NSIM)
xi = np.exp(np.log(E) - eta)
q = {p: float(np.quantile(xi, p)) for p in (0.1, 0.5, 0.75, 0.9, 0.95, 0.99)}
pred90 = q[0.9] / q[0.5]
pred10 = q[0.1] / q[0.5]
predsd = float(np.std(np.log(xi)))
print(f"  混合預言：q90/q50 {pred90:.4f}｜q10/q50 {pred10:.4f}｜sd(ln ξ) {predsd:.4f}"
      f"｜q99/q50 {q[0.99]/q[0.5]:.4f}")
print(f"  Exp(1) 對照：3.321928｜0.152003｜1.282549｜6.643856")

# ---- 實測 ξ（全 n，m=180/240） ----
fail = 0
obs = {}
mono_bad = []
for m in SHAPE_M:
    n_all, deltas, argmins, sec = F.delta_argmins(m)
    zs = []
    for k in range(1, n_all + 1):
        s = mp.mpf(0)
        for t in argmins[k - 1]:
            s += 2 - 2 * mp.cos(2 * mp.pi * (int(t) + 1) / m)
        d = float(abs(s - (2 - 2 * mp.cos(2 * mp.pi * k / m))))
        zs.append(d / (C0 * m ** (-P) * k ** (-Q)))
    md = quant(zs, 0.5)
    xi_emp = [z / md for z in zs]
    D_exp, p_exp = ks(xi_emp, lambda x: 1 - math.exp(-x) if x >= 0 else 0.0)
    # 混合模型 CDF：F(x) = E_η[1 - exp(-x e^{η})]
    grid = np.sort(np.asarray(xi_emp))
    Fmix = np.array([float(np.mean(1 - np.exp(-x * np.exp(eta[:20000])))) for x in grid])
    nn = len(grid)
    D_mix = float(np.max(np.abs(Fmix - np.arange(1, nn + 1) / nn)))
    D_mix2 = float(np.max(np.abs(Fmix - np.arange(0, nn) / nn)))
    D_mix = max(D_mix, D_mix2)
    lam = (math.sqrt(nn) + 0.12 + 0.11 / math.sqrt(nn)) * D_mix
    s = sum(((-1) ** (k - 1)) * math.exp(-2 * k * k * lam * lam) for k in range(1, 101))
    p_mix = max(0.0, min(1.0, 2 * s))
    r90 = quant(xi_emp, .9) / quant(xi_emp, .5)
    r10 = quant(xi_emp, .1) / quant(xi_emp, .5)
    sd = float(np.std(np.log(xi_emp)))
    obs[m] = {"n": n_all, "q90_q50": r90, "q10_q50": r10, "sd_log": sd,
              "D_exp": D_exp, "p_exp": p_exp, "D_mix": D_mix, "p_mix": p_mix}
    print(f"  實測 m={m:<4}（n {n_all}）q90/q50 {r90:.3f}｜q10/q50 {r10:.3f}｜sd {sd:.3f}"
          f"｜D_exp {D_exp:.3f}(p {p_exp:.4f})｜D_mix {D_mix:.3f}(p {p_mix:.3f})")

fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    print(("  [PASS] " if kind == "machine" else ("  [預言中] " if cond else "  [預言否] ")) + name
          + (f"  {detail}" if detail else ""))


gate("M1 σ_G > 0（三鏈以上量得）", sum(1 for v in sigG.values() if v > 0) >= 3,
     f"{len(sigG)} 鏈")
gate("M2 ξ 樣本數 ≥ 60", all(v["n"] >= 60 for v in obs.values()),
     str({m: v["n"] for m, v in obs.items()}))
gate("P1 混合預言 q90/q50 ∈ 實測範圍", OBS_RANGE_90Q[0] <= pred90 <= OBS_RANGE_90Q[1],
     f"{pred90:.3f} ∈ {OBS_RANGE_90Q}", kind="prediction")
gate("P2 混合預言 q10/q50 ∈ 實測範圍", OBS_RANGE_10Q[0] <= pred10 <= OBS_RANGE_10Q[1],
     f"{pred10:.3f} ∈ {OBS_RANGE_10Q}", kind="prediction")
gate("P3 混合 KS p>0.05 至少一鏈", any(v["p_mix"] > 0.05 for v in obs.values()),
     str({m: round(v["p_mix"], 3) for m, v in obs.items()}), kind="prediction")
gate("P4 混合 D < Exp(1) D（全部鏈）", all(v["D_mix"] < v["D_exp"] for v in obs.values()),
     str({m: (round(v["D_mix"], 3), round(v["D_exp"], 3)) for m, v in obs.items()}), kind="prediction")

res = {"sigma_G": sigG, "sigma_ref": sig_ref,
       "pred": {"q90_q50": pred90, "q10_q50": pred10, "sd_log": predsd, "q99_q50": q[0.99] / q[0.5]},
       "obs": obs, "fail": fail}
with open(os.path.join(OUT, "61_tail_mixture.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  FAIL = {fail}")
sys.exit(1 if fail else 0)