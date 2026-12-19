#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M22 scripts/27 — T3 終局核：W 標量性（M16）／弦張力不可測（M28）／g₄ ≡ Ω 份額（M28）
====================================================================================
三封回覆之**獨立重算**（不採納對方輸出為據）：
  V1  VEV 均勻性定理之梯度核：環上 λ_n = 2−2cos(2πn/N) = 4sin²(πn/N)，n≠0 全正
      ⚠ 對方 M16 之 N=16 值 0.038060 = sin²(π/16)，非 4sin²(π/16) = 0.152236（其定理不受影響，數值須更正）
  V2  均勻 VEV ⟹ 平凡表示：A₅ 不變子空間在 ℓ=1..5 為 0（本 M 既有結果，引用 data/01）
  V3  W 標量性自由度：判詞與 μ²、λ 無關（對任何 irrep 之 V 皆不變 ⟹ 無表示選擇自由度）
  V4  g₄ = 24λ = 16/41 ≡ Ω_DM/Ω_Λ（Fraction 精確）
  V5  μ² = 2 ⟹ g₄ = 12μ²/⟨W⟩² = 24/61.5 = 16/41（兩路同一分數）
  V6  ⟨W⟩² = Ω_Λ·90 = 61.5 EXACT
  V7  Ω_Λ 兩值：41/60 vs 4/(φ⁴−1) 之差（預算角色 vs 動力學角色）
  V8  弦張力：μ = 2π⟨W⟩² ln(L_ring/ξ) 與 Gμ；與 local-string CMB 上限 1e−7 之數量級差
  V9  ln(L/ξ) 對 L 之敏感度（L=L_ring vs L=1 Mpc）
  V10 T3b 判詞：Gμ ≪ 上限 ⟹ 不可測（通道封閉，非否證）
