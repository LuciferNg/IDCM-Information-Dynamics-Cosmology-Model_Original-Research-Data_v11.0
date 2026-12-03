#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""58 — CO1：β(m) 曲線形式判別（凍結 docs/72）"""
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
CH = [144, 180, 210, 240, 300, 360]
EPS_MULT = [3, 10, 30, 100]
C_REF = 151.3          # 由 docs/71 三點定（凍結）
PRED = {210: 2.719, 300: 2.503, 360: 2.419}


def build_upto(m, n):
    vals = np.array([2.0 - 2.0 * np.cos(2.0 * np.pi * k / m) for k in range(1, n + 1)])
    i2 = np.array([(a, b) for a, b in combinations_with_replacement(range(n), 2)])
    s2 = np.sort(vals[i2[:, 0]] + vals[i2[:, 1]])
    i3 = np.array([(a, b, c) for a, b, c in combinations_with_replacement(range(n), 3)])
    s3 = np.sort(vals[i3[:, 0]] + vals[i3[:, 1]] + vals[i3[:, 2]])
    return vals, s2, s3


def count_within(target, eps, s2, s3):
    tot = 0
    for k in range(s2.size):
        lo = np.searchsorted(s3, target - eps - s2[k], side="left")
        hi = np.searchsorted(s3, target + eps - s2[k], side="right")
        tot += int(hi - lo)
    return tot


def lstsq(A, y):
    Am = np.asarray(A, float)
    yv = np.asarray(y, float)
    coef, *_ = np.linalg.lstsq(Am, yv, rcond=None)
    return coef, float(((yv - Am @ coef) ** 2).sum())


