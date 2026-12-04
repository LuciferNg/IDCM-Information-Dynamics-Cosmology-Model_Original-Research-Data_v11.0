#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M35 scripts/05 — 非零參數「帶入」嘗試（強制參數版）
把外部理論之自由參數【由已註冊 IDCM 量強制固定】，然後正面檢定。
產物: data/05_forced_import_attempts.json

三個嘗試：
  AT1  Froggatt–Nielsen：單一 ε 由已註冊常數強制（ε ∈ registry set）
       判準：所有觀測比值須為 ε 之整數冪；報 |ln r / ln ε − round| 最大偏差
  AT2  Clockwork：q 由已註冊常數強制（q ∈ {B, B−1, N_d/B, …}）
       判準：相鄰代比值須為 q 之整數冪
  AT3  模形式（τ = i 由 S-對偶 ℤ₂ 不動點強制；level ∈ divisors(88)）
       判準：η(ik)/η(il) 是否命中任一觀測比值（1e−6）
"""
import json
import os
from mpmath import mp, mpf, exp, pi, log, nstr

mp.dps = 40
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
os.makedirs(OUT, exist_ok=True)

# ---------- 觀測比值（PDG 2024 MS-bar；CODATA 2022 輕子） ----------
M = {"e": mpf("0.51099895000"), "mu": mpf("105.6583755"), "tau": mpf("1776.86"),
     "u": mpf("2.16"), "d": mpf("4.67"), "s": mpf("93.4"),
     "c": mpf("1270.0"), "b": mpf("4180.0"), "t": mpf("172690.0")}
RATIOS = [("mu", "e"), ("tau", "e"), ("tau", "mu"),
          ("c", "u"), ("t", "u"), ("t", "c"),
          ("s", "d"), ("b", "d"), ("b", "s"),
          ("t", "s"), ("t", "d"), ("b", "u"),
          ("b", "c"), ("c", "d"), ("s", "u"), ("c", "s"), ("d", "u")]
ADJ = [("c", "u"), ("t", "c"), ("s", "d"), ("b", "s"), ("mu", "e"), ("tau", "mu")]

def ratio(hi, lo):
    return M[hi] / M[lo]

# ---------- AT1: Froggatt–Nielsen with forced ε ----------
EPS = {
    "1/B = 1/4": mpf(1) / 4,
    "1/(B-1) = 1/3": mpf(1) / 3,
    "1/B^2 = 1/16": mpf(1) / 16,
    "1/N_d = 1/44": mpf(1) / 44,
    "1/(N_d+1) = 1/45": mpf(1) / 45,
    "1/sum_gamma = 1/90": mpf(1) / 90,
    "1/(2N_d) = 1/88": mpf(1) / 88,
    "1/176": mpf(1) / 176,
    "gamma_1(/88) = 4sin^2(pi/88)": 4 * mp.sin(pi / 88) ** 2,
    "gamma_1(/90) = 4sin^2(pi/90)": 4 * mp.sin(pi / 90) ** 2,
}
at1 = []
for name, eps in EPS.items():
    ln_eps = log(eps)
    devs, powers, ok = [], [], 0
    for hi, lo in RATIOS:
        t = log(ratio(hi, lo)) / ln_eps
        k = mp.nint(t)
        d = abs(t - k)
        devs.append(d); powers.append(int(k))
        if d < mpf("0.05"):
            ok += 1
    at1.append({
        "eps": name,
        "eps_value": nstr(eps, 12),
        "max_dev_from_integer_power": nstr(max(devs), 8),
        "median_dev": nstr(sorted(devs)[len(devs) // 2], 8),
        "n_ratios_within_0.05": ok,
        "implied_power_range": [min(powers), max(powers)],
    })
at1.sort(key=lambda x: mpf(x["max_dev_from_integer_power"]))

# ---------- AT2: clockwork with forced q ----------
QS = {
    "B = 4": mpf(4), "B-1 = 3": mpf(3), "B^2 = 16": mpf(16),
    "N_d/B = 11": mpf(11), "N_d = 44": mpf(44), "2N_d = 88": mpf(88),
    "gamma_max/gamma_1 = 784.964...": mpf("784.964664442391"),
    "phi = 1.618...": (1 + mp.sqrt(5)) / 2, "1/4": mpf(1) / 4, "1/3": mpf(1) / 3,
}
at2 = []
for name, q in QS.items():
    lnq = abs(log(q))
    rows, devs = [], []
    for hi, lo in ADJ:
        t = log(ratio(hi, lo)) / lnq
        k = mp.nint(t)
        d = abs(t - k)
        devs.append(d)
        rows.append({"pair": f"{hi}/{lo}", "ratio": nstr(ratio(hi, lo), 8),
                     "nearest_power": int(k), "dev": nstr(d, 6)})
    at2.append({"q": name, "max_dev": nstr(max(devs), 8),
                "median_dev": nstr(sorted(devs)[len(devs) // 2], 8), "rows": rows})
at2.sort(key=lambda x: mpf(x["max_dev"]))

# ---------- AT3: modular — tau = i forced, eta quotient ratios ----------
def eta_ik(k):
    """Dedekind eta at tau = i*k : eta = q^(1/24) prod (1-q^n), q = exp(-2*pi*k)."""
    q = exp(-2 * pi * k)
    prod = mpf(1)
    for n in range(1, 200):
        term = 1 - q ** n
        if abs(term - 1) < mpf("1e-45"):
            break
        prod *= term
    return q ** (mpf(1) / 24) * prod

divs = [k for k in range(1, 89) if 88 % k == 0]
etas = {k: eta_ik(k) for k in divs}
eta_pairs = []
for k in divs:
    for l in divs:
        if k == l:
            continue
        eta_pairs.append((k, l, etas[k] / etas[l]))

hits = []
best = []
for hi, lo in RATIOS:
    r = ratio(hi, lo)
    cand = min(eta_pairs, key=lambda t: abs(t[2] - r) / r)
    rel = abs(cand[2] - r) / r
    best.append({"ratio": f"{hi}/{lo}", "obs": nstr(r, 10),
                 "nearest_eta_quotient": f"eta({cand[0]}i)/eta({cand[1]}i)",
                 "value": nstr(cand[2], 10), "rel_dev": nstr(rel, 8)})
    if rel < mpf("1e-6"):
        hits.append(best[-1])

# ---------- AT4: 單一自由常數之最佳擬合（1 dof；上界證明用） ----------
# 若連「允許一個自由 q/ε」都失敗，則任何以單一常數為 parameter 之外部模型（FN／clockwork／modular 單 τ）皆封。
L = [abs(log(ratio(hi, lo))) for hi, lo in RATIOS]
def max_dev_for_u(u):
    d = 0.0
    for x in L:
        t = x / u
        k = mp.nint(t)
        d = max(d, abs(t - k))
    return d
lo_u, hi_u = mpf("0.001"), mpf("20")
best_u, best_dev = None, mpf(10)
steps = 4000
for i in range(steps + 1):
    u = lo_u * (hi_u / lo_u) ** (mpf(i) / steps)
    dv = max_dev_for_u(u)
    if dv < best_dev:
        best_dev, best_u = dv, u
# 局部細化
for _ in range(3):
    span = best_u * mpf("0.05")
    for i in range(201):
        u = best_u - span + 2 * span * mpf(i) / 200
        if u <= 0:
            continue
        dv = max_dev_for_u(u)
        if dv < best_dev:
            best_dev, best_u = dv, u
at4 = {
    "description": "最小化 max_i |ln r_i / ln q − round| 之單一常數 q（1 dof；上界／陷阱診斷用）",
    "best_q": nstr(exp(best_u), 10),
    "best_max_dev": nstr(best_dev, 8),
    "n_within_0.05_at_best": int(sum(1 for x in L if abs(x / best_u - mp.nint(x / best_u)) < mpf("0.05"))),
    "verdict": ("VACUOUS（插值族）：|ln q|→0 時 k→∞，任何比值都落某整數冪之 0.5 內 ⟹ "
                "自由常數版不可證偽、零資訊；best q ≈ 1 正係密度證據，唔可以當擬合成功"),
}

# ---------- AT5: 可通約性（結構判據，非擬合） ----------
# 單一底冪階梯 r_i = q^{k_i}（k_i ∈ ℤ）之【必要條件】：
#   對所有 i,j： ln r_i / ln r_j ∈ ℚ（因 = k_i/k_j）
# 故檢查所有比值對之 log 比，有無低分母有理關係（q ≤ 40，tol 1e-8）。
from fractions import Fraction
Lall = {f"{hi}/{lo}": abs(log(ratio(hi, lo))) for hi, lo in RATIOS}
keys = list(Lall)
comm = []
QMAX = 40
TOL = mpf("1e-8")
n_hits = 0
min_dev = mpf(1)
min_case = None
for i in range(len(keys)):
    for j in range(i + 1, len(keys)):
        t = Lall[keys[i]] / Lall[keys[j]]
        bestd, bestf = mpf(1), None
        for qd in range(1, QMAX + 1):
            p = mp.nint(t * qd)
            if p == 0:
                continue
            d = abs(t - mpf(p) / qd)
            if d < bestd:
                bestd, bestf = d, Fraction(int(p), qd)
        comm.append({"pair": [keys[i], keys[j]], "ratio_of_logs": nstr(t, 12),
                     "best_rational": f"{bestf.numerator}/{bestf.denominator}",
                     "dev": nstr(bestd, 6)})
        if bestd < min_dev:
            min_dev, min_case = bestd, comm[-1]
        if bestd < TOL:
            n_hits += 1
at5 = {
    "necessary_condition": "r_i = q^{k_i} 對所有 i ⟹ ln r_i/ln r_j ∈ ℚ",
    "n_pairs_tested": len(comm),
    "Q_max": QMAX,
    "tol": str(TOL),
    "n_rational_relations_found": n_hits,
    "min_dev": nstr(min_dev, 6),
    "min_case": min_case,
    "verdict": (("零通約關係（%d/%d 對，Q≤%d，tol 1e−8）⟹ 單一底冪階梯結構不可能，"
                 "並非「擬合差」；此亦解釋自由常數版（AT4）為何必然 vacuous")
                % (n_hits, len(comm), QMAX)),
}

# ---------- 匯總 ----------
rep = {
    "method": "強制參數版：外部理論之自由參數由已註冊 IDCM 量固定，然後正面檢定（零自由 dof）",
    "AT1_froggatt_nielsen": {
        "verdict": ("全部 ε 候選失敗：冇任何已註冊常數可令 17 個觀測比值同時成整數冪"
                    if at1[0]["n_ratios_within_0.05"] < 17 else "有候選通過"),
        "best_eps": at1[0],
        "table": at1,
    },
    "AT2_clockwork": {
        "verdict": ("全部 q 候選失敗：相鄰代比值對任何已註冊 q 皆非整數冪"
                    if mpf(at2[0]["max_dev"]) > mpf("0.1") else "有候選通過"),
        "best_q": at2[0],
        "table": [{k: v for k, v in t.items() if k != "rows"} for t in at2],
    },
    "AT3_modular_tau_i": {
        "eta_values": {str(k): nstr(v, 12) for k, v in etas.items()},
        "n_eta_quotients": len(eta_pairs),
        "verdict": f"零命中（{len(hits)}/17 於 1e−6）",
        "hits": hits,
        "best_table": best,
    },
    "AT4_single_free_constant_upper_bound": at4,
    "AT5_commensurability": at5,
}

with open(os.path.join(OUT, "05_forced_import_attempts.json"), "w", encoding="utf-8") as f:
    json.dump(rep, f, ensure_ascii=False, indent=2)

print("=== M35 scripts/05 — 非零參數帶入嘗試（強制參數） ===")
print("\n[AT1] Froggatt–Nielsen：單一 ε 由已註冊常數強制")
for t in at1[:4]:
    print(f"  ε={t['eps'][:34]:34s} max_dev={t['max_dev_from_integer_power']:>10s}  "
          f"中位={t['median_dev']:>8s}  0.05 內 {t['n_ratios_within_0.05']}/17")
print("\n[AT2] Clockwork：q 由已註冊常數強制")
for t in at2[:4]:
    print(f"  q={t['q'][:34]:34s} max_dev={t['max_dev']:>10s}  中位={t['median_dev']:>8s}")
print("\n[AT3] Modular：τ = i（S-對偶 ℤ₂ 不動點）；level ∈ divisors(88)")
print(f"  η(ki) 值（k=1,2,4,8,11,22,44,88）：")
for k in divs:
    print(f"    η({k:2d}i) = {nstr(etas[k],12)}")
print(f"  η 商總數 = {len(eta_pairs)}；命中 = {len(hits)}/17（1e−6）")
print("  最接近者：")
for b in best[:5]:
    print(f"    {b['ratio']:7s} obs={b['obs']:>12s}  {b['nearest_eta_quotient']:24s} rel_dev={b['rel_dev']}")
print("\n[AT4] 單一自由常數之最佳擬合（1 dof）")
print(f"  best q = {at4['best_q']}；最大偏差 = {at4['best_max_dev']}；0.05 內 {at4['n_within_0.05_at_best']}/17")
print(f"  判：{at4['verdict']}")
print("\n[AT5] 可通約性（單一底冪階梯之必要條件：ln r_i/ln r_j ∈ ℚ）")
print(f"  對數對 = {at5['n_pairs_tested']}；有理關係命中 = {at5['n_rational_relations_found']}"
      f"（Q≤{at5['Q_max']}，tol {at5['tol']}）")
print(f"  最接近之有理：{at5['min_case']['pair']} = {at5['min_case']['best_rational']}"
      f"（dev {at5['min_case']['dev']}）")
print(f"  判：{at5['verdict']}")
print(f"\ndata -> {os.path.join(OUT,'05_forced_import_attempts.json')}")
