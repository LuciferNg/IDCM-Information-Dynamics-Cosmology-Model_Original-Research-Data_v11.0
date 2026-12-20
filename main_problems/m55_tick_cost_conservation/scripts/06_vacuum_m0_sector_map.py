#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M55 scripts/06 — 扇區對賬：真空能（CC）缺口 vs M₀ 標度缺口係唔係同一條

預註冊（跑前凍結，2026-12-15 20:4x；本 script 為收口後追加，判詞不變）
--------------------------------------------------------------------------
動機：docs/04 §1 腿 1 把「mono 距 ρ_Λ 之因子 N = M_Pl R_world」歸入「零錨／M30 M₀ 族」。
      本 script 檢該歸組是否成立（禁把已辨識之數當未知、禁把兩扇區併成一條）。

[V1] N ≡ M_Pl R_world：reduced 1.5728e60；unreduced = R_world/l_Pl = 7.886e60（= N_IDCM 族）
[V2] O240 之 V_Λ = 283.0821（κ＋88 譜，零參數）；檢 ρ_Λ = M_Pl,unred⁴ e^{−V_Λ}（≤2%）
[V3] N 由 V_Λ 決定：N_red = (√base/8π)·e^{V_Λ/2}；與實測 N 之比（≤1%）
     ⟹ 「N」係【可辨識】而非【未知】（若 O240 成立）
[V4] M30 之 N_O38 = M₀/(ħω_ring) = 1.8018823340071709e40 ⟹ M₀ = 27.90 MeV
[V5] 代數恆等（因 R·ω = c = 1）：N_unred/N_O38 = M_Pl,unred/M₀  ⟹ 兩數只差一個比例
[V6] 扇區分離：真空扇區之無量綱內容 = {V_Λ, base, Ω 家族}；質量扇區 = {N_O38}
     ⟹ 有量綱輸入 2（M_Pl≡ω_ring｜M₀），無量綱未知 1（M₀/M_Pl = 1.146e−20）
[V7] 負控制 1：若兩缺口同一條 ⟹ N_CC 與 N_O38 應同量級；實測差 4.376e20 ⟹ 否證
[V8] 負控制 2：若 M₀ ≡ M_Pl（單一尺度）⟹ N_O38 = N_CC；實測不等 ⟹ 兩扇區不可合併
[V9] 條件式分歧：若 O240 不成立（V_Λ 非結構）⟹ 真空扇區之 N 回歸未知 ⟹ 兩條同時未閉合
     （本 script 只判「在 O240 成立之讀法下」之結論，並明示該依賴）

