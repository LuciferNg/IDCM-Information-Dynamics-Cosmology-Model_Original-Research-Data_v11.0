#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M35 scripts/16 — 低 dof 族掃描（非零參數帶入，dof ≤ 3）
產物: data/16_lowdof_families.json

紀律：探索准許帶參數，但
  (i) 家族【先寫死】；(ii) 指派由質量秩固定（不自由搜）；(iii) 報 dof 與殘差；
  (iv) 判準先寫死：max|log₁₀ ratio| < 0.05 dex（≈12%）且 dof ≤ 3 ⟹ 值得追；否則作廢。
"""
import json
import os
from mpmath import mp, mpf, sin, pi, log10, nstr, mpf as M

mp.dps = 30
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
os.makedirs(OUT, exist_ok=True)

M0 = mpf("27.900915")
gamma = {n: 4 * sin(pi * n / 88) ** 2 for n in range(1, 45)}
MASS = {"u": "2.160", "d": "4.670", "s": "93.40", "c": "1270.0",
        "b": "4180.0", "t": "172760.0", "e": "0.5110", "mu": "105.66", "tau": "1776.86"}
order = sorted(MASS, key=lambda k: mpf(MASS[k]))
m = [mpf(MASS[f]) for f in order]
N = 9
n = [mpf(i + 1) for i in range(N)]
g = [gamma[i + 1] for i in range(N)]

# ---- 家族（先寫死）----
# F1 m = M0 γ_n A x^(n-1)      3 參數：A、x（M0 固定）＋ 指派固定
# F2 m = M0 A x^(n-1)          2 參數：純幾何階梯
# F3 m = M0 γ_n                0 參數
# F4 m = M0 γ_n^s              1 參數
# F5 m = M0 γ_n (A + B(n-1))   3 參數

def fit_loglin(xv, yv):
    """最小二乘 y = a + b x，回傳 (a,b)"""
    Nn = len(xv)
    sx = sum(xv); sy = sum(yv)
    sxx = sum(x * x for x in xv); sxy = sum(x * y for x, y in zip(xv, yv))
    den = Nn * sxx - sx * sx
    b = (Nn * sxy - sx * sy) / den
    a = (sy - b * sx) / Nn
    return a, b

ly = [log10(mm / M0) for mm in m]
lg = [log10(gg) for gg in g]

res = {}

# F3：0 參數
r3 = [ly[i] - lg[i] for i in range(N)]
res["F3_m=M0*gamma_n"] = {"dof": 0, "max_abs_log10": nstr(max(abs(r) for r in r3), 6),
                          "rms_log10": nstr((sum(r * r for r in r3) / N) ** M("0.5"), 6)}

# F2：2 參數（y = a + b(n-1)）
a2, b2 = fit_loglin([i for i in range(N)], ly)
r2 = [ly[i] - (a2 + b2 * i) for i in range(N)]
res["F2_m=M0*A*x^(n-1)"] = {"dof": 2, "A": nstr(10 ** a2, 8), "x": nstr(10 ** b2, 8),
                            "max_abs_log10": nstr(max(abs(r) for r in r2), 6),
                            "rms_log10": nstr((sum(r * r for r in r2) / N) ** M("0.5"), 6)}

# F1：3 參數（y = a + b(n-1) + log γ_n）
z = [ly[i] - lg[i] for i in range(N)]
a1, b1 = fit_loglin([i for i in range(N)], z)
r1 = [z[i] - (a1 + b1 * i) for i in range(N)]
res["F1_m=M0*gamma_n*A*x^(n-1)"] = {"dof": 3, "A": nstr(10 ** a1, 8), "x": nstr(10 ** b1, 8),
                                    "max_abs_log10": nstr(max(abs(r) for r in r1), 6),
                                    "rms_log10": nstr((sum(r * r for r in r1) / N) ** M("0.5"), 6)}

# F4：1 參數 m = M0 γ_n^s ⟹ ly = s·lg（通過原點；含 M0 固定）
num = sum(ly[i] * lg[i] for i in range(N))
den = sum(lg[i] * lg[i] for i in range(N))
s4 = num / den
r4 = [ly[i] - s4 * lg[i] for i in range(N)]
res["F4_m=M0*gamma_n^s"] = {"dof": 1, "s": nstr(s4, 8),
                            "max_abs_log10": nstr(max(abs(r) for r in r4), 6),
                            "rms_log10": nstr((sum(r * r for r in r4) / N) ** M("0.5"), 6)}

# F5：3 參數 m = M0 γ_n (A + B(n-1))
zz = [ly[i] - lg[i] for i in range(N)]
a5, b5 = fit_loglin([i for i in range(N)], zz)
# 對 (A + B*i) 係線性擬合於對數域，屬近似族，明示
r5 = [zz[i] - (a5 + b5 * i) for i in range(N)]
res["F5_m=M0*gamma_n*(A+B(n-1))_loglin"] = {"dof": 3, "note": "對數域擬合，族本身非精確線性",
                                            "max_abs_log10": nstr(max(abs(r) for r in r5), 6),
                                            "rms_log10": nstr((sum(r * r for r in r5) / N) ** M("0.5"), 6)}

PASS = mpf("0.05")
best = min(res.items(), key=lambda kv: mpf(kv[1]["max_abs_log10"]))
verdict = (f"最佳族 = {best[0]}（dof = {best[1]['dof']}），max|log₁₀| = {best[1]['max_abs_log10']}；"
           f"判準 0.05 dex ⟹ {'通過' if mpf(best[1]['max_abs_log10']) < PASS else '全族不過'}。")

rep = {"families": res, "criterion": "max|log10 ratio| < 0.05 dex 且 dof ≤ 3", "verdict": verdict,
       "mass_order": {f: MASS[f] for f in order}}
with open(os.path.join(OUT, "16_lowdof_families.json"), "w", encoding="utf-8") as f:
    json.dump(rep, f, ensure_ascii=False, indent=2)

print("=== scripts/16 — 低 dof 族掃描（探索用，准許帶參數）===")
print(f"{'族':34s} {'dof':>4} {'max|log10|':>11} {'rms':>9}")
for k, v in res.items():
    print(f"{k:34s} {v['dof']:>4} {v['max_abs_log10']:>11} {v['rms_log10']:>9}")
print(f"\n{verdict}")
print(f"data -> {os.path.join(OUT,'16_lowdof_families.json')}")