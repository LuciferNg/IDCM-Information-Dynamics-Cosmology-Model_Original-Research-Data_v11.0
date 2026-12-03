#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""57 — CM1 可辨識性 ＋ 乘積律假說（凍結 docs/70）"""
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
D1_M = [120, 144, 180, 210, 240, 300]
D1_N = [20, 30, 40]
D2_M = [144, 180, 240]
EPS_MULT = [3, 10, 30, 100]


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
    pred = Am @ coef
    return coef, float(((yv - pred) ** 2).sum())


print("=" * 78)
print("M32/57 — CM1 可辨識性 ＋ 乘積律")
print("=" * 78)
cache = {}
rec = {}


def G_of(m, n):
    key = (m, n)
    if key in rec:
        return rec[key]
    if m not in cache:
        cache[m] = F.delta_argmins(m)
    n_all, deltas, argmins, sec = cache[m]
    assert n <= n_all, (m, n, n_all)
    s = mp.mpf(0)
    for t in argmins[n - 1]:
        s += 2 - 2 * mp.cos(2 * mp.pi * (int(t) + 1) / m)
    d = abs(s - (2 - 2 * mp.cos(2 * mp.pi * n / m)))
    vals, s2, s3 = build_upto(m, n)
    tgt = float(vals[n - 1])
    Ns = [count_within(tgt, mult * float(d), s2, s3) for mult in EPS_MULT]
    G = Ns[1] / (10 * float(d))
    rec[key] = {"G": G, "delta": float(d), "N": Ns, "mono": all(Ns[i] <= Ns[i + 1] for i in range(3))}
    with open(os.path.join(OUT, "57_points_partial.jsonl"), "a", encoding="utf-8") as _fh:
        _fh.write(json.dumps({"m": m, "n": n, "G": G, "delta": float(d), "N": Ns}, ensure_ascii=False) + "\n")
    return rec[key]


pts = []
print("  D1（固定 n，變 m）")
for n in D1_N:
    for m in D1_M:
        if n >= F.delta_argmins(m)[0]:
            continue
        r = G_of(m, n)
        pts.append((m, n, "D1", r["G"]))
        print(f"    m={m:<4} n={n:<3} δ {r['delta']:.3e}｜G {r['G']:.3e}｜mono {r['mono']}")

