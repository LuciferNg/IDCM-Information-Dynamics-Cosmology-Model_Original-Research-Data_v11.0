#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M35 scripts/02 — 階2價對之比值容量界與 SM 費米子比值分類（mpmath dps=40）
產物: data/02_capacity_ledger.json

界: 單一價對之 γ 比 γ_b/γ_a ∈ [γ_1/γ_44, γ_44/γ_1]
  /88 環 (γ_n = 4sin²(πn/88), 4|88 ⟹ γ44 = 4):  CAP = 784.964664442391
  /90 Dirichlet (γ_n = 4sin²(πn/90)):            CAP = 820.035002083295
⚠ 此為【界】而非【生成器】: 「質量比 ∝ 天花板 × 單一冪」已由 M14 docs/49 §四十 判死
   (null z = +0.2884) 及 M26 docs/06 判 falsified —— 本腳本只查「窗口外」之結構不可能。
輸入: PDG 2024 MS-bar (u,d,s,c,b) / t (direct) ; CODATA 2022 輕子
"""
import json
import os
from mpmath import mp, mpf, sin, pi, nstr

mp.dps = 40
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
os.makedirs(OUT, exist_ok=True)

g88 = lambda n: 4 * sin(pi * n / 88) ** 2
g90 = lambda n: 4 * sin(pi * n / 90) ** 2
CAP88 = g88(44) / g88(1)
CAP90 = g90(44) / g90(1)
gmin88 = g88(1) / g88(44)

MASS = {  # MeV
    "e":   mpf("0.51099895000"),
    "mu":  mpf("105.6583755"),
    "tau": mpf("1776.86"),
    "u":   mpf("2.16"),
    "d":   mpf("4.67"),
    "s":   mpf("93.4"),
    "c":   mpf("1270.0"),
    "b":   mpf("4180.0"),
    "t":   mpf("172690.0"),
}
PROVENANCE = {
    "leptons": "CODATA 2022 (m_e, m_mu, m_tau)",
    "u,d,s,c,b": "PDG 2024 MS-bar (2 GeV for u,d,s ; m_c(m_c), m_b(m_b))",
    "t": "PDG 2024 direct/pole 172.69 GeV (MS-bar 162.5 GeV 亦在窗內, 結論不變)",
}

# sector tagging: (heavy, light, sector)
RATIOS = [
    ("mu", "e", "lepton"), ("tau", "e", "lepton"), ("tau", "mu", "lepton"),
    ("c", "u", "up"), ("t", "u", "up"), ("t", "c", "up"),
    ("s", "d", "down"), ("b", "d", "down"), ("b", "s", "down"),
    ("t", "s", "cross"), ("t", "d", "cross"), ("b", "u", "cross"),
    ("b", "c", "cross"), ("c", "d", "cross"), ("s", "u", "cross"),
    ("c", "s", "cross"), ("d", "u", "cross"),
]

rows = []
for hi, lo, sec in RATIOS:
    r = MASS[hi] / MASS[lo]
    rows.append({
        "ratio": f"{hi}/{lo}",
        "sector": sec,
        "value": nstr(r, 12),
        "inside_CAP88": bool(r <= CAP88),
        "inside_CAP90": bool(r <= CAP90),
        "factor_vs_CAP88": nstr(r / CAP88, 8),
    })

outside88 = [x["ratio"] for x in rows if not x["inside_CAP88"]]
inside88 = [x["ratio"] for x in rows if x["inside_CAP88"]]
outside90 = [x["ratio"] for x in rows if not x["inside_CAP90"]]

rep = {
    "constants": {
        "CAP_over_88": nstr(CAP88, 18),
        "CAP_over_90": nstr(CAP90, 18),
        "floor_over_88": nstr(gmin88, 18),
        "note": "CAP = gamma_44/gamma_1 ; 4|88 使 gamma_44 = 4 精確；4∤90 使 /90 之 gamma_44 < 4",
    },
    "provenance": PROVENANCE,
    "rows": rows,
    "outside_CAP88": outside88,
    "inside_CAP88": inside88,
    "outside_CAP90": outside90,
    "counts": {"n_ratios": len(rows), "outside88": len(outside88), "outside90": len(outside90)},
    "verdict": (
        "窗口外者 = 任何【單一價對 γ 比】模型之結構不可能（不論指派）。"
        "窗口內者 ≠ 可承載，只係未被子空間界排除；M14 docs/49 §四十一 已判 0/8 合格（1e−6），"
        "M9 已判 μ/e 428σ、M26 已判乘積譜 falsified。"
    ),
    "prior_rulings_cited_not_repushed": [
        "M14 docs/49 §四十：天花板 820.035 + 單一冪 —— 判死（null z +0.2884）",
        "M14 docs/49 §四十一：946 γ 比 vs 8 質量比 —— 0/8 合格（1e−6）",
        "M26 docs/06：乘積譜 λ=γ_n·μ_m —— falsified（μ/e 1315σ；τ/μ 7.3σ 僅 88/90 環）",
        "M34 handoff：ℓ 分量天花板判死（t/u 超 4.6235 dex）",
        "M9：輕子 σ 級無結構比值；CAP 784.9646644；τ/e = 4.43×CAP",
    ],
}

with open(os.path.join(OUT, "02_capacity_ledger.json"), "w", encoding="utf-8") as f:
    json.dump(rep, f, ensure_ascii=False, indent=2)

print("=== M35 scripts/02 — 價對比值容量界 + SM 費米子分類 ===")
print(f"CAP/88 = {nstr(CAP88,15)}   CAP/90 = {nstr(CAP90,15)}   floor/88 = {nstr(gmin88,10)}")
print(f"比值 {len(rows)} 條：窗外 /88 = {len(outside88)}，窗外 /90 = {len(outside90)}")
print("\n[窗外 · 單一價對 γ 比結構不可能]")
for x in rows:
    if not x["inside_CAP88"]:
        print(f"  {x['ratio']:8s} {x['value']:>14s}  ratio/CAP88 = {x['factor_vs_CAP88']}")
print("\n[窗內 · 未被子空間界排除（但已由 M14/M26/M9 各自判死）]")
for x in rows:
    if x["inside_CAP88"]:
        print(f"  {x['ratio']:8s} {x['value']:>14s}  ratio/CAP88 = {x['factor_vs_CAP88']}")
print(f"\ndata -> {os.path.join(OUT, '02_capacity_ledger.json')}")
