#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""L3 — 文檔交叉核（M28；idcm-audit-verify §2.4）

鐵律
  R1 唯讀：只讀 docs／四件套，零寫入（只寫 data/ 兩檔）
  R2 期望值只可來自 L2（_derived 數值／_fractions 精確式字串）；禁抄 docs
  R3 容差依文檔有效位：≥6 位 1e−4｜≥4 位 5e−4｜其餘 5e−3（可逐 claim 覆寫）
  R4 負值以絕對值比（文檔用 U+2212）
  R5 容差仍要分辨真錯（負控制：期望值 ×1.01 必須 FAIL）
  R6 細整數 claim 必帶 anchor（錨點窗口）；str 模式亦走錨點窗
產出 data/l3_doc_crosscheck.json ＋ data/run_l3.log
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
DATA = ROOT / "data"
L2PATH = DATA / "l2_independent_verify.json"

LOG = []
RES = {}
NFAIL = 0


def chk(tag, cond, detail=""):
    global NFAIL
    ok = bool(cond)
    if not ok:
        NFAIL += 1
    line = f"[{'PASS' if ok else 'FAIL'}] {tag}" + (f"  |  {detail}" if detail else "")
    print(line)
    LOG.append(line)
    RES[tag] = {"pass": ok, "detail": detail}
    return ok


def hdr(s):
    print("\n" + "=" * 78 + f"\n{s}\n" + "=" * 78)
    LOG.append("\n" + "=" * 78 + f"\n{s}\n" + "=" * 78)