print("=" * 78)
print("M32/58 — CO1：β(m) 曲線形式判別")
print("=" * 78)
print(f"  凍結預言（c = {C_REF}）：" + "｜".join(f"β({k}) = {v:.3f}±0.12" for k, v in PRED.items()))
rows = {}
rec = {}
mono_bad = []
for m in CH:
    n_all, deltas, argmins, sec = F.delta_argmins(m)
    step = max(5, n_all // 10)
    ns = list(range(step, n_all + 1, step))
    if n_all not in ns:
        ns.append(n_all)
    betas = []
    for n in ns:
        s = mp.mpf(0)
        for t in argmins[n - 1]:
            s += 2 - 2 * mp.cos(2 * mp.pi * (int(t) + 1) / m)
        d = float(abs(s - (2 - 2 * mp.cos(2 * mp.pi * n / m))))
        vals, s2, s3 = build_upto(m, n)
        tgt = float(vals[n - 1])
        Ns = [count_within(tgt, mult * d, s2, s3) for mult in EPS_MULT]
        if any(Ns[i] > Ns[i + 1] for i in range(3)):
            mono_bad.append((m, n, Ns))
        G = Ns[1] / (10 * d)
        rec[(m, n)] = {"G": G, "delta": d, "N": Ns}
        betas.append((n, math.log(G)))
    A = [[math.log(n), 1.0] for n, _ in betas]
    y = [v for _, v in betas]
    cb, rss = lstsq(A, y)
    npt = len(betas)
    s2v = rss / max(1, npt - 2)
    cov = s2v * np.linalg.inv(np.asarray(A, float).T @ np.asarray(A, float))
    se = math.sqrt(cov[0, 0])
    rows[m] = {"beta": float(cb[0]), "se": se, "npts": npt, "rss": rss,
               "n_min": ns[0], "n_max": ns[-1], "S": n_all}
    print(f"  m={m:<4}｜S｜{n_all:<4} 點 {npt:<3} β {cb[0]:+.3f} ± {se:.3f}")

ms = sorted(rows)
bs = [rows[m]["beta"] for m in ms]
ws = [1.0 / rows[m]["se"] ** 2 for m in ms]


def wrss(pred):
    return sum(ws[i] * (bs[i] - pred[i]) ** 2 for i in range(len(ms)))


# F0 常數
b0 = sum(ws[i] * bs[i] for i in range(len(ms))) / sum(ws)
rss0 = wrss([b0] * len(ms))
# F1 2 + c/m：加權最小平方
x1 = [1.0 / m for m in ms]
y1 = [b - 2.0 for b in bs]
c1 = sum(ws[i] * x1[i] * y1[i] for i in range(len(ms))) / sum(ws[i] * x1[i] ** 2 for i in range(len(ms)))
rss1 = wrss([2.0 + c1 / m for m in ms])
# F2 對數
A2 = np.asarray([[math.log(m), 1.0] for m in ms], float)
W = np.diag(ws)
coef2 = np.linalg.solve(A2.T @ W @ A2, A2.T @ W @ np.asarray(bs, float))
rss2 = float(((np.asarray(bs, float) - A2 @ coef2) ** 2 @ ws))
print("-" * 78)
print(f"  F0 常數：β₀ = {b0:.4f}｜χ²(w) {rss0:.3f}")
print(f"  F1 反比：β = 2 + c/m，c = {c1:.2f}｜χ²(w) {rss1:.3f}")
print(f"  F2 對數：β = {coef2[1]:+.3f} {coef2[0]:+.4f}·ln m｜χ²(w) {rss2:.3f}")
print(f"  χ² 比（F0/F1）= {rss0/rss1:.2f}")

fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    print(("  [PASS] " if kind == "machine" else ("  [預言中] " if cond else "  [預言否] ")) + name
          + (f"  {detail}" if detail else ""))


gate("M1 N(ε) 單調", not mono_bad, str(mono_bad[:3]))
gate("M2 δ_n > 0", all(v["delta"] > 0 for v in rec.values()), f"{len(rec)} 點")

mono_ok = all(bs[i] >= bs[i + 1] - max(rows[ms[i]]["se"], rows[ms[i + 1]]["se"]) for i in range(len(bs) - 1))
gate("P1 六鏈 β 單調不增（容 1 SE）且 β(360)<2.9",
     mono_ok and rows[360]["beta"] < 2.9,
     f"{[round(b,3) for b in bs]}｜β(360) {rows[360]['beta']:.3f}", kind="prediction")
hits = {m: abs(rows[m]["beta"] - PRED[m]) <= 0.12 for m in PRED}
gate("P2 F1 穿過樣本外（210/300/360 全中）", all(hits.values()),
     str({m: (round(rows[m]["beta"], 3), round(PRED[m], 3), hits[m]) for m in PRED}), kind="prediction")
gate("P3 χ²(F0)/χ²(F1) ≥ 3", rss0 / rss1 >= 3.0, f"比 {rss0/rss1:.2f}", kind="prediction")

res = {"betas": {str(m): rows[m] for m in ms}, "fits": {"F0": {"beta0": b0, "chi2": rss0},
       "F1": {"c": c1, "chi2": rss1}, "F2": {"b": float(coef2[0]), "a": float(coef2[1]), "chi2": rss2}},
       "pred": {"c_ref": C_REF, "table": PRED}, "mono_bad": mono_bad, "fail": fail}
with open(os.path.join(OUT, "58_beta_curve.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1, default=str)
try:
    pf = os.path.join(OUT, "58_points.jsonl")
    oldp = {}
    if os.path.exists(pf):
        for line in open(pf, encoding="utf-8"):
            if line.strip():
                r = json.loads(line)
                oldp[(int(r["m"]), int(r["n"]))] = r
    for (m, n), v in rec.items():
        oldp[(m, n)] = {"m": m, "n": n, "G": v["G"], "delta": v["delta"], "N": v["N"]}
    with open(pf, "w", encoding="utf-8") as fh:
        for k in sorted(oldp):
            fh.write(json.dumps(oldp[k], ensure_ascii=False) + "\n")
    print(f"  逐點檔：{len(oldp)} 點")
except Exception as e:
    print(f"  [warn] {e}")
print(f"  FAIL = {fail}")
sys.exit(1 if fail else 0)