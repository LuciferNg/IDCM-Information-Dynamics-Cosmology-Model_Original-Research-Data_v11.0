#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""87 — CU7b：殘留分解（同一 null 集合；凍結 docs/117）"""
import json
import os
import sys
from itertools import combinations_with_replacement

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "data")
CHAIN = [(60, "ctrl"), (88, "ctrl"), (132, "sig"), (144, "sig"), (240, "sig")]
NR = 200
RNG = np.random.default_rng(20261212)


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
print("M32/87 — CU7b：殘留分解（同一 null 集合）")
print("=" * 78)
res = {}
for m, kind in CHAIN:
    nmax = m // 2
    Gobs, dobs, Gall, Dall = [], [], [], []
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
    Gmat = np.vstack(Gall)
    Dmat = np.vstack(Dall)
    med = float(np.median(Gobs))
    cnt_obs = int((Gobs < 0.10 * med).sum())
    cnt_null = (Gmat < 0.10 * med).sum(axis=0)
    dmin_obs = float(dobs.min())
    gmin_obs = float(Gobs.min())
    dmin_null = Dmat.min(axis=0)
    gmin_null = Gmat.min(axis=0)
    rho_eff = dmin_obs / float(np.median(dmin_null))
    rG = gmin_obs / float(np.median(gmin_null))
    Uo = 2 * dmin_obs / gmin_obs
    Un = 2 * float(np.median(dmin_null)) / float(np.median(gmin_null))
    res[str(m)] = {"kind": kind, "nmax": nmax,
                   "dmin_obs": dmin_obs, "dmin_null_med": float(np.median(dmin_null)),
                   "gmin_obs": gmin_obs, "gmin_null_med": float(np.median(gmin_null)),
                   "rho_eff": rho_eff, "ratio_G": rG,
                   "residual": rho_eff / rG, "U_eff_obs": Uo, "U_eff_null": Un,
                   "cnt_obs": cnt_obs, "cnt_null_med": float(np.median(cnt_null)),
                   "cnt_ratio": (float(np.median(cnt_null)) / cnt_obs) if cnt_obs > 0 else float("inf")}
    print(f"  m={m:<4}({kind}) ρ_eff {rho_eff:7.2f}｜ratio_G {rG:6.3f}｜殘留 {rho_eff/rG:6.2f}"
          f"｜U_eff {Uo:.3f} vs {Un:.3f}｜cnt {cnt_obs} vs {np.median(cnt_null):.1f}")

fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    tag = "[PASS] " if cond else ("[FAIL] " if kind == "machine" else "[預言否] ")
    print("  " + tag + name + (f"  {detail}" if detail else ""))


sig = {k: v for k, v in res.items() if v["kind"] == "sig"}
ctrl = {k: v for k, v in res.items() if v["kind"] == "ctrl"}
ref = {"132": 20.33, "144": 22.25, "240": 22.17}
gate("M1 每鏈 n_max ≥ 28", all(v["nmax"] >= 28 for v in res.values()),
     str({k: v["nmax"] for k, v in res.items()}))
gate("M2 每 n 抽樣 = 200", NR == 200, f"NR = {NR}")
gate("M3 哨兵：ρ_eff 與 CU6b 相對差 ≤ 30%",
     all(abs(v["rho_eff"] / ref[k] - 1) <= 0.30 for k, v in sig.items()),
     str({k: (round(v["rho_eff"], 2), ref[k]) for k, v in sig.items()}))
gate("P1 ρ_eff ∈ [15, 30]（三顯著鏈）",
     all(15 <= v["rho_eff"] <= 30 for v in sig.values()),
     str({k: round(v["rho_eff"], 2) for k, v in sig.items()}), kind="prediction")
gate("P2 residual ∈ [3.0, 12.0]（三顯著鏈）",
     all(3.0 <= v["residual"] <= 12.0 for v in sig.values()),
     str({k: round(v["residual"], 2) for k, v in sig.items()}), kind="prediction")
gate("P3 residual / (U_eff_obs/U_eff_null) ∈ [0.5, 1.5]（三顯著鏈）",
     all(0.5 <= v["residual"] / (v["U_eff_obs"] / v["U_eff_null"]) <= 1.5 for v in sig.values()),
     str({k: round(v["residual"] / (v["U_eff_obs"] / v["U_eff_null"]), 3) for k, v in sig.items()}),
     kind="prediction")
gate("P4 cnt 比 ≥ 2.5×（三顯著鏈）",
     all(v["cnt_ratio"] >= 2.5 for v in sig.values()),
     str({k: round(v["cnt_ratio"], 2) for k, v in sig.items()}), kind="prediction")
gate("P5 對照鏈 ρ_eff ∈ [0.3, 5]",
     all(0.3 <= v["rho_eff"] <= 5 for v in ctrl.values()),
     str({k: round(v["rho_eff"], 2) for k, v in ctrl.items()}), kind="prediction")

res["fail"] = fail
with open(os.path.join(OUT, "87_cu7b_decomp.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  FAIL = {fail}")
sys.exit(1 if fail else 0)