# ============================================================================
# ① CLAIMS —— mode: "num"（預設）｜"str"（L2 _fractions 之精確式字串）
# ============================================================================
CLAIMS = [
    # ---------------- docs/01 約定與層級帳
    {"doc": "docs/01_conventions_and_layer_ledger.md", "mode": "str", "key": "lamC_frac", "label": "λ_C = 2/123", "anchor": "λ_C = μ²/(2⟨W⟩²)"},
    {"doc": "docs/01_conventions_and_layer_ledger.md", "mode": "str", "key": "g4_frac", "label": "g₄ = 16/41", "anchor": "g₄ = 24λ_C"},
    {"doc": "docs/01_conventions_and_layer_ledger.md", "key": "mh_C", "label": "m_h[C] = 10.0629631", "anchor": "4M₀/√123 = 10.0629631"},
    {"doc": "docs/01_conventions_and_layer_ledger.md", "key": "mh_A", "label": "m_h[A] = 13.9504575", "anchor": "M₀/2 = 13.9504575"},
    {"doc": "docs/01_conventions_and_layer_ledger.md", "key": "layer_ratio", "label": "1.3863170633", "anchor": "兩包之 m 比"},
    {"doc": "docs/01_conventions_and_layer_ledger.md", "key": "g3sq_over_m2", "label": "48/41 = 1.1707317073", "anchor": "g₃²/m_h²"},
    {"doc": "docs/01_conventions_and_layer_ledger.md", "key": "g4_over_m2", "label": "3.853757320031923e−3", "anchor": "g₄/m_h²"},
    {"doc": "docs/01_conventions_and_layer_ledger.md", "key": "M_thr", "label": "M_thr = 1.5609756098", "anchor": "M_thr = 64/41"},
    {"doc": "docs/01_conventions_and_layer_ledger.md", "key": "a_times_m", "label": "a·m_h = −0.01552731152116052", "anchor": "a·m_h"},
    {"doc": "docs/01_conventions_and_layer_ledger.md", "key": "k_crit", "label": "κ_crit = 0.0045513202", "anchor": "κ_crit"},
    {"doc": "docs/01_conventions_and_layer_ledger.md", "key": "kappa_lat_over_kcrit", "label": "超臨界 13.73×", "anchor": "超臨界 13.73×"},
    # ---------------- docs/02 振幅與截面
    {"doc": "docs/02_amplitude_and_cross_section.md", "key": "g4", "label": "g₄ = 0.39024390243902…", "anchor": "g₄ = 16/41 ="},
    {"doc": "docs/02_amplitude_and_cross_section.md", "key": "M_thr", "label": "M_thr = 1.5609756098", "anchor": "M_thr = 4g₄"},
    {"doc": "docs/02_amplitude_and_cross_section.md", "key": "g3_MeV", "label": "g₃ = 10.8881619512", "anchor": "g₃            ="},
    {"doc": "docs/02_amplitude_and_cross_section.md", "key": "g3sq_over_m2", "label": "1.1707317073", "anchor": "g₃²/m_h²"},
    {"doc": "docs/02_amplitude_and_cross_section.md", "key": "a_times_m", "label": "−0.01552731152116052", "anchor": "a·m_h = −2/(41π) ="},
    {"doc": "docs/02_amplitude_and_cross_section.md", "key": "a_MeV_inv", "label": "a = −1.543015840805062e−3", "anchor": "a   = −1.543015840805062e−3"},
    {"doc": "docs/02_amplitude_and_cross_section.md", "key": "a_fm", "label": "0.304479 fm", "anchor": "a   = −1.543015840805062e−3", "span": 140},
    {"doc": "docs/02_amplitude_and_cross_section.md", "key": "sigma_low_MeV_inv2", "label": "σ_low = 5.9838490435088e−5", "anchor": "σ_low = 8πa²"},
    {"doc": "docs/02_amplitude_and_cross_section.md", "key": "sigma_low_cm2", "label": "2.3299852e−26 cm²", "anchor": "2.3299852e−26"},
    {"doc": "docs/02_amplitude_and_cross_section.md", "key": "sigma_over_m_cm2_per_g", "label": "1.2988479 cm²/g", "anchor": "1.2988479"},
    {"doc": "docs/02_amplitude_and_cross_section.md", "key": "mh_C", "label": "10.0629631340 MeV", "anchor": "採用 m_h ="},
    {"doc": "docs/02_amplitude_and_cross_section.md", "key": "mh_ratio_C_over_A", "label": "0.72133 = 8/√123", "anchor": "0.72133"},
    # ---------------- docs/03 通道普查
    {"doc": "docs/03_channel_survey.md", "key": "n_decay_channels_C", "label": "衰變通道 2 條", "anchor": "開通通道"},
    {"doc": "docs/03_channel_survey.md", "key": "Omega_h2_thermal", "label": "Ωh² = 5.154e−12", "anchor": "Ωh²"},
    {"doc": "docs/03_channel_survey.md", "key": "sigma_v_cm3_s", "label": "6.985e−16", "anchor": "⟨σv⟩"},
    {"doc": "docs/03_channel_survey.md", "key": "frac_h_dm", "label": "4.3e−11", "anchor": "4.3e−11"},
    {"doc": "docs/03_channel_survey.md", "key": "sigma_over_m_cm2_per_g", "label": "1.2988 cm²/g", "anchor": "1.2988"},
    # ---------------- docs/04 B2 分支
    {"doc": "docs/04_b2_branch.md", "key": "sum_int", "label": "整數扇區 Σγ = 90", "anchor": "整數扇區"},
    {"doc": "docs/04_b2_branch.md", "key": "sum_half", "label": "半整數扇區 Σγ = 88", "anchor": "半整數扇區 k = n+½"},
    {"doc": "docs/04_b2_branch.md", "key": "sum_half_full", "label": "176 = 4N_d", "anchor": "n=0..87"},
    {"doc": "docs/04_b2_branch.md", "key": "gamma_min_half", "label": "1.274348686e−3", "anchor": "γ_min(半整數)"},
    {"doc": "docs/04_b2_branch.md", "key": "y_t", "label": "y_t = 5842", "anchor": "y_t"},
    {"doc": "docs/04_b2_branch.md", "key": "mh_C", "label": "10.0629631 MeV", "anchor": "m_h ="},
    # ---------------- final_result
    {"doc": "final_result.md", "key": "g4", "label": "0.39024390243902439024", "anchor": "g₄        = 24λ_C = 16/41 = 0.3902"},
    {"doc": "final_result.md", "key": "M_thr", "label": "1.5609756098", "anchor": "M_thr     = 4g₄ = 64/41 = 1.5609"},
    {"doc": "final_result.md", "key": "g3sq_over_m2", "label": "1.1707317073", "anchor": "g₃²/m_h²"},
    {"doc": "final_result.md", "key": "a_times_m", "label": "−0.01552731152", "anchor": "a·m_h = −2/(41π) = −0.01552731152"},
    {"doc": "final_result.md", "key": "sigma_low_MeV_inv2", "label": "5.98385e−5", "anchor": "σ_low = 5.98385e−5"},
    {"doc": "final_result.md", "key": "sigma_low_cm2", "label": "2.32999e−26", "anchor": "σ_low = 5.98385e−5", "span": 120},
    {"doc": "final_result.md", "key": "a_fm", "label": "0.304479", "anchor": "a = 0.304479"},
    {"doc": "final_result.md", "key": "mh_C", "label": "10.0629631", "anchor": "m_h = 4M₀/√123 = 10.0629631"},
    {"doc": "final_result.md", "key": "layer_ratio", "label": "1.3863170633", "anchor": "√123/8 = 1.3863170633"},
    {"doc": "final_result.md", "key": "kappa_lat_over_kcrit", "label": "13.73×", "anchor": "超臨界 13.73×"},
    {"doc": "final_result.md", "key": "sum_half", "label": "Σγ = 88（B2 扇區）", "anchor": "半整數扇區 Σγ = 88"},
    # ---------------- README
    {"doc": "README.md", "mode": "str", "key": "M_thr_frac", "label": "M_thr = 64/41", "anchor": "M_thr = 64/41"},
    {"doc": "README.md", "mode": "str", "key": "a_times_m_frac", "label": "a·m_h = −2/(41π)", "anchor": "a·m_h = −2/(41π)"},
    {"doc": "README.md", "key": "mh_C", "label": "10.0629631 MeV", "anchor": "4M₀/√123 = 10.0629631"},
    {"doc": "README.md", "key": "layer_ratio", "label": "1.3863170633", "anchor": "√123/8 = 1.3863170633"},
    {"doc": "README.md", "key": "kappa_lat_over_kcrit", "label": "13.73×", "anchor": "超臨界"},
    # ---------------- SESSION_START
    {"doc": "SESSION_START.md", "mode": "str", "key": "M_thr_frac", "label": "M_thr = 64/41", "anchor": "M_thr = 64/41"},
    {"doc": "SESSION_START.md", "mode": "str", "key": "a_times_m_frac", "label": "a·m_h = −2/(41π)", "anchor": "a·m_h = −2/(41π)"},
    {"doc": "SESSION_START.md", "key": "mh_C", "label": "10.0629631339748326 MeV", "anchor": "4M₀/√123 = 10.0629631339748326"},
    {"doc": "SESSION_START.md", "key": "sigma_low_MeV_inv2", "label": "5.98385e−5", "anchor": "σ_low = 8πa²"},
    {"doc": "SESSION_START.md", "key": "sigma_low_cm2", "label": "2.32999e−26", "anchor": "σ_low = 8πa²", "span": 140},
    {"doc": "SESSION_START.md", "key": "kappa_lat_over_kcrit", "label": "13.73×", "anchor": "超臨界"},
    # ---------------- docs/05 審計報告（納入覆蓋分母）
    {"doc": "docs/05_audit_verify.md", "mode": "str", "key": "g4_frac", "label": "g₄ = 24λ_C（16/41）", "anchor": "g₄ = 24λ_C"},
    {"doc": "docs/05_audit_verify.md", "mode": "str", "key": "M_thr_frac", "label": "M_thr = 64/41", "anchor": "M_thr = 64/41"},
    {"doc": "docs/05_audit_verify.md", "key": "mh_C", "label": "10.0629631", "anchor": "10.0629631"},
    {"doc": "docs/05_audit_verify.md", "key": "sum_half", "label": "88（雙重精確實現）", "anchor": "雙重精確實現", "span": 200},
    {"doc": "docs/05_audit_verify.md", "key": "sum_half_full", "label": "176", "anchor": "176"},
    {"doc": "docs/05_audit_verify.md", "key": "gamma1_int", "label": "0.005095770779492917", "anchor": "0.005095770779492917"},
    {"doc": "docs/05_audit_verify.md", "key": "gamma1_dir90", "label": "0.004871899480351505", "anchor": "0.004871899480351505"},
    {"doc": "docs/05_audit_verify.md", "key": "lamB_over_lamC", "label": "90.0068…", "anchor": "90.0068177310888998734"},
    {"doc": "docs/05_audit_verify.md", "key": "OmegaL_rel_diff", "label": "−7.5747e−5", "anchor": "相對差"},
    {"doc": "docs/05_audit_verify.md", "key": "sigma_ratio_C_over_A", "label": "1.9219×", "anchor": "1.9219"},
    {"doc": "docs/05_audit_verify.md", "key": "mh_reduction_pct", "label": "−27.9%", "anchor": "−27.9%"},
    # ---------------- docs/06 殘留攻堅（P5／P8）
    {"doc": "docs/06_residual_p5_p8.md", "key": "sum_int", "label": "Σγ = 90", "anchor": "Σγ = 90"},
    {"doc": "docs/06_residual_p5_p8.md", "key": "sum_half", "label": "Σγ = 88", "anchor": "Σγ = 88"},
    {"doc": "docs/06_residual_p5_p8.md", "key": "sum_half_full", "label": "176 = 4N_d", "anchor": "176 = 4N_d"},
    {"doc": "docs/06_residual_p5_p8.md", "key": "low44_twisted", "label": "最低 44 個之和 = 31.9656", "anchor": "31.9656"},
    {"doc": "docs/06_residual_p5_p8.md", "key": "gamma1_int", "label": "γ₁(88 整數)", "anchor": "0.005095770779"},
    {"doc": "docs/06_residual_p5_p8.md", "key": "gamma1_dir90", "label": "γ₁(90 鏈)", "anchor": "0.004871899480"},
    {"doc": "docs/06_residual_p5_p8.md", "key": "gamma_min_half", "label": "γ_min(半整數)", "anchor": "0.001274348686"},
    {"doc": "docs/06_residual_p5_p8.md", "key": "gamma_ratio", "label": "3.9987", "anchor": "3.9987"},
    {"doc": "docs/06_residual_p5_p8.md", "key": "two_mh", "label": "2m_h = 20.1259 MeV", "anchor": "20.1259"},
    {"doc": "docs/06_residual_p5_p8.md", "key": "Gamma_over_H", "label": "Γ/H = 1.04417e17", "anchor": "1.04417e17"},
    {"doc": "docs/06_residual_p5_p8.md", "key": "mh_over_Tcmb", "label": "m_h/T = 4.28576e10", "anchor": "4.28576e10"},
    {"doc": "docs/06_residual_p5_p8.md", "key": "tau_h_s", "label": "τ = 7.812e−19 s", "anchor": "7.812e−19"},
    {"doc": "docs/06_residual_p5_p8.md", "key": "T_kd_MeV", "label": "T_kd = 8.553e−14 MeV", "anchor": "8.553e−14"},
    # ---------------- docs/07 域壁張力（handoff 答覆）
    {"doc": "docs/07_wall_tension_handoff.md", "key": "sigma_wall_MeV3", "label": "σ = 5222.4166 MeV³", "anchor": "5222.4166"},
    {"doc": "docs/07_wall_tension_handoff.md", "key": "sigma_over_M03", "label": "0.2404452359 M₀³", "anchor": "0.2404452359"},
    {"doc": "docs/07_wall_tension_handoff.md", "key": "sigma_cuberoot", "label": "σ^{1/3} = 17.3496 MeV", "anchor": "17.3496415"},
    {"doc": "docs/07_wall_tension_handoff.md", "key": "v_phys", "label": "v = 27.900915 MeV", "anchor": "27.900915"},
    {"doc": "docs/07_wall_tension_handoff.md", "key": "v_over_mh", "label": "√123/4 = 2.7726341", "anchor": "2.7726341"},
    {"doc": "docs/07_wall_tension_handoff.md", "key": "v_A", "label": "層 A v = 38.6795145", "anchor": "38.6795145"},
    {"doc": "docs/07_wall_tension_handoff.md", "key": "ratio_wall_A_over_C", "label": "3.6936035", "anchor": "3.6936035"},
    {"doc": "docs/07_wall_tension_handoff.md", "key": "mh_implied_by_v", "label": "78.9157 MeV", "anchor": "78.9157"},
    {"doc": "docs/07_wall_tension_handoff.md", "key": "mh_sqrt2", "label": "39.4579 MeV", "anchor": "39.4579"},
    # ---------------- docs/08 P5 唯一性
    {"doc": "docs/08_p5_uniqueness.md", "key": "W2_twisted", "label": "Ω_Λ·88 = 60.1333", "anchor": "60.1333333"},
    {"doc": "docs/08_p5_uniqueness.md", "key": "dev_twisted_pct", "label": "−2.2222%", "anchor": "−2.2222%"},
    {"doc": "docs/08_p5_uniqueness.md", "key": "lam_twisted", "label": "0.0166297118", "anchor": "0.0166297118"},
    {"doc": "docs/08_p5_uniqueness.md", "key": "g4_twisted", "label": "0.399113082", "anchor": "0.399113082"},
    {"doc": "docs/08_p5_uniqueness.md", "key": "E_J_twisted", "label": "120.2666667", "anchor": "120.2666667"},
    {"doc": "docs/08_p5_uniqueness.md", "key": "gamma_min_half", "label": "1.2743487e−3", "anchor": "1.2743487e−3"},
    {"doc": "docs/08_p5_uniqueness.md", "key": "gamma_ratio", "label": "3.9987257", "anchor": "3.9987257"},
    {"doc": "docs/08_p5_uniqueness.md", "key": "gamma1_int", "label": "5.0957708e−3", "anchor": "5.0957708e−3"},
    # ---------------- docs/09 弦張力
    {"doc": "docs/09_string_tension.md", "key": "xi_fm", "label": "ξ = 19.609232 fm", "anchor": "19.609232"},
    {"doc": "docs/09_string_tension.md", "key": "ln_ring_over_xi", "label": "93.510314", "anchor": "93.510314"},
    {"doc": "docs/09_string_tension.md", "key": "Gmu", "label": "3.06848e−39", "anchor": "3.06848e−39"},
    {"doc": "docs/09_string_tension.md", "key": "Gmu_orders_below_1e-7", "label": "31.51", "anchor": "31.51"},
    {"doc": "docs/09_string_tension.md", "key": "hw_ring_MeV", "label": "1.54843e−39", "anchor": "1.54843e−39"},
    {"doc": "docs/09_string_tension.md", "key": "mu_string_MeV2", "label": "457379.06", "anchor": "457379.06"},
    {"doc": "docs/09_string_tension.md", "key": "L_ring_fm", "label": "8.0070724e41", "anchor": "8.0070724e41"},
    # ---------------- docs/10 P11 內部解決
    {"doc": "docs/10_p11_internal_and_m0_status.md", "key": "trace_L", "label": "trace = 176", "anchor": "176"},
    {"doc": "docs/10_p11_internal_and_m0_status.md", "key": "sum_P_rep", "label": "Σ_P = 90", "anchor": "90 = N + 2"},
    {"doc": "docs/10_p11_internal_and_m0_status.md", "key": "sum_T_rep", "label": "Σ_T = 88", "anchor": "N = 88"},
    {"doc": "docs/10_p11_internal_and_m0_status.md", "key": "delta_P_T", "label": "差 2", "anchor": "= 2，且 2 為 N-無關"},
    # ---------------- docs/11 殘留裁決
    {"doc": "docs/11_residual_adjudication.md", "key": "lam_A", "label": "λ_A = 1/32", "anchor": "1/32 = 0.031250"},
    {"doc": "docs/11_residual_adjudication.md", "key": "lam_B", "label": "1/512", "anchor": "1/512 = 0.001953"},
    {"doc": "docs/11_residual_adjudication.md", "key": "lam_ratio_A_C", "label": "123/64 = 1.921875", "anchor": "123/64 = 1.921875"},
    {"doc": "docs/11_residual_adjudication.md", "key": "OmL_alg", "label": "0.683281573", "anchor": "0.683281573"},
    {"doc": "docs/11_residual_adjudication.md", "key": "W2_alg", "label": "61.49534157", "anchor": "61.49534157"},
    {"doc": "docs/11_residual_adjudication.md", "key": "W2_layerA", "label": "⟨W⟩²=32", "anchor": "=32"},
    {"doc": "docs/11_residual_adjudication.md", "key": "W2_layerB", "label": "=512", "anchor": "=512"},
    {"doc": "docs/11_residual_adjudication.md", "key": "m_ratio_A_C", "label": "m_A/m_C = 1.3863171", "anchor": "1.3863171"},
    {"doc": "docs/11_residual_adjudication.md", "key": "g4", "label": "g₄ = 16/41", "anchor": "16/41 = 0.390243902439"},
    # ---------------- docs/12 層級更正（Layer D）
    {"doc": "docs/12_layer_correction.md", "key": "mh_D", "label": "m_h = 78.9157048", "anchor": "78.9157047912"},
    {"doc": "docs/12_layer_correction.md", "key": "v_D", "label": "v = 218.8043762", "anchor": "218.804376229"},
    {"doc": "docs/12_layer_correction.md", "key": "mu2_layerC", "label": "25.3158 MeV²", "anchor": "25.3158"},
    {"doc": "docs/12_layer_correction.md", "key": "sigma_wall_D", "label": "σ = 2518744.924", "anchor": "2518744.924"},
    {"doc": "docs/12_layer_correction.md", "key": "sigma_wall_M03_D", "label": "115.9655121", "anchor": "115.9655121"},
    {"doc": "docs/12_layer_correction.md", "key": "gamma_22", "label": "γ_22 = 2", "anchor": "γ_22 = 4sin²(22π/88) = 4sin²(π/4) = 2"},
    {"doc": "docs/12_layer_correction.md", "key": "xi_D_fm", "label": "ξ = 2.500478", "anchor": "2.500478"},
    {"doc": "docs/12_layer_correction.md", "key": "mu_str_coeff_D", "label": "300809.7275", "anchor": "300809.7275"},
    {"doc": "docs/12_layer_correction.md", "key": "ln_1Mpc_D", "label": "85.405938", "anchor": "85.405938"},
    {"doc": "docs/12_layer_correction.md", "key": "ln_Lring_D", "label": "95.569832", "anchor": "95.569832"},
    {"doc": "docs/12_layer_correction.md", "key": "ln_gap_Lring_Mpc", "label": "ln gap 10.163894", "anchor": "10.163894"},
    {"doc": "docs/12_layer_correction.md", "key": "Gmu_D", "label": "Gμ = 1.9287e−37", "anchor": "1.9287e−37"},
    {"doc": "docs/12_layer_correction.md", "key": "tau_D_s", "label": "τ = 9.9615e−20", "anchor": "9.9615e−20"},
    {"doc": "docs/12_layer_correction.md", "key": "T_kd_D_MeV", "label": "T_kd = 2.13625e−13", "anchor": "2.13625e−13"},
    {"doc": "docs/12_layer_correction.md", "key": "mh_over_T_D", "label": "3.36098e11", "anchor": "3.36098e11"},
    # ---------------- docs/13 P14 閾值
    {"doc": "docs/13_threshold_degeneracy.md", "key": "gamma_22", "label": "γ_22 = 2", "anchor": "4sin²(π/4) = 2"},
    {"doc": "docs/13_threshold_degeneracy.md", "key": "mh_D", "label": "m_h = 78.9157047912", "anchor": "78.9157047912"},
    {"doc": "docs/13_threshold_degeneracy.md", "key": "beta_21", "label": "β_21 = 0.267094", "anchor": "0.267094"},
    {"doc": "docs/13_threshold_degeneracy.md", "key": "g0_single", "label": "g₀ = 0.10211239", "anchor": "0.10211239"},
    {"doc": "docs/13_threshold_degeneracy.md", "key": "Gamma_total_MeV", "label": "Γ = 1.2578976", "anchor": "1.2578976"},
    {"doc": "docs/13_threshold_degeneracy.md", "key": "Gamma_over_mh", "label": "0.0159398", "anchor": "0.0159398"},
    {"doc": "docs/13_threshold_degeneracy.md", "key": "tau_thr_s", "label": "τ = 5.23264e−22", "anchor": "5.23264e−22"},
    # ---------------- docs/14 禁區／κ／M₀
    {"doc": "docs/14_ban_audit_kappa_m0.md", "key": "g7_over_g1", "label": "γ₇/γ₁ = 48.0088", "anchor": "48.0088"},
    {"doc": "docs/14_ban_audit_kappa_m0.md", "key": "kappa_lat_over_crit", "label": "13.7323", "anchor": "13.7323"},
    {"doc": "docs/14_ban_audit_kappa_m0.md", "key": "kappa_canon", "label": "κ = μ² = 2", "anchor": "46 − 44 = 2"},
    {"doc": "docs/14_ban_audit_kappa_m0.md", "key": "m_deltaW_kappa_mu2", "label": "78.9157048", "anchor": "78.9157048"},
    {"doc": "docs/14_ban_audit_kappa_m0.md", "key": "m_kappa_lat", "label": "m = 13.95046", "anchor": "13.95046"},
    {"doc": "docs/14_ban_audit_kappa_m0.md", "key": "sigma_wall_M03_D", "label": "115.96551", "anchor": "115.96551"},
    {"doc": "docs/14_ban_audit_kappa_m0.md", "key": "Gamma_over_mh", "label": "0.0159398", "anchor": "0.0159398"},
    {"doc": "docs/14_ban_audit_kappa_m0.md", "key": "Gmu_orders_D", "label": "29.7147", "anchor": "29.7147"},
]

