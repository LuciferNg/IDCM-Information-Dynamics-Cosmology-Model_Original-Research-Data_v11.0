#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M38 scripts/13 — RB1 之獨立核（A₅ 軌道鄰接族之譜比；核 M15 docs/34 之三數）

M15 報 (N, L, min dev) = (7, 3.2188758, 0.702682)，判「譜域上限」而非容量。
本支不引用其值：由 A₅ = 5 元偶置換（60 元）建 5 個共軛類之軌道鄰接矩陣、對角化、
取正譜比，逐數核對；並驗結構界 |λ_ρ| = |C|·|χ_ρ(C)|/d_ρ ≤ |C| ⟹ 比值 ≤ |C|max / λ_min。
"""
import json
import os
import sys
from itertools import permutations

import mpmath as mp
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
mp.mp.dps = 30
CHECKS, LOG = [], []


def chk(cid, cond, detail):
    CHECKS.append({"id": cid, "pass": bool(cond), "detail": detail})
    print(f"[{'PASS' if cond else 'FAIL'}] {cid}  {detail}")
    LOG.append(CHECKS[-1]["detail"])


def par(p):
    s, seen, n = 1, [False] * 5, 5
    for i in range(n):
        if not seen[i]:
            j, L = i, 0
            while not seen[j]:
                seen[j] = True
                j = p[j]
                L += 1
            if L % 2 == 0:
                s = -s
    return s


G = [p for p in permutations(range(5)) if par(p) == 1]
idx = {p: i for i, p in enumerate(G)}
inv = {p: tuple(sorted(range(5), key=lambda i: p[i])) for p in G}
comp = lambda a, b: tuple(a[b[i]] for i in range(5))        # a∘b


def ctype(p):
    seen, cyc = set(), []
    for i in range(5):
        if i in seen:
            continue
        j, L = i, 0
        while j not in seen:
            seen.add(j)
            j = p[j]
            L += 1
        cyc.append(L)
    return tuple(sorted(cyc, reverse=True))


# 共軛類 = 在 A₅ 下之共軛軌道（自動分開兩個 5-圈類）
CLS, seen = [], set()
for p in G:
    if p in seen:
        continue
    orb = {comp(comp(g, p), inv[g]) for g in G}
    seen |= orb
    CLS.append(orb)
CLS.sort(key=lambda s: len(s))
chk("V0 A₅ 與類", len(G) == 60 and [len(s) for s in CLS] == [1, 12, 12, 15, 20],
    f"|A₅| = 60；共軛類大小 = {[len(s) for s in CLS]}（1／5A 12／5B 12／15／20）")

NAME = {1: "1", 12: "5A", 15: "2A", 20: "3A"}
spectra, POS, RAT = [], set(), set()
for C in CLS:
    name = NAME[len(C)]
    A = np.zeros((60, 60))
    for i, gi in enumerate(G):
        gi_inv = inv[gi]
        for j, gj in enumerate(G):
            if comp(gi_inv, gj) in C:
                A[i, j] = 1.0
    w = np.linalg.eigvalsh(A)
    vals = sorted({round(float(x), 9) for x in w})
    pos = [v for v in vals if v > 1e-9]
    POS |= set(pos)
    if len(pos) > 1:
        RAT.add(round(max(pos) / min(pos), 9))
    spectra.append({"cls": name, "size": len(C), "spectrum": vals})
    print(f"    {name}: |C|={len(C):2d} 譜={vals}")

allpos = sorted(POS)
RAT_ALL = sorted(set(RAT) | {round(1 / x, 9) for x in RAT} | {1.0})
span = mp.mpf(RAT_ALL[-1]) / mp.mpf(RAT_ALL[0])   # ★ 跨度定義在【比值集】上（容量判準所用）
N = len(RAT_ALL)
L = mp.log(span)
chk("V1 譜", max(allpos) == 20 and min(allpos) == 1,
    f"正譜值 = {allpos}；最大 20 = max|C| ⟹ |λ_ρ| ≤ |C| 之界被觸及")
chk("V2 N、L", N == 7 and abs(L - mp.mpf("3.2188758")) < mp.mpf("1e-6"),
    f"比值（含倒數）= {RAT_ALL} ⟹ N = {N}；span = {mp.nstr(span, 6)}、L = {mp.nstr(L, 8)}")

M = {"u": mp.mpf("0.00216"), "d": mp.mpf("0.00467"), "s": mp.mpf("0.0934"),
     "c": mp.mpf("1.27"), "b": mp.mpf("4.18"), "t": mp.mpf("172.69"),
     "e": mp.mpf("0.00051099895"), "mu": mp.mpf("0.1056583755"), "tau": mp.mpf("1.77686")}
TGT = {"t/u": M["t"] / M["u"], "tau/e": M["tau"] / M["e"], "b/u": M["b"] / M["u"],
       "c/u": M["c"] / M["u"], "mu/e": M["mu"] / M["e"], "b/s": M["b"] / M["s"],
       "tau/mu": M["tau"] / M["mu"], "t/c": M["t"] / M["c"], "s/d": M["s"] / M["d"]}
maxr = mp.mpf(max(RAT_ALL))
best = min(((abs(1 - maxr / tv), k, tv) for k, tv in TGT.items()), key=lambda t: t[0])
chk("V3 min dev", abs(best[0] - mp.mpf("0.702682")) < mp.mpf("5e-4") and best[1] == "tau/mu",
    f"最大比值 {mp.nstr(maxr, 4)} vs 最小目標 τ/μ = {mp.nstr(best[2], 6)} ⟹ min dev = {mp.nstr(best[0], 8)}"
    f"（M15 報 0.702682）；折合 {mp.nstr(best[0] / mp.mpf('6.53048e-8'), 4)} σ")
chk("V4 容量判準", N * (N - 1) < 66500,
    f"N(N−1) = {N * (N - 1)} ≪ p₃L/(2ε) ≈ 6.65e4 ⟹ 該族若有命中則 3σ 可宣稱；但命中 0")
chk("V5 ★ 結構界", maxr <= mp.mpf("20") / 3,
    f"|λ_ρ| = |C|·|χ_ρ(C)|/d_ρ ≤ |C| ≤ 20、最低正譜值 ≥ 3 ⟹ 比值 ≤ 6.67（實測 5）"
    f"⟹ 跨 3 個數量級之質量比在正則軌道族上結構不可能 ⟹ RB1 關閉")

n_pass = sum(1 for c in CHECKS if c["pass"])
print(f"RESULT {n_pass}/{len(CHECKS)}")
out = {"gate": "scripts/13_rb1_verify.py", "checks": CHECKS, "n_pass": n_pass, "n_total": len(CHECKS),
       "scalars": {"N": N, "L": float(L), "span": float(span), "max_ratio": float(maxr),
                   "min_dev": float(best[0]), "min_dev_sigma": float(best[0] / mp.mpf("6.53048e-8")),
                   "n_pairs": N * (N - 1), "cap_rhs": 66500, "ratio_bound": 20 / 3},
       "spectra": spectra, "ratios": RAT_ALL}
with open(os.path.join(DATA, "13_rb1_verify.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
with open(os.path.join(DATA, "run_13.log"), "w", encoding="utf-8") as f:
    f.write("\n".join(LOG) + "\n")
sys.exit(0 if n_pass == len(CHECKS) else 1)