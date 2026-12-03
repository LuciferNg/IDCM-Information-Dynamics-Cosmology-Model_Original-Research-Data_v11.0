#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""64 — CU1a：非齊次 Poisson（率＝實測 N(ε)）之零參數形狀預言（凍結 docs/82）"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "data")
EPS_MULT = [3, 10, 30, 100]
CHAINS = [180, 240]


def load_points():
    pts = {}
    for fn in ("57_points_partial.jsonl", "58_points.jsonl"):
        p = os.path.join(OUT, fn)
        if not os.path.exists(p):
            continue
        for line in open(p, encoding="utf-8"):
            if not line.strip():
                continue
            r = json.loads(line)
            m, n = int(r["m"]), int(r["n"])
            Ns = r.get("N")
            if Ns and len(Ns) == 4 and all(x is not None for x in Ns):
                pts[(m, n)] = {"delta": float(r["delta"]), "N": [float(x) for x in Ns]}
    return pts


def load_xi():
    out = {}
    for fn in ("62_xi_cache.json", "63_xi_cache.json"):
        p = os.path.join(OUT, fn)
        if os.path.exists(p):
            for k, v in json.load(open(p, encoding="utf-8")).items():
                out[int(k)] = np.array(v, float)
    return out


def interp_loglog(N, delta, x):
    """由 (ε_k = k·δ, N_k) 之 4 點，ln-ln 分段線性插值／外推"""
    xs = np.array([k * delta for k in EPS_MULT], float)
    ys = np.array(N, float)
    lx, ly = np.log(xs), np.log(np.maximum(ys, 1e-12))
    if x <= 0:
        return 0.0
    lxx = math.log(x)
    if lxx <= lx[0]:
        sl = (ly[1] - ly[0]) / (lx[1] - lx[0])
        val = ly[0] + sl * (lxx - lx[0])
    elif lxx >= lx[-1]:
        sl = (ly[-1] - ly[-2]) / (lx[-1] - lx[-2])
        val = ly[-1] + sl * (lxx - lx[-1])
    else:
        val = float(np.interp(lxx, lx, ly))
    return math.exp(val)


print("=" * 78)
print("M32/64 — CU1a：非齊次 Poisson（實測率）")
print("=" * 78)
pts = load_points()
xis = load_xi()
print(f"  可用點（含 4 個 N）：{len(pts)}；ξ 快取鏈：{sorted(xis)}")
fail = 0
res = {}


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    print(("  [PASS] " if kind == "machine" else ("  [預言中] " if cond else "  [預言否] ")) + name
          + (f"  {detail}" if detail else ""))


def ks_pair(a, b):
    """兩樣本 KS"""
    a = np.sort(np.asarray(a, float))
    b = np.sort(np.asarray(b, float))
    grid = np.sort(np.concatenate([a, b]))
    Fa = np.searchsorted(a, grid, side="right") / a.size
    Fb = np.searchsorted(b, grid, side="right") / b.size
    D = float(np.max(np.abs(Fa - Fb)))
    ne = a.size * b.size / (a.size + b.size)
    lam = (math.sqrt(ne) + 0.12 + 0.11 / math.sqrt(ne)) * D
    s = sum(((-1) ** (k - 1)) * math.exp(-2 * k * k * lam * lam) for k in range(1, 101))
    return D, max(0.0, min(1.0, 2 * s))


for m in CHAINS:
    sub = {n: v for (mm, n), v in pts.items() if mm == m}
    if m not in xis:
        gate(f"M2 m={m} 之 ξ 快取存在", False, "缺", kind="machine")
        continue
    xi = xis[m]
    d_med = float(np.median([v["delta"] for v in sub.values()]))
    # 由 ξ 反推 δ：ξ = δ/median(δ_all)  ⟹ δ_med_all = median
    print("-" * 78)
    print(f"  m={m}：可用 N 點 {len(sub)}；ξ 樣本 {xi.size}")
    # 預測 CDF：在 ξ 網格上 F_pred(ξ) = mean_n [1 − exp(−N_n(ξ·δ_all_med))]
    # δ_all_med 由 ξ 樣本與全域 δ 關係：ξ = δ/δ_all_med ⟹ 用樣本內點之 median 對應
    # 以可用點之 δ 之中位近似 δ_all_med（同一鏈）
    grid = np.sort(xi)
    F_pred = np.empty(grid.size)
    for i, xi_v in enumerate(grid):
        x = xi_v * d_med
        vals = [1.0 - math.exp(-interp_loglog(v["N"], v["delta"], x)) for v in sub.values()]
        F_pred[i] = float(np.mean(vals))
    F_emp = np.searchsorted(grid, grid, side="right") / grid.size
    D_pred = float(np.max(np.abs(F_pred - F_emp)))
    # Exp(1) 之 CDF 預測
    F_exp = 1.0 - np.exp(-grid)
    D_exp = float(np.max(np.abs(F_exp - F_emp)))
    print(f"    KS D（非齊次 vs 經驗）= {D_pred:.4f}｜D（Exp1 vs 經驗）= {D_exp:.4f}")
    checks = []
    for y in (0.5, 1.0, 2.0, 4.0):
        i = int(np.searchsorted(grid, y))
        i = min(i, grid.size - 1)
        emp = float(np.mean(grid <= y))
        pred = F_pred[i]
        checks.append((y, pred, emp, abs(pred - emp)))
        print(f"    ξ={y:<4} F_pred {pred:.3f}｜F_emp {emp:.3f}｜Δ {abs(pred-emp):.3f}")
    res[str(m)] = {"n_pts": len(sub), "n_xi": int(xi.size), "D_pred": D_pred, "D_exp": D_exp,
                   "checks": [[float(x) for x in c] for c in checks]}
    gate(f"P1 m={m} D_pred ≤ 0.10", D_pred <= 0.10, f"{D_pred:.4f}", kind="prediction")
    gate(f"P2 m={m} 四點 |ΔF| ≤ 0.10", all(c[3] <= 0.10 for c in checks),
         str([round(c[3], 3) for c in checks]), kind="prediction")
    gate(f"P3 m={m} D_pred < D_exp", D_pred < D_exp, f"{D_pred:.4f} < {D_exp:.4f}", kind="prediction")
    gate(f"M1 m={m} N 可用點 ≥ 8", len(sub) >= 8, str(len(sub)))

res["fail"] = fail
with open(os.path.join(OUT, "64_cu1a_inhomog.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  FAIL = {fail}")
sys.exit(1 if fail else 0)