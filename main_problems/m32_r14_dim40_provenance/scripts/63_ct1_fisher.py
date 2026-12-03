#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""63 — CT1：跨鏈聚合 KS（Fisher），Exp(1) vs 混合（凍結 docs/80）"""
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
CH = [91, 88, 120, 144, 180, 240]
SEED = 20261203
SIG_TABLE = {180: 0.421, 240: 0.299, 144: 0.552}
SIG_DEF = 0.375
CACHE = os.path.join(OUT, "63_xi_cache.json")


def ks_stat(v, cdf):
    n = len(v)
    zs = sorted(v)
    D = 0.0
    for i, x in enumerate(zs):
        Fv = cdf(x)
        D = max(D, abs((i + 1) / n - Fv), abs(Fv - i / n))
    lam = (math.sqrt(n) + 0.12 + 0.11 / math.sqrt(n)) * D
    s = sum(((-1) ** (k - 1)) * math.exp(-2 * k * k * lam * lam) for k in range(1, 101))
    return D, max(0.0, min(1.0, 2 * s))


print("=" * 78)
print("M32/63 — CT1：跨鏈聚合（Fisher）")
print("=" * 78)
rng = np.random.default_rng(SEED)
xi = {}
if os.path.exists(CACHE):
    for k, v in json.load(open(CACHE, encoding="utf-8")).items():
        xi[int(k)] = np.array(v, float)
for m in CH:
    if m in xi:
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
    md = float(np.median(zs))
    xi[m] = np.array([z / md for z in zs], float)
    print(f"  m={m:<4} ξ {xi[m].size}")
json.dump({str(k): list(map(float, v)) for k, v in xi.items()}, open(CACHE, "w", encoding="utf-8"))

# 混合 CDF 之模擬網格（每鏈）
res = {}
for m in CH:
    arr = xi[m]
    sig = SIG_TABLE.get(m, SIG_DEF)
    eta = rng.normal(0.0, sig, 40000)
    grid = np.sort(arr)
    Fmix = np.array([float(np.mean(1 - np.exp(-x * np.exp(eta)))) for x in grid])
    n = grid.size
    D_mix = max(float(np.max(np.abs(Fmix - np.arange(1, n + 1) / n))),
                float(np.max(np.abs(Fmix - np.arange(0, n) / n))))
    lam = (math.sqrt(n) + 0.12 + 0.11 / math.sqrt(n)) * D_mix
    s = sum(((-1) ** (k - 1)) * math.exp(-2 * k * k * lam * lam) for k in range(1, 101))
    p_mix = max(0.0, min(1.0, 2 * s))
    D_e, p_e = ks_stat(arr, lambda x: 1 - math.exp(-x) if x >= 0 else 0.0)
    res[m] = {"n": n, "sigma": sig, "D_exp": D_e, "p_exp": p_e, "D_mix": D_mix, "p_mix": p_mix}
    print(f"  m={m:<4} n {n:<4} σ {sig:.3f}｜Exp1 D {D_e:.3f} p {p_e:.4f}"
          f"｜Mix D {D_mix:.3f} p {p_mix:.4f}")

def fisher(ps):
    X2 = -2.0 * sum(math.log(max(p, 1e-30)) for p in ps)
    dof = 2 * len(ps)
    p = float(mp.gammainc(mp.mpf(dof) / 2, mp.mpf(X2) / 2, mp.inf) / mp.gamma(mp.mpf(dof) / 2))
    return X2, dof, p


X2e, dofe, pe = fisher([res[m]["p_exp"] for m in CH])
X2m, dofm, pm = fisher([res[m]["p_mix"] for m in CH])
print("-" * 78)
print(f"  Fisher（Exp1）：X² {X2e:.2f}（dof {dofe}）⟹ p {pe:.5f}")
print(f"  Fisher（混合）：X² {X2m:.2f}（dof {dofm}）⟹ p {pm:.5f}")

fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    print(("  [PASS] " if kind == "machine" else ("  [預言中] " if cond else "  [預言否] ")) + name
          + (f"  {detail}" if detail else ""))


gate("M1 六鏈皆算得 ξ（n ≥ 44）", len(xi) == len(CH) and all(v.size >= 44 for v in xi.values()),
     str({k: v.size for k, v in xi.items()}))
gate("M2 全部 ξ > 0", all((v > 0).all() for v in xi.values()), "全部")
gate("P1 混合 Fisher X² < Exp(1)", X2m < X2e, f"{X2m:.2f} < {X2e:.2f}", kind="prediction")
gate("P2 兩族皆被拒（Fisher p < 0.05）", pe < 0.05 and pm < 0.05, f"{pe:.5f}／{pm:.5f}", kind="prediction")
gate("P3 Exp(1) Fisher p < 0.01", pe < 0.01, f"{pe:.5f}", kind="prediction")

res["fisher"] = {"exp1": {"X2": X2e, "dof": dofe, "p": pe}, "mix": {"X2": X2m, "dof": dofm, "p": pm}}
res["chains"] = CH
res["fail"] = fail
with open(os.path.join(OUT, "63_ct1_fisher.json"), "w", encoding="utf-8") as fh:
    json.dump({str(k): v for k, v in res.items()}, fh, ensure_ascii=False, indent=1)
print(f"  FAIL = {fail}")
sys.exit(1 if fail else 0)