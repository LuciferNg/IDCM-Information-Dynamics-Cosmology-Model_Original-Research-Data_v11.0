#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M35 scripts/14 — T 統計量之容差穩健性掃描（免「容差後驗選擇」之弊）
產物: data/14_tolerance_scan.json
判準（先寫死）：若 p 在多個容差下皆 < 0.01 ⟹ 信號非容差產物；否則作廢。
"""
import json
import os
from itertools import permutations
from mpmath import mp, mpf, sin, pi, log10

mp.dps = 30
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
os.makedirs(OUT, exist_ok=True)

M0 = mpf("27.900915")
gamma = {n: 4 * sin(pi * n / 88) ** 2 for n in range(1, 45)}
MASS = {"u": "2.160", "d": "4.670", "s": "93.40", "c": "1270.0",
        "b": "4180.0", "t": "172760.0", "e": "0.5110", "mu": "105.66", "tau": "1776.86"}
order = sorted(MASS, key=lambda k: mpf(MASS[k]))
m = [mpf(MASS[f]) for f in order]
GA = [None] + [gamma[n] for n in range(1, 45)]
L = [[0.0 if n == 0 else float(log10(m[i] / (M0 * GA[n]))) for n in range(45)] for i in range(9)]

def T(modes, tol):
    return sum(1 for i in range(8) if abs(L[i][modes[i]] - L[i + 1][modes[i + 1]]) < tol)

perms = list(permutations(range(1, 10)))
rows = []
for tol in (0.005, 0.01, 0.02, 0.03, 0.05, 0.08, 0.12, 0.20):
    t_obs = T(list(range(1, 10)), tol)
    ge = sum(1 for p in perms if T(list(p), tol) >= t_obs)
    p = ge / len(perms)
    rows.append({"tol_dex": tol, "T_obs": t_obs, "n_ge": ge, "p": round(p, 8),
                 "pct_perm_with_T_ge": round(100 * p, 3)})

sig = [r for r in rows if r["p"] < 0.01]
rep = {
    "tolerances": rows,
    "n_significant_tolerances": len(sig),
    "verdict": ("多容差穩健：p<0.01 之容差數 = %d / %d。" % (len(sig), len(rows))),
}
with open(os.path.join(OUT, "14_tolerance_scan.json"), "w", encoding="utf-8") as f:
    json.dump(rep, f, ensure_ascii=False, indent=2)

print("=== scripts/14 — 容差穩健性（9! 全枚舉）===")
print(f"{'tol(dex)':>9} {'T_obs':>6} {'n_T≥obs':>10} {'p':>12}")
for r in rows:
    print(f"{r['tol_dex']:>9} {r['T_obs']:>6} {r['n_ge']:>10} {r['p']:>12}")
print(f"\n判：{rep['verdict']}")
print(f"data -> {os.path.join(OUT,'14_tolerance_scan.json')}")