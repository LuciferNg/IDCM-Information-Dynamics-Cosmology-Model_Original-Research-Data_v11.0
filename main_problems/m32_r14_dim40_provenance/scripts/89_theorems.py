#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""89 — 定理 A／B 之數值驗收（凍結 docs/122）"""
import json
import os
import sys

import mpmath as mp

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lib_full as F

mp.mp.dps = 50
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "data")
CHAIN = [88, 120, 180, 240]


def gam(k, m):
    return 2 - 2 * mp.cos(2 * mp.pi * k / m)


print("=" * 78)
print("M32/89 — 定理 A／B 驗收：δ_n ≤ 4γ₁（n=1 取等）｜max(E_n) ≤ n")
print("=" * 78)
res = {}
viol_a = viol_b = 0
for m in CHAIN:
    n, _deltas, argmins, sec = F.delta_argmins(m)
    g1 = gam(1, m)
    cap = 4 * g1
    ds, mx, viol = [], [], []
    for k in range(1, n + 1):
        idx = sorted(int(t) + 1 for t in argmins[k - 1])
        d = abs(sum(gam(t, m) for t in idx) - gam(k, m))
        ds.append(d)
        mx.append(max(idx))
        if d > cap * (1 + mp.mpf(10) ** (-30)):
            viol_a += 1
            viol.append(("A", k, float(d), float(cap)))
        if max(idx) > k:
            viol_b += 1
            viol.append(("B", k, max(idx), k))
    ratio1 = ds[0] / cap
    rmax = max(ds) / cap
    over = [k for k in range(1, n + 1) if ds[k - 1] > cap * (1 - mp.mpf(10) ** (-25))]
    res[str(m)] = {"nmax": n, "sec": sec, "g1": float(g1), "cap_4g1": float(cap),
                   "delta1": float(ds[0]), "ratio_delta1": float(ratio1),
                   "ratio_max": float(rmax), "n_at_cap": over,
                   "delta_min": float(min(ds)), "violations": viol,
                   "max_idx_le_n": viol_b == 0}
    print(f"  m={m:<4} n_max {n:<4} 4γ₁ {float(cap):.6e}｜δ₁/4γ₁ {float(ratio1):.12f}"
          f"｜max δ/4γ₁ {float(rmax):.12f}｜δ_min {float(min(ds)):.3e}"
          f"｜達上界之 n {over[:6]}{'…' if len(over) > 6 else ''}")

summary = {"viol_A": viol_a, "viol_B": viol_b, "chains": res}

fail = 0


def gate(name, cond, detail="", kind="machine"):
    global fail
    if not cond and kind == "machine":
        fail += 1
    tag = "[PASS] " if cond else ("[FAIL] " if kind == "machine" else "[預言否] ")
    print("  " + tag + name + (f"  {detail}" if detail else ""))


gate("M1 四鏈皆跑", len(res) == len(CHAIN), str(list(res)))
gate("M2 n_max = m/2", all(res[str(m)]["nmax"] == m // 2 for m in CHAIN), "")
gate("C1 δ_n ≤ 4γ₁（零違例）", viol_a == 0, f"違例 {viol_a}", kind="prediction")
gate("C2 max(E_n) ≤ n（零違例）", viol_b == 0, f"違例 {viol_b}", kind="prediction")
gate("C3 δ₁/4γ₁ = 1（相對差 <1e−12）",
     all(abs(res[str(m)]["ratio_delta1"] - 1) < 1e-12 for m in CHAIN),
     str({m: f"{res[str(m)]['ratio_delta1']:.12f}" for m in CHAIN}), kind="prediction")
gate("C4 max δ/4γ₁ = 1", all(abs(res[str(m)]["ratio_max"] - 1) < 1e-12 for m in CHAIN),
     str({m: f"{res[str(m)]['ratio_max']:.12f}" for m in CHAIN}), kind="prediction")

summary["fail"] = fail
with open(os.path.join(OUT, "89_theorems.json"), "w", encoding="utf-8") as fh:
    json.dump(summary, fh, ensure_ascii=False, indent=1)
print(f"  FAIL = {fail}")
sys.exit(1 if fail else 0)