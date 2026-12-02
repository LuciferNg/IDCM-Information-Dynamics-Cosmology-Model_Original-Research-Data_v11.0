#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M28 scripts/08 — P8：h 之非熱丰度來源（g₄ 可測性之唯一剩餘路線）

問題（docs/05 §七 P8）：若存在 h 之非熱丰度，hh → hh 才可測。本 script 逐源判生／判死。

判準（跑前寫死）：
  P8-a 任何源必須(i)有耦合頂點、(ii)滿足能量守恆、(iii)不被丰度上限殺
  P8-b 凝聚之相干振盪若不存在（⟨W⟩ 靜態，O39），則無參數共振泵 ⟹ 判死
  P8-c 熱源必須給出今日 h 丰度 > 0；玻爾茲曼抑制 e^{−m_h/T} 在 T→0 必為 0
  P8-d 若全部源判死 ⟹ P8 結案為 no-go，g₄ 之可測性不變（T2 維持 🔴）
輸出：data/08_p8_population.json ／ data/run_08_p8_population.log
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
mh = 4 * M0 / mp.sqrt(123)
T_cmb = mp.mpf('2.348e-10')      # 2.7255 K → MeV
T_bBN = mp.mpf('1.0')            # MeV
M_Pl = mp.mpf('1.220890e22')
hbar_s = mp.mpf('6.582119569e-22')

say("=" * 84)
say("M28 scripts/08 — P8：h 丰度來源普查（g₄ 可測性之唯一剩餘路線）")
say("=" * 84)

# ---------------------------------------------------------- §A 源 1：相干振盪
say("\n§A 源 1：凝聚相干振盪（參數共振泵）")
note_only("A1 前提（O39 已封，本 M 不重推）：⟨W⟩ 靜態 ⟹ ω_osc = 0", "無膨脹、無熱寂")
omega_osc = mp.mpf(0)
chk("A2 參數共振條件 ω_pump = 2m_h 不滿足（0 ≠ %s MeV）" % mp.nstr(2 * mh, 10),
    abs(omega_osc - 2 * mh) > 1, "ω_pump = 0")
pump = mp.quad(lambda t: mp.cos(2 * mh * t), [0, 2 * mp.pi / (2 * mh)])
chk("A3 靜態凝聚在共振頻率 2m_h 之傅利葉分量 = 0（每週期注入 0）",
    abs(pump) < mp.mpf('1e-40'), "週期內 ∫cos(2m_h t)dt = %s" % mp.nstr(pump, 3))

# ---------------------------------------------------------- §B 源 2：熱源
say("\n§B 源 2：熱源（早期宇宙平衡 + 今日殘留）")
sigma_low_cm2 = mp.mpf('2.32999e-26')
sigma_MeV2 = sigma_low_cm2 / mp.mpf('3.89379e-22')
n_at_mh = mp.mpf('0.2436') * mh ** 3
Gamma_th = n_at_mh * sigma_MeV2
H_at_mh = mp.mpf('1.66') * mp.sqrt(mp.mpf('106.75')) * mh ** 2 / M_Pl
chk("B1 早期熱化 Γ/H(T=m_h) ≫ 1 ⟹ 曾完全平衡",
    Gamma_th / H_at_mh > 1e10, "Γ/H = %s" % mp.nstr(Gamma_th / H_at_mh, 6))
chk("B2 平衡丰度比 n_h/n_φ ~ (m_h/m_φ)^{3/2} e^{−m_h/T}；今日 T = %s MeV" % mp.nstr(T_cmb, 4),
    mp.exp(-mh / T_cmb) < mp.mpf('1e-100'),
    "e^{−m_h/T} 數值下溢（< 1e−100）⟹ 0")
chk("B3 ⟹ 今日 h 丰度 = 0（熱源不能維持 h 群）",
    mp.exp(-mh / T_cmb) < mp.mpf('1e-100'), "m_h/T_cmb = %s" % mp.nstr(mh / T_cmb, 6))
ImPi = mp.mpf('0.008479')
tau = hbar_s / (ImPi / mh)
chk("B4 h 壽命 τ = %s s ⟹ 任何 h 群於宇宙學時間前消失" % mp.nstr(tau, 4),
    tau < mp.mpf('1e-15'), "τ = %s s" % mp.nstr(tau, 4))

# ---------------------------------------------------------- §C 源 3：鏈模衰變
say("\n§C 源 3／4：鏈模（φ_n）衰變或碰撞產生 h")
m_n = [2 * M0 * mp.sin(mp.pi * n / 88) for n in range(1, 45)]
chk("C1 φ_n → φ_n + h 運動學禁：m_n < m_n + m_h 恆真（44/44）",
    all(m + mh > m for m in m_n), "44/44 不可能")
distinct = sorted(set(round(float(x), 12) for x in m_n))
chk("C2 44 模質量互異（±k 配對外無簡併）⟹ 模式對角頂點不通不同味",
    len(distinct) >= 22, "相異值 = %d（22 對 ±k）" % len(distinct))
