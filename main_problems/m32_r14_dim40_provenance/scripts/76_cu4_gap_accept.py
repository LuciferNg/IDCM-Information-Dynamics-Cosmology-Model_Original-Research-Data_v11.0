#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""76 — CU4：間隙模型驗收 ＋ 奇 m 延伸（凍結 docs/101）"""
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
CHAINS = [(91, "odd"), (105, "odd"), (88, "even"), (240, "even")]
RNG = np.random.default_rng(20261204)
NSIM = 10000


def build(m, n):
    vals = np.array([2.0 - 2.0 * np.cos(2.0 * np.pi * k / m) for k in range(1, n + 1)])
    i2 = np.array([(a, b) for a, b in combinations_with_replacement(range(n), 2)])
    s2 = np.sort(vals[i2[:, 0]] + vals[i2[:, 1]])
    i3 = np.array([(a, b, c) for a, b, c in combinations_with_replacement(range(n), 3)])
    s3 = np.sort(vals[i3[:, 0]] + vals[i3[:, 1]] + vals[i3[:, 2]])
    return vals, s2, s3


def bracket(tgt, s2, s3):
    lo_best, hi_best = -np.inf, np.inf
    for k in range(s2.size):
        x = tgt - s2[k]
        j = np.searchsorted(s3, x, side="left")
        if j > 0:
            v = s2[k] + s3[j - 1]
            if lo_best < v < tgt:
                lo_best = v
        j2 = np.searchsorted(s3, x, side="right")
        if j2 < s3.size:
            v = s2[k] + s3[j2]
            if tgt < v < hi_best:
                hi_best = v
    return float(lo_best), float(hi_best)


def ks_uniform(q):
    q = np.sort(np.asarray(q, float))
    N = q.size
    F = np.arange(1, N + 1) / N
    D = float(np.max(np.abs(F - q)))
    lam = (math.sqrt(N) + 0.12 + 0.11 / math.sqrt(N)) * D
    s = sum(((-1) ** (k - 1)) * math.exp(-2 * k * k * lam * lam) for k in range(1, 101))
    return D, max(0.0, min(1.0, 2 * s))


def spearman(a, b):
    a = np.asarray(a, float)
    b = np.asarray(b, float)
    ra = np.argsort(np.argsort(a)).astype(float)
    rb = np.argsort(np.argsort(b)).astype(float)
    ra -= ra.mean()
    rb -= rb.mean()
    return float((ra @ rb) / math.sqrt((ra @ ra) * (rb @ rb)))


print("=" * 78)
print("M32/76 — CU4：間隙模型驗收 ＋ 奇 m")
print("=" * 78)
res = {}
n_mismatch = 0
n_skip = 0
for m, par in CHAINS:
    n_all, dv, argmins, sec = F.delta_argmins(m)
    qs, Gs, ds = [], [], []
    for n in range(1, n_all + 1):
        acc = mp.mpf(0)
        for t in argmins[n - 1]:
            acc += 2 - 2 * mp.cos(2 * mp.pi * (int(t) + 1) / m)
        d = float(abs(acc - (2 - 2 * mp.cos(2 * mp.pi * n / m))))
        if d <= 0:
            continue
        vals, s2, s3 = build(m, n)
        tgt = float(vals[n - 1])
        lo, hi = bracket(tgt, s2, s3)
        if not (np.isfinite(lo) and np.isfinite(hi)):
            n_skip += 1
            continue
        G = hi - lo
        d_re = min(tgt - lo, hi - tgt)
        if abs(d_re - d) > 1e-12:
            n_mismatch += 1
        qs.append(d_re / (G / 2.0))
        Gs.append(G)
        ds.append(d_re)
    qs = np.array(qs)
    Gs = np.array(Gs)
    ds = np.array(ds)
    D, p = ks_uniform(np.clip(qs, 0, 1))
    rho = spearman(np.clip(qs, 0, 1), Gs)
    # 形狀預言：以實測 G 配隨機 U
    idx = RNG.integers(0, Gs.size, size=(NSIM, Gs.size))
    U = RNG.random((NSIM, Gs.size))
    sim = (Gs[idx] / 2.0) * U
    q90p = float(np.median(np.quantile(sim, 0.90, axis=1) / np.quantile(sim, 0.50, axis=1)))
    q10p = float(np.median(np.quantile(sim, 0.10, axis=1) / np.quantile(sim, 0.50, axis=1)))
    q90o = float(np.quantile(ds, 0.90) / np.quantile(ds, 0.50))
    q10o = float(np.quantile(ds, 0.10) / np.quantile(ds, 0.50))
    # R 檢查：R = δ·G（若 δ = R/G）
    Rv = ds * Gs
    corr_RG2 = float(np.corrcoef(Rv, Gs ** 2)[0, 1])
    res[str(m)] = {"parity": par, "n": int(qs.size), "D": D, "p": p, "rho_qG": rho,
                   "q90_pred": q90p, "q90_obs": q90o, "q10_pred": q10p, "q10_obs": q10o,
                   "corr_R_G2": corr_RG2}
    print(f"  m={m:<4}({par}) n {qs.size:<4} KS D {D:.4f}（p {p:.4f}）｜ρ(q,G) {rho:+.3f}"
          f"｜q90/q50 預 {q90p:.3f} 實 {q90o:.3f}｜q10/q50 預 {q10p:.3f} 實 {q10o:.3f}"
          f"｜corr(R,G²) {corr_RG2:+.4f}")

fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    tag = "[PASS] " if cond else ("[FAIL] " if kind == "machine" else "[預言否] ")
    print("  " + tag + name + (f"  {detail}" if detail else ""))


odd = [v for v in res.values() if v["parity"] == "odd"]
evens = {k: v for k, v in res.items() if v["parity"] == "even"}
gate("M1 每鏈界內 n ≥ 40", all(v["n"] >= 40 for v in res.values()),
     str({k: v["n"] for k, v in res.items()}))
gate("M2 重算一致（不符 0）", n_mismatch == 0, f"不符 {n_mismatch}｜界外跳過 {n_skip}")
gate("P1 奇 m 之 KS(q,U) p>0.05（兩 m）", all(v["p"] > 0.05 for v in odd),
     str({k: round(v["p"], 4) for k, v in res.items() if v["parity"] == "odd"}), kind="prediction")
gate("P2 |ρ(q,G)| ≤ 0.30（全部）", all(abs(v["rho_qG"]) <= 0.30 for v in res.values()),
     str({k: round(v["rho_qG"], 3) for k, v in res.items()}), kind="prediction")
ok90 = all(abs(v["q90_pred"] - v["q90_obs"]) <= 0.60 for v in evens.values())
ok10 = all(abs(v["q10_pred"] - v["q10_obs"]) <= 0.06 for v in evens.values())
gate("P3 形狀預言（偶 m 之 q90/q50 Δ≤0.60、q10/q50 Δ≤0.06）", ok90 and ok10,
     str({k: (round(v["q90_pred"], 3), round(v["q90_obs"], 3),
              round(v["q10_pred"], 3), round(v["q10_obs"], 3)) for k, v in evens.items()}),
     kind="prediction")
gate("P4 corr(R,G²) ≥ 0.95（全部）", all(v["corr_R_G2"] >= 0.95 for v in res.values()),
     str({k: round(v["corr_R_G2"], 4) for k, v in res.items()}), kind="prediction")

res["fail"] = fail
with open(os.path.join(OUT, "76_cu4_gap_accept.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  FAIL = {fail}")
sys.exit(1 if fail else 0)