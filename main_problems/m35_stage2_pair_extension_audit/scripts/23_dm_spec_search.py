#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M35 scripts/23 — |dm| 重建之規格搜索：邊個變體能重現 M4 之 1.536211 / 0.5456？
產物: data/23_dm_spec_search.json

變體維度：NC ∈ {88, 90}；分母 signed/abs；位置算子 centered/non-centered；std 範圍 44 或 9
"""
import json
import math
import os

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
os.makedirs(OUT, exist_ok=True)

MASS = {"e": 0.510999, "mu": 105.6584, "tau": 1776.86,
        "u": 2.16, "d": 4.67, "s": 93.4, "c": 1270.0, "b": 4180.0, "t": 172690.0}
LM = sorted(math.log(v) for v in MASS.values())
LM_MU = sum(LM) / 9
LM_STD = (sum((v - LM_MU) ** 2 for v in LM) / 9) ** 0.5
A5 = [1, 2, 3, 4, 5, 7, 9, 11, 13]

def build(NC, centered=True, absden=False):
    xs = list(range(1, NC + 1))
    xbar = sum(xs) / NC
    Psi = [[0.0] * NC for _ in range(NC)]
    for n in range(1, NC + 1):
        col = [math.sin(n * math.pi * x / (NC + 1)) for x in xs]
        nr = math.sqrt(sum(c * c for c in col))
        for i in range(NC):
            Psi[i][n - 1] = col[i] / nr
    w = [(x - xbar) if centered else float(x) for x in xs]
    V = [[0.0] * NC for _ in range(NC)]
    for n in range(NC):
        for m in range(n, NC):
            s = 0.0
            for i in range(NC):
                s += Psi[i][n] * w[i] * Psi[i][m]
            V[n][m] = s
            V[m][n] = s
    E = [4 * math.sin(n * math.pi / NC) ** 2 for n in range(1, NC + 1)]
    dm = {}
    for n in range(1, NC + 1):
        tot = 0.0
        for m in range(1, NC + 1):
            if m == n or (m - n) % 2 == 0:
                continue
            den = abs(E[n - 1] - E[m - 1]) if absden else (E[n - 1] - E[m - 1])
            if den == 0:
                continue
            tot += abs(V[n - 1][m - 1]) ** 2 / den
        dm[n] = abs(tot)
    return dm

def logscore(vals):
    v = [abs(x) for x in vals]
    if min(v) <= 0:
        return 9e9
    lv = sorted(math.log(x) for x in v)
    if max(lv) - min(lv) < 1e-14:
        return 9e9
    mx = sum(lv) / len(lv)
    sxy = sum((a - mx) * (b - LM_MU) for a, b in zip(lv, LM)) if len(lv) == 9 else 0
    if len(lv) != 9:
        return 9e9
    sxx = sum((a - mx) ** 2 for a in lv)
    syy = sum((b - LM_MU) ** 2 for b in LM)
    r = sxy / math.sqrt(sxx * syy)
    return LM_STD * math.sqrt(max(0.0, 1.0 - r * r))

rows = []
for NC in (88, 90):
    for centered in (True, False):
        for absden in (False, True):
            dm = build(NC, centered, absden)
            keys = sorted(dm)
            lv = [math.log(dm[n]) for n in keys]
            mu = sum(lv) / len(lv)
            sd = (sum((x - mu) ** 2 for x in lv) / (len(lv) - 1)) ** 0.5
            sd9 = None
            if max(A5) <= NC:
                l9 = [math.log(dm[n]) for n in A5]
                m9 = sum(l9) / 9
                sd9 = (sum((x - m9) ** 2 for x in l9) / 8) ** 0.5
            rows.append({
                "NC": NC, "centered": centered, "absden": absden,
                "std_all": round(sd, 6), "std_A5": None if sd9 is None else round(sd9, 6),
                "logscore_A5": None if max(A5) > NC else round(logscore([dm[n] for n in A5]), 6),
                "dm_1": round(dm[1], 8),
            })

targets = {"std": 1.536211, "logscore": 0.5456}
hits = [r for r in rows if abs(r["std_all"] - targets["std"]) < 0.01 or
        (r["logscore_A5"] is not None and abs(r["logscore_A5"] - targets["logscore"]) < 0.01) or
        (r["std_A5"] is not None and abs(r["std_A5"] - targets["std"]) < 0.01)]

rep = {"targets": targets, "variants": rows, "hits": hits,
       "verdict": ("若有變體命中 ⟹ 重建規格已定；若無 ⟹ M4 docs/56 之 |dm| 規格未足，"
                   "須取其 scripts 原碼方可供獨立驗證。")}
with open(os.path.join(OUT, "23_dm_spec_search.json"), "w", encoding="utf-8") as f:
    json.dump(rep, f, ensure_ascii=False, indent=2)

print("=== scripts/23 — |dm| 規格搜索（目標 std 1.536211 / logscore 0.5456）===")
print(f"{'NC':>3} {'center':>7} {'absden':>7} {'std_all':>10} {'std_A5':>9} {'logscore_A5':>12} {'dm(1)':>12}")
for r in rows:
    print(f"{r['NC']:>3} {str(r['centered']):>7} {str(r['absden']):>7} {r['std_all']:>10} "
          f"{str(r['std_A5']):>9} {str(r['logscore_A5']):>12} {r['dm_1']:>12}")
print(f"\n命中（±0.01）：{json.dumps(hits, ensure_ascii=False) if hits else '無'}")
print(f"判：{rep['verdict']}")
print(f"data -> {os.path.join(OUT,'23_dm_spec_search.json')}")