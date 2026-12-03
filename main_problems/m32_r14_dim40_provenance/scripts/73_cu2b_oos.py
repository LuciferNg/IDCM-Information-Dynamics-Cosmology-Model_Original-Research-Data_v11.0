#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""73 — CU2b：C(m) 之樣本外檢定（m = 105、300；凍結 docs/95）"""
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
LN2 = math.log(2.0)
FIT_M = np.array([88, 120, 144, 180, 240], float)
FIT_C = np.array([2.045, 3.481, 3.946, 4.679, 4.898], float)
TEST_M = [105, 300]


def build(m, n):
    vals = np.array([2.0 - 2.0 * np.cos(2.0 * np.pi * k / m) for k in range(1, n + 1)])
    i2 = np.array([(a, b) for a, b in combinations_with_replacement(range(n), 2)])
    s2 = np.sort(vals[i2[:, 0]] + vals[i2[:, 1]])
    i3 = np.array([(a, b, c) for a, b, c in combinations_with_replacement(range(n), 3)])
    s3 = np.sort(vals[i3[:, 0]] + vals[i3[:, 1]] + vals[i3[:, 2]])
    return vals, s2, s3


A = np.vstack([np.log(FIT_M), np.ones_like(FIT_M)]).T
coef, *_ = np.linalg.lstsq(A, np.log(FIT_C), rcond=None)
print("=" * 78)
print("M32/73 — CU2b：C(m) 樣本外")
print("=" * 78)
print(f"  擬合（5 點，樣本內）：ln C = {coef[0]:+.4f}·ln m {coef[1]:+.4f}"
      f" ⟹ C ∝ m^{coef[0]:+.3f}")

res = {}
for m in TEST_M:
    c_fit = math.exp(coef[0] * math.log(m) + coef[1])
    n_all, dv, argmins, sec = F.delta_argmins(m)
    us = []
    for n in range(1, n_all + 1):
        acc = mp.mpf(0)
        for t in argmins[n - 1]:
            acc += 2 - 2 * mp.cos(2 * mp.pi * (int(t) + 1) / m)
        d = float(abs(acc - (2 - 2 * mp.cos(2 * mp.pi * n / m))))
        if d <= 0:
            continue
        vals, s2, s3 = build(m, n)
        tgt = float(vals[n - 1])
        eps = 100.0 * d
        tot = 0
        for k in range(s2.size):
            lo = np.searchsorted(s3, tgt - eps - s2[k], side="left")
            hi = np.searchsorted(s3, tgt + eps - s2[k], side="right")
            tot += int(hi - lo)
        us.append(max(tot, 1) / (2.0 * eps) * d)
    med = float(np.median(us))
    c_obs = med / LN2
    res[str(m)] = {"n_pts": len(us), "median_u": med, "C_obs": c_obs, "C_fit": c_fit,
                   "dev": abs(c_obs - c_fit)}
    print(f"  m={m:<4} n 點 {len(us):<4} median u {med:.4f}｜C_obs {c_obs:.3f}"
          f"｜C_fit {c_fit:.3f}｜|Δ| {abs(c_obs-c_fit):.3f}")

fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    print(("  [PASS] " if kind == "machine" else ("  [預言中] " if cond else "  [預言否] ")) + name
          + (f"  {detail}" if detail else ""))


gate("M1 每 m ≥ 40 n", all(v["n_pts"] >= 40 for v in res.values()),
     str({k: v["n_pts"] for k, v in res.items()}))
gate("P1 C(105) > C(88)=2.045 且 C(300) > C(240)=4.898",
     res["105"]["C_obs"] > 2.045 and res["300"]["C_obs"] > 4.898,
     f"C(105) {res['105']['C_obs']:.3f}｜C(300) {res['300']['C_obs']:.3f}", kind="prediction")
gate("P2 |C_obs − C_fit| ≤ 0.50（兩 m）",
     all(v["dev"] <= 0.50 for v in res.values()),
     str({k: round(v["dev"], 3) for k, v in res.items()}), kind="prediction")

res["fit"] = {"a": float(coef[0]), "b": float(coef[1]), "fail": fail}
with open(os.path.join(OUT, "73_cu2b_oos.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  FAIL = {fail}")
sys.exit(1 if fail else 0)