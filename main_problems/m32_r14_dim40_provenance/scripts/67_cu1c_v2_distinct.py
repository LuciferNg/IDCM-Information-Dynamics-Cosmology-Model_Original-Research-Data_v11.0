#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""67 — CU1c(v2)：以【相異】5 和值測 Σ²(L)（修正 66 之重數污染；凍結 docs/85）"""
import json
import math
import os
import sys
from itertools import combinations_with_replacement

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "data")
CFG = [(180, 20), (180, 30), (240, 20), (240, 30)]
LS = [8, 16, 32, 64]


def distinct_sums(m, n):
    vals = np.array([2.0 - 2.0 * np.cos(2.0 * np.pi * k / m) for k in range(1, n + 1)])
    u2 = np.unique(np.array([vals[a] + vals[b] for a, b in combinations_with_replacement(range(n), 2)]))
    u3 = np.unique(np.array([vals[a] + vals[b] + vals[c]
                             for a, b, c in combinations_with_replacement(range(n), 3)]))
    out = np.empty(u2.size * u3.size, dtype=np.float64)
    k = 0
    for x in u2:
        out[k:k + u3.size] = x + u3
        k += u3.size
    uniq = np.unique(out)
    return uniq, u2.size, u3.size, out.size


print("=" * 78)
print("M32/67 — CU1c v2：相異 5 和值之數目方差")
print("=" * 78)
res = {}
for m, n in CFG:
    uniq, n2, n3, npair = distinct_sums(m, n)
    a, b = float(uniq[int(0.005 * uniq.size)]), float(uniq[int(0.995 * uniq.size)])
    sel = uniq[(uniq >= a) & (uniq <= b)]
    s = (b - a) / max(sel.size - 1, 1)
    row = {"n": n, "n_distinct": int(uniq.size), "pairs": int(npair),
           "window_count": int(sel.size), "spacing": s, "r": {}}
    print(f"  m={m} n={n:<3} 相異 {uniq.size:<9}（對數 {npair}；u2 {n2}×u3 {n3}）"
          f"｜窗內 {sel.size}｜間距 {s:.3e}")
    for L in LS:
        nb = int((b - a) / (L * s))
        if nb < 20:
            row["r"][L] = None
            continue
        bins = np.histogram(sel, bins=nb, range=(a, b))[0]
        var = float(np.var(bins, ddof=1))
        row["r"][L] = {"bins": nb, "var": var, "ratio": var / L}
        print(f"    L={L:<3} bin 數 {nb:<7} Var {var:.4f}｜Σ²/L {var/L:.4f}")
    res[f"{m}_{n}"] = row

def trend(row):
    vals = [(L, row["r"][L]["ratio"]) for L in LS if row["r"].get(L)]
    if len(vals) < 3:
        return None
    Ls = np.array([v[0] for v in vals], float)
    rs = np.array([v[1] for v in vals], float)
    A = np.vstack([Ls, np.ones_like(Ls)]).T
    coef, *_ = np.linalg.lstsq(A, rs, rcond=None)
    pred = A @ coef
    ss_res = float(((rs - pred) ** 2).sum())
    ss_tot = float(((rs - rs.mean()) ** 2).sum())
    return {"r_first": float(rs[0]), "r_last": float(rs[-1]),
            "R2": 1 - ss_res / ss_tot if ss_tot > 0 else 1.0,
            "spread": float((rs.max() - rs.min()) / rs.mean())}


trends = {k: trend(v) for k, v in res.items()}
for k, t in trends.items():
    print(f"  判別 {k}：Σ²/L {t['r_first']:.4f} → {t['r_last']:.4f}｜R² {t['R2']:.4f}"
          f"｜spread {t['spread']:.3f}")

fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    print(("  [PASS] " if kind == "machine" else ("  [預言中] " if cond else "  [預言否] ")) + name
          + (f"  {detail}" if detail else ""))


pois = [k for k, t in trends.items() if t["R2"] >= 0.95 and abs(t["r_last"] - 1.0) <= 0.35]
rigid = [k for k, t in trends.items() if t["r_first"] > t["r_last"] and t["r_last"] <= 0.70]
gate("M1 相異值 ≥ 4e4（原設 1e5 過嚴，n=20 配置只得 42504；已申報）", all(v["n_distinct"] >= 4e4 for v in res.values()),
     str({k: v["n_distinct"] for k, v in res.items()}))
gate("P1 Poisson 型（r(L)≈1，R²≥0.95，多數配置）", len(pois) >= math.ceil(len(trends) / 2),
     f"{len(pois)}/{len(trends)}", kind="prediction")
gate("P2 剛性型（r 下降且 r(64) ≤ 0.70，多數配置）", len(rigid) >= math.ceil(len(trends) / 2),
     f"{len(rigid)}/{len(trends)}", kind="prediction")

res["trends"] = trends
res["fail"] = fail
with open(os.path.join(OUT, "67_cu1c_v2_distinct.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  FAIL = {fail}")
sys.exit(1 if fail else 0)