#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M35 scripts/12 — 非零參數帶入（修正紀律後）：讓 C_f 自由，睇 9 個係數本身有無結構
產物: data/12_free_cf_scan.json

紀律更正（調律者 2026-12-01）：零參數係【理論終態原則】，非【研究綱領】；
探索階段准許帶入自由係數。故本腳本【不】預設 C_f = 1，而係：
  ① 以質量秩 ↔ γ_n 秩之自然配對定出 9 個 C_f（無擬合）
  ② 掃描每個費米子 × 全部 44 模之 C_f，搵「簡有理」命中（分母 ≤8、分子 ≤200，容差 0.5%）
  ③ 檢查 9 個 C_f 是否同族（等比／同分母／整數比）
"""
import json
import os
from mpmath import mp, mpf, sin, pi, log10, nstr

mp.dps = 30
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
os.makedirs(OUT, exist_ok=True)

M0 = mpf("27.900915")                     # MeV（O38 標度）
gamma = {n: 4 * sin(pi * n / 88) ** 2 for n in range(1, 45)}   # γ_n = 4sin²(πn/88)；Σ=90

# 宣告質量集（MeV）—— 單一 scheme 宣告，非混用（u,d,s: MS̄2GeV；c,b: MS̄(m)；t,e,μ,τ: pole）
MASS = {
    "u": "2.160", "d": "4.670", "s": "93.40", "c": "1270.0",
    "b": "4180.0", "t": "172760.0", "e": "0.5110", "mu": "105.66", "tau": "1776.86",
}
names = list(MASS.keys())
order = sorted(names, key=lambda k: mpf(MASS[k]))       # 質量秩
print("質量秩：", " < ".join(order))

# ① 自然配對：質量秩 ↔ γ 秩（n = 1..9，γ 嚴格遞增）
assign = {f: i + 1 for i, f in enumerate(order)}
cf = {f: mpf(MASS[f]) / (M0 * gamma[assign[f]]) for f in names}

def nice_rational(x, tol=mpf("0.005")):
    """回傳 (p,q,rel) 若 x ≈ p/q（q ≤ 8、p ≤ 200），否則 None"""
    q_max, p_max = 8, 200
    if x <= 0:
        return None
    best = None
    for q in range(1, q_max + 1):
        p = round(x * q)
        if p < 1 or p > p_max:
            continue
        val = mpf(p) / q
        rel = abs(x - val) / x
        if rel <= tol and (best is None or rel < best[2]):
            best = (p, q, rel)
    return best

# ② 每費米子 × 44 模：搵簡有理命中
scan = {}
for f in names:
    hits = []
    for n in range(1, 45):
        c = mpf(MASS[f]) / (M0 * gamma[n])
        r = nice_rational(c)
        if r:
            hits.append({"n": n, "C": nstr(c, 8), "p/q": f"{r[0]}/{r[1]}", "rel": nstr(r[2], 4)})
    scan[f] = {"n_hits": len(hits), "hits": hits[:6]}

# ③ 9 個 C_f 之同族檢查
vals = [cf[f] for f in order]
logs = [log10(v) for v in vals]
ratios = [nstr(vals[i + 1] / vals[i], 6) for i in range(len(vals) - 1)]

rep = {
    "scheme_note": "u,d,s: MS̄(2GeV)；c,b: MS̄(m)；t,e,μ,τ: pole。單一宣告集，勿與他表混用。",
    "M0_MeV": nstr(M0, 9),
    "assignment_mass_rank_to_n": {f: assign[f] for f in order},
    "Cf": {f: nstr(cf[f], 8) for f in order},
    "Cf_log10": {f: nstr(log10(cf[f]), 6) for f in order},
    "Cf_consecutive_ratio": ratios,
    "Cf_span_log10": nstr(max(logs) - min(logs), 6),
    "nice_rational_scan": scan,
    "gamma_n_1_9": {n: nstr(gamma[n], 8) for n in range(1, 10)},
    "sum_gamma_1_44": nstr(sum(gamma.values()), 10),
    "verdict": (
        "C_f 自由（9 dof，非零參數帶入）下之自然配對結果見 Cf："
        f"跨度 {nstr(max(logs)-min(logs),4)} 個數量級；"
        "此跨度本身即『單一譜 + 逐味係數』所需之代價。"
        "簡有理掃描用以判定：係數是否落在低分母有理網（有 ⟹ 可反推結構；無 ⟹ 純擬合）。"
    ),
}

with open(os.path.join(OUT, "12_free_cf_scan.json"), "w", encoding="utf-8") as f:
    json.dump(rep, f, ensure_ascii=False, indent=2)

print("\n=== ① 自然配對（質量秩 ↔ γ_n 秩）之 C_f ===")
for f in order:
    print(f"  {f:4s} n={assign[f]:2d}  γ_n={nstr(gamma[assign[f]],6):>12}  m={MASS[f]:>10} MeV  "
          f"C_f={nstr(cf[f],8):>14}   log10={nstr(log10(cf[f]),4)}")
print(f"\n跨度 = {nstr(max(logs)-min(logs),4)} 個數量級")
print("相鄰比：", ", ".join(ratios))

print("\n=== ② 簡有理命中（分母 ≤8、分子 ≤200、容差 0.5%）===")
for f in names:
    s = scan[f]
    print(f"  {f:4s} 命中 {s['n_hits']:2d}/44", end="")
    if s["hits"]:
        print("  例：" + "；".join(f"n={h['n']}→{h['p/q']}" for h in s["hits"][:4]))
    else:
        print()

print(f"\nΣγ(1..44) = {nstr(sum(gamma.values()),10)}（應 = 90）")
print(f"判：{rep['verdict']}")
print(f"data -> {os.path.join(OUT,'12_free_cf_scan.json')}")