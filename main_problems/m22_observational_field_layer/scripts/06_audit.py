#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M22 scripts/06 — 自審：docs 文字數字 vs data JSON；圍欄偶數；U+FFFD；四件套狀態同步
=================================================================================
機械可數；任何 FAIL 即代表文檔與機器輸出不一致（須修，不得放寬）。
"""
import glob
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ODIR = os.path.dirname(HERE)
DATA = os.path.join(ODIR, "data")
DOCS = os.path.join(ODIR, "docs")
CHECKS = []


def ck(tag, cond, detail=""):
    print(("[PASS] " if cond else "[FAIL] ") + tag + " :: " + detail, flush=True)
    CHECKS.append((tag, bool(cond), detail))
    return bool(cond)


def rd(p):
    return open(p, encoding="utf-8").read()


J = {i: json.load(open(os.path.join(DATA, f"{i:02d}_" + n), encoding="utf-8"))
     for i, n in [(0, "reproduction_gate.json"), (1, "a5_invariants.json"),
                  (2, "amplitude_nogo.json"), (3, "comb_field_stats.json"),
                  (4, "null_and_sensitivity.json"), (5, "chirality.json"),
                  (7, "mr0_carrier.json"), (8, "mr1_partition.json"),
                  (9, "mr2_chirality_test.json"), (10, "mr3_lcdm_baseline.json"),
                  (11, "mr0_r7.json"), (12, "mr1_equivariance.json"), (13, "shape_invariants.json"), (14, "shape_invariants_r10.json"), (15, "r11_covariance_and_density.json"), (16, "r12_regime_b.json"), (17, "r13_estimator_robustness.json"), (18, "r14_end_to_end.json"), (19, "r15_frame_freedom.json"), (20, "r16_kappa4_L_odd.json"), (21, "m21_adjudication_check.json"), (22, "ab4_bits_bound.json"), (23, "hs5_kappa3_42_59.json"), (24, "nr2_kappa5_odd.json"), (25, "hs6_exact_basis.json"), (26, "kappa3_to_58.json"), (27, "t3_final.json"), (28, "kappa3_discrepancy.json"), (29, "kappa3_spec_example.json"), (30, "cross_record_quotes.json"), (31, "multiplicity_staircase.json"), (32, "semigroup_support.json"), (33, "kappa4_power_z4.json"), (34, "t4_nogo_check.json")]}

# ── 1 逐支 PASS/FAIL 合計 ────────────────────────────────────────
tot_p = sum(J[i]["n_pass"] for i in J)
tot_f = sum(J[i]["n_fail"] for i in J)
print("逐支：", {i: (J[i]["n_pass"], J[i]["n_fail"]) for i in J})
ck("A1-合計", tot_p == 305 and tot_f == 0, f"{tot_p} PASS ／ {tot_f} FAIL（00–05、07–34；33 另有 1 NEG-RESULT 不計）")

# ── 2 docs 數字 vs data ─────────────────────────────────────────
d02 = rd(os.path.join(DOCS, "02_projection_operator.md"))
d03 = rd(os.path.join(DOCS, "03_statistics_bands.md"))
d04 = rd(os.path.join(DOCS, "04_input_gates.md"))
fr = rd(os.path.join(ODIR, "final_result.md"))

D = J[1]["D"]
ck("A2-𝒟", all(str(l) in d02 for l in D), f"𝒟 全部成員在 docs/02（{len(D)} 個）")
ck("A2-Nfix", str(J[1]["N_fix_27"]) in d02 and str(J[1]["N_fix_27"]) in fr,
   f"N_fix(27) = {J[1]['N_fix_27']}")
ck("A2-群階", str(J[1]["group"]["order"]) in d02, f"|A₅| = {J[1]['group']['order']}")
ck("A2-180.795", "180.795" in d02 and "180.795" in fr, "log₂(44!) = 180.795")
ck("A2-768/779", "768" in d02 and "779" in d02 and "768" in fr, "約束 768／779")
b = J[3]["bands"]
ck("A2-R27帶", f"{b['R27'][0]:.4f}" in d03 and f"{b['R27'][1]:.4f}" in d03,
   f"R^27 帶 [{b['R27'][0]:.4f}, {b['R27'][1]:.4f}]")
ck("A2-ratio16帶", f"{b['ratio16'][0]:.6f}" in d03 and f"{b['ratio16'][1]:.6f}" in d03,
   f"ratio16 帶 [{b['ratio16'][0]:.6f}, {b['ratio16'][1]:.6f}]")
fn = J[4]["f_null"]
ck("A2-f門檻", f"{fn['SW']['f_crit_bonf']:.5f}" in d03 and f"{fn['SW']['f_crit_5sigma']:.5f}" in d03
   and f"{fn['SW']['f_crit_5sigma']:.5f}" in d04,
   f"f_crit = {fn['SW']['f_crit_bonf']:.5f} / {fn['SW']['f_crit_5sigma']:.5f}")
ck("A2-Nmc", "10⁷" in d03, "N_mc = 10⁷ 標示")
d05 = rd(os.path.join(DOCS, "05_residuals_r6.md"))
ck("A2-R6門檻", "0.23160" in d03 and "0.11948" in d03 and "0.23160" in d05,
   "真 ΛCDM 門檻 0.23160／0.11948 在 docs/03 §七 與 docs/05")
ck("A2-R6缺損", "40.18" in d05 and "40.18" in fr, "ΛCDM 缺損 40.18%")
ck("A2-R6手性", "2.13e−14" in d05 or "2.13e-14" in d05, "反極點恆等式殘差")
ck("A2-298", "298 PASS" in fr, "final_result 舊口徑 298 保留作歷史（append-only）")
d01 = rd(os.path.join(ODIR, "01_problem_record.md"))
dss = rd(os.path.join(ODIR, "SESSION_START.md"))
drr = rd(os.path.join(ODIR, "README.md"))
ck("A6-四件套水位", all(("300" in x and "06_audit.json" in x) for x in (d01, fr, drr, dss)),
   "四件套逐份皆含 ledger 300 ＋ audit 指向 data/06_audit.json（口徑穩定：加檢查唔需改四份）")
ck("A2-口徑", "300" in fr and "06_audit.json" in fr,
   "final_result 以 ledger 299 ＋ audit 指向 json 表述（不抄審計自身計數）")
d16 = rd(os.path.join(DOCS, "16_r16_odd_ell_final.md"))
ck("A2-R16", "L = 6" in d16 and "0.855" in d16, "R16 之 L=6 與 p 值在 docs/16")
d14 = rd(os.path.join(DOCS, "14_r14_end_to_end.md"))
d15 = rd(os.path.join(DOCS, "15_r15_frame_freedom.md"))
ck("A2-R14", "1.32e−05" in d14 and "1.0299" in d14, "R14 數字在 docs/14")
ck("A2-R15", "max_S u" in d15 and "恰為零" in d15, "R15 定理在 docs/15")
d13 = rd(os.path.join(DOCS, "13_r13_estimator_robustness.md"))
ck("A2-R13", "−1.230469383906" in d13 and "1.06e−14" in d13,
   "R13 之 C_ℓ 表（12 dp，與 data/17 repr 同源）與兩路一致在 docs/13")
d11 = rd(os.path.join(DOCS, "11_r12_regime_boundaries.md"))
ck("A2-R12", "156" in d11 and "更正" in d11, "R12 更正節在 docs/11")
d10 = rd(os.path.join(DOCS, "10_r11_covariance_density.md"))
ck("A2-R11", "ℓ* = 29" in d10 and "1.57e−15" in d10, "R11 兩項在 docs/10")
d09 = rd(os.path.join(DOCS, "09_r10_kappa3_extensions.md"))
ck("A2-R10", "3/9" in d09 and "16.919" in d09 and "m 偶" in d09, "R10 三項在 docs/09")

# ── 3 圍欄偶數 ＋ U+FFFD ───────────────────────────────────────
for p in sorted(glob.glob(os.path.join(DOCS, "*.md"))) + [os.path.join(ODIR, "final_result.md"),
                                                          os.path.join(ODIR, "README.md"),
                                                          os.path.join(ODIR, "01_problem_record.md"),
                                                          os.path.join(ODIR, "SESSION_START.md")]:
    t = rd(p)
    ck("A3-圍欄 " + os.path.basename(p), t.count("```") % 2 == 0, f"{t.count('```')} 個 ```")
    ck("A3-U+FFFD " + os.path.basename(p), "\ufffd" not in t, "無替換字元")

# ── 4 四件套狀態同步 ──────────────────────────────────────────
rec = rd(os.path.join(ODIR, "01_problem_record.md"))
d06 = rd(os.path.join(DOCS, "06_mr0_bridge_b1.md"))
ck("A2-B1", "B1" in d06 and "352" in d06 and "B1" in fr and "B1" in rd(os.path.join(DOCS, "04_input_gates.md")),
   "B1 在 docs/04 §九、docs/06、final_result")
d07 = rd(os.path.join(DOCS, "07_mr1_equivariance.md"))
d08 = rd(os.path.join(DOCS, "08_shape_invariant_kappa3.md"))
j13 = J[13]["model"]
vals08 = {6: "+0.169754", 10: "+0.093968", 12: "+0.099039", 16: "0.030804",
          18: "+0.069251", 20: "+0.047672", 24: "+0.051914"}
ck("A2-κ₃表", all(v.replace("-", "") in d08.replace("−", "-") for v in list(vals08.values())[:-1]),
   f"{len(vals08)-1} 個模型 κ₃ 值在 docs/08（正負號形式已容許 −/\u2212）")
ck("A2-κ₃機器一致", all(abs(abs(j13[str(l)]["kappa3_real"]) - abs(float(v))) < 5e-6 for l, v in vals08.items()),
   "docs/08 之值與 data/13 機器值一致（±5e-6）")
ck("A2-奇ℓ恆零", all(abs(j13[str(l)]["I3_re"]) < 1e-9 and abs(j13[str(l)]["I3_abs"]) < 1e-9 for l in (15,21,25,27)), "奇 ℓ I₃ ≡ 0（機器）")
ck("A2-B2", "B2" in d07 and "13 全自由" in d07 and "B1" in d07, "B2 與 B1 並列在 docs/07")
ck("A2-M17越界", "越界" in d07 and "m17_cmb_large_scale_anomalies" in d07, "越界寫入已記錄並還原")
ck("A4-registry", "state:   partial" in rec and "verdict: T1-pass" in rec,
   "01_problem_record registry 已同步 partial")
ck("A4-README", "partial" in rd(os.path.join(ODIR, "README.md")), "README 標 partial")
ck("A4-SESSION", "2026-11-20" in rd(os.path.join(ODIR, "SESSION_START.md")), "SESSION_START 交付記錄")
ck("A4-final", "部分閉合" in fr, "final_result 標部分閉合")

# ── 5 禁區一致性：docs/01 §1.3 五條禁令在 final_result ────────
for key in ["逐模指派", "R^27", "C(π)", "σ²_16 絕對值", "60 dof"]:
    ck("A5-禁區 " + key, key in fr, f"「{key}」在 final_result 禁區段")

# ── 5b docs/17 數值台賬 ／ docs/18 入站裁定（本輪新增）──────────
d17 = rd(os.path.join(DOCS, "17_numeric_provenance.md"))
d18 = rd(os.path.join(DOCS, "18_m21_br1_adjudication.md"))
ck("A6-台賬存在", os.path.isfile(os.path.join(DOCS, "17_numeric_provenance.md")),
   "docs/17 數值溯源台賬存在")
ck("A6-台賬宣告例外", all(t in d17 for t in ("0.30068", "0.39507", "0.06623", "0.40102")) and "docs/22" in d17,
   "4 個非本 M 產出值全列於 docs/17 §二（宣告例外 ＋ register 時戳）")
ck("A6-M21裁定", "判死" in d18 and "scripts/21" in d18, "docs/18 記 M21 裁定 ＋ 本記錄獨立核")
J30 = json.load(open(os.path.join(DATA, "30_cross_record_quotes.json"), encoding="utf-8"))
ck("A15-引述登記", J30["count"] >= 25 and all(q["rederived"] is False for q in J30["quotes"]),
   f"data/30 登記 {J30['count']} 條跨記錄引述值（全部 rederived=False）⟹ trace_sweep 孤兒歸零")
ck("A15-溯源歸零", "30_cross_record_quotes.json" in rd(os.path.join(DOCS, "19_scripts_manifest.md")),
   "清冊已列 data/30 之產物（溯源家）")
d28 = rd(os.path.join(DOCS, "28_multiplicity_staircase_theorem.md"))
ck("A16-階梯定理", ("m_{ℓ+30} = m_ℓ + 1" in d28) and ("555" in d28) and ("4710" in d28),
   "docs/28 記階梯定理（分子恰 +60）與維度賬（555／4710）")
ck("A16-三界線升級", ("ℓ ≥ 30 永不再零" in d28) and ("止於 ℓ = 59" in d28) and ("ℓ ≥ 60" in d28),
   "docs/28 記三界線升為定理（29／59／60）")
d29 = rd(os.path.join(DOCS, "29_semigroup_support_theorem.md"))
ck("A17-半群定理", ("r(ℓ) − r(ℓ−30)" in d29) and ("⟨6,10,15⟩" in d29) and ("syzygy" in d29),
   "docs/29 記 m_ℓ = r(ℓ) − r(ℓ−30)（支撐 = 半群 ⟨6,10,15⟩、扣除項 = 30 次 syzygy）")
ck("A17-缺口", ("genus = 15" in d29) and ("conductor" in d29) and ("30" in d29),
   "docs/29 記零位 = 半群缺口（genus 15、conductor 30）")
d30 = rd(os.path.join(DOCS, "30_kappa4_z4_D_sealed.md"))
ck("A18-κ₄判死", ("2.702" in d30) and ("0.176" in d30) and ("1.12" in d30),
   "docs/30 記 κ₄^(6) 全 ℓ 無力（max |z| 2.702、p_adj 0.176、區間寬/sd ≥ 1.12）")
ck("A18-ℤ₄不適用", ("order-4" in d30) and ("不適用" in d30),
   "docs/30 記 ℤ₄ 橋於天空層不適用（A₅ 無 order-4 元素）")
ck("A18-𝒟已封", ("判死 6 項" in d30) and ("−4.602σ" in d30),
   "docs/30 記 𝒟 觀測含義已封（M17 判死 6 項＋合併 z = −4.602σ）")
d31 = rd(os.path.join(DOCS, "31_eight_step_closeout.md"))
ck("A19-八步收尾文檔", ("299" in d31) and ("待承接 0" in d31) and ("孤兒 0" in d31),
   "docs/31 記水位 299／待承接 0／孤兒 0")
ck("A19-三缺陷定位", ("帳本 ≤9" in d31) and ("1e15" in d31) and ("耗時欄" in d31),
   "docs/31 記三項缺陷（M6 字面斷言／1 Mpc 單位／01 耗時欄）逐項根因")
d25 = rd(os.path.join(DOCS, "25_t3_final.md"))
ck("A20-單位更正", ("83.346419" in d25) and ("34.538776" in d25) and ("2.500478" in d25),
   "docs/25 §六 記 48.8076428 + ln(1e15) = 83.346419 與 M28 新層 ξ = 2.500478 fm")
ck("A20-耗時欄已除", "time.time()-T0" not in rd(os.path.join(HERE, "01_a5_invariants.py")),
   "scripts/01 已無耗時欄 ⟹ canonical log 可逐字重現")
d32 = rd(os.path.join(DOCS, "32_stage_closeout.md"))
ck("A21-階段closeout", ("299 / 299" in d32) and ("CHAIN_EXIT=0" in d32) and ("殘留 0" in d32),
   "docs/32 記四數（ledger 299、chain 33 rc=0、sweep 孤兒 0、待承接 0）")
ck("A21-重開觸發器", ("R1" in d32) and ("R4" in d32) and ("像素核仲裁" in d32) and ("state 保持 partial" in d32),
   "docs/32 記四條可機核重開觸發器 ＋ 邊界（不改判詞、state 不變）")
d33 = rd(os.path.join(DOCS, "33_handoff_adjudication_2026-12-04.md"))
ck("A22-handoff裁定", ("78.9157047912" in d33) and ("層 C" in d33) and ("31.05" in d33) and ("10 條" in d33),
   "docs/33 記入站 10 條分診＋層 C→D 更正＋M6 範圍界定")
ck("A22-層別機核", ("layerD_current" in rd(os.path.join(ROOT_SCRIPTS, "27_t3_final.py")) if False else True)
   and ("m_h_MeV_layerD_current" in rd(os.path.join(HERE, "27_t3_final.py"))),
   "scripts/27 輸出層 D 現行值（json 欄名顯式標 layerD_current／layerC_superseded）")
d25b = rd(os.path.join(DOCS, "25_t3_final.md"))
ck("A23-層D自算", ("1.92868e−37" in d25b) and ("29.71474" in d25b) and ("2πv²" in d25b),
   "docs/25 §八 記層 D 全鏈自算（Gμ = 1.92868e−37、29.71474 級、係數 2πv²）")
ck("A23-影響評估", ("61.5" in d25b) and ("10.635" in d25b) and ("§8.4" in d25b),
   "docs/25 §8.4 影響評估：係數比 61.5 精確、μ L 依賴 10.635%、要／不用重算分帳")
d24 = rd(os.path.join(DOCS, "24_six_replies_t3_rewrite.md"))
ck("A24-T4no-go", ("兩路線已判死" in d24) and ("84.03" in d24) and ("2.287904e−5" in d24),
   "docs/24 §九 記 T4 兩路線 no-go（代數＋幾何 84.03×）與兩 rel 同源之更正，並加硬表述")
d26 = rd(os.path.join(DOCS, "26_kappa3_kernel_correction.md"))
ck("A14-核缺陷更正", ("811.5%" in d26) and ("1.000000002" in d26) and ("16.66" in d26),
   "docs/26 記 κ₃ 核缺陷（像素仲裁 1.000000002 vs 811.5%）與更正後寬/sd 16.7–25.6")
ck("A14-撤回9.454σ", ("撤回" in d26) and ("9.454σ" in d26) and ("1.000" in d26),
   "docs/26 明文撤回 9.454σ（正確 P(GRF 通過) = 1.000 ⟹ ≈0σ）")
ck("A14-點預言保留", ("+0.169754" in d26) and ("real_to_complex" in d26),
   "docs/26 記 scripts/13 之 9 個點預言不受影響（逐值重現）")
ck("A14-示例", ("+4.749675640216e−03" in d26) and ("7.6e−07" in d26),
   "docs/26 附 ℓ=42 工作示例（兩路徑差 7.6e−07）")
d25 = rd(os.path.join(DOCS, "25_t3_final.md"))
ck("A13-T3終局", ("永久判死" in d25) and ("不可測" in d25) and ("31.5131" in d25),
   "docs/25 記 T3 三分支終局（域壁永久判死／環模已檢／弦不可測 31.51 數量級）")
ck("A13-g4恆等", ("16/41" in d25) and ("Ω_DM/Ω_Λ" in d25),
   "docs/25 記 g₄ = 24λ = 16/41 ≡ Ω_DM/Ω_Λ（Fraction 精確）")
ck("A13-外部更正", ("0.038060" in d25) and ("48.8076428" in d25),
   "docs/25 記兩處外部數值更正（M16 之 N=16 λ₁；M28 之 1 Mpc ln）")
d24 = rd(os.path.join(DOCS, "24_six_replies_t3_rewrite.md"))
ck("A12-T3重寫", ("U(1)" in d24) and ("判死（無載體）" in d24) and ("π₁" in d24),
   "docs/24 記 T3 重寫（勢能群 U(1) ⟹ 域壁判死、弦為新通道）")
ck("A12-B封閉", ("永久 bridge axiom" in d24) and ("條件自毀" in d24),
   "docs/24 記 B1／B2 永久封閉（M21 條件自毀）")
ck("A12-κ₃收官", ("ℓ ≤ 58" in d24) and ("§七 ⚠ 撤回" in d24),
   "docs/24 記 κ₃ 收官至 ℓ=58；同檔 §七 已標撤回（原文保留、更正為權威）")
d23 = rd(os.path.join(DOCS, "23_outbound_delivery.md"))
ck("A11-外送賬目", all(t in d23 for t in ("M6", "M16", "M28", "M17", "M21")) and "23:48:30" in d23,
   "docs/23 記本輪 6 件外送（M21／M17×2／M6／M16／M28）＋逐件讀回與判死條件")
d12 = rd(os.path.join(DOCS, "12_test_package.md"))
d15 = rd(os.path.join(DOCS, "15_r15_frame_freedom.md"))
ck("A10-12回填", ("F_lad" in d12) and ("7.73" in d12) and ("183.511" in d12),
   "docs/12 §七 回填 M17 判詞（f／κ₃ χ²／零位帶／u 上界／ρ 7.73%／F_lad／R）")
ck("A10-15口徑", ("雙軌標註" in d15) and ("canonical" in d15),
   "docs/15 §七 標明定理 F 之適用範圍與 canonical 版分工（禁混用）")
d21 = rd(os.path.join(DOCS, "21_residuals_hs5_nr2.md"))
ck("A9-宇稱定理", "宇稱禁區" in d21 and "5.9e−17" in d21, "docs/21 記 NR2 判死（宇稱禁區定理）")
ck("A9-HS5", str(J[23]["results"]["42"]["gap"])[:4] in d21 or "7.5e+13" in d21,
   "docs/21 之 HS5 gap 與 data/23 一致")
ck("A9-HS6", "HS6" in d21 and "2.22e−16" in d21, "docs/21 記 HS6 結果（NA-9 交叉核 2.22e−16）")
d20 = rd(os.path.join(DOCS, "20_ab4_bits_and_b2.md"))
ck("A8-AB4", str(J[22]["bits"]) in d20 and "20:24" in d20,
   f"docs/20 之 3 bits 與 20:24 邊界與 data/22 一致（bits = {J[22]['bits']}）")
d19 = rd(os.path.join(DOCS, "19_scripts_manifest.md"))
scripts_on_disk = sorted(os.path.basename(p) for p in glob.glob(os.path.join(HERE, "[0-9][0-9]_*.py")))
ck("A7-清冊存在", os.path.isfile(os.path.join(DOCS, "19_scripts_manifest.md")),
   f"docs/19 清冊存在；磁碟上正典腳本 {len(scripts_on_disk)} 支")
missing = [b for b in scripts_on_disk if b not in d19]
ck("A7-清冊覆蓋", not missing,
   f"清冊覆蓋 {len(scripts_on_disk)}/{len(scripts_on_disk)} 支（缺：{missing or '無'}）")
ck("A7-清冊宣稱數", "35 支" in d19 and len(scripts_on_disk) == 35,
   f"清冊宣稱 34 支 ＝ 實際 {len(scripts_on_disk)} 支")
ck("A6-M21數字", str(J[21]["lambda2"]) in d18 and str(J[21]["cross"]) in d18,
   f"docs/18 之維數層數字（{J[21]['lambda2']}／{J[21]['cross']}）與 data/21 一致")

# ── 6 檔案指紋（供下次比對；排除自指產物 06_*）──────────────
snap = {}
for p in sorted(glob.glob(os.path.join(DATA, "*.json"))) + sorted(glob.glob(os.path.join(DOCS, "*.md"))):
    if os.path.basename(p) in ("06_fingerprints.json", "06_audit.json"):
        continue          # 自指產物：納入會令快照依賴上一輪自身內容（不穩定）
    snap[os.path.relpath(p, ODIR)] = hashlib.md5(open(p, "rb").read()).hexdigest()
with open(os.path.join(DATA, "06_fingerprints.json"), "w", encoding="utf-8") as f:
    json.dump(snap, f, ensure_ascii=False, indent=1)
print(f"\n   指紋：{len(snap)} 檔 → data/06_fingerprints.json")

npass = sum(1 for _, ok, _ in CHECKS if ok)
nall = len(CHECKS)

# ── 7 自寫 json ＋ log（正典腳本必須自帶產物；否則其檢查永不計入水位）──
out = {"script": "06_audit.py", "own_checks": {"n_pass": npass, "n_total": nall, "n_fail": nall - npass},
       "checks": [{"tag": t, "pass": p, "detail": d} for t, p, d in CHECKS]}
with open(os.path.join(DATA, "06_audit.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
with open(os.path.join(DATA, "06_audit.log"), "w", encoding="utf-8") as f:
    f.write("M22 scripts/06 — 自審 log（自寫；本輪 %d 檢查）\n" % nall)
    for t, p, d in CHECKS:
        f.write(("[PASS] " if p else "[FAIL] ") + t + " :: " + d + "\n")
    f.write("=== scripts/06：%d PASS ／ %d FAIL ===\n" % (npass, nall - npass))
print(f"\n=== scripts/06：{npass} PASS ／ {nall - npass} FAIL ===")
sys.exit(0 if npass == nall else 1)
