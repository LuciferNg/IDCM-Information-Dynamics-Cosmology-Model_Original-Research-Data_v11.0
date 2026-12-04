#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M35 scripts/19 — M28 裁定之獨立核算（兩公約 × 三 v 候選）
產物: data/19_m28_crosscheck.json

公約 A：V = (λ/4)(φ²−v²)²  ⟹ μ² = λv²、m_h² = 2λv²、φ⁴係數 = λ/4 ⟹ g₄ = 6λ
公約 B：V = λ(φ²−v²)²      ⟹ μ² = 2λv²、m_h² = 8λv²、φ⁴係數 = λ   ⟹ g₄ = 24λ
已註冊錨：λ = 2/123、⟨W⟩² = 61.5、μ² = 2、g₄ = 24λ = 16/41
σ = (前因子)·√λ·v³；前因子 A = 2√2/3、B = 4√2/3
"""
import json
import os
from mpmath import mp, mpf, sqrt, nstr

mp.dps = 35
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data")
os.makedirs(OUT, exist_ok=True)

M0 = mpf("27.900915")
lam = mpf(2) / 123
W2 = mpf("61.5")

rows = []
for conv, mu_f, mh_f, g4_f, pref in (
    ("A  V=(λ/4)(φ²−v²)²", mpf(1), mpf(2), mpf(6), 2 * sqrt(2) / 3),
    ("B  V=λ(φ²−v²)²",     mpf(2), mpf(8), mpf(24), 4 * sqrt(2) / 3),
):
    for vname, v2 in (("v²=⟨W⟩²=61.5", W2), ("v²=M₀²=1", mpf(1)), ("v²=2", mpf(2))):
        mu2 = mu_f * lam * v2
        mh2 = mh_f * lam * v2
        v = sqrt(v2) * M0
        sigma = pref * sqrt(lam) * v ** 3
        rows.append({
            "convention": conv, "v": vname,
            "mu_sq": nstr(mu2, 8), "m_h_MeV": nstr(sqrt(mh2) * M0, 8),
            "g4_over_lambda": nstr(g4_f, 4),
            "g4": nstr(g4_f * lam, 8),
            "sigma_MeV3": nstr(sigma, 10),
            "sigma_in_M0_3": nstr(sigma / M0 ** 3, 8),
            "mu2_ok(2)": abs(mu2 - 2) < mpf("1e-20"),
            "g4_ok(16/41)": abs(g4_f * lam - mpf(16) / 41) < mpf("1e-20"),
        })

# M28 宣稱值之反解：σ = 0.2404452 M₀³ 需要 v³ = ?
prefB = 4 * sqrt(2) / 3
coefB = prefB * sqrt(lam)                     # 0.240459...
v3_implied = mpf("0.2404452") / coefB
v_implied = v3_implied ** (mpf(1) / 3)

# M28 之 m_h = 4M₀/√123 反解 v（公約 B：m_h² = 8λv²）
mh28 = 4 * M0 / sqrt(123)
v_from_mh_B = sqrt(mh28 ** 2 / (8 * lam)) / M0

rep = {
    "anchors": {"lambda": "2/123", "W_sq": "61.5", "mu_sq_registered": 2, "g4_registered": "16/41 = 24λ"},
    "table": rows,
    "coefficient_B": nstr(coefB, 10),
    "m28_sigma_coefficient": "0.2404452",
    "implied_v3_if_m28_sigma": nstr(v3_implied, 10),
    "implied_v_if_m28_sigma": nstr(v_implied, 8),
    "m28_mh_MeV": nstr(mh28, 10),
    "v_from_m28_mh_under_B": nstr(v_from_mh_B, 10),
    "verdict": ("① M28 之兩條關係（前因子 4√2/3、m_h=4v/√123）在公約 B 下正確。"
                "② 但 σ = 0.2404452 M₀³ 之數值只等於【係數】（v³=1 ⟹ v=M₀），"
                "與其自報 ⟨W⟩²=61.5（⟹v³=482.29）矛盾 ⟹ 漏乘 v³。"
                "③ 用其自身前因子與已註冊 ⟨W⟩²：σ = " + nstr(coefB * W2 ** mpf("1.5"), 8) + " M₀³；"
                "公約 A 下則為 41√2 = 57.98 M₀³ ⟹ 兩公約差 2×，0.2404 兩者皆非。"),
}

with open(os.path.join(OUT, "19_m28_crosscheck.json"), "w", encoding="utf-8") as f:
    json.dump(rep, f, ensure_ascii=False, indent=2)

print("=== scripts/19 — M28 裁定獨立核算 ===")
print(f"{'公約':26s} {'v':16s} {'μ²':>8} {'m_h(MeV)':>12} {'g₄':>8} {'σ(M₀³)':>12} {'σ(MeV³)':>16}")
for r in rows:
    print(f"{r['convention']:26s} {r['v']:16s} {r['mu_sq']:>8} {r['m_h_MeV']:>12} "
          f"{r['g4']:>8} {r['sigma_in_M0_3']:>12} {r['sigma_MeV3']:>16}")
print(f"\n公約 B 係數 4√2/3·√(2/123) = {nstr(coefB,8)}（M28 報 0.2404452）")
print(f"M28 σ 之反解 v³ = {nstr(v3_implied,8)} ⟹ v = {nstr(v_implied,8)} M₀（即 v=M₀，非 √61.5=7.842）")
print(f"M28 之 m_h = 4M₀/√123 = {nstr(mh28,8)} MeV ⟹ 公約 B 反解 v = {nstr(v_from_mh_B,8)} M₀")
print(f"以 M28 前因子 + 已註冊 ⟨W⟩²：σ = {nstr(coefB * W2 ** mpf('1.5'),8)} M₀³")
print(f"判：{rep['verdict']}")
print(f"data -> {os.path.join(OUT,'19_m28_crosscheck.json')}")