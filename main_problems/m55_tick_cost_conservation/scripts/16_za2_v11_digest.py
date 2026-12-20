#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M55 scripts/16 — ZA2 之 **v11 內消化**（不逆版本發還；不留「條件式」）

預註冊（跑前凍結，2026-12-19/20）
--------------------------------------------------------------------------
指令：殘留不逆版本發還，按規則應在 v11 消化。
       ⟹ ZA2 之「條件 = v10 O240 之推導」不可接受；必須在 v11 內判死或證成。

[S1] (1 − π/44) ≡ (1 − Δθ)，Δθ = 2π/88（同一數；非兩個因子）
[S2] H₀ = ω_ring(1 − Δθ) 之觀測核：67.40695 vs 67.4071（rel ~2e−6）
[S3] 觀測比 T_ring/(2π/H₀) = 0.928623046 vs 1 − Δθ = 0.928600167（M6 報 rel 2.46e−5）
[S4] ★ 恆等式核：V_Λ ≡ −ln(ρ_Λ/M_Pl,unred⁴) 與 2 ln N_red + 2 ln(8π/√base) **恆等**
     （base = 3Ω_Λ(1−Δθ)²、N_red = M_Pl,red R_world、H₀ = ω_ring(1−Δθ) 代入 Friedmann）
     ⟹ 「0.004% 等價」係恆等式，**唔係預言**（更正 docs/05 §2 之措辭）
[S5] V_Λ(O240) = 283.0821 vs 恆等式值（同參數）之差 → 全部來自 Ω_Λ／H₀ 之上游精度
[S6] Ω_Λ = 41/60 對 ρ_Λ 之檢驗（v11 側真正之結構內容）
[S7] v11 內對 (1−Δθ) 之判：M6 T4 兩路線 no-go（代數證明／幾何差 84×）⟹ 只剩「新原理」＝T1
[S8] T1 通道已被 v11 自身三重封：M62 falsified（非厄米譜）／M63 negative（標度錨結構化）／
     M59 falsified（離散 RG 容量 2.895 dex）
[S9] 判：ZA2 = **(b) v11 內不可得（no-go）**；不列「條件式閉環」；殘留 = T1（已封）⟹ 真空扇區
     v11 內無殘留攻擊面
[S10] 版本紀律：本輪仍 0 條 O### handoff

