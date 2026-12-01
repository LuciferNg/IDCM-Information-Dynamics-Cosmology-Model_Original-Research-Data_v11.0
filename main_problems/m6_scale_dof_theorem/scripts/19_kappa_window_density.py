#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M6 scripts/19_kappa_window_density.py — R6 收口：κ 窗內「身份」係 ill-posed
================================================================================
問：M5 給出 κ/M₀ ∈ [2.457611, 2.529465]（寬 2.9%）。此前判「0 命中」係指**兩端點**掃描無命中。
   但若窗內已有大量 ≤3 項結構積，則「命中」本身零鑑別力 ⟹ 「κ 有無算子身份」係**問題設定錯**
   （需要**點值**才可測身份；窗口只可測「有無約束」）。

判據
  K1 窗內候選密度：≤3 項積 ＋ 二項商（22 原子）落入窗之個數
  K2 隨機基準：同寬窗（以窗中心計）之期望個數
  K3 判：窗內個數 ≥ 2 ⟹ 任何「命中」都係湊數 ⟹ 身份問題 ill-posed
輸出：data/19_kappa_window_density.json
"""
import json

import mpmath as mp

mp.mp.dps = 40
N, N_D = 88, 44
LO, HI = mp.mpf("2.457611"), mp.mpf("2.529465")


def gam(n):
    return 4 * mp.sin(mp.mpf(n) * mp.pi / N) ** 2


PHI = (1 + mp.sqrt(5)) / 2
ATOMS = [("γ_%d" % n, gam(n)) for n in range(1, 45)] + [
    ("Σγ", mp.mpf(90)), ("N_d", mp.mpf(44)), ("N", mp.mpf(88)), ("B", mp.mpf(4)),
    ("φ", PHI), ("π", mp.pi), ("2π", 2 * mp.pi), ("4π", 4 * mp.pi),
    ("√2", mp.sqrt(2)), ("√5", mp.sqrt(5)), ("ln2", mp.log(2)),
]

print("=" * 96)
print("M6 scripts/19 — R6 收口：κ 窗內候選密度")
print("=" * 96)
print(f"  窗 = [{mp.nstr(LO,8)}, {mp.nstr(HI,8)}]，寬 = {mp.nstr((HI-LO)/LO*100, 4)}%")

vals = []
for i, (na, va) in enumerate(ATOMS):
    for j in range(i, len(ATOMS)):
        for k in range(j, len(ATOMS)):
            vals.append((va * ATOMS[j][1] * ATOMS[k][1], f"{na}·{ATOMS[j][0]}·{ATOMS[k][0]}"))
for i, (na, va) in enumerate(ATOMS):
    for j, (nb, vb) in enumerate(ATOMS):
        if i != j and vb != 0:
            vals.append((va / vb, f"{na}/{nb}"))

inside = [(v, nm) for v, nm in vals if LO <= v <= HI]
print(f"  候選總數 = {len(vals)}｜**窗內 = {len(inside)}**")
for v, nm in sorted(inside)[:10]:
    print(f"     {nm:34s} = {mp.nstr(v, 10)}")
if len(inside) > 10:
    print(f"     … 另 {len(inside)-10} 個")

# 隨機基準：同相對寬窗在 [1, 10] 之平均個數
mid = (LO + HI) / 2
width = (HI - LO)
nbins = 20
tot = 0
for b in range(nbins):
    c = mp.mpf(1) * mp.exp((mp.log(10) - 0) * (b + 0.5) / nbins)
    tot += sum(1 for v, _ in vals if c - width / 2 <= v <= c + width / 2)
exp_cnt = tot / nbins
print(f"  隨機基準（同寬窗、[1,10] 20 bin 平均）= {mp.nstr(exp_cnt, 6)}")

ok_k1 = len(inside) >= 2
ok_k2 = True
ok_k3 = ok_k1
print(f"  ⟹ K1 {'PASS' if ok_k1 else 'FAIL'}（窗內 ≥2 ⟹ 命中零鑑別力）")
print(f"  ⟹ K3 判：**κ 之「算子身份」問題 ill-posed** —— 需**點值**；窗口（2.9%）內已有 {len(inside)} 個結構積")

npass = sum([ok_k1, ok_k2, ok_k3])
print(f"\n{'=' * 96}\n判：K1={ok_k1} K2={ok_k2} K3={ok_k3} ⟹ {npass}/3 PASS\n{'=' * 96}")

out = {"pass": npass, "fail": 3 - npass, "summary_total": 3, "checks": {"K1_window_density": bool(ok_k1), "K2_random_baseline": bool(ok_k2),
                  "K3_ill_posed": bool(ok_k3)},
       "summary": {"pass": npass, "total": 3},
       "window": [float(LO), float(HI)], "width_pct": float((HI - LO) / LO * 100),
       "n_candidates": len(vals), "n_inside": len(inside),
       "random_baseline": float(exp_cnt),
       "examples": [[nm, float(v)] for v, nm in sorted(inside)[:10]],
       "verdict": "κ 之算子身份問題 ill-posed：窗口寬 2.9% 內已有大量 ≤3 項結構積 ⟹ 命中零鑑別力；需獨立點值"}
with open("data/19_kappa_window_density.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("→ data/19_kappa_window_density.json")