#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""80 — CU5b：L57 之重抽 null 檢定（凍結 docs/108）"""
import json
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
CHAINS = [60, 88, 132, 144, 240]
R = 200
RNG = np.random.default_rng(20261206)


def sets_for(m, n):
    vals = np.array([2.0 - 2.0 * np.cos(2.0 * np.pi * k / m) for k in range(1, n + 1)])
    i2 = [(a, b) for a, b in combinations_with_replacement(range(n), 2)]
    s2 = np.sort(vals[[p[0] for p in i2]] + vals[[p[1] for p in i2]])
    i3 = [(a, b, c) for a, b, c in combinations_with_replacement(range(n), 3)]
    s3 = np.sort(vals[[p[0] for p in i3]] + vals[[p[1] for p in i3]] + vals[[p[2] for p in i3]])
    return vals, s2, s3


def deltas_vec(T, s2, s3):
    """對每個目標 T[j] 回傳到最近 5 和之距離（向量化）。"""
    best = np.full(T.size, np.inf)
    n3 = s3.size
    for k in range(s2.size):
        x = T - s2[k]
        j = np.searchsorted(s3, x, side="left")
        jl = np.clip(j - 1, 0, n3 - 1)
        jr = np.clip(j, 0, n3 - 1)
        dl = np.abs(x - s3[jl])
        dr = np.abs(s3[jr] - x)
        np.minimum(best, np.minimum(dl, dr), out=best)
    return best


print("=" * 78)
print("M32/80 — CU5b：重抽 null 檢定（L57）")
print("=" * 78)
null = json.load(open(os.path.join(OUT, "40_random_null.json"), encoding="utf-8"))["table"]
res = {}
n_mismatch = 0
for m in CHAINS:
    nmax = m // 2
    cache = {}
    lo_glob, hi_glob = np.inf, -np.inf
    for n in range(1, nmax + 1):
        vals, s2, s3 = sets_for(m, n)
        cache[n] = (vals, s2, s3)
        lo_glob = min(lo_glob, float(s3[0]))
        hi_glob = max(hi_glob, float(s3[-1]))
    # 抽檢 M3：m=88 之 n=44
    if m == 88:
        n_all88, dv88, argmins88, sec88 = F.delta_argmins(88)
        vals, s2, s3 = cache[nmax]
        for t in RNG.integers(0, nmax, size=5):
            tgt = float(vals[t])
            dd = deltas_vec(np.array([tgt]), s2, s3)[0]
            acc = mp.mpf(0)
            for q in argmins88[t]:
                acc += 2 - 2 * mp.cos(2 * mp.pi * (int(q) + 1) / 88)
            d_lib = float(abs(acc - (2 - 2 * mp.cos(2 * mp.pi * (t + 1) / 88))))
            if abs(d_lib - dd) > 1e-9:
                n_mismatch += 1
    dmin = np.empty(R)
    for j in range(R):
        vals_n, s2_n, s3_n = None, None, None
        best = np.inf
        T_all = lo_glob + (hi_glob - lo_glob) * RNG.random((nmax, ))
        nb = 1
        for n in range(1, nmax + 1):
            vals, s2, s3 = cache[n]
            Tn = T_all[n - 1:n]
            d = deltas_vec(Tn, s2, s3)[0]
            if d < best:
                best = d
        dmin[j] = best
    obs = float(null[str(m)]["obs_min"])
    pct = float((dmin <= obs).mean())
    lo95, med, hi95 = np.quantile(dmin, [0.025, 0.5, 0.975])
    res[str(m)] = {"nmax": nmax, "obs": obs, "null_lo95": float(lo95),
                   "null_med": float(med), "null_hi95": float(hi95),
                   "spread": float(hi95 / lo95), "pct_of_obs": pct,
                   "rho_obs": null[str(m)]["ratio"],
                   "in_band": bool(lo95 <= obs <= hi95)}
    print(f"  m={m:<4} n_max {nmax:<4} obs {obs:.4e}｜null 95% [{lo95:.4e}, {hi95:.4e}]"
          f"｜中位 {med:.4e}｜散佈 {hi95/lo95:8.2f}｜obs 百分位 {pct:.3f}"
          f"｜ρ_obs {null[str(m)]['ratio']:7.2f}")

fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    tag = "[PASS] " if cond else ("[FAIL] " if kind == "machine" else "[預言否] ")
    print("  " + tag + name + (f"  {detail}" if detail else ""))


n_in = sum(1 for v in res.values() if v["in_band"])
n_sp = sum(1 for v in res.values() if v["spread"] >= 10)
gate("M1 每鏈 n_max ≥ 28", all(v["nmax"] >= 28 for v in res.values()),
     str({k: v["nmax"] for k, v in res.items()}))
gate("M2 R = 200", R == 200, f"R = {R}")
gate("M3 δ 與 lib 一致（m=88 抽檢）", n_mismatch == 0, f"不符 {n_mismatch}")
gate("P1 obs 落 null 95% band 之鏈 ≥ 3/5", n_in >= 3, f"{n_in}/5", kind="prediction")
gate("P2 null 散佈 ≥ 10 之鏈 ≥ 3", n_sp >= 3,
     str({k: round(v["spread"], 2) for k, v in res.items()}), kind="prediction")
gate("P3 高 ρ 鏈之 obs > null 97.5 百分位",
     all(res[k]["obs"] > res[k]["null_hi95"] for k in ["60", "132", "144", "240"]),
     str({k: f"{res[k]['pct_of_obs']:.3f}" for k in ["60", "132", "144", "240"]}),
     kind="prediction")

res["fail"] = fail
res["n_in_band"] = n_in
res["n_spread"] = n_sp
with open(os.path.join(OUT, "80_cu5b_null_rep.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  FAIL = {fail}")
sys.exit(1 if fail else 0)