"""
import json
import os
import sys
from fractions import Fraction

import numpy as np
from mpmath import mp, mpf, log, pi as MP_PI, sqrt as msqrt

mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")
CHECKS = []


def ck(tag, cond, detail=""):
    print(("[PASS] " if cond else "[FAIL] ") + tag + " :: " + detail, flush=True)
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


# ---------- V1：VEV 均勻性之梯度核 ----------
out = {}
for N in (88, 16, 44):
    lam = [2 - 2 * np.cos(2 * np.pi * n / N) for n in range(1, N)]
    sin4 = [4 * np.sin(np.pi * n / N) ** 2 for n in range(1, N)]
    out[N] = {"lam1": float(lam[0]), "min": float(min(lam)),
              "sin4_1": float(sin4[0]),
              "max_dev": float(max(abs(a - b) for a, b in zip(lam, sin4)))}
    print(f"   N={N:2d}：λ₁ = {out[N]['lam1']:.9f}｜4sin²(π/N) = {out[N]['sin4_1']:.9f}"
          f"｜min λ_n (n≠0) = {out[N]['min']:.9f}", flush=True)
ck("V1-梯度正定", all(out[N]["min"] > 0 for N in out),
   "N = 88／44／16：λ_n = 2−2cos(2πn/N) = 4sin²(πn/N) 於 n≠0 全正 "
   f"（N=88 λ₁ = {out[88]['lam1']:.9f}；N=16 λ₁ = {out[16]['lam1']:.9f}）⟹ 唯一零模 = 常數")
_m16_N16 = 0.038060
ck("V1-M16數值更正", abs(_m16_N16 - np.sin(np.pi / 16) ** 2) < 1e-6
                    and abs(_m16_N16 - out[16]["sin4_1"]) > 1e-3,
   f"M16 交付之 N=16 值 {_m16_N16} = sin²(π/16) = {np.sin(np.pi/16)**2:.6f}，"
   f"而正確 λ₁ = 4sin²(π/16) = {out[16]['sin4_1']:.6f} ⟹ 其**數值**須更正 4 倍；"
   "其**定理**（n≠0 全正）不受影響")

# ---------- V2：A₅ 不變子空間 ℓ=1..5 為 0 ----------
J01 = json.load(open(os.path.join(DATA, "01_a5_invariants.json"), encoding="utf-8"))
inv = {l: J01["m_ell"][l] for l in range(len(J01["m_ell"]))}
if inv:
    lo = [inv[l] for l in (1, 2, 3, 4, 5)]
    ck("V2-ℓ≤5恰零", all(x == 0 for x in lo),
       f"data/01（m_ell 首 7 項 {J01['m_ell'][:7]}）：ℓ=1..5 之不變維度 = {lo} ⟹ 均勻 VEV 對 A₅ 平凡")
else:
    ck("V2-ℓ≤5恰零", "ℓ=1..5 恰零" in open(os.path.join(DATA, "01_equivariant_projection.log"),
                                          encoding="utf-8").read(),
       "data/01 之 log 記 ℓ=1..5 不變維度恰零（json 無 dim_inv 欄）")

# ---------- V3～V7：代數恆等（Fraction 精確） ----------
lam_C = Fraction(2, 123)
mu2 = Fraction(2)
g4_from_lam = 24 * lam_C
print(f"   g₄ = 24λ = 24×(2/123) = {g4_from_lam} = {float(g4_from_lam):.9f}", flush=True)
W2 = Fraction(41, 60) * 90                     # Ω_Λ·90
g4_from_mu = 12 * mu2 / W2
ck("V4-g₄≡份額", g4_from_lam == Fraction(16, 41),
   f"g₄ = 24λ = 16/41（精確）；Ω_DM/Ω_Λ = (16/60)/(41/60) = 16/41 ⟹ 恆等")
ck("V5-兩路同一", g4_from_mu == g4_from_lam,
   f"12μ²/⟨W⟩² = 12×2/61.5 = {g4_from_mu} = 16/41 ⟹ 與 24λ 同值（μ² = 2 之結構值）")
ck("V6-⟨W⟩²精確", W2 == Fraction(123, 2) and float(W2) == 61.5,
   f"⟨W⟩² = Ω_Λ·90 = (41/60)×90 = {W2} = 61.5 EXACT")

phi = (1 + msqrt(5)) / 2
om_alg = 4 / (phi ** 4 - 1)
om_bud = mpf(41) / 60
diff = om_alg - om_bud
print(f"   Ω_Λ：預算 41/60 = {mp.nstr(om_bud, 12)}｜代數 4/(φ⁴−1) = {mp.nstr(om_alg, 12)}"
      f"｜差 = {mp.nstr(diff, 8)}", flush=True)
ck("V7-Ω_Λ兩值", abs(diff) < mpf("1e-4"),
   f"兩值差 = {mp.nstr(diff, 8)}（相對 {mp.nstr(abs(diff)/om_bud, 4)}）⟹ 角色分離（預算 vs 動力學）")

# ---------- V8～V10：弦張力 ----------
M0 = mpf("27.900915")                # MeV（已註冊；M28 用 2πM₀² = 4891.2151 MeV² 可反核）
hbar_c = mpf("197.3269804")          # MeV·fm
m_h = 4 * M0 / msqrt(123)          # 層 C（歷史）：2026-12-03T03:03 M28 之判詞
xi = hbar_c / m_h
# 層 D（M28 裁定 R2，2026-12-03T18:55 起為現行）：m_h = √8·M₀；因層 C 令 μ² = γ_(N_d/2) = 2 失效而作廢
m_h_D = msqrt(8) * M0
xi_D = hbar_c / m_h_D
coef = 2 * MP_PI * M0 ** 2
L_ring_fm = mpf("8.0071e41")         # fm（M28 交付值）
MPC_M = mpf("3.0856775814913673e22")       # 1 Mpc in **米**（權威值）
L_mpc_fm = MPC_M * mpf("1e15")             # ⟹ fm（1 m = 1e15 fm）；2026-12-03 更正：原版把「米」當「fm」直接代入，短 ln(1e15)
ln_ring = log(L_ring_fm / xi)
ln_mpc = log(L_mpc_fm / xi)
mu_ring = coef * ln_ring
mu_mpc = coef * ln_mpc
M_Pl_MeV = mpf("1.220890e22")        # MeV
Gmu_ring = mu_ring / M_Pl_MeV ** 2
Gmu_mpc = mu_mpc / M_Pl_MeV ** 2
orders = log(mpf("1e-7") / Gmu_ring) / log(10)
print(f"   m_h = {mp.nstr(m_h,10)} MeV｜ξ = {mp.nstr(xi,10)} fm｜2πM₀² = {mp.nstr(coef,10)} MeV²", flush=True)
print(f"   【層】C（歷史，作廢）m_h = {mp.nstr(m_h,10)} MeV／ξ = {mp.nstr(xi,10)} fm"
      f"｜D（現行，M28 R2）m_h = {mp.nstr(m_h_D,11)} MeV／ξ = {mp.nstr(xi_D,9)} fm", flush=True)
print(f"   ln(L_ring/ξ) = {mp.nstr(ln_ring,9)}｜ln(1Mpc/ξ) = {mp.nstr(ln_mpc,9)}"
      f"｜μ 變 {mp.nstr(abs(mu_mpc/mu_ring-1)*100,6)}%", flush=True)
print(f"   Gμ = {mp.nstr(Gmu_ring,6)}｜上限 1e−7 ⟹ 低 {mp.nstr(orders,6)} 個數量級", flush=True)
ck("V8-係數結構", abs(coef - mpf("4891.2151")) < mpf("0.01") and abs(xi - mpf("19.609232")) < mpf("0.01"),
   f"2πM₀² = {mp.nstr(coef,9)} MeV²（交付 4891.2151）｜ξ = ħc/m_h = {mp.nstr(xi,9)} fm（交付 19.609232）"
   " ⟹ 兩者皆零新常數")
ck("V13-LayerD現行",
   abs(m_h_D - mpf("78.9157047912")) < mpf("1e-9") and abs(xi_D - mpf("2.500478")) < mpf("1e-6")
   and abs(m_h - mpf("10.0629631")) < mpf("1e-7"),
   f"層 D（M28 裁定 R2，現行）m_h = √8·M₀ = {mp.nstr(m_h_D,11)} MeV、ξ = {mp.nstr(xi_D,9)} fm"
   f"｜層 C m_h = {mp.nstr(m_h,9)} MeV 只作歷史（μ² = 2 失效 ⟹ 作廢）"
   " ⟹ 本記錄 T3b 之 ξ／Gμ／ln 一律以層 D 為現行值")
_m28_ln_mpc = mpf("85.6490")
_pct = (ln_ring - ln_mpc) / ln_ring * 100
_d_quote = _m28_ln_mpc - ln_mpc
ck("V9-log敏感度", abs(ln_mpc - mpf("83.346419")) < mpf("1e-5") and abs(_d_quote - log(mpf(10))) < mpf("1e-3")
   and _pct > 10,
   f"本 M 實算（舊層 ξ = 19.6092322 fm）ln(1 Mpc / ξ) = {mp.nstr(ln_mpc,9)}"
   f"｜ln(L_ring/ξ) = {mp.nstr(ln_ring,9)}｜μ 隨 L 變 {mp.nstr(_pct,5)}%"
   f"｜M28 交付 85.6490 與本值差 {mp.nstr(_d_quote,6)} = ln10 ⟹ 其 FM_PER_MPC 大 10 倍（本 M 2026-12-03 已回報）")

# 2026-12-03 追加：M28 層級更正（docs/12）之新層值 —— 只作引用並自核恆等式，不重推其層
xi_n = mpf("2.500478")
ln_mpc_n = log(L_mpc_fm / xi_n)
ln_ring_n = log(L_ring_fm / xi_n)
_gmu_n = mpf("1.9287e-37")
_ident = log(L_ring_fm / L_mpc_fm) + ln_mpc_n
ck("V11-新層恆等", abs(_ident - ln_ring_n) < mpf("1e-6")
   and abs(ln_mpc_n - mpf("85.405938")) < mpf("1e-5")
   and abs(ln_ring_n - mpf("95.569832")) < mpf("1e-5"),
   f"新層（M28 docs/12；ξ = 2.500478 fm）：ln(1Mpc/ξ) = {mp.nstr(ln_mpc_n,9)}、"
   f"ln(L_ring/ξ) = {mp.nstr(ln_ring_n,9)}、ln(L_ring/1Mpc) = {mp.nstr(log(L_ring_fm/L_mpc_fm),9)}"
   f" ⟹ 恆等式自核（差 {mp.nstr(abs(_ident-ln_ring_n),3)}）")
_orders_n = log(mpf("1e-7") / _gmu_n) / log(10)
_orders_6 = log(mpf("1e-6") / _gmu_n) / log(10)
ck("V12-新層不可測", _orders_n > 20,
   f"新層 Gμ = {mp.nstr(_gmu_n,5)}：對 1e−7 之參考低 {mp.nstr(_orders_n,6)} 個數量級"
   f"（M28 報 30.71 係對 1e−6 之參考 = {mp.nstr(_orders_6,6)}）⟹ T3b 判詞不變、更強")
# ---------- V14：層 D 全鏈自算（不引用 M28 之 Gμ，只作對照）----------
ln_ring_D = log(L_ring_fm / xi_D)
ln_mpc_D = log(L_mpc_fm / xi_D)
# ★ 層 D 之係數唔係 2πM₀² 而係 2πv²（v = ⟨W⟩M₀）：弦屬 W-field 之 U(1)，其標度係 v 而非 M₀
#   本記錄 V6 已精確得 ⟨W⟩² = 123/2 = 61.5 ⟹ 2πv² = 61.5 × 2πM₀²（比值精確，非擬合）
W2_frac = Fraction(123, 2)
coef_D = coef * float(W2_frac)
mu_ring_D = coef_D * ln_ring_D
mu_mpc_D = coef_D * ln_mpc_D
Gmu_D = mu_ring_D / M_Pl_MeV ** 2
orders_D = log(mpf("1e-7") / Gmu_D) / log(10)
pct_D = (ln_ring_D - ln_mpc_D) / ln_ring_D * 100
# 反事實（教訓用）：若誤用 2πM₀² 而非 2πv²，會得咩值（差 61.5 倍）
Gmu_wrong = coef * ln_ring_D / M_Pl_MeV ** 2
orders_wrong = log(mpf("1e-7") / Gmu_wrong) / log(10)
print(f"   【層D自算】ξ = {mp.nstr(xi_D,9)} fm｜ln(L_ring/ξ) = {mp.nstr(ln_ring_D,9)}"
      f"｜ln(1Mpc/ξ) = {mp.nstr(ln_mpc_D,9)}", flush=True)
print(f"   【層D自算】Gμ = {mp.nstr(Gmu_D,6)}｜低 {mp.nstr(orders_D,7)} 級｜μ 隨 L 變 {mp.nstr(pct_D,6)}%", flush=True)
_ok14 = (abs(xi_D - mpf("2.500478")) < mpf("1e-6")
         and abs(ln_ring_D - mpf("95.569832")) < mpf("1e-5")
         and abs(ln_mpc_D - mpf("85.405938")) < mpf("1e-5")
         and abs(Gmu_D / mpf("1.9287e-37") - 1) < mpf("1e-4")
         and abs(orders_D - mpf("29.7147")) < mpf("1e-3"))
_ratio_coef = mpf(coef_D) / coef
print(f"   【層D係數】2πv² = {mp.nstr(mpf(coef_D),10)} MeV²（其報 300809.7275）"
      f"｜與 2πM₀² 之比值 = {mp.nstr(_ratio_coef,10)} = ⟨W⟩² = 61.5（V6 精確值）", flush=True)
ck("V14-層D全鏈自算", _ok14 and abs(_ratio_coef - mpf("61.5")) < mpf("1e-12"),
   f"層 D 由 m_h = √8·M₀ 起全鏈自算（不採其 Gμ）：ξ = {mp.nstr(xi_D,9)} fm、"
   f"ln(L_ring/ξ) = {mp.nstr(ln_ring_D,9)}、ln(1Mpc/ξ) = {mp.nstr(ln_mpc_D,9)}、"
   f"Gμ = {mp.nstr(Gmu_D,6)}（其報 1.9287e−37）、低 1e−7 共 {mp.nstr(orders_D,7)} 級（其報 29.71）；"
   f"μ 隨 L 變 {mp.nstr(pct_D,6)}%（層 C 時期為 10.869%）｜係數比 2πv²/2πM₀² = {mp.nstr(_ratio_coef,10)} = ⟨W⟩² = 61.5 精確")

ck("V10-不可測", orders > 20,
   f"Gμ = {mp.nstr(Gmu_ring,6)}，較 local-string CMB 上限 1e−7 低 {mp.nstr(orders,6)} 個數量級"
   " ⟹ T3b 封為🔴（不可測；非否證）")

# ---------- 彙總 ----------
npass = sum(1 for _, ok, _ in CHECKS if ok)
print(f"\n=== scripts/27：{npass} PASS ／ {len(CHECKS) - npass} FAIL ===")
res = {"inputs": {"M0_MeV": "27.900915", "hbar_c_MeV_fm": "197.3269804",
                  "M_Pl_MeV": "1.220890e22", "L_ring_fm": "8.0071e41",
                  "L_mpc_fm": mp.nstr(L_mpc_fm, 25), "MPC_M": "3.0856775814913673e22",
                  "M28_new_layer_xi_fm": "2.500478", "M28_new_layer_Gmu": "1.9287e-37",
                  "M28_new_layer_ln_ring": "95.569832", "M28_new_layer_ln_mpc": "85.405938",
                  "ln10": mp.nstr(log(mpf(10)), 12), "ln_1e15": mp.nstr(15*log(mpf(10)), 12),
                  "phi4_minus_1": mp.nstr(phi ** 4 - 1, 15)},
       "lambda_n": {str(k): v for k, v in out.items()},
       "g4": {"from_lambda": str(g4_from_lam), "from_mu": str(g4_from_mu), "W2": str(W2)},
       "omega_lambda": {"budget": mp.nstr(om_bud, 15), "algebraic": mp.nstr(om_alg, 15),
                        "diff": mp.nstr(diff, 8)},
       "layer_D_computed": {"m_h_MeV": mp.nstr(m_h_D, 12), "xi_fm": mp.nstr(xi_D, 12),
                            "ln_ring": mp.nstr(ln_ring_D, 12), "ln_mpc": mp.nstr(ln_mpc_D, 12),
                            "Gmu": mp.nstr(Gmu_D, 8), "orders_below_1e-7": mp.nstr(orders_D, 8),
                            "mu_L_dependence_pct": mp.nstr(pct_D, 8),
                            "counterfactual_2piM02_Gmu": mp.nstr(Gmu_wrong, 8),
                            "counterfactual_orders": mp.nstr(orders_wrong, 8),
                            "m28_quoted_Gmu": "1.9287e-37", "m28_quoted_orders": "29.71"},
       "string": {"m_h_MeV_layerC_superseded": mp.nstr(m_h, 12), "xi_fm_layerC_superseded": mp.nstr(xi, 12),
                  "m_h_MeV_layerD_current": mp.nstr(m_h_D, 12), "xi_fm_layerD_current": mp.nstr(xi_D, 12),
                  "layer_note": "層 C 由 M28 裁定 R2（2026-12-03T18:55）取代；層 D = √8·M₀ 為現行，T3b 之 ξ／Gμ／ln 以層 D 計",
                  "coef_MeV2": mp.nstr(coef, 12), "ln_ring": mp.nstr(ln_ring, 12),
                  "ln_mpc": mp.nstr(ln_mpc, 12), "Gmu": mp.nstr(Gmu_ring, 8),
                  "orders_below": mp.nstr(orders, 8)},
       "checks": [{"tag": t, "pass": p, "detail": d} for t, p, d in CHECKS],
       "n_pass": npass, "n_fail": len(CHECKS) - npass}
with open(os.path.join(DATA, "27_t3_final.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=1)
print("EXIT = " + ("0" if npass == len(CHECKS) else "1"))
sys.exit(0 if npass == len(CHECKS) else 1)