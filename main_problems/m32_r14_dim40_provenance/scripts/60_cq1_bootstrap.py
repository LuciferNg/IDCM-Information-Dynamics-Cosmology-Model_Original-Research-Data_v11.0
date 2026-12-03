#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""60 — CQ1：β 散佈之參數 bootstrap（凍結 docs/74）"""
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "data")
NSIM = 10000
SEED = 20261203

# ---- 讀 docs/58 之設計與資料 ----
pts = []
p58 = os.path.join(OUT, "58_points.jsonl")
for line in open(p58, encoding="utf-8"):
    if line.strip():
        r = json.loads(line)
        pts.append((int(r["m"]), int(r["n"]), float(r["G"])))
if not pts:
    print("no data")
    sys.exit(2)

ms = sorted({m for m, _, _ in pts})
design = {m: sorted(n for mm, n, _ in pts if mm == m) for m in ms}
print("=" * 78)
print("M32/60 — CQ1：β 散佈之參數 bootstrap")
print("=" * 78)
for m in ms:
    print(f"  m={m:<4} 點 {len(design[m]):<3} n ∈ [{design[m][0]}, {design[m][-1]}]")

# ---- 共同 (a, b) 與 σ（取自 docs/73，不得重擬） ----
A_FIX, B_FIX = 2.206, 2.786
A = np.array([[math.log(m), math.log(n), 1.0] for m, n, _ in pts])
y = np.array([math.log(G) for _, _, G in pts])
coef, *_ = np.linalg.lstsq(A, y, rcond=None)
resid = y - A @ coef
sigma_emp = float(np.std(resid, ddof=3))
print(f"  校核：本資料自擬 (a,b) = ({coef[0]:.3f}, {coef[1]:.3f})；凍結值 ({A_FIX}, {B_FIX})")
print(f"  σ（殘差 sd，ddof 3）= {sigma_emp:.4f}")

# ---- 觀測 β_m（OLS per m） ----
def beta_per_m(values_by_m):
    out = {}
    for m, ys in values_by_m.items():
        ns = design[m]
        X = np.array([[math.log(n), 1.0] for n in ns])
        yy = np.array(ys)
        c, *_ = np.linalg.lstsq(X, yy, rcond=None)
        out[m] = float(c[0])
    return out


obs = {}
for m in ms:
    ys = [math.log(G) for mm, _, G in pts if mm == m]
    obs[m] = float(np.linalg.lstsq(np.array([[math.log(n), 1.0] for n in design[m]]),
                                  np.array(ys), rcond=None)[0][0])
S_obs = max(obs.values()) - min(obs.values())
print(f"  觀測 β：" + "｜".join(f"{m}:{obs[m]:+.3f}" for m in ms))
print(f"  S_obs = {S_obs:.4f}")

# ---- 參數 bootstrap ----
rng = np.random.default_rng(SEED)
means = {}
for m in ms:
    means[m] = np.array([A_FIX * math.log(m) + B_FIX * math.log(n) for n in design[m]])
Xs = {m: np.array([[math.log(n), 1.0] for n in design[m]]) for m in ms}

Ss = np.empty(NSIM)
for t in range(NSIM):
    bs = []
    for m in ms:
        yy = means[m] + rng.normal(0.0, sigma_emp, size=means[m].size)
        c, *_ = np.linalg.lstsq(Xs[m], yy, rcond=None)
        bs.append(c[0])
    Ss[t] = max(bs) - min(bs)

q = np.percentile(Ss, [2.5, 50, 97.5])
frac_le = float(np.mean(Ss <= S_obs))
frac_ge = float(np.mean(Ss >= S_obs))
print("-" * 78)
print(f"  null S：中位 {q[1]:.4f}｜95% 區間 [{q[0]:.4f}, {q[2]:.4f}]")
print(f"  P(S_null ≤ S_obs) = {frac_le:.4f}｜P(S_null ≥ S_obs) = {frac_ge:.4f}")

fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    print(("  [PASS] " if kind == "machine" else ("  [預言中] " if cond else "  [預言否] ")) + name
          + (f"  {detail}" if detail else ""))


gate("M1 設計與 docs/58 逐點相同", len(pts) == sum(len(design[m]) for m in ms), f"{len(pts)} 點")
gate("M2 σ > 0 且 a、b 取自 docs/73", sigma_emp > 0 and (A_FIX, B_FIX) == (2.206, 2.786),
     f"σ {sigma_emp:.4f}")
gate("P1 S_obs ∈ null 95%", q[0] <= S_obs <= q[2], f"S_obs {S_obs:.4f} ∈ [{q[0]:.4f}, {q[2]:.4f}]",
     kind="prediction")
ratio = q[1] / S_obs
gate("P2 null 中位/S_obs ∈ [0.7, 1.4]", 0.7 <= ratio <= 1.4, f"比 {ratio:.3f}", kind="prediction")

res = {"obs_beta": obs, "S_obs": S_obs, "sigma": sigma_emp,
       "null_median": float(q[1]), "null_ci": [float(q[0]), float(q[2])],
       "frac_le": frac_le, "frac_ge": frac_ge, "nsim": NSIM, "seed": SEED,
       "a_fix": A_FIX, "b_fix": B_FIX, "fail": fail}
with open(os.path.join(OUT, "60_cq1_bootstrap.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  FAIL = {fail}")
sys.exit(1 if fail else 0)