DOCS_COVERED = {
    "docs/01_conventions_and_layer_ledger.md",
    "docs/02_amplitude_and_cross_section.md",
    "docs/03_channel_survey.md",
    "docs/04_b2_branch.md",
    "docs/05_audit_verify.md",
    "docs/06_residual_p5_p8.md",
    "docs/07_wall_tension_handoff.md",
    "docs/08_p5_uniqueness.md",
    "docs/09_string_tension.md",
    "docs/10_p11_internal_and_m0_status.md",
    "docs/11_residual_adjudication.md",
    "docs/12_layer_correction.md",
    "docs/13_threshold_degeneracy.md",
    "docs/14_ban_audit_kappa_m0.md",
    "final_result.md",
    "README.md",
    "SESSION_START.md",
}

TOK = re.compile(r"(\d+(?:\.\d+)?)(?:[eE]([+\u2212-]?\d+))?")


def tokens(text):
    out = []
    for m in TOK.finditer(text.replace("\u2212", "-")):
        mant, exp = m.group(1), m.group(2)
        try:
            v = float(mant) * (10.0 ** int(exp)) if exp else float(mant)
        except (ValueError, OverflowError):
            continue
        sig = len(mant.replace(".", "").lstrip("0")) or 1
        out.append((v, sig))
    return out


