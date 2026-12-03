#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""71 — CU1g：λ(n, m) 之標度律（描述量；凍結 docs/91）"""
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
CHAINS = [88, 120, 144, 180, 240]
MULT = 100.0


def build(m, n):
    vals = np.array([2.0 - 2.0 * np.cos(2.0 * np.pi * k / m) for k in range(1, n + 1)])
    i2 = np.array([(a, b) for a, b in combinations_with_replacement(range(n), 2)])
    s2 = np.sort(vals[i2[:, 0]] + vals[i2[:, 1]])
    i3 = np.array([(a, b, c) for a, b, c in combinations_with_replacement(range(n), 3)])
    s3 = np.sort(vals[i3[:, 0]] + vals[i3[:, 1]] + vals[i3[:, 2]])
    return vals, s2, s3


print("=" * 78)
print("M32/71 — CU1g：λ(n,m) 標度律")
print("=" * 78)
rows = []
per_chain = {}
for m in CHAINS:
    n_all, dv, argmins, sec = F.delta_argmins(m)
    ns, lams = [], []
    for n in range(1, n_all + 1):
        acc = mp.mpf(0)
        for t in argmins[n - 1]:
            acc += 2 - 2 * mp.cos(2 * mp.pi * (int(t) + 1) / m)
        d = float(abs(acc - (2 - 2 * mp.cos(2 * mp.pi * n / m))))
        if d <= 0:
            continue
        vals, s2, s3 = build(m, n)
        tgt = float(vals[n - 1])
        eps = MULT * d
        tot = 0
        for k in range(s2.size):
            lo = np.searchsorted(s3, tgt - eps - s2[k], side="left")
            hi = np.searchsorted(s3, tgt + eps - s2[k], side="right")
            tot += int(hi - lo)
        lam = max(tot, 1) / (2.0 * eps)
        rows.append((math.log(n), math.log(m), math.log(lam)))
        ns.append(n)
        lams.append(lam)
    ns = np.array(ns, float)
    lams = np.array(lams, float)
    A = np.vstack([np.log(ns), np.ones_like(ns)]).T
    coef, *_ = np.linalg.lstsq(A, np.log(lams), rcond=None)
    resid = np.log(lams) - A @ coef
    per_chain[str(m)] = {"a_m": float(coef[0]), "c_m": float(coef[1]),
                         "sd_resid": float(np.std(resid, ddof=2)), "n_pts": int(ns.size)}
    print(f"  m={m}：n 點 {ns.size}｜斜率 a_m {coef[0]:+.3f}｜殘差 sd {np.std(resid, ddof=2):.3f}")

X = np.array([[r[0], r[1], 1.0] for r in rows])
y = np.array([r[2] for r in rows])
coef, *_ = np.linalg.lstsq(X, y, rcond=None)
pred = X @ coef
ss_res = float(((y - pred) ** 2).sum())
ss_tot = float(((y - y.mean()) ** 2).sum())
R2 = 1 - ss_res / ss_tot
print(f"  池化（{len(rows)} 點）：a(n) {coef[0]:+.4f}｜b(m) {coef[1]:+.4f}｜R² {R2:.4f}"
      f"｜殘差 sd {math.sqrt(ss_res/(len(rows)-3)):.4f}")

fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    print(("  [PASS] " if kind == "machine" else ("  [預言中] " if cond else "  [預言否] ")) + name
          + (f"  {detail}" if detail else ""))


a_vals = [v["a_m"] for v in per_chain.values()]
gate("M1 池化樣本 ≥ 300", len(rows) >= 300, str(len(rows)))
gate("M2 每鏈 ≥ 40 點", all(v["n_pts"] >= 40 for v in per_chain.values()),
     str({k: v["n_pts"] for k, v in per_chain.items()}))
gate("P1 a(n) > 0", coef[0] > 0, f"{coef[0]:+.4f}", kind="prediction")
gate("P2 b(m) < 0", coef[1] < 0, f"{coef[1]:+.4f}", kind="prediction")
gate("P3 逐鏈 a_m 散佈 ≤ 0.25", (max(a_vals) - min(a_vals)) <= 0.25,
     f"{max(a_vals)-min(a_vals):.3f}", kind="prediction")

res = {"pooled": {"a_n": float(coef[0]), "b_m": float(coef[1]), "R2": R2,
                  "sd": math.sqrt(ss_res / (len(rows) - 3)), "n_pts": len(rows)},
       "per_chain": per_chain, "fail": fail}
with open(os.path.join(OUT, "71_cu1g_scaling.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  FAIL = {fail}")
sys.exit(1 if fail else 0)