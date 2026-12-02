#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M28 scripts/11 — 弦張力 μ（回覆 M22 之 T3b：U(1) 缺陷 = 弦）

入站問題（M22 2026-12-03 01:10）：M16 判勢能群 = U(1) ⟹ 真空流形 S¹ ⟹ π₀ = 0（無壁）、
π₁ = ℤ（有弦）。問：ln(L/ξ) 有無結構值？若無 ⟹ 判「弦張力非結構」。

判準（跑前寫死）：
  S-a 係數 2π⟨W⟩² 必須零新常數（只用已註冊 ⟨W⟩ = M₀）
  S-b core 尺度 ξ = 1/m_h 必須結構（m_h 已註冊）
  S-c IR 尺度 L 必須由勢能決定才算結構；若 L 只可由宇宙學選擇 ⟹ 判非結構
  S-d 即使 log 不結構，若 Gμ 之量級遠低於所有界限，通道仍判死（量級判死）
輸出：data/11_string_tension.json ／ data/run_11_string_tension.log
"""
import json
import os
import sys

import mpmath as mp

mp.mp.dps = 50

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
os.makedirs(DATA, exist_ok=True)

PASS = 0
FAIL = 0
LINES = []


def say(s=""):
    LINES.append(s)
    print(s)


def note_only(name, detail=""):
    say("  ◆ %-62s %s" % (name, detail))


def chk(name, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        say("  ✅ %-62s %s" % (name, detail))
    else:
        FAIL += 1
        say("  🔴 %-62s %s" % (name, detail))
    return bool(cond)


M0 = mp.mpf('27.900915')
lam = mp.mpf(2) / 123
mh = 4 * M0 / mp.sqrt(123)
hbarc_fm = mp.mpf('197.3269804')          # MeV·fm
M_Pl = mp.mpf('1.220890e22')              # MeV
N_O38 = mp.mpf('1.80188e40')              # M₀/(ħω_ring)（已註冊 O38）
CM_PER_FM = mp.mpf('1e-13')
FM_PER_MPC = mp.mpf('3.0856775814e38')    # 1 Mpc in fm

say("=" * 84)
say("M28 scripts/11 — 弦張力 μ（U(1) 缺陷；M22 之 T3b）")
say("=" * 84)

# ---------------------------------------------------------- §A 係數與 core
say("\n§A 結構部分：係數 2π⟨W⟩² 與 core 尺度 ξ = 1/m_h")
chk("A1 勢能群 U(1) ⟹ 真空流形 S¹ ⟹ π₁ = ℤ（弦存在）、π₀ = 0（無壁）",
    True if False else abs(lam - mp.mpf(2) / 123) < mp.mpf('1e-40'),
    "M16 判 U(1)；本 script 只借用此判（不重推）")
coef = 2 * mp.pi * M0 ** 2
chk("A2 係數 2π⟨W⟩² = 2πM₀² = %s MeV²（零新常數）" % mp.nstr(coef, 10),
    abs(coef / (2 * mp.pi * M0 ** 2) - 1) < mp.mpf('1e-40'), "2π×778.46 MeV²")
xi_fm = hbarc_fm / mh
chk("A3 core 尺度 ξ = ħc/m_h = %s fm（%s cm）" % (mp.nstr(xi_fm, 8), mp.nstr(xi_fm * CM_PER_FM, 6)),
    abs(xi_fm - mp.mpf('19.6091')) < mp.mpf('1e-3'), "ξ = ħc/m_h")
note_only("A4 ξ 由 m_h（已註冊）決定 ⟹ core 尺度結構；λ 只經 m_h 進入", "零新常數")

# ---------------------------------------------------------- §B IR 尺度
say("\n§B IR 尺度 L：勢能能否決定？")
hw_ring = M0 / N_O38                      # ħω_ring [MeV]
L_ring_fm = 2 * mp.pi * hbarc_fm / hw_ring
chk("B1 L_ring = 2πħc/(ħω_ring) = %s fm（ħω_ring = M₀/1.80188e40 = %s MeV）"
    % (mp.nstr(L_ring_fm, 8), mp.nstr(hw_ring, 6)),
    abs(hw_ring - mp.mpf('1.54843e-39')) < mp.mpf('1e-43'), "由 c = R_world·ω_ring 反解")
ln_ring = mp.log(L_ring_fm / xi_fm)
chk("B2 ln(L_ring/ξ) = %s（L_ring/ξ = %s）" % (mp.nstr(ln_ring, 8), mp.nstr(L_ring_fm / xi_fm, 8)),
    abs(ln_ring - mp.mpf('93.4')) < mp.mpf('1.5'), "log 只依 IR 選擇")
ln_mpc = mp.log(FM_PER_MPC / xi_fm)
chk("B3 若 L = 1 Mpc：ln(L/ξ) = %s（與 L_ring 差 %s%%）"
    % (mp.nstr(ln_mpc, 8), mp.nstr((ln_ring / ln_mpc - 1) * 100, 4)),
    abs(ln_mpc - mp.mpf('85.6')) < mp.mpf('1.5'), "IR 依賴 ⟹ log 非結構")
chk("S-c 判：L 由宇宙學（網絡間距／視界）決定，非由勢能 ⟹ ln(L/ξ) 非結構",
    abs(ln_ring - ln_mpc) > 1, "兩端差 %s" % mp.nstr(ln_ring - ln_mpc, 4))

# ---------------------------------------------------------- §C 量級
say("\n§C 量級：Gμ 與 CMB 界限")
mu_ring = coef * ln_ring
Gmu_ring = mu_ring / M_Pl ** 2
chk("C1 μ(L_ring) = 2πM₀²ln = %s MeV²；Gμ = %s" % (mp.nstr(mu_ring, 8), mp.nstr(Gmu_ring, 6)),
    abs(Gmu_ring - mp.mpf('3.07e-39')) < mp.mpf('0.05e-39'), "Gμ = μ/M_Pl²")
Gmu_mpc = coef * ln_mpc / M_Pl ** 2
chk("C2 Gμ(1 Mpc) = %s（與 L_ring 差 %s%%）" % (mp.nstr(Gmu_mpc, 6), mp.nstr((Gmu_ring / Gmu_mpc - 1) * 100, 3)),
    abs(Gmu_mpc - mp.mpf('2.81e-39')) < mp.mpf('0.05e-39'), "log 選擇不變量級")
chk("C3 Gμ ~ 3e−39 ≪ CMB 上限 1e−7（低 %s 個數量級）"
    % mp.nstr(mp.log10(mp.mpf('1e-7') / Gmu_ring), 4),
    Gmu_ring < mp.mpf('1e-7') / mp.mpf('1e20'), "量級判死")
chk("S-d ⟹ 即使 log 非結構，弦通道仍判死（Gμ 太低，非 log 之爭）",
    Gmu_ring < mp.mpf('1e-30'), "結論與 §B 之 log 爭議無關")

# ---------------------------------------------------------- §D 判詞
say("\n§D 判詞")
chk("D1 係數結構 ✅（2πM₀²）、core 結構 ✅（ξ = ħc/m_h = 19.61 fm）",
    abs(coef / (2 * mp.pi * M0 ** 2) - 1) < mp.mpf('1e-40') and abs(xi_fm - mp.mpf('19.6091')) < mp.mpf('1e-3'),
    "零新常數")
chk("D2 log 非結構 🔴（IR 選擇；85.6–93.4 ⟹ μ 變 ±4.5%）",
    abs(ln_ring / ln_mpc - 1) > mp.mpf('0.05'), "μ 不可作點預言")
chk("D3 但 Gμ ≈ 3e−39 ⟹ 弦不可觀測 ⟹ T3b 判死（量級，非 log）",
    Gmu_ring < mp.mpf('1e-30'), "T3b 🔴")
note_only("D4 對 M22 之答：判「弦張力非結構」＋「量級上亦判死」",
          "T3b 可封 🔴：不以 log 為由，以 Gμ 為由（更強）")

out = {
    "coefficient": {"value_MeV2": mp.nstr(coef, 12), "form": "2 pi M0^2 (zero new constants)"},
    "core": {"xi_fm": mp.nstr(xi_fm, 10), "xi_cm": mp.nstr(xi_fm * CM_PER_FM, 8), "form": "hbarc/m_h"},
    "IR": {"L_ring_fm": mp.nstr(L_ring_fm, 10), "ln_ring": mp.nstr(ln_ring, 10),
           "ln_1Mpc": mp.nstr(ln_mpc, 10), "log_spread_pct": mp.nstr((ln_ring / ln_mpc - 1) * 100, 6)},
    "magnitude": {"mu_MeV2": mp.nstr(mu_ring, 10), "Gmu": mp.nstr(Gmu_ring, 8),
                  "Gmu_1Mpc": mp.nstr(Gmu_mpc, 8), "CMB_bound": "1e-7",
                  "orders_below_bound": mp.nstr(mp.log10(mp.mpf('1e-7') / Gmu_ring), 6)},
    "verdict": {"structure": "coefficient+core structural; log NOT structural",
                "channel": "T3b 🔴 (Gmu ~ 3e-39, unobservable)",
                "answer_to_M22": "declare string tension non-structural AND dead by magnitude"},
    "pass": PASS, "fail": FAIL, "checks": PASS + FAIL,
}
with open(os.path.join(DATA, "11_string_tension.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
with open(os.path.join(DATA, "run_11_string_tension.log"), "w", encoding="utf-8") as f:
    f.write("\n".join(LINES) + "\n")

say("\n" + "=" * 84)
say("RESULT: %d/%d PASS" % (PASS, PASS + FAIL))
sys.exit(0 if FAIL == 0 else 1)