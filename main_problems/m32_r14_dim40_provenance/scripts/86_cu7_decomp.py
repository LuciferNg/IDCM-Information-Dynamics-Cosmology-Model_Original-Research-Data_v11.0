#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""86 — CU7：L214 殘留分解（細間隙密度 × U_eff；凍結 docs/115）"""
import json
import os
import sys
from itertools import combinations_with_replacement

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "data")
CHAIN = [(60, "ctrl"), (88, "ctrl"), (132, "sig"), (144, "sig"), (240, "sig")]
NR = 200
RNG = np.random.default_rng(20261211)


def sets_for(m, n):
    vals = np.array([2.0 - 2.0 * np.cos(2.0 * np.pi * k / m) for k in range(1, n + 1)])
    i2 = [(a, b) for a, b in combinations_with_replacement(range(n), 2)]
    s2 = np.sort(vals[[p[0] for p in i2]] + vals[[p[1] for p in i2]])
    i3 = [(a, b, c) for a, b, c in combinations_with_replacement(range(n), 3)]
    s3 = np.sort(vals[[p[0] for p in i3]] + vals[[p[1] for p in i3]] + vals[[p[2] for p in i3]])
    return vals, s2, s3


def gap_vec(T, s2, s3):
    lo = np.full(T.size, -np.inf)
    hi = np.full(T.size, np.inf)
    n3 = s3.size
    for k in range(s2.size):
        base = s2[k]
        x = T - base
        j = np.searchsorted(s3, x, side="left")
        ok = j > 0
        if ok.any():
            v = base + s3[np.clip(j - 1, 0, n3 - 1)]
            lo = np.where(ok & (v < T) & (v > lo), v, lo)
        j2 = j + (np.take(s3, np.clip(j, 0, n3 - 1)) < x)
        ok2 = j2 < n3
        if ok2.any():
            v2 = base + s3[np.clip(j2, 0, n3 - 1)]
            hi = np.where(ok2 & (v2 > T) & (v2 < hi), v2, hi)
    return hi - lo, np.minimum(T - lo, hi - T)


print("=" * 78)
print("M32/86 — CU7：L214 殘留分解")
print("=" * 78)
null = json.load(open(os.path.join(OUT, "40_random_null.json"), encoding="utf-8"))["table"]
res = {}
for m, kind in CHAIN:
    nmax = m // 2
    Gobs, dobs = [], []
    Gall = []                 # [n][j]
    Dall = []
    for n in range(1, nmax + 1):
        vals, s2, s3 = sets_for(m, n)
        tgt = np.array([float(vals[n - 1])])
        Gg, dg = gap_vec(tgt, s2, s3)
        Gobs.append(float(Gg[0]))
        dobs.append(float(dg[0]))
        T = s3[0] + (s3[-1] - s3[0]) * RNG.random(NR)
        Gr, dr = gap_vec(T, s2, s3)
        Gall.append(Gr)
        Dall.append(dr)
    Gobs = np.array(Gobs)
    dobs = np.array(dobs)
    med = float(np.median(Gobs))
    Gmat = np.vstack(Gall)           # (nmax, NR)
    out = {}
    for t in (0.01, 0.03, 0.10):
        cnt_obs = int((Gobs < t * med).sum())
        cnt_null = (Gmat < t * med).sum(axis=0)
        out[f"cnt_{t}"] = {"obs": cnt_obs, "null_med": float(np.median(cnt_null)),
                           "null_lo": float(np.quantile(cnt_null, 0.025)),
                           "null_hi": float(np.quantile(cnt_null, 0.975))}
    minG_obs = float(Gobs.min())
    minG_mat = Gmat.min(axis=0)
    Ueff_obs = float(2 * dobs.min() / minG_obs)
    Dmat = np.vstack(Dall)
    dmin_null = Dmat.min(axis=0)
    Ueff_null = float(2 * np.median(dmin_null) / np.median(minG_mat))
    # null 之 δ_min：以同一隨機 G 配隨機 U 不便；改用 CU5b/CU6b 之 obs/null 比值
    rho_obs = null[str(m)]["ratio"]
    rG = minG_obs / float(np.median(minG_mat))
    res[str(m)] = {"kind": kind, "nmax": nmax, "med_G": med,
                   "minG_obs": minG_obs, "minG_null_med": float(np.median(minG_mat)),
                   "ratio_G": rG, "U_eff_obs": Ueff_obs, "U_eff_null": Ueff_null,
                   "rho_obs": rho_obs, "residual": rho_obs / rG,
                   **out}
    print(f"  m={m:<4}({kind}) med G {med:.3e}｜minG 比 {rG:6.3f}｜U_eff(obs) {Ueff_obs:.4f}"
          f"｜ρ_obs {rho_obs:7.2f}｜殘留 ρ/ratio_G {rho_obs/rG:6.2f}")
    for t in (0.01, 0.03, 0.10):
        c = out[f"cnt_{t}"]
        print(f"      t={t:<5} cnt_obs {c['obs']:<3} vs null 中位 {c['null_med']:6.1f}"
              f" [{c['null_lo']:.0f}, {c['null_hi']:.0f}]")

fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    tag = "[PASS] " if cond else ("[FAIL] " if kind == "machine" else "[預言否] ")
    print("  " + tag + name + (f"  {detail}" if detail else ""))


sig = {k: v for k, v in res.items() if v["kind"] == "sig"}
ctrl = {k: v for k, v in res.items() if v["kind"] == "ctrl"}
gate("M1 每鏈 n_max ≥ 28", all(v["nmax"] >= 28 for v in res.values()),
     str({k: v["nmax"] for k, v in res.items()}))
gate("M2 每 n 抽樣 = 200", NR == 200, f"NR = {NR}")
gate("P1 三顯著鏈 t=0.10：cnt_obs ≤ 1 且 null 中位 ≥ 3",
     all(v["cnt_0.1"]["obs"] <= 1 and v["cnt_0.1"]["null_med"] >= 3 for v in sig.values()),
     str({k: (v["cnt_0.1"]["obs"], v["cnt_0.1"]["null_med"]) for k, v in res.items()}),
     kind="prediction")
gate("P2 殘留 ρ/ratio_G ∈ [3, 12]（三顯著鏈）",
     all(3 <= v["residual"] <= 12 for v in sig.values()),
     str({k: round(v["residual"], 2) for k, v in sig.items()}), kind="prediction")
gate("P4 殘留 / (U_eff_obs/U_eff_null) ∈ [0.5, 1.5]（三顯著鏈）",
     all(0.5 <= (v["residual"] / (v["U_eff_obs"] / v["U_eff_null"])) <= 1.5 for v in sig.values()),
     str({k: round(v["residual"] / (v["U_eff_obs"] / v["U_eff_null"]), 3) for k, v in sig.items()}),
     kind="prediction")
gate("P3 對照鏈 cnt_obs 落 null 95% 帶內（t=0.10）",
     all(v["cnt_0.1"]["null_lo"] <= v["cnt_0.1"]["obs"] <= v["cnt_0.1"]["null_hi"]
         for v in ctrl.values()),
     str({k: (v["cnt_0.1"]["obs"], v["cnt_0.1"]["null_lo"], v["cnt_0.1"]["null_hi"])
          for k, v in ctrl.items()}), kind="prediction")

res["fail"] = fail
with open(os.path.join(OUT, "86_cu7_decomp.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  FAIL = {fail}")
sys.exit(1 if fail else 0)