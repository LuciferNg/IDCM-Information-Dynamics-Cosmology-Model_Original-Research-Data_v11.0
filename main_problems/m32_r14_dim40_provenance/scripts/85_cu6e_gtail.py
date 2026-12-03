#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""85 — CU6e：G 之下尾（凍結 docs/113）"""
import json
import math
import os
import sys
from itertools import combinations_with_replacement

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "data")
CHAIN = [(60, "ctrl"), (88, "ctrl"), (132, "sig"), (144, "sig"), (240, "sig")]
NR = 200
RNG = np.random.default_rng(20261210)


def sets_for(m, n):
    vals = np.array([2.0 - 2.0 * np.cos(2.0 * np.pi * k / m) for k in range(1, n + 1)])
    i2 = [(a, b) for a, b in combinations_with_replacement(range(n), 2)]
    s2 = np.sort(vals[[p[0] for p in i2]] + vals[[p[1] for p in i2]])
    i3 = [(a, b, c) for a, b, c in combinations_with_replacement(range(n), 3)]
    s3 = np.sort(vals[[p[0] for p in i3]] + vals[[p[1] for p in i3]] + vals[[p[2] for p in i3]])
    return vals, s2, s3


def gap_vec(T, s2, s3):
    """回傳每個目標所在之間隙長度與 δ。"""
    lo = np.full(T.size, -np.inf)
    hi = np.full(T.size, np.inf)
    n3 = s3.size
    for k in range(s2.size):
        base = s2[k]
        x = T - base
        j = np.searchsorted(s3, x, side="left")
        # 左鄰
        ok = j > 0
        if ok.any():
            v = base + s3[np.clip(j - 1, 0, n3 - 1)]
            upd = ok & (v < T) & (v > lo)
            lo = np.where(upd, v, lo)
        # 右鄰
        j2 = j + (np.take(s3, np.clip(j, 0, n3 - 1)) < x)
        ok2 = j2 < n3
        if ok2.any():
            v2 = base + s3[np.clip(j2, 0, n3 - 1)]
            upd2 = ok2 & (v2 > T) & (v2 < hi)
            hi = np.where(upd2, v2, hi)
    G = hi - lo
    d = np.minimum(T - lo, hi - T)
    return G, d


print("=" * 78)
print("M32/85 — CU6e：G 之下尾")
print("=" * 78)
null = json.load(open(os.path.join(OUT, "40_random_null.json"), encoding="utf-8"))["table"]
res = {}
for m, kind in CHAIN:
    nmax = m // 2
    gmin_obs = np.inf
    minGj = np.full(NR, np.inf)
    for n in range(1, nmax + 1):
        vals, s2, s3 = sets_for(m, n)
        tgt = np.array([float(vals[n - 1])])
        Gg, dg = gap_vec(tgt, s2, s3)
        if np.isfinite(Gg[0]) and Gg[0] < gmin_obs:
            gmin_obs = float(Gg[0])
        T = s3[0] + (s3[-1] - s3[0]) * RNG.random(NR)
        Gr, dr = gap_vec(T, s2, s3)
        np.minimum(minGj, np.nan_to_num(Gr, nan=np.inf, posinf=np.inf), out=minGj)
    lo, med, hi = np.quantile(minGj, [0.025, 0.5, 0.975])
    pct = float((minGj <= gmin_obs).mean())
    res[str(m)] = {"kind": kind, "nmax": nmax, "minG_obs": gmin_obs,
                   "minG_null_lo": float(lo), "minG_null_med": float(med),
                   "minG_null_hi": float(hi), "pct": pct,
                   "ratio": gmin_obs / med if med > 0 else float("inf"),
                   "rho_obs": null[str(m)]["ratio"]}
    print(f"  m={m:<4}({kind}) minG_γ {gmin_obs:.4e}｜null 95% [{lo:.4e}, {hi:.4e}]"
          f"｜中位 {med:.4e}｜比 {gmin_obs/med:7.2f}｜百分位 {pct:.3f}"
          f"｜ρ_obs {null[str(m)]['ratio']:7.2f}")

mk = list(res)
x = np.log([res[k]["ratio"] for k in mk])
y = np.log([res[k]["rho_obs"] for k in mk])
rx = np.argsort(np.argsort(x)).astype(float)
ry = np.argsort(np.argsort(y)).astype(float)
rx -= rx.mean()
ry -= ry.mean()
sp = float((rx @ ry) / math.sqrt((rx @ rx) * (ry @ ry)))
print(f"  Spearman(log ratio, log ρ) = {sp:+.4f}")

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
gate("M2 每 n 抽樣 200", NR == 200, f"NR = {NR}")
gate("P1 minG_γ > null 97.5 百分位（三顯著鏈）",
     all(v["minG_obs"] > v["minG_null_hi"] for v in sig.values()),
     str({k: round(v["pct"], 3) for k, v in res.items()}), kind="prediction")
gate("P2 對照鏈落於 95% 帶內",
     all(v["minG_null_lo"] <= v["minG_obs"] <= v["minG_null_hi"] for v in ctrl.values()),
     str({k: round(v["pct"], 3) for k, v in ctrl.items()}), kind="prediction")
gate("P3 Spearman(log ratio, log ρ) ≥ 0.80", sp >= 0.80, f"{sp:+.4f}", kind="prediction")

res["fail"] = fail
res["spearman"] = sp
with open(os.path.join(OUT, "85_cu6e_gtail.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  FAIL = {fail}")
sys.exit(1 if fail else 0)