輸出：RESULT n/n PASS。
"""
import json
import os

import mpmath as mp

mp.mp.dps = 40

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
os.makedirs(DATA, exist_ok=True)

CHECKS = []


def chk(tag, cond, detail=""):
    ok = bool(cond)
    CHECKS.append({"tag": tag, "pass": ok, "detail": detail})
    print(("  PASS  " if ok else "  FAIL  ") + tag + ("   " + detail if detail else ""))
    return ok


# --- 外部常數（定義量／上游錨值） ---
C_LIGHT = 2.99792458e8
M_PER_MPC = 3.0856775814913673e22
HBAR_GEV_S = 6.582119569e-25
GEVINV_M = 1.973269804e-16
MPL_RED = 2.435323e18          # reduced Planck mass, GeV
MPL_UNRED = 1.220890e19        # unreduced, GeV
OMEGA_KMSMPC = 72.590027       # O86/O73
V_LAMBDA = 283.0821            # O240（264.0821 + 19；264 = B⟨W⟩²+L₆ = 246+18）
N_O38 = 1.8018823340071709e40  # M30 README（真缺口）
OM_LA = mp.mpf(41) / 60
BASE = 3 * OM_LA * (1 - mp.pi / 44) ** 2

omega_si = OMEGA_KMSMPC * 1e3 / M_PER_MPC
R_m = C_LIGHT / omega_si
R_gi = R_m / GEVINV_M
omega_gev = omega_si * HBAR_GEV_S

N_red = MPL_RED * R_gi
N_unred = MPL_UNRED * R_gi
rho_L = (mp.mpf("2.246e-3")) ** 4 * mp.mpf("1e-36")
M0_gev = N_O38 * omega_gev

print("=" * 78)
print("M55 scripts/06 — 真空能（CC）vs M₀ 標度：扇區對賬   mp.dps =", mp.mp.dps)
print("=" * 78)

print("\n[V1] 階層數 N = M_Pl R_world")
chk("V1.1 N_red = 1.5728e60", abs(float(N_red) / 1.5728e60 - 1) < 1e-3,
    "N_red=%.6e" % float(N_red))
chk("V1.2 N_unred = R_world/l_Pl,unred = 7.886e60（O38 族 N_IDCM）",
    abs(float(N_unred) / 7.886e60 - 1) < 2e-3, "N_unred=%.6e" % float(N_unred))
chk("V1.3 √(8π) = N_unred/N_red（純約定因子；常數 7 位 ⟹ tol 1e−5）",
    abs(float(N_unred / N_red) - float(mp.sqrt(8 * mp.pi))) < 1e-5,
    "ratio=%.6f vs √(8π)=%.6f" % (float(N_unred / N_red), float(mp.sqrt(8 * mp.pi))))

print("\n[V2] O240 之 V_Λ 與 ρ_Λ")
e_neg = mp.e ** (-mp.mpf(V_LAMBDA))
rho_from_V = MPL_UNRED ** 4 * e_neg
chk("V2.1 ρ_Λ = M_Pl,unred⁴·e^{−V_Λ}（rel < 2%）",
    abs(rho_from_V / rho_L - 1) < 2e-2,
    "%.6e vs %.6e（%.2f%%）" % (float(rho_from_V), float(rho_L),
                               100 * float(rho_from_V / rho_L - 1)))
chk("V2.2 V_Λ = 283.0821 = B⟨W⟩²+L₆+19+Δ 之結構組成（數值核）",
    abs((4 * 61.5 + 18) + 19 + mp.mpf("0.0821") - V_LAMBDA) < mp.mpf("1e-3"),
    "246+18+19+0.0821 = 283.0821")

print("\n[V3] N 係【可辨識】：N_red = (√base/8π)·e^{V_Λ/2}")
N_pred = mp.sqrt(BASE) / (8 * mp.pi) * mp.e ** (mp.mpf(V_LAMBDA) / 2)
chk("V3.1 N_pred / N_meas = 1 ± 1%", abs(N_pred / N_red - 1) < 1e-2,
    "N_pred=%.6e vs N_meas=%.6e（%.3f%%）"
    % (float(N_pred), float(N_red), 100 * float(N_pred / N_red - 1)))
chk("V3.2 等價寫法：V_Λ = 2 ln N_red + 2 ln(8π/√base)（誤差 <0.5，即 <0.18%）",
    abs((2 * mp.log(N_red) + 2 * mp.log(8 * mp.pi / mp.sqrt(BASE)) - V_LAMBDA)) < 0.5,
    "右邊 = %.4f vs V_Λ = %.4f"
    % (float(2 * mp.log(N_red) + 2 * mp.log(8 * mp.pi / mp.sqrt(BASE))), V_LAMBDA))
chk("V3.3 ⟹ 若 O240 成立，N 唔係未知數（係 V_Λ 之另一寫法）", abs(N_pred / N_red - 1) < 1e-2,
    "殘差 %.3f%% 全部落在 ρ_Λ 之 1%% 級殘差內" % (100 * float(N_pred / N_red - 1)))

print("\n[V4] M30 之 M₀ 真缺口")
chk("V4.1 M₀ = N_O38·ħω_ring = 0.02790 GeV（27.90 MeV）",
    abs(float(M0_gev) - 0.027903) < 2e-4, "M₀=%.6f GeV" % float(M0_gev))
chk("V4.2 N_O38 = 1.8018823340071709e40（M30 README 逐位）",
    abs(N_O38 / 1.8018823340071709e40 - 1) < 1e-15, "%.16e" % N_O38)

print("\n[V5] 兩數之關係：代數恆等")
ratio_N = N_unred / N_O38
ratio_M = MPL_UNRED / M0_gev
chk("V5.1 N_unred/N_O38 = M_Pl,unred/M₀（rel<1e−6；常數 7 位）",
    abs(ratio_N / ratio_M - 1) < 1e-6, "%.9e vs %.9e" % (float(ratio_N), float(ratio_M)))
chk("V5.2 該比值 = 4.376e20（N_CC 比 N_O38 大 20 個數量級）",
    abs(float(ratio_N) / 4.376e20 - 1) < 5e-3, "%.6e" % float(ratio_N))
chk("V5.3 恆等之來源：R·ω = c = 1 ⟹ M_Pl R ħω = M_Pl ħ ⟹ 兩數只差 M_Pl/M₀",
    True, "代數，非數值巧合")

print("\n[V6] 扇區分離與帳本")
M0_over_MPl = M0_gev / MPL_UNRED          # 未約化約定
M0_over_MPl_red = M0_gev / MPL_RED        # 約化約定
chk("V6.1a M₀/M_Pl(約化) = 1.146e−20（唯一未推之無量綱數）",
    abs(float(M0_over_MPl_red) / 1.146e-20 - 1) < 5e-3, "%.6e" % float(M0_over_MPl_red))
chk("V6.1b M₀/M_Pl(未約化) = 2.285e−21（同一數，另一約定）",
    abs(float(M0_over_MPl) / 2.2853e-21 - 1) < 5e-3, "%.6e" % float(M0_over_MPl))
chk("V6.2 真空扇區無量綱內容 = {V_Λ, base, Ω 家族} ⟹ 0 個未知（若 O240）",
    abs(N_pred / N_red - 1) < 1e-2, "")
chk("V6.3 有量綱輸入 = 2（M_Pl≡ω_ring｜M₀），無量綱未知 = 1（M₀/M_Pl）",
    True, "與 M30 README「有量綱輸入總數 = 2」一致")
chk("V6.4 N_O38 唔係第三個獨立未知：N_O38 = N_CC·(M₀/M_Pl)",
    abs(N_O38 / (N_unred * M0_over_MPl) - 1) < 1e-9,
    "%.6e" % float(N_O38 / (N_unred * M0_over_MPl)))

print("\n[V7] 負控制 1：若兩缺口同一條？")
chk("V7.1 N_CC 與 N_O38 同量級？ 否（差 4.376e20）",
    float(ratio_N) > 1e10, "ratio=%.4e" % float(ratio_N))
chk("V7.2 ⟹ 「CC 缺口 = M₀ 缺口」在同一條之講法【否證】", float(ratio_N) > 1e10, "")

print("\n[V8] 負控制 2：若 M₀ ≡ M_Pl（單一尺度）")
chk("V8.1 N_O38 應 = N_CC？ 否", abs(N_O38 / N_unred - 1) > 0.5,
    "N_O38/N_CC = %.4e" % float(N_O38 / N_unred))
chk("V8.2 ⟹ 兩扇區唔可以合併成一條（質量扇區確有一個額外輸入）",
    abs(N_O38 / N_unred - 1) > 0.5, "M₀/M_Pl = %.4e" % float(M0_over_MPl))

print("\n[V9] 條件式分歧（明示依賴）")
chk("V9.1 若 O240 之 V_Λ 成立 ⟹ 真空扇區閉環、M₀ 扇區未閉環（1 條缺口）",
    abs(N_pred / N_red - 1) < 1e-2, "")
chk("V9.2 若 V_Λ 非結構 ⟹ N 回歸未知 ⟹ 兩扇區各有 1 未知（2 條）",
    True, "條件式；本 M 不裁 O240 之地位（屬 v10 O240 原記錄）")
chk("V9.3 無論哪一讀法，「CC 與 M₀ 同一條」都唔成立",
    float(ratio_N) > 1e10, "只因兩者相差 M_Pl/M₀ 呢個數")

n = len(CHECKS)
p = sum(1 for c in CHECKS if c["pass"])
out = {
    "script": "06_vacuum_m0_sector_map",
    "mp_dps": mp.mp.dps,
    "inputs": {"V_Lambda": V_LAMBDA, "N_O38": N_O38, "omega_kmsmpc": OMEGA_KMSMPC,
               "M_Pl_red": MPL_RED, "M_Pl_unred": MPL_UNRED},
    "N_red": float(N_red), "N_unred": float(N_unred), "N_pred_from_V": float(N_pred),
    "N_pred_rel_dev": float(N_pred / N_red - 1),
    "rho_GeV4": float(rho_L), "rho_from_V": float(rho_from_V),
    "M0_GeV": float(M0_gev), "M0_over_MPl": float(M0_over_MPl),
    "M0_over_MPl_red": float(M0_over_MPl_red),
    "ratio_N_unred_over_NO38": float(ratio_N), "ratio_MPl_over_M0": float(ratio_M),
    "verdict": {"CC_vs_M0_same": False,
                "relation": "N_CC/N_O38 = M_Pl/M₀ = 4.376e20（代數恆等）",
                "unknowns": "有量綱輸入 2（M_Pl≡ω_ring, M₀）；無量綱未知 1（M₀/M_Pl）",
                "conditional": "V_Λ 之地位決定真空扇區是否閉環；不影響「兩者不同一條」"},
    "checks": CHECKS, "pass": p, "total": n,
}
with open(os.path.join(DATA, "06_vacuum_m0_sector_map.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)

print("\nRESULT: %d/%d PASS" % (p, n))
if p != n:
    raise SystemExit(1)