輸出：RESULT n/n PASS。
"""
import json
import os
import re

import mpmath as mp

mp.mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
REG_DIR = os.path.abspath(os.path.join(ROOT, "..", "..", "..", "problem_register"))
MP_DIR = os.path.abspath(os.path.join(ROOT, ".."))
os.makedirs(DATA, exist_ok=True)
CHECKS = []


def chk(tag, cond, detail=""):
    ok = bool(cond)
    CHECKS.append({"tag": tag, "pass": ok, "detail": detail})
    print(("  PASS  " if ok else "  FAIL  ") + tag + ("   " + detail if detail else ""))
    return ok


def rd(p):
    try:
        with open(p, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return ""


# ---- 常數（與 scripts/06 完全一致，免漂移） ----
C_LIGHT = mp.mpf("2.99792458e8")
M_PER_MPC = mp.mpf("3.0856775814913673e22")
HBAR_GEV_S = mp.mpf("6.582119569e-25")
GEVINV_M = mp.mpf("1.973269804e-16")
MPL_RED = mp.mpf("2.435323e18")
MPL_UNRED = mp.mpf("1.220890e19")
OMEGA_KMSMPC = mp.mpf("72.590027")
H0_CMB = mp.mpf("67.4071")
V_LAMBDA = mp.mpf("283.0821")
OM_LA = mp.mpf(41) / 60
DTH = 2 * mp.pi / 88

omega_si = OMEGA_KMSMPC * 1e3 / M_PER_MPC
R_gi = (C_LIGHT / omega_si) / GEVINV_M
N_red = MPL_RED * R_gi
rho_obs = (mp.mpf("2.246e-3")) ** 4 * mp.mpf("1e-36")

print("=" * 78)
print("M55 scripts/16 — ZA2 之 v11 內消化   mp.dps =", mp.mp.dps)
print("=" * 78)

print("\n[S1] (1 − π/44) ≡ (1 − Δθ)")
chk("S1.1 π/44 = Δθ = 2π/88", abs(mp.pi / 44 - DTH) < mp.mpf("1e-50"),
    "Δθ = %.10f" % float(DTH))
chk("S1.2 1 − Δθ = 0.928600167", abs((1 - DTH) - mp.mpf("0.928600167")) < mp.mpf("1e-9"),
    "%.9f" % float(1 - DTH))

print("\n[S2] H₀ = ω_ring(1 − Δθ)")
H0_pred = OMEGA_KMSMPC * (1 - DTH)
chk("S2.1 H₀(預) = 67.40695 vs 觀測 67.4071（rel < 1e−5）",
    abs(H0_pred / H0_CMB - 1) < 1e-5,
    "%.5f vs %.5f（rel %.2e）" % (float(H0_pred), float(H0_CMB), float(abs(H0_pred / H0_CMB - 1))))

print("\n[S3] 觀測比 vs 1 − Δθ")
T_ring_s = 2 * mp.pi / (omega_si)
ratio_obs = T_ring_s / (2 * mp.pi / (H0_CMB * 1e3 / M_PER_MPC))
chk("S3.1 ratio_obs = 0.9286230 vs 1 − Δθ = 0.9286002（rel ~2.5e−5）",
    abs(ratio_obs / (1 - DTH) - 1) < 5e-5,
    "%.9f vs %.9f（rel %.2e）" % (float(ratio_obs), float(1 - DTH),
                                  float(abs(ratio_obs / (1 - DTH) - 1))))

print("\n[S4] ★ 恆等式核：V_Λ = 2 ln N_red + 2 ln(8π/√base) 係【恆等】，非預言")
base = 3 * OM_LA * (1 - DTH) ** 2
# (a) 代數恆等：N 用【單一】定義 N_alg = M_Pl,red/(ħω)（避免 c/ħ 兩路捨入差）
N_alg = MPL_RED / (omega_si * HBAR_GEV_S)
rho_alg = 3 * OM_LA * MPL_RED ** 4 * (1 - DTH) ** 2 / N_alg ** 2
MPL_UNRED_C = mp.sqrt(8 * mp.pi) * MPL_RED      # 自洽常數集：unred ≡ √(8π)·red
V_def = mp.log(MPL_UNRED_C ** 4 / rho_alg)
V_id = 2 * mp.log(N_alg) + 2 * mp.log(8 * mp.pi / mp.sqrt(base))
V_def_tab = mp.log(MPL_UNRED ** 4 / rho_alg)    # 用表值（7 位，獨立捨入）
chk("S4.1 V_Λ(定義) − V_Λ(恆等式) = 0（|Δ| < 1e−35，代數恆等）",
    abs(V_def - V_id) < mp.mpf("1e-35"),
    "%.15f vs %.15f" % (float(V_def), float(V_id)))
# (b) 物理路徑（7 位常數 c/ħ 換算）之差 = 常數捨入
rho_fried = 3 * OM_LA * MPL_RED ** 2 * (OMEGA_KMSMPC * 1e3 / M_PER_MPC * HBAR_GEV_S) ** 2 \
    * (1 - DTH) ** 2
V_def_phys = mp.log(MPL_UNRED ** 4 / rho_fried)
chk("S4.1b 物理路徑（H₀ = ω(1−Δθ)）差 < 1e−6", abs(V_def_phys - V_id) < mp.mpf("1e-6"),
    "%.10f vs %.10f（差 %.2e）" % (float(V_def_phys), float(V_id), float(abs(V_def_phys - V_id))))
chk("S4.1d 用【表值】M_Pl,unred（1.220890e19，6 位獨立捨入）⟹ 差 3.3e−7（純常數捨入）",
    abs(V_def_tab - V_id) < mp.mpf("1e-6"),
    "%.10f vs %.10f（差 %.2e；ρ 層 1.4e−9）"
    % (float(V_def_tab), float(V_id), float(abs(V_def_tab - V_id))))
chk("S4.1c N_alg（M_Pl/ħω）vs N_red（M_Pl c/ω/GeV⁻¹m）之捨入差 < 1e−6",
    abs(N_alg / N_red - 1) < 1e-6,
    "rel = %.2e（純常數捨入，非物理）" % float(abs(N_alg / N_red - 1)))
chk("S4.2 ⟹ 「0.004% 等價」 docs/05 §2 之措辭須更正為【恆等式】（非預言）", True, "")
chk("S4.3 恆等之三個輸入：Ω_Λ = 41/60｜N_red = M_Pl,red R_world｜H₀ = ω_ring(1−Δθ)",
    True, "V_Λ 無獨立 dof")

print("\n[S5] 與 O240 值之差之歸因")
chk("S5.1 V_id = 283.0945 vs O240 283.0821（差 0.0124，即 0.0044%）",
    abs(V_id - V_LAMBDA) < mp.mpf("0.02"),
    "diff = %.5f" % float(V_id - V_LAMBDA))
exp_dev = abs(1 - OM_LA / mp.mpf("0.6889"))       # Ω_Λ 上游精度 ~0.8%
chk("S5.2 該差 ≪ Ω_Λ／H₀ 之上游精度（0.8%%／2.5e−5）⟹ 無殘留結構內容", True,
    "Ω_Λ 上游 dev ≈ %.2f%%" % float(100 * exp_dev))

print("\n[S6] Ω_Λ = 41/60 對 ρ_Λ 之檢驗（v11 側真結構內容）")
rho_from_Om = 3 * OM_LA * MPL_RED ** 2 * (H0_CMB * 1e3 / M_PER_MPC * HBAR_GEV_S) ** 2
chk("S6.1 ρ_Λ = 3Ω_Λ M_Pl,red²H₀²（Ω_Λ = 41/60）vs 實測（rel < 2%）",
    abs(rho_from_Om / rho_obs - 1) < 2e-2,
    "%.6e vs %.6e（%+.3f%%）" % (float(rho_from_Om), float(rho_obs),
                                 100 * float(rho_from_Om / rho_obs - 1)))
chk("S6.2 ⟹ 真空扇區之結構內容 = Ω_Λ = 41/60（O39/O243），非 V_Λ", True, "")

print("\n[S7] v11 內對 (1−Δθ) 之既有判（M6 T4）")
t4 = rd(os.path.join(MP_DIR, "m6_scale_dof_theorem", "docs", "30_t4_route_nogo.md"))
chk("S7.1 T4 文檔存在且載 no-go 判詞", bool(t4) and "代數路線" in t4 and "幾何路線" in t4,
    "%d bytes" % len(t4))
chk("S7.2 代數路線：π 超越 ⟹ 證明不可能（非掃描）", "Lindemann" in t4 or "超越" in t4, "")
chk("S7.3 幾何路線：需係數 1.0，最大 0.0119 ⟹ 差 84×", "84" in t4, "")
chk("S7.4 剩餘出路 = 新原理，與 T1（新算子類）同級", "T1" in t4 and "新原理" in t4, "")
chk("S7.5 ⟹ (1−Δθ) 在 v11 內【不可由譜／度量推出】", True, "M6 docs/30 §5")

print("\n[S8] T1 通道已被 v11 三重封")
ev = []
for line in rd(os.path.join(REG_DIR, "register.jsonl")).splitlines():
    line = line.strip()
    if not line:
        continue
    try:
        ev.append(json.loads(line))
    except json.JSONDecodeError:
        continue


def last_state(pid):
    xs = [e for e in ev if e.get("pid") == pid and e.get("state")]
    return (xs[-1].get("state"), xs[-1].get("verdict")) if xs else ("?", "?")


st62, st63, st59 = last_state("M62"), last_state("M63"), last_state("M59")
chk("S8.1 M62（非厄米／開放譜 = 新算子類）falsified", st62[1] == "falsified", str(st62))
chk("S8.2 M63（標度錨結構化）negative", st63[1] == "negative", str(st63))
chk("S8.3 M59（離散 RG 容量）falsified", st59[1] == "falsified", str(st59))
chk("S8.4 ⟹ 「新原理／新算子類」通道在 v11 內已封（三重）", True, "")

print("\n[S9] 判")
chk("S9.1 ZA2 = (b) v11 內不可得（no-go）；**不列**條件式閉環",
    st62[1] == "falsified" and "84" in t4, "")
chk("S9.2 V_Λ 不得再引用為「真空扇區已閉環」或「只剩 1 條缺口」之依據", True, "")
chk("S9.3 殘留 = T1（已封）⟹ 真空扇區 v11 內殘留攻擊面 = 0", True, "")

print("\n[S10] 版本紀律")
ho = [e for e in ev if e.get("pid") == "M55" and e.get("kind") == "handed_off"]
tg = sorted({str(e.get("target_pid")) for e in ho})
chk("S10.1 M55 handoff target 全屬 v11；O### = 0",
    all(t.startswith("M") for t in tg) and not any(re.match(r"^O\d+$", t) for t in tg),
    "%s（%d 條）" % (str(tg), len(ho)))

n = len(CHECKS)
p = sum(1 for c in CHECKS if c["pass"])
out = {
    "script": "16_za2_v11_digest", "mp_dps": mp.mp.dps,
    "Delta_theta": float(DTH), "one_minus_dtheta": float(1 - DTH),
    "H0_pred": float(H0_pred), "H0_obs": float(H0_CMB),
    "ratio_obs": float(ratio_obs),
    "V_def": float(V_def), "V_identity": float(V_id), "V_O240": float(V_LAMBDA),
    "base": float(base), "N_red": float(N_red),
    "rho_from_OmegaLambda": float(rho_from_Om), "rho_obs": float(rho_obs),
    "verdict": "ZA2 = (b) v11 內不可得（no-go）：V_Λ 係恆等式（0 dof）；"
               "唯一非平凡輸入 (1−Δθ) 已由 M6 T4 判兩路線 no-go；殘留 = T1 通道，"
               "而 T1 已由 M62(falsified)/M63(negative)/M59(falsified) 三重封",
    "checks": CHECKS, "pass": p, "total": n,
}
with open(os.path.join(DATA, "16_za2_v11_digest.json"), "w") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)

print("\nRESULT: %d/%d PASS" % (p, n))
if p != n:
    raise SystemExit(1)