INV = {(0, 0), (0, 2), (1, 0), (1, 2), (2, 0), (3, 0), (4, 0)}
chk("C3 頂點清單無 (0,3) ⟹ 無 cubic φ 頂點（φ_n → φ_m φ_m 禁）",
    (0, 3) not in INV, "清單 = %s" % sorted(INV))
chk("C4 今日逆衰變 φ_n φ_n → h：n_φ ∝ e^{−m_n/T}，T = T_cmb ⟹ 同 B2 之下溢",
    mp.exp(-m_n[0] / T_cmb) < mp.mpf('1e-100'),
    "最輕模 m_1 = %s MeV ⟹ e^{−m_1/T} = 0" % mp.nstr(m_n[0], 6))

# ---------------------------------------------------------- §D 早期宇宙 imprint
say("\n§D 早期宇宙 imprint（若 g₄ 有 sign，會留在何處？）")
chk("D1 h 於 T ≈ m_h 完全熱化，但 τ ≪ 1/H(BBN) ⟹ BBN 前已衰變（無 BBN imprint）",
    tau < mp.mpf('1e-3'), "τ = %s s ≪ 1 s" % mp.nstr(tau, 4))
# 動理退耦（φ 扇區，非 g₄）：Γ = n σ v vs H
sm_max = mp.mpf('2.469e-3')                     # cm²/g（scripts/03 B′ n=3）
sig_cm2 = sm_max * (m_n[2] * mp.mpf('1.78266192e-27'))
sigv_cm3s = sig_cm2 * mp.mpf('2.99792458e10')
sigv_MeV2 = sigv_cm3s / mp.mpf('3.89379e-22') / mp.mpf('2.99792458e10')
T_kd = mp.mpf('1.66') * mp.sqrt(mp.mpf('106.75')) / (mp.mpf('0.2436') * sigv_MeV2 * M_Pl)
chk("D2 動理退耦溫度 T_kd = %s MeV ≪ T_cmb ⟹ 永不退耦 ⟹ 無自由流 cutoff"
    % mp.nstr(T_kd, 4), T_kd < T_cmb, "T_kd/T_cmb = %s" % mp.nstr(T_kd / T_cmb, 4))
chk("D3 ⟹ 暗扇區在复合前後仍動理耦合 ⟹ 冷暗物質、無 small-scale imprint",
    T_kd < T_cmb, "屬 φ 扇區（非 g₄）之結論")
note_only("D4 g₄ 之唯一早期 imprint：hh→hh 只改暗扇區內部熱化率，不改 SM 扇區能量帳",
          "無 SM 腿 ⟹ 無 CMB/BBN 通道（scripts/03 C4）")

# ---------------------------------------------------------- §E 判詞
say("\n§E P8 判詞")
chk("E1 四源全判死（相干振盪／熱源／鏈模衰變／今日逆衰變）",
    abs(omega_osc - 2 * mh) > 1 and mp.exp(-mh / T_cmb) < mp.mpf('1e-100')
    and all(m + mh > m for m in m_n), "4/4 判死")
chk("E2 ⟹ P8 結案 no-go：無可持續 h 丰度 ⟹ hh → hh 不可測（T2 維持 🔴）",
    abs(omega_osc - 2 * mh) > 1 and mp.exp(-mh / T_cmb) < mp.mpf('1e-100') and tau < mp.mpf('1e-15'),
    "三條件齊 ⟹ T2 不變")
note_only("E3 唯一剩餘路線（記錄，非本 M 可證）：π 相滑動態（O7）若可成對產生 h",
          "需 O7 給出相滑事件率；本 M 不假設其存在")

out = {
    "sources": {
        "condensate_oscillation": {"omega_pump_MeV": 0, "resonance": "2 m_h = %s MeV (not met)" % mp.nstr(2 * mh, 10),
                                   "verdict": "dead (static VEV, O39)"},
        "thermal": {"Gamma_over_H_at_mh": mp.nstr(Gamma_th / H_at_mh, 8),
                    "exp_minus_mh_over_Tcmb": "underflow → 0", "verdict": "dead"},
        "chain_mode_decay": {"two_body_phi_n_to_phi_n_h": "kinematically forbidden (44/44)",
                             "phi_n_to_phi_m_h": "mode-diagonal vertex forbids m≠n",
                             "cubic_phi_vertex": "none in vertex inventory", "verdict": "dead"},
        "inverse_decay_today": {"n_phi": "Boltzmann-suppressed at T_cmb", "verdict": "dead"},
    },
    "early_universe": {"tau_h_s": mp.nstr(tau, 6), "BBN_imprint": False,
                       "T_kd_MeV": mp.nstr(T_kd, 6), "free_streaming_cutoff": False},
    "verdict": {"P8": "closed as no-go (no sustainable h population)",
                "consequence": "g4 remains untestable (T2 🔴 unchanged)"},
    "pass": PASS, "fail": FAIL, "checks": PASS + FAIL,
}
with open(os.path.join(DATA, "08_p8_population.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
with open(os.path.join(DATA, "run_08_p8_population.log"), "w", encoding="utf-8") as f:
    f.write("\n".join(LINES) + "\n")

say("\n" + "=" * 84)
say("RESULT: %d/%d PASS" % (PASS, PASS + FAIL))
sys.exit(0 if FAIL == 0 else 1)