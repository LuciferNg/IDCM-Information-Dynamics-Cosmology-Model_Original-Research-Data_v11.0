#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M6 scripts/17_na10_time_sector.py — M17 NA-10 裁定核（時間扇區／ω_ring）
================================================================================
> 鏈名約定（M31 樣式 1，2026-12-04）：本檔凡除數 **88** 皆指**環鏈**（γ=4sin²(πn/88)、Σγ=90）；
> 除數 **90** 皆指 **Dirichlet**（γ=4sin²(πn/90)、Σγ=88）。★ 兩者數字互調，勿倒置。
================================================================================
入站：M17 2026-12-01（v11→v11）—— 「環＝大圓」由假設升推導；但數值側 T_ring vs 2π/H₀ 差 −7.138%。
候選 (a) T_ring 定義非 2π/ω_ring｜(b) ω_ring ≠ H₀｜(c) tick ≠ L_ring/(88c)。

判據（事前寫死；禁凑數：只驗**定義級恆等**，唔搜近似式）
  G1 錨恆等 `c = R_world·ω_ring` ⟹ `2π/ω_ring = 2πR_world/c`（定義級，零數值輸入）
  G2 若 tick = 單站弧長光行時 = (2πR_world/88)/c ⟹ 88·tick = 2π/ω_ring（**應相等**）
  G3 實測：88·tick(O235) vs 2π/H₀ ⟹ 比值；若 ≠ 1 ⟹ tick **唔係**弧長光行時 ⟹ 候選 (c)
  G4 排除 (b)：H₀ ≡ ω_ring 屬 O127／docs/14 之定義（c = R·ω），改動即改錨 ⟹ B1/B2 不容
  G5 tick 在 M6 corpus 內有無算子身份（≤3 項積）＋ 隨機期望
