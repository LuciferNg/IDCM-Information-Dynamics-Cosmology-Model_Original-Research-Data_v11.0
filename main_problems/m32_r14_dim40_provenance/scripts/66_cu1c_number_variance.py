#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""66 — CU1c：5 和多重集之數目方差 Σ²(L)（凍結 docs/85）"""
import json
import math
import os
import sys
from itertools import combinations_with_replacement

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "data")
CFG = [(180, 20), (180, 30), (180, 40), (240, 20), (240, 30), (240, 40)]
LS = [8, 16, 32, 64]


def build(m, n):
    vals = np.array([2.0 - 2.0 * np.cos(2.0 * np.pi * k / m) for k in range(1, n + 1)])
    i2 = np.array([(a, b) for a, b in combinations_with_replacement(range(n), 2)])
    s2 = np.sort(vals[i2[:, 0]] + vals[i2[:, 1]])
    i3 = np.array([(a, b, c) for a, b, c in combinations_with_replacement(range(n), 3)])
    s3 = np.sort(vals[i3[:, 0]] + vals[i3[:, 1]] + vals[i3[:, 2]])
    return s2, s3


def cum_count(xs, s2, s3):
    """對每個 x，計 5 和 ≤ x 之數（含重數）"""
    out = np.empty(len(xs), dtype=np.int64)
    for i, x in enumerate(xs):
        lo = np.searchsorted(s3, x - s2, side="right")
        out[i] = lo.sum()
    return out


print("=" * 78)
print("M32/66 — CU1c：Σ²(L) 二階判別")
print("=" * 78)
res = {}
fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    print(("  [PASS] " if kind == "machine" else ("  [預言中] " if cond else "  [預言否] ")) + name
          + (f"  {detail}" if detail else ""))


for m, n in CFG:
    s2, s3 = build(m, n)
    lo_x = float(s3[0] + s2[0])
    hi_x = float(s3[-1] + s2[-1])
    # 取中央 99% 之計數窗（以等分探測）
    probe = np.linspace(lo_x, hi_x, 201)
    cc = cum_count(probe, s2, s3)
    total = int(cc[-1])
    # 找 cum ≥ 0.5%、≥ 99.5% 之位置
    i_lo = int(np.searchsorted(cc, 0.005 * total))
    i_hi = int(np.searchsorted(cc, 0.995 * total))
    a, b = float(probe[min(i_lo, 200)]), float(probe[min(i_hi, 200)])
    count = int(cum_count(np.array([b]), s2, s3)[0] - cum_count(np.array([a]), s2, s3)[0])
    s = (b - a) / max(count, 1)
    row = {"n": n, "window": [a, b], "count": count, "spacing": s, "r": {}}
    print(f"  m={m} n={n:<3} 窗內計數 {count:<9} 平均間距 {s:.3e}")
    for L in LS:
        nb = int((b - a) / (L * s))
        if nb < 20 or count < 1e5:
            row["r"][L] = None
            print(f"    L={L:<3} bin 數 {nb:<6} 或計數不足 ⟹ 跳過")
            continue
        edges = a + np.arange(nb + 1) * (L * s)
        cs = cum_count(edges, s2, s3)
        bins = np.diff(cs)
        var = float(np.var(bins, ddof=1))
        row["r"][L] = {"bins": nb, "var": var, "ratio": var / L}
        print(f"    L={L:<3} bin 數 {nb:<6} Var {var:.3f}｜Σ²/L {var/L:.3f}")
    res[f"{m}_{n}"] = row

# 判別（以每配置 r(L) 之趨勢）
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
    r2 = 1 - ss_res / ss_tot if ss_tot > 0 else 1.0
    return {"r_first": float(rs[0]), "r_last": float(rs[-1]), "R2_lin_Σ2_vs_L": r2,
            "spread": float((rs.max() - rs.min()) / rs.mean())}


trends = {k: trend(v) for k, v in res.items()}
for k, t in trends.items():
    print(f"  判別 {k}：r(L) {t['r_first']:.3f} → {t['r_last']:.3f}｜R²(Σ²∝L) {t['R2_lin_Σ2_vs_L']:.4f}"
          f"｜spread {t['spread']:.3f}")

ok_rigid = [k for k, t in trends.items() if t["r_first"] > t["r_last"]]
ok_p2 = [k for k, t in trends.items() if t["r_last"] <= 0.70]
ok_pois = [k for k, t in trends.items() if t["R2_lin_Σ2_vs_L"] >= 0.99 and t["spread"] <= 0.15]
gate("M1 每配置窗內計數 ≥ 1e5", all(v["count"] >= 1e5 for v in res.values()),
     str({k: v["count"] for k, v in res.items()}))
gate("M2 每配置至少 3 個 L 可算", all(sum(1 for L in LS if v["r"].get(L)) >= 3 for v in res.values()),
     str({k: sum(1 for L in LS if v["r"].get(L)) for k, v in res.items()}))
gate("P1 r(L) 下降（多數配置）", len(ok_rigid) >= math.ceil(len(trends) / 2),
     f"{len(ok_rigid)}/{len(trends)}", kind="prediction")
gate("P2 r(L=64) ≤ 0.70（多數配置）", len(ok_p2) >= math.ceil(len(trends) / 2),
     f"{len(ok_p2)}/{len(trends)}", kind="prediction")
gate("P3 Σ² ∝ L（R²≥0.99 且 spread≤0.15，多數配置）", len(ok_pois) >= math.ceil(len(trends) / 2),
     f"{len(ok_pois)}/{len(trends)}", kind="prediction")

res["trends"] = trends
res["fail"] = fail
with open(os.path.join(OUT, "66_cu1c_number_variance.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  FAIL = {fail}")
sys.exit(1 if fail else 0)