print("  D2（固定 m，掃 n）")
for m in D2_M:
    n_all = F.delta_argmins(m)[0]
    step = max(5, n_all // 10)
    for n in range(step, n_all + 1, step):
        r = G_of(m, n)
        pts.append((m, n, "D2", r["G"]))
        print(f"    m={m:<4} n={n:<4} δ {r['delta']:.3e}｜G {r['G']:.3e}｜mono {r['mono']}")

# 舊 24 點（data/56）併入
old = json.load(open(os.path.join(OUT, "56_fixed_window.json"), encoding="utf-8"))["points"]
for p in old:
    if p["G"] and p["G"] > 0:
        pts.append((int(p["m"]), int(p["n"]), "D0", float(p["G"])))
print(f"  合計 {len(pts)} 點（D0 {sum(1 for p in pts if p[2]=='D0')}）")

# ---- 擬合 ----
def fit2(sub):
    A = [[math.log(m), math.log(n), 1.0] for m, n, k, G in sub]
    y = [math.log(G) for m, n, k, G in sub]
    return lstsq(A, y)


def fitP(sub):
    A = [[math.log(m * n), 1.0] for m, n, k, G in sub]
    y = [math.log(G) for m, n, k, G in sub]
    return lstsq(A, y)


c2, rss2 = fit2(pts)
cp, rssp = fitP(pts)
sdp = math.sqrt(rssp / (len(pts) - 2))
sd2 = math.sqrt(rss2 / (len(pts) - 3))
print("-" * 78)
print(f"  雙指數：a {c2[0]:+.3f}｜b {c2[1]:+.3f}｜sd {sd2:.4f}｜RSS {rss2:.4f}")
print(f"  乘積律：t {-cp[0]:+.3f}｜sd {sdp:.4f}｜RSS {rssp:.4f}")
print(f"  sd 比（乘積/雙指數）= {sdp/sd2:.3f}")

# ---- D2 逐 m 之 β ----
betas = {}
for m in D2_M:
    sub = [p for p in pts if p[0] == m and p[2] == "D2"]
    if len(sub) >= 3:
        A = [[math.log(n), 1.0] for _m, n, k, G in sub]
        y = [math.log(G) for _m, n, k, G in sub]
        cb, rssb = lstsq(A, y)
        # 標準誤
        npt = len(sub)
        s2v = rssb / (npt - 2)
        X = np.asarray(A, float)
        cov = s2v * np.linalg.inv(X.T @ X)
        betas[m] = (float(cb[0]), float(math.sqrt(cov[0, 0])), npt)
        print(f"  D2 m={m:<4} β {cb[0]:+.3f} ± {math.sqrt(cov[0,0]):.3f}（{npt} 點）")

fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    print(("  [PASS] " if kind == "machine" else ("  [預言中] " if cond else "  [預言否] ")) + name
          + (f"  {detail}" if detail else ""))


mono_bad = [k for k, v in rec.items() if not v["mono"]]
gate("M1 N(ε) 單調", not mono_bad, str(mono_bad[:3]))
gate("M2 δ_n > 0", all(v["delta"] > 0 for v in rec.values()), f"{len(rec)} 點")
gate("P1 乘積律 sd 比 ≤ 1.3", sdp / sd2 <= 1.3, f"比 {sdp/sd2:.3f}", kind="prediction")
if len(betas) >= 2:
    bb = [v[0] for v in betas.values()]
    spread = max(bb) - min(bb)
    gate("P2a D2 逐 m β 之差 ≤ 0.15", spread <= 0.15, f"spread {spread:.3f}", kind="prediction")
else:
    gate("P2a D2 逐 m β 之差 ≤ 0.15", False, "點不足", kind="prediction")
se_a = None
try:
    A = np.asarray([[math.log(m), math.log(n), 1.0] for m, n, k, G in pts], float)
    y = np.asarray([math.log(G) for m, n, k, G in pts], float)
    s2v = rss2 / (len(pts) - 3)
    cov = s2v * np.linalg.inv(A.T @ A)
    se_a = (math.sqrt(cov[0, 0]), math.sqrt(cov[1, 1]))
except Exception:
    pass
gate("P2b 雙指數 SE < 0.10", bool(se_a) and se_a[0] < 0.10 and se_a[1] < 0.10,
     f"SE a {se_a[0]:.3f}｜b {se_a[1]:.3f}" if se_a else "NA", kind="prediction")
gate("P3 t ∈ [2.30, 2.50]", 2.30 <= -cp[0] <= 2.50, f"t {-cp[0]:.3f}", kind="prediction")

res = {"points": [{"m": m, "n": n, "set": k, "G": G} for m, n, k, G in pts],
       "two_exp": {"a": float(c2[0]), "b": float(c2[1]), "rss": rss2, "sd": sd2},
       "product": {"t": float(-cp[0]), "rss": rssp, "sd": sdp, "sd_ratio": sdp / sd2},
       "betas_D2": {str(k): v for k, v in betas.items()},
       "se_two_exp": se_a, "fail": fail}
with open(os.path.join(OUT, "57_identifiability.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1, default=str)

# 逐點累積檔：去重後重寫（鏈重跑不膨脹）
try:
    _p = os.path.join(OUT, "57_points_partial.jsonl")
    _rows = {}
    for (m2, n2), v in rec.items():
        _rows[(m2, n2)] = {"m": m2, "n": n2, "G": v["G"], "delta": v["delta"], "N": v["N"]}
    if os.path.exists(_p):
        for _line in open(_p, encoding="utf-8"):
            if _line.strip():
                _r = json.loads(_line)
                _rows[(int(_r["m"]), int(_r["n"]))] = _r
    with open(_p, "w", encoding="utf-8") as _fh:
        for _k in sorted(_rows):
            _fh.write(json.dumps(_rows[_k], ensure_ascii=False) + "\n")
    print(f"  逐點檔重寫：{len(_rows)} 點（去重）")
except Exception as _e:
    print(f"  [warn] points file rewrite: {_e}")
print(f"  FAIL = {fail}")
sys.exit(1 if fail else 0)