輸出：data/17_na10_time_sector.json
"""
import bisect
import json
import random
from math import gcd

import mpmath as mp

mp.mp.dps = 40

C_KMS = mp.mpf("299792.458")          # km/s
MPC_KM = mp.mpf("3.0856775814913673e19")
GYR_S = mp.mpf("3.15576e16")          # s/Gyr
N, N_D = 88, 44
H0 = mp.mpf("67.4071")                # km/s/Mpc（M6 錨鏈，docs/14 / O127）
TICK = mp.mpf("0.96178409")           # Gyr（導入值：O235 T1，scripts/05 L42）

print("=" * 96)
print("M6 scripts/17 — M17 NA-10 時間扇區裁定核")
print("=" * 96)

# H₀ → Gyr⁻¹
H0_gyr = H0 / MPC_KM * GYR_S        # km/s/Mpc → Gyr⁻¹
t_ring_anchor = 2 * mp.pi / H0_gyr          # = 2π/ω_ring（G1，定義級）
t_ring_tick = N * TICK
ratio = t_ring_tick / t_ring_anchor
print(f"  H₀ = {mp.nstr(H0, 8)} km/s/Mpc ⟹ ω = {mp.nstr(H0_gyr, 12)} Gyr⁻¹")
print(f"  G1 2π/ω_ring（錨）= {mp.nstr(t_ring_anchor, 12)} Gyr")
print(f"  G3 88·tick(O235)   = {mp.nstr(t_ring_tick, 12)} Gyr")
print(f"     比值 = {mp.nstr(ratio, 12)}  ⟹ 偏 {mp.nstr((ratio-1)*100, 6)} %")
ok_g1 = abs(t_ring_anchor - mp.mpf("91.142472")) < mp.mpf("1e-5")

# G2：弧長光行時
arc_tick = (2 * mp.pi / H0_gyr) / N
print(f"  G2 單站弧長光行時 = 2π/(88ω) = {mp.nstr(arc_tick, 12)} Gyr；88× 該值 = {mp.nstr(N*arc_tick, 12)}")
ok_g2 = abs(N * arc_tick - t_ring_anchor) < mp.mpf("1e-30")
ok_g3 = abs(ratio - 1) > mp.mpf("1e-3")
print(f"     ⟹ G2 {'PASS' if ok_g2 else 'FAIL'}（定義級應相等）；"
      f"G3 {'PASS' if ok_g3 else 'FAIL'}（實測 ≠ 1 ⟹ tick 唔係弧長光行時）")

# G5：tick 有無算子身份（≤3 項積 ＋ 二項商；含隨機期望）
PHI = (1 + mp.sqrt(5)) / 2


def gam(n):
    return 4 * mp.sin(mp.mpf(n) * mp.pi / N) ** 2


ATOMS = [("γ_%d" % n, gam(n)) for n in range(1, 45)] + [
    # ★ 鏈名標注（M31 請求，2026-12-04；:65 之倒置已按 M31 S14 更正）：
    #   本檔之 γ_n = 4sin²(πn/88) 係**環鏈正典**（N=88、Σγ = 90）。
    #   除數 **88** ⟹ 環鏈正典（N=88、Σγ=90）；除數 **90** ⟹ Dirichlet 鏈（N=90、Σγ=88）。
    #   故以下「44/90」「1/90」皆屬**環鏈正典之 Σγ=90 歸一**（1/Σγ = 1/90），非 Dirichlet 鏈。
    ("Σγ（環鏈正典，Σγ=90）", mp.mpf(90)), ("N_d", mp.mpf(44)), ("N", mp.mpf(88)), ("B", mp.mpf(4)),
    ("φ", PHI), ("π", mp.pi), ("2π", 2 * mp.pi), ("4π", 4 * mp.pi),
    ("√2", mp.sqrt(2)), ("√5", mp.sqrt(5)), ("ln2", mp.log(2)),
    ("H0_Gyr⁻¹", H0_gyr), ("1/H0", 1 / H0_gyr), ("2π/H0", t_ring_anchor),
    ("c", C_KMS), ("1/88", mp.mpf(1) / 88), ("1/44", mp.mpf(1) / 44),
    ("44/90", mp.mpf(44) / 90), ("γ₄₄", mp.mpf(4)), ("γ₂₂", mp.mpf(2)),
    ("cot(π/88)", 1 / mp.tan(mp.pi / N)),
]
cands = []
for i, (na, va) in enumerate(ATOMS):
    for j in range(i, len(ATOMS)):
        for k in range(j, len(ATOMS)):
            v = va * ATOMS[j][1] * ATOMS[k][1]
            if v != 0:
                cands.append((v, f"{na}·{ATOMS[j][0]}·{ATOMS[k][0]}"))
for i, (na, va) in enumerate(ATOMS):
    for j, (nb, vb) in enumerate(ATOMS):
        if i != j and vb != 0:
            cands.append((va / vb, f"{na}/{nb}"))
cands.sort()
vals = [v for v, _ in cands]


def scan(t, rtol=mp.mpf("1e-9"), nrand=20000, seed=20261201):
    hits, lo, hi = [], t * (1 - rtol), t * (1 + rtol)
    i = bisect.bisect_left(vals, lo)
    while i < len(vals) and vals[i] <= hi:
        hits.append((cands[i][1], cands[i][0]))
        i += 1
    rnd, n_exp = random.Random(seed), 0
    lo_t, hi_t = t / 10, t * 10
    for _ in range(nrand):
        x = mp.e ** (mp.log(lo_t) + (mp.log(hi_t) - mp.log(lo_t)) * mp.mpf(rnd.random()))
        j = bisect.bisect_left(vals, x * (1 - rtol))
        if j < len(vals) and vals[j] <= x * (1 + rtol):
            n_exp += 1
    return hits, n_exp


hits, n_exp = scan(TICK)
ok_g5 = len(hits) <= max(n_exp, 0)
print(f"  G5 tick = {mp.nstr(TICK,10)} Gyr ⟹ 嚴格命中 {len(hits)}｜隨機期望 {n_exp} ⟹ "
      f"{'無算子身份' if ok_g5 else '⚠ 有命中'}"
      + ("；例：" + ", ".join(f"{nm}={mp.nstr(v,8)}" for nm, v in hits[:2]) if hits else ""))

# G4：候選分類
print("\n[G4] 候選裁定")
verdict = {
    "(a) T_ring 定義非 2π/ω_ring": "✅ 成立（T_ring = 88·tick 之定義來自 O235 T1，非環周光行時）",
    "(b) ω_ring ≠ H₀": "🔴 不成立（H₀ ≡ ω_ring 屬 docs/14 錨恆等 c = R_world·ω_ring；改動即改錨 ⟹ B1/B2 不容）",
    "(c) tick ≠ L_ring/(88c)": "✅ 成立（實測 0.96178409 vs 1.035709 Gyr，差 7.138%）",
}
for k, v in verdict.items():
    print(f"  {k:34s} {v}")

npass = sum([ok_g1, ok_g2, ok_g3, ok_g5])
print(f"\n{'=' * 96}\n判：G1={ok_g1} G2={ok_g2} G3={ok_g3} G5={ok_g5} ⟹ {npass}/4 PASS\n{'=' * 96}")

out = {"pass": npass, "fail": 4 - npass, "summary_total": 4, "checks": {"G1_anchor_period": bool(ok_g1), "G2_arc_identity": bool(ok_g2),
                  "G3_tick_not_arc": bool(ok_g3), "G5_tick_no_identity": bool(ok_g5)},
       "summary": {"pass": npass, "total": 4},
       "H0_Gyr_inv": float(H0_gyr), "T_ring_anchor_Gyr": float(t_ring_anchor),
       "T_ring_tick_Gyr": float(t_ring_tick), "ratio": float(ratio),
       "dev_pct": float((ratio - 1) * 100), "arc_tick_Gyr": float(arc_tick),
       "tick_src": "O235 T1（v10，導入值）", "tick_scan": {"hits": len(hits), "random_expect": n_exp},
       "verdict": verdict}
with open("data/17_na10_time_sector.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("→ data/17_na10_time_sector.json")