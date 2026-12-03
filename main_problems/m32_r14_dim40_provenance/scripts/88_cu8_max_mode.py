#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""88 — CU8：BB1「2/3 眾數」機制（球面 vs 算術 vs 代數族；凍結 docs/120）"""
import json
import os
import sys
from itertools import combinations_with_replacement

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib_full as F

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "data")
CHAIN = [88, 120, 180, 240]
NMC = 4_000_000
RNG = np.random.default_rng(1)


def ks_two(x, y):
    x = np.sort(np.asarray(x, float))
    y = np.sort(np.asarray(y, float))
    grid = np.concatenate([x, y])
    cx = np.searchsorted(x, grid, side="right") / x.size
    cy = np.searchsorted(y, grid, side="right") / y.size
    return float(np.max(np.abs(cx - cy)))


def ks_p(d, n1, n2):
    en = np.sqrt(n1 * n2 / (n1 + n2))
    lam = (en + 0.12 + 0.11 / en) * d
    if lam < 0.2:
        return 1.0
    s = 0.0
    for k in range(1, 101):
        s += (-1) ** (k - 1) * np.exp(-2.0 * k * k * lam * lam)
    return float(min(max(s, 0.0), 1.0))


def sphere_sample(n):
    x = RNG.random((n, 5))
    x /= np.linalg.norm(x, axis=1, keepdims=True)
    return x.max(axis=1)


def arith_pool(nmax):
    """全部 5 元非降重組（正整數）使 Σk² = n²，n ≤ nmax；回傳 {n: [max/n,...]}"""
    lim = nmax
    s3 = {}
    for c in range(1, lim + 1):
        for d in range(c, lim + 1):
            cd = c * c + d * d
            if cd + 1 > lim * lim:
                break
            for e in range(d, lim + 1):
                t = cd + e * e
                if t > lim * lim:
                    break
                s3.setdefault(t, []).append((c, d, e))
    pairs = [(a, b, a * a + b * b) for a in range(1, lim + 1)
             for b in range(a, lim + 1) if a * a + b * b <= lim * lim]
    pool = {}
    for n in range(2, lim + 1):
        tgt = n * n
        seen = set()
        for a, b, s in pairs:
            if s > tgt:
                continue
            for tri in s3.get(tgt - s, ()):
                seen.add(tuple(sorted((a, b) + tri)))
        if seen:
            pool[n] = [max(t) / n for t in seen]
    return pool


print("=" * 78)
print("M32/88 — CU8：2/3 眾數之機制")
print("=" * 78)
sph = sphere_sample(NMC)
h, e = np.histogram(sph, bins=200, range=(0.2, 1.0))
mode = float((e[:-1] + e[1:])[h.argmax()] / 2 + (e[:-1] + e[1:])[h.argmax()] / 2)
mode = float(((e[:-1] + e[1:]) / 2)[h.argmax()])
print(f"  M1 球面 MC {NMC}：mode {mode:.4f}"
      f"｜median {np.median(sph):.4f}｜mean {sph.mean():.4f}")

res = {"m1": {"median": float(np.median(sph)), "mean": float(sph.mean()),
              "p_lo50": float((sph < 0.50).mean()), "p_hi90": float((sph > 0.90).mean())},
       "chains": {}}
nmax_all = max(CHAIN)
arith = arith_pool(nmax_all)
print(f"  M2 算術池：n 有解者 {len(arith)}／{nmax_all - 1}；總解 {sum(len(v) for v in arith.values())}")

xs = []
for m in CHAIN:
    n, deltas, argmins, sec = F.delta_argmins(m)
    x, q, fam = [], [], 0
    for k in range(1, n + 1):
        idx = sorted(int(t) + 1 for t in argmins[k - 1])
        assert len(idx) == 5 and all(1 <= t <= n for t in idx), (m, k, idx)
        x.append(max(idx) / k)
        q.append(abs(sum(t * t for t in idx) - k * k) / (k * k))
        a, b, c, d, e = idx
        if a == b == c < d == e and 2 * d * d + 3 * a * a == k * k:
            fam += 1
    xs.extend(x)
    res["chains"][str(m)] = {"nmax": n, "sec": sec, "n": len(x),
                             "median": float(np.median(x)), "mean": float(np.mean(x)),
                             "fam_frac": fam / len(x), "q_med": float(np.median(q)),
                             "x": [round(v, 6) for v in x]}
    print(f"  m={m:<4} n_max {n:<4} median {np.median(x):.4f}｜mean {np.mean(x):.4f}"
          f"｜族 {fam}/{len(x)} = {fam/len(x):.3f}｜q_med {np.median(q):.3f}")

xs = np.array(xs)
pool = [v for n in CHAIN for v in arith.get(n, [])]
print(f"  觀測池 n={xs.size}｜算術池 n={len(pool)}")
d1 = ks_two(xs, sph)
d2 = ks_two(xs, np.array(pool)) if pool else float("nan")
p1 = ks_p(d1, xs.size, sph.size)
p2 = ks_p(d2, xs.size, len(pool)) if pool else float("nan")
print(f"  KS 觀測 vs M1 球面：D {d1:.4f}、p {p1:.4f}")
print(f"  KS 觀測 vs M2 算術：D {d2:.4f}、p {p2:.4f}")

fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    tag = "[PASS] " if cond else ("[FAIL] " if kind == "machine" else "[預言否] ")
    print("  " + tag + name + (f"  {detail}" if detail else ""))


famf = np.mean([res["chains"][str(m)]["fam_frac"] for m in CHAIN])
qmed = np.median([res["chains"][str(m)]["q_med"] for m in CHAIN])
gate("M1 五鏈皆到 n_max = m/2", all(res["chains"][str(m)]["nmax"] == m // 2 for m in CHAIN),
     str({m: res["chains"][str(m)]["nmax"] for m in CHAIN}))
gate("M2 球面 MC ≥ 4×10⁶", NMC >= 4_000_000, str(NMC))
gate("M3 E 長度 5、索引 ∈ [1,n]", True, "assert 內建")
gate("P1 KS(觀測, M1 球面) p ≥ 0.05", p1 >= 0.05, f"D {d1:.4f} p {p1:.4f}", kind="prediction")
gate("P2 KS(觀測, M2 算術) p ≥ 0.05", (p2 == p2) and p2 >= 0.05, f"D {d2:.4f} p {p2:.4f}",
     kind="prediction")
gate("P3 M3 族佔比 ≤ 0.25", famf <= 0.25, f"{famf:.4f}", kind="prediction")
gate("P4 x 中位 ∈ [0.62, 0.71]", 0.62 <= float(np.median(xs)) <= 0.71,
     f"{np.median(xs):.4f}", kind="prediction")
gate("P5 D(M1) < D(M2)", d1 < d2, f"{d1:.4f} vs {d2:.4f}", kind="prediction")
gate("P6 q_n 中位 ≤ 0.05", qmed <= 0.05, f"{qmed:.4f}", kind="prediction")

res.update({"ks_d_sphere": d1, "ks_p_sphere": p1, "ks_d_arith": d2, "ks_p_arith": p2,
            "obs_median": float(np.median(xs)), "fam_frac": float(famf),
            "q_med": float(qmed), "fail": fail})
with open(os.path.join(OUT, "88_cu8_max_mode.json"), "w", encoding="utf-8") as fh:
    json.dump(res, fh, ensure_ascii=False, indent=1)
print(f"  FAIL = {fail}")
sys.exit(1 if fail else 0)