def match(toks, target, tol_override=None):
    t = abs(target)
    if t == 0:
        return False, None, float("inf")
    best, best_d = None, float("inf")
    for v, sig in toks:
        if v == 0:
            continue
        rel = abs(abs(v) - t) / t
        tol = tol_override if tol_override else (1e-4 if sig >= 6 else (5e-4 if sig >= 4 else 5e-3))
        if rel <= tol and rel < best_d:
            best, best_d = v, rel
    return (best is not None), best, best_d


def window_around(text, anchor, span=70):
    flat = re.sub(r"[\s\u00a0]+", "", text)
    a = re.sub(r"[\s\u00a0]+", "", str(anchor))
    i = flat.find(a)
    if i < 0:
        return ""
    return flat[max(0, i - 12): i + len(a) + span]


def norm(s):
    return str(s).replace("\u2212", "-")


def main():
    hdr("§0 讀 L2（期望值唯一來源）")
    if not L2PATH.exists():
        print(f"✗ 缺 {L2PATH} —— 先跑 scripts/l2_independent_verify.py")
        return 2
    l2 = json.loads(L2PATH.read_text(encoding="utf-8"))
    der = l2.get("_derived", {})
    frac = l2.get("_fractions", {})
    chk("E1 L2 有 _derived 且非空", bool(der), f"keys = {len(der)}")
    chk("E1b L2 有 _fractions（精確式）", bool(frac), f"keys = {len(frac)}")

    hdr("§1 逐 claim 交叉核（唯讀）")
    cache, by_doc = {}, {}
    for c in CLAIMS:
        doc, key, label = c["doc"], c["key"], c.get("label", c["key"])
        mode = c.get("mode", "num")
        p = ROOT / doc
        if not p.exists():
            chk(f"C.{doc} 存在", False, "檔案不存在")
            continue
        if doc not in cache:
            cache[doc] = p.read_text(encoding="utf-8")
        src = frac if mode == "str" else der
        if key not in src:
            chk(f"C.{doc}.{label}（L2 key={key}）", False, f"L2 冇此 key（mode={mode}）")
            continue
        by_doc.setdefault(doc, [0, 0])
        by_doc[doc][1] += 1
        _txt = cache[doc]
        if c.get("anchor"):
            _txt = window_around(cache[doc], c["anchor"], c.get("span", 70))
            if not _txt:
                chk(f"C.{doc.split('/')[-1][:16]}.{label}", False, f"✗ 錨點「{c['anchor']}」不存在")
                continue

        if mode == "str":
            want = norm(src[key])
            ok = want in norm(_txt)
            if ok:
                by_doc[doc][0] += 1
            chk(f"C.{doc.split('/')[-1][:16]}.{label}（字串）", ok,
                f"L2 {want!r}" if ok else f"✗ 窗口內無 {want!r}")
            continue

        exp = src[key].get("float")
        if exp is None:
            chk(f"C.{doc.split('/')[-1][:16]}.{label}", False, "L2 值超出 float 範圍")
            continue
        ok, got, rel = match(tokens(_txt), exp, c.get("tol"))
        if ok:
            by_doc[doc][0] += 1
        chk(f"C.{doc.split('/')[-1][:16]}.{label}", ok,
            f"L2 {exp:.6g} ↔ 文檔 {got:.6g}（rel {rel:.1e}）" if ok
            else f"✗ L2 {exp:.6g}，文檔最近 {got if got is None else format(got, '.6g')}")

    hdr("§1b 負控制（數值 claim 期望值 ×1.01 必須 FAIL；str claim 期望值末字元改動必須 FAIL）")
    bad = []
    for c in CLAIMS:
        doc, key, mode = c["doc"], c["key"], c.get("mode", "num")
        if doc not in cache:
            continue
        _txt = window_around(cache[doc], c["anchor"], c.get("span", 70)) if c.get("anchor") else cache[doc]
        if not _txt:
            continue
        if mode == "str":
            if key not in frac:
                continue
            w = norm(frac[key])
            pert = w[:-1] + ("7" if w[-1] != "7" else "3")
            if pert in norm(_txt):
                bad.append((doc.split("/")[-1], c.get("label", key), "str"))
            continue
        if key not in der or der[key].get("float") is None:
            continue
        if match(tokens(_txt), der[key]["float"] * 1.01, c.get("tol"))[0]:
            bad.append((doc.split("/")[-1], c.get("label", key), "num"))
    chk(f"N1 負控制：無零鑑別力 claim（{len(CLAIMS) - len(bad)}/{len(CLAIMS)}）", not bad, f"{bad}")

    hdr("§2 逐檔命中率")
    for d, (h, t) in by_doc.items():
        print(f"    {d:48s} {h}/{t}")
        chk(f"F.{d} 全命中（{h}/{t}）", h == t)

    hdr("§3 文檔覆蓋（磁碟 docs/*.md ↔ DOCS_COVERED）")
    disk = {f"docs/{p.name}" for p in (ROOT / "docs").glob("*.md")}
    disk |= {"final_result.md", "README.md", "SESSION_START.md"}
    extra = sorted(disk - DOCS_COVERED)
    miss = sorted(DOCS_COVERED - disk)
    chk("E2 無未覆蓋文檔（額外清單須空）", not extra, f"額外 = {extra}")
    chk("E3 無懸空宣告（宣告而未落碟須空）", not miss, f"缺 = {miss}")
    chk("E4 docs/05 有 claims（納入覆蓋分母）",
        sum(1 for c in CLAIMS if c["doc"] == "docs/05_audit_verify.md") >= 3,
        f"{sum(1 for c in CLAIMS if c['doc']=='docs/05_audit_verify.md')} 條")

    hdr("§4 匯總")
    n = len([k for k in RES if not k.startswith("_")])
    print(f"檢查項 = {n}，FAIL = {NFAIL}")
    _pas = n - NFAIL
    print(f"{_pas}/{n} PASS（L3）")
    LOG.append(f"{_pas}/{n} PASS（L3）")
    RES["_summary"] = {"checks": n, "fail": NFAIL, "by_doc": by_doc, "claims": len(CLAIMS)}
    RES["pass"] = n - NFAIL
    RES["fail"] = NFAIL

    (DATA / "l3_doc_crosscheck.json").write_text(
        json.dumps(RES, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA / "run_l3.log").write_text("\n".join(LOG) + "\n", encoding="utf-8")
    print(f"\n寫出: {DATA / 'l3_doc_crosscheck.json'}\n寫出: {DATA / 'run_l3.log'}")
    print(f"{_pas}/{n} PASS（L3）")
    return 0 if NFAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
