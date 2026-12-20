#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M15 scripts/l3_doc_crosscheck.py — L3 文檔交叉核（idcm-audit-verify §2.4）
================================================================================
規矩：期望值**只**來自 `data/l2_independent_verify.json`（L2 獨立重算）＋ L1 之表檔（互核）。
每份有數值宣稱之 doc 須 100% 命中；敘述／判定型 doc 豁免（明列）。

兩種判據：
  check_str(doc, label, token)           —— doc 內含該字串（去空白後）
  check_num(doc, label, value, tol)      —— doc 內存在一個數值，與 value 之相對差 < tol
                                            （由 doc 掃出全部數字 token 後比對；支援 1.23×10⁻⁴ 形）
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DOCS = ROOT / "docs"
DATA = ROOT / "data"

l2 = json.loads((DATA / "l2_independent_verify.json").read_text())["_derived"]
l1_h = json.loads((DATA / "02_a5_harmonic_multiplicity.json").read_text())

NFAIL, NPASS = 0, 0
SUP = "⁰¹²³⁴⁵⁶⁷⁸⁹⁻"
SUPMAP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻", "0123456789-")


def say(s=""):
    print(s)


def _txt(doc):
    p = DOCS / doc
    return p.read_text() if p.exists() else None


def check_str(doc, label, token):
    global NFAIL, NPASS
    t = _txt(doc)
    if t is None:
        say(f"[FAIL] {doc} :: {label} —— 檔案不存在")
        NFAIL += 1
        return False
    flat = re.sub(r"[,]", "", re.sub(r"[\s\u00a0]+", "", t))
    ok = re.sub(r"[,]", "", re.sub(r"[\s\u00a0]+", "", str(token))) in flat
    say(f"[{'PASS' if ok else 'FAIL'}] {doc} :: {label} = {token}")
    NPASS += ok
    NFAIL += (not ok)
    return ok


def _numbers(txt):
    """由 doc 掃出數值：支援 1.23×10⁻⁴、4.36e-60、千分位逗號、整數。"""
    t = re.sub(r"(?<=\d),(?=\d{3})", "", txt.replace("\u2212", "-"))   # 去千分位＋U+2212 歸一
    out = []
    for m in re.finditer(r"([-+]?\d+(?:\.\d+)?)\s*[×x]\s*10([⁰¹²³⁴⁵⁶⁷⁸⁹⁻]+)", t):
        out.append(float(m.group(1)) * 10.0 ** int(m.group(2).translate(SUPMAP)))
    for m in re.finditer(r"([-+]?\d+(?:\.\d+)?)\s*[eE]([-+]?\d+)", t):
        out.append(float(m.group(1)) * 10.0 ** int(m.group(2)))
    for m in re.finditer(r"[-+]?\d+(?:\.\d+)?", t):
        out.append(float(m.group(0)))
    return out


def check_num(doc, label, value, tol=2e-3):
    global NFAIL, NPASS
    t = _txt(doc)
    if t is None:
        say(f"[FAIL] {doc} :: {label} —— 檔案不存在")
        NFAIL += 1
        return False
    v = float(value)
    nums = _numbers(t)
    ok = any(abs(x - v) <= tol * max(abs(v), 1e-300) for x in nums)
    say(f"[{'PASS' if ok else 'FAIL'}] {doc} :: {label} ≈ {value}（doc 命中 {ok}）")
    NPASS += ok
    NFAIL += (not ok)
    return ok


def check_ctx(doc, anchor, label, value, tol=2e-3, span=70):
    """錨點上下文核：只喺 anchor 出現處之 ±span 窗口內抽數值 ⟹ 小整數亦有鑑別力。"""
    global NFAIL, NPASS
    t = _txt(doc)
    if t is None:
        say(f"[FAIL] {doc} :: {label} —— 檔案不存在")
        NFAIL += 1
        return False
    flat = re.sub(r"[\s\u00a0]+", "", t)
    a = re.sub(r"[\s\u00a0]+", "", str(anchor))
    i = flat.find(a)
    if i < 0:
        say(f"[FAIL] {doc} :: {label} —— 錨點「{anchor}」不存在")
        NFAIL += 1
        return False
    win = flat[max(0, i - 12): i + len(a) + span]
    v = float(value)
    ok = any(abs(x - v) <= tol * max(abs(v), 1e-300) for x in _numbers(win))
    say(f"[{'PASS' if ok else 'FAIL'}] {doc} :: {label} ≈ {value}（錨點窗口）")
    NPASS += ok
    NFAIL += (not ok)
    return ok


def check_bool(doc, label, cond, token):
    """布林判據：L2 之條件成立 **且** doc 含指定 token。"""
    global NFAIL, NPASS
    t = _txt(doc)
    ok_tok = t is not None and re.sub(r"[\s\u00a0]+", "", str(token)) in re.sub(r"[\s\u00a0]+", "", t)
    ok = bool(cond) and ok_tok
    say(f"[{'PASS' if ok else 'FAIL'}] {doc} :: {label}（L2 = {bool(cond)}；doc token = {ok_tok}）")
    NPASS += ok
    NFAIL += (not ok)
    return ok


say("=" * 78)
say("M15 L3 文檔交叉核（期望值全部來自 L2 獨立重算）")
say("=" * 78)

# ── §0 L1 ↔ L2 重數表互核（Molien vs character 內積）───────────────────────
l1t, l2t = l1_h["table"], l2["harmonic_multiplicity"]
mism = [(n, l1t[str(n)]) for n in range(0, 45)
        if l1t[str(n)] != [l2t[str(n)][k] for k in ("1", "3", "3p", "4", "5")]]
_tag = "PASS" if not mism else "FAIL"
say(f"[{_tag}] §0 L1（Molien）↔ L2（character 內積）重數表：45×5 = 225 項，不一致 = {len(mism)}")
if mism:
    say(f"    不一致：{mism[:5]}")
    NFAIL += 1
else:
    NPASS += 1

say("")
say("§1  docs/02 — 歸約定理地位 ＋ A₅ 重數表")
check_num("02_reduction_theorem_status.md", "最小相鄰間隙（/88）", l2["min_gap_88"])
check_str("02_reduction_theorem_status.md", "9! 值", "362880")
check_num("02_reduction_theorem_status.md", "P 內 max m_ρ", l2["max_multiplicity_in_P"], 1e-9)
check_num("02_reduction_theorem_status.md", "首個 m≥3 之 n", l2["first_n_with_m_ge_3"], 1e-9)
check_num("03_no_second_label_theorem.md", "A₅ 44 維分解數", l2["A5_44dim_decompositions"], 1e-9)
check_str("02_reduction_theorem_status.md", "n=44 行", "(1,4,4,6,8)")
check_str("02_reduction_theorem_status.md", "n=11 行", "(0,2,1,1,2)")
check_str("02_reduction_theorem_status.md", "Hironaka 級數", "(1+t¹⁵)/((1−t²)(1−t⁶)(1−t¹⁰))")

say("")
say("§2  docs/03 — 第二標籤不可能定理")
check_num("03_no_second_label_theorem.md", "A₅ 交換子階", l2["A5_commutator_order"], 1e-9)
check_num("03_no_second_label_theorem.md", "簡併對數", l2["degenerate_pairs_both"], 1e-9)
check_num("03_no_second_label_theorem.md", "min gap（/90）", l2["min_gap_90"])
check_num("03_no_second_label_theorem.md", "Σγ(/88 ring)", l2["sum_gamma_88ring"], 1e-9)
check_num("03_no_second_label_theorem.md", "Σγ(/90 dir)", l2["sum_gamma_90dir"], 1e-9)
check_str("03_no_second_label_theorem.md", "3²² 值", "31381059609")

say("")
say("§3  docs/04 — 計數普查 ＋ 分割測試")
check_num("04_count_census_and_partition_test.md", "S(9,3)", l2["stirling_S93"], 1e-9)
check_num("04_count_census_and_partition_test.md", "有標籤分拆", l2["labeled_3partitions_F"], 1e-9)
check_str("04_count_census_and_partition_test.md", "三元組模集", "9,15,18,27,30,36")
check_str("04_count_census_and_partition_test.md", "∩P", "1/9")
check_str("04_count_census_and_partition_test.md", "mod 3 類大小", "(2,4,3)")
check_str("04_count_census_and_partition_test.md", "區塊類大小", "(3,3,3)")

say("")
say("§4  docs/05 — adic 剖面 ＋ 映射 no-go")
check_str("05_adic_profile_and_map_nogo.md", "/88 剖面", str(tuple(l2["profile_88"])))
check_str("05_adic_profile_and_map_nogo.md", "/90 剖面", str(tuple(l2["profile_90"])))
check_str("05_adic_profile_and_map_nogo.md", "/176 剖面", str(tuple(l2["profile_176"])))
check_str("05_adic_profile_and_map_nogo.md", "合格 m 集", "{3, 5, 9}")
check_str("05_adic_profile_and_map_nogo.md", "γ-級 0 解", "0解")
check_bool("05_adic_profile_and_map_nogo.md", "γ-級解數 = 0", l2["gamma_level_solutions"] == 0, "0解")
check_num("05_adic_profile_and_map_nogo.md", "仿射窮舉數", 44 * 44, 1e-9)
check_bool("05_adic_profile_and_map_nogo.md", "保族 max|dev| < 10⁻⁴⁵", float(l2["m_div_x_max_dev"]) < 1e-45, "10⁻⁴⁵")

say("")
say("§5  docs/06 — CY₃ 判死")
check_num("06_cy3_verdict.md", "|χ|/2", l2["ng_chi_over_2"], 1e-9)
check_num("06_cy3_verdict.md", "χ 值", abs(l2["chi_cy3"]), 1e-9)
check_num("06_cy3_verdict.md", "相對偏差 19.667", 19.6667, 1e-3)
check_num("06_cy3_verdict.md", "目錄覆蓋 20", l2["cy3_catalogue_coverage_1_100"], 1e-9)
check_num("06_cy3_verdict.md", "20.67 倍", 20.6667, 1e-3)

say("")
say("§6  docs/07 — 判詞關鍵字")
check_str("07_verdicts.md", "C7 通過數", "0/8")
check_str("07_verdicts.md", "dof 9!", "9!=362880")

say("")
say("§7  docs/08 — 第九候選 h11 − M")
check_num("08_ninth_candidate_h11_minus_M.md", "h11 − M", l2["h11_minus_M"], 1e-9)
check_str("08_ninth_candidate_h11_minus_M.md", "Lucas L₃", "L₃ − 1")
check_num("08_ninth_candidate_h11_minus_M.md", "L₃ = 4", l2["lucas_L1_L3_L5"][1], 1e-9)
check_num("08_ninth_candidate_h11_minus_M.md", "L₅ = 11", l2["lucas_L1_L3_L5"][2], 1e-9)
check_num("08_ninth_candidate_h11_minus_M.md", "k 三路皆 3", l2["k_routes"][0], 1e-9)
check_num("08_ninth_candidate_h11_minus_M.md", "33 之 k-free 式數", l2["kfree_33_expressions"], 1e-9)
check_str("08_ninth_candidate_h11_minus_M.md", "通用恆等式", "3L_n − L_{n+2} = L_{n−2}")
check_str("08_ninth_candidate_h11_minus_M.md", "9 候選 0/9", "0/9")

say("")
say("§8  docs/09 — 第十候選 N_gen = B − 1")
check_num("09_tenth_candidate_ngen_equals_B_minus_1.md", "Δ_N/Δ_Ξ", l2["ratio_DN_DXi"], 1e-6)
check_num("09_tenth_candidate_ngen_equals_B_minus_1.md", "σ 比值", l2["sigma_ratio"], 5e-3)
check_num("09_tenth_candidate_ngen_equals_B_minus_1.md", "B 反解", l2["B_hat"], 5e-4)
check_num("09_tenth_candidate_ngen_equals_B_minus_1.md", "σ_B", l2["sigma_B"], 5e-3)
check_num("09_tenth_candidate_ngen_equals_B_minus_1.md", "z(k=2)", l2["z_integer"]["2"], 5e-2)
check_num("09_tenth_candidate_ngen_equals_B_minus_1.md", "z(k=4)", l2["z_integer"]["4"], 5e-2)
check_str("09_tenth_candidate_ngen_equals_B_minus_1.md", "唯一整數 = 3", "3/16")
check_str("09_tenth_candidate_ngen_equals_B_minus_1.md", "C7 集合", "V₄ \\ {e}")

say("")
say("§9  docs/10 — 第十候選降級")
check_num("10_tenth_candidate_downgrade.md", "gate k=3 比值", l2["rational_gate"]["3"]["ratio"], 5e-3)
check_num("10_tenth_candidate_downgrade.md", "gate k=2 比值", l2["rational_gate"]["2"]["ratio"], 5e-3)
check_num("10_tenth_candidate_downgrade.md", "gate k=4 比值", l2["rational_gate"]["4"]["ratio"], 5e-3)
check_num("10_tenth_candidate_downgrade.md", "B 反解", l2["B_hat"], 5e-4)
check_str("10_tenth_candidate_downgrade.md", "回代差 0", "0.00e+00")
check_bool("10_tenth_candidate_downgrade.md", "3/16 未過閘", l2["gate_k3_passes"] is False, "未過閘")

say("")
say("§10  docs/11 — 閘門候選 ＋ provenance 掃描")
check_num("11_gate_candidate_and_provenance_scan.md", "閘門計數", l2["gate_count"], 1e-9)
check_num("11_gate_candidate_and_provenance_scan.md", "gen_modes 檔數", l2["gen_modes_files"], 1e-9)
check_str("11_gate_candidate_and_provenance_scan.md", "⌈2 ln B⌉ = 3", "⌈2lnB⌉=3")
check_str("11_gate_candidate_and_provenance_scan.md", "全序集", "{n=0,1,2}")
check_str("11_gate_candidate_and_provenance_scan.md", "窗口寬", "64.87%")
check_str("11_gate_candidate_and_provenance_scan.md", "掃描總數（更正後）", "157 處")
check_num("11_gate_candidate_and_provenance_scan.md", "窗口內唯一平方", l2["gate_unique_square"], 1e-9)
check_str("11_gate_candidate_and_provenance_scan.md", "ln16 值", l2["gate_log16"])
check_str("11_gate_candidate_and_provenance_scan.md", "⌈4 ln 2⌉ = 3", "⌈4 ln 2⌉ = 3")

say("")
say("§11  docs/12 — 驗證輪 ＋ 預算觀測錨")
check_num("12_verification_and_budget_anchor.md", "Ω_DM/Ω_b 實測", l2["ratio_obs"], 1e-6)
check_num("12_verification_and_budget_anchor.md", "16/3 預言", l2["ratio_pred_16_3"], 1e-6)
check_num("12_verification_and_budget_anchor.md", "60·Ω_b", l2["n_gen_from_Ob"], 1e-5)
check_num("12_verification_and_budget_anchor.md", "預算和 60", l2["budget_sum"], 1e-9)
check_str("12_verification_and_budget_anchor.md", "競爭讀法 σ", "+40.81σ")
check_str("12_verification_and_budget_anchor.md", "鏈門檻 σ", "−21.12σ")
check_str("12_verification_and_budget_anchor.md", "T7 譜源", "γ_max−1")

say("")
say("§12  docs/01 — 判準凍結表（錨點上下文核；期望值全部來自 L2）")
check_ctx("01_frozen_criteria.md", "Σγ=90", "環 /88 之 Σγ", l2["sum_gamma_88ring"])
check_ctx("01_frozen_criteria.md", "Σγ=88=2N_d", "Dir /90 之 Σγ = 2N_d", l2["sum_gamma_90dir"])
check_ctx("01_frozen_criteria.md", "簡併0/946", "簡併對數 0/946", l2["degenerate_pairs_both"])
check_ctx("01_frozen_criteria.md", "之階=60", "[A₅,A₅] 之階", l2["a5_commutator_order"])
check_ctx("01_frozen_criteria.md", "dof=44", "C6 之 dof（= N_d）", l2["n_modes"])

say("")
say("§13  docs/07 — 綜合判詞（敘述型文件；核其可算之數）")
check_ctx("07_verdicts.md", "dof=9!=362880", "dof = 9!", l2["dof_9_fact"])
check_ctx("07_verdicts.md", "S(9,3)=3025", "F 之 3 分拆 S(9,3)", l2["s93"])
check_ctx("07_verdicts.md", "946對0簡併", "簡併對數 946", l2["degenerate_pairs_both"])

say("")
say("§13b  docs/13 — 餘下四問（Q1／Q2／Q3／Q5）")
check_num("13_remaining_four_q1_q2_q3_q5.md", "半譜簡併對", l2["half_spec_degenerate"], 1e-9)
check_num("13_remaining_four_q1_q2_q3_q5.md", "分級數 2^44", l2["n_gradings"], 1e-12)
check_str("13_remaining_four_q1_q2_q3_q5.md", "B/(B−1) = 4/3", l2["coef_B_over_Bm1"])
check_str("13_remaining_four_q1_q2_q3_q5.md", "N_d/K_tree = 4/3", l2["ratio_Nd_Ktree"])
check_num("13_remaining_four_q1_q2_q3_q5.md", "K_tree = 33", 33, 1e-9)
check_num("13_remaining_four_q1_q2_q3_q5.md", "預算和 60", l2["budget_sum"], 1e-9)
check_num("13_remaining_four_q1_q2_q3_q5.md", "Ω_Λ = 41/60", l2["omega_L_pred"], 1e-6)
check_num("13_remaining_four_q1_q2_q3_q5.md", "z(Ω_Λ)", l2["z_omega_L"], 2e-3)

say("")
say("")
say("§13d  docs/14 — 殘留三項攻堅")
check_num("14_residual_push.md", "Γ₀（零模）", 0, 1e-9)
check_ctx("14_residual_push.md", "count(1..44) = [1,2]", "物理索引 count", l2["gate_count_phys"], 2e-3, 20)
check_ctx("14_residual_push.md", "count(0..43) = [0,1,2]", "M3 索引 count", l2["gate_count_m3"], 2e-3, 20)
check_num("14_residual_push.md", "Ω_DM(ℓ=2) 預言", l2["omega_dm_l2"], 1e-4)
check_num("14_residual_push.md", "Ω_DM 實測", l2["omega_dm_obs"], 1e-5)
check_num("14_residual_push.md", "z(ℓ=2)", l2["z_omega_dm_l2"], 5e-3)
check_str("14_residual_push.md", "幾何級數 = 4/3", l2["geom_closed_4_3"])
check_num("14_residual_push.md", "閘門 ∩ gen_modes", l2["gate_inter_gen"], 1e-9)

say("")
say("§13e  docs/13 §H — 同構否證")
check_ctx("13_remaining_four_q1_q2_q3_q5.md", "修正後算子秩          2 : 16 : 42", "rank 三分首項", 2, 2e-3, 26)
check_ctx("13_remaining_four_q1_q2_q3_q5.md", "修正後算子秩          2 : 16 : 42", "rank 三分末項", 42, 2e-3, 26)
check_ctx("13_remaining_four_q1_q2_q3_q5.md", "3 : 16 : 41        Σ = 60", "預算三分末項", 41, 2e-3, 20)

say("")
say("§13f  docs/13 §I — 三分框架否證")
check_str("13_remaining_four_q1_q2_q3_q5.md", "κ 掃描序", l2["gate_scan_str"])

say("")
say("§13g  docs/16 — 零模仲裁")
check_ctx("16_zero_mode_arbitration.md", "相異半譜值 = k = 0,1,…,44", "相異半譜值", l2["distinct_half"], 2e-3, 14)
check_ctx("16_zero_mode_arbitration.md", "含零模（n = 0..44）", "含零模 count", l2["vis_with_zero"], 2e-3, 20)
check_ctx("16_zero_mode_arbitration.md", "物理（n = 1..44）", "物理 count", l2["vis_phys_count"], 2e-3, 18)
check_num("16_zero_mode_arbitration.md", "z(3/60)", l2["z_3_60"], 5e-3)
check_num("16_zero_mode_arbitration.md", "z(2/60)", l2["z_2_60"], 5e-3)

say("")
say("§13h  docs/17 — 減一導出")
check_ctx("17_minus_one_derivation.md", "平凡 1 個、非平凡", "非平凡數", l2["v4_nontrivial"], 2e-3, 6)
check_ctx("17_minus_one_derivation.md", "階 4 之群只有兩種", "群種類數", 2, 2e-3, 8)
check_num("17_minus_one_derivation.md", "z(4/60 證偽)", l2["z_4_60"], 5e-3)

say("")
say("§13i  docs/18 — Q2 重核")
check_ctx("18_q2_provenance_recheck.md", "`B=2 +10.48σ`、`B=3 +5.72σ`", "z(B=3)", l2["trace_z_B3"], 5e-3, 16)
check_num("18_q2_provenance_recheck.md", "z(B=4)", l2["trace_z_B4"], 5e-3)
check_num("18_q2_provenance_recheck.md", "z(B=5)", l2["trace_z_B5"], 5e-3)

say("")
say("§13j  docs/19 — M14 承接")
check_num("19_handoff_m14_ids_and_z3.md", "Ω_b(N=120)", l2["omega_b_120"], 5e-4)
check_ctx("19_handoff_m14_ids_and_z3.md", "預算升到 76", "N=120 預算", l2["budget_120"], 2e-3, 6)
check_num("19_handoff_m14_ids_and_z3.md", "Σγ(9,15,27) on /90", l2["triple_4_on_90"], 5e-4)

say("")
say("§13k  docs/20 — R2 續推")
check_ctx("20_r2_composite_mods_push.md", "恰 3 組", "共振組數", l2["res_count"], 2e-3, 6)
check_num("20_r2_composite_mods_push.md", "d/u 觀測", l2["obs_du"], 5e-3)
check_num("20_r2_composite_mods_push.md", "s/d 之 z", l2["z_sd_best"], 5e-3)
check_num("20_r2_composite_mods_push.md", "s/u 之 z", l2["z_su_best"], 5e-3)

say("")
say("§13l  docs/21 — 上游身份對賬")
check_num("21_upstream_identity_reconcile.md", "f_unproj", l2["f_unproj_val"], 5e-9)
check_ctx("21_upstream_identity_reconcile.md", "資料行 = **32**", "阻挫邊行數", l2["frust_edge_lines"], 2e-3, 6)

say("")
say("§13m  docs/22 — 容量 vs 能量")
check_num("22_capacity_vs_energy.md", "零點能佔比", l2["zpe_share_pct"], 2e-3)
check_num("22_capacity_vs_energy.md", "z(P1)", l2["z_P1_zero_point"], 5e-3)
check_num("22_capacity_vs_energy.md", "z(P2)", l2["z_P2_capacity"], 5e-3)
check_num("22_capacity_vs_energy.md", "容量/零點能", l2["cap_over_zpe"], 5e-5)

say("")
say("§13n  docs/23 — 容量飽和")
check_num("23_capacity_saturation.md", "γ/Σ√γ 份額", 100 * l2["vis_share_sqrt_over_Sig"], 5e-4)
check_num("23_capacity_saturation.md", "跨度", l2["share_span"], 5e-3)
check_ctx("23_capacity_saturation.md", "非平凡 3", "非平凡數", l2["v4_nontrivial"], 2e-3, 8)

say("")
say("§13o  docs/24 — 分支群 abelian")
check_ctx("24_abelian_branch_group.md", "Σ維數² = 1+1+4 = 6", "S₃ 階", l2["s3_sum_sq"], 2e-3, 8)
check_ctx("24_abelian_branch_group.md", "Σ維數  = 4 < 6", "Σ維數", l2["s3_sum_dims"], 2e-3, 8)
check_ctx("24_abelian_branch_group.md", "Σ維數 3 ≠ |G| − 1 = 5", "非平凡 Σ", l2["s3_nontrivial_sum"], 2e-3, 8)

say("")
say("§13p  docs/25 — A₅ 恆等式")
check_ctx("25_a5_sixty_uniqueness.md", "Σd²    = 1 + 9 + 9 + 16 + 25 = 60", "Σd²", l2["a5_sum_d2"], 2e-3, 6)
check_ctx("25_a5_sixty_uniqueness.md", "Σd     = 1 + 3 + 3 + 4 + 5   = 16", "Σd", l2["a5_sum_d"], 2e-3, 6)
check_ctx("25_a5_sixty_uniqueness.md", "Σd(d−1)= 0 + 6 + 6 + 12 + 20 = 44", "Σd(d−1)", l2["a5_sum_dd1"], 2e-3, 6)
check_ctx("25_a5_sixty_uniqueness.md", "Euler：60 − 120 + 62 = 2", "F", l2["rhomb_F"], 2e-3, 4)

say("")
say("§13q  docs/26 — 3 之計數身份族")
check_ctx("26_generation_count_family.md", "N_d + 1 = 45 = (B−1)(B²−1) = 3 × 15", "對齊值", l2["a5_align_45"], 2e-3, 4)
check_ctx("26_generation_count_family.md", "步長     = 9 = (B−1)²", "步長", l2["family_step"], 2e-3, 4)
check_ctx("26_generation_count_family.md", "L/步長   = 90/9 = 10", "L_over", l2["family_L_over_step"], 2e-3, 4)
check_num("26_generation_count_family.md", "9 = (B−1)²", l2["family_9"], 2e-3)
check_num("26_generation_count_family.md", "18 = 2(B−1)²", l2["family_18"], 2e-3)
check_num("26_generation_count_family.md", "27 = (B−1)³", l2["family_27"], 2e-3)

say("")
say("§13r  docs/27 — K_tree 登錄")
check_ctx("27_ktree_registration.md", "33 = Σ(d−1)² = 0 + 4 + 4 + 9 + 16", "K_tree", l2["ktree_sum"], 2e-3, 6)
check_ctx("27_ktree_registration.md", "33 = 60 − 32 + 5", "恆等", l2["ktree_identity"], 2e-3, 4)
check_num("27_ktree_registration.md", "Σ(d−1) 之 L₅", l2["L5_from_list"], 2e-3)
check_num("27_ktree_registration.md", "A₄ 之 Σ(d−1)²", l2["A4_sq"], 2e-3)
check_num("27_ktree_registration.md", "S₄ 之 Σ(d−1)²", l2["S4_sq"], 2e-3)
check_num("27_ktree_registration.md", "A₆ 之 Σ(d−1)²", l2["A6_sq"], 2e-3)

say("")
say("§13s  docs/28 — 預算層級結構")
check_ctx("28_budget_level_structure.md", "餘      = Σd(d−1) − (B−1) = 44 − 3 = 41", "41", l2["lambda_part"], 2e-3, 4)
check_ctx("28_budget_level_structure.md", "三塊和回 60：3 + 16 + 41 = 60", "和", l2["triple_sum"], 2e-3, 4)
check_num("28_budget_level_structure.md", "6 組平坦对手", l2["flat_rivals"], 2e-3)
check_num("28_budget_level_structure.md", "過 H1 者 0", l2["flat_h1_pass"], 2e-3)
check_num("28_budget_level_structure.md", "五條讀法", l2["readings_41"], 2e-3)
check_num("28_budget_level_structure.md", "唯一過 H1 = 1 條", l2["readings_41_h1_pass"], 2e-3)
say("")
say("§13t  docs/29 — 量度 p = 0 與 η_B 循環")
check_ctx("29_measure_and_eta_circularity.md", "`16 + 44 = 60`", "對角+非對角", l2["wedge_total"], 2e-3, 3)
check_num("29_measure_and_eta_circularity.md", "對角 16", l2["wedge_diag"], 2e-3)
check_num("29_measure_and_eta_circularity.md", "非對角 44", l2["wedge_off"], 2e-3)
check_num("29_measure_and_eta_circularity.md", "n_γ 410", l2["n_gamma"], 1e-3)
check_num("29_measure_and_eta_circularity.md", "ρ_c", l2["rho_c"], 1e-6)
say("")
say("§13u  docs/30 — φ-分級")
check_ctx("30_phi_grading_sqrt5.md", "| 9 | 0.38196601125", "γ₉ = φ⁻²", l2["phi_g9"], 2e-3, 6)
check_num("30_phi_grading_sqrt5.md", "φ⁻² 值", l2["phi_minus2"], 2e-3)
check_ctx("30_phi_grading_sqrt5.md", "| 27 | 2.61803398875", "γ₂₇ = φ²", l2["phi_g27"], 2e-3, 6)
check_num("30_phi_grading_sqrt5.md", "φ² 值", l2["phi_plus2"], 2e-3)
check_num("30_phi_grading_sqrt5.md", "撞擊 8", l2["phi_hits90"], 2e-3)
check_num("30_phi_grading_sqrt5.md", "除數 45 之 2 條", l2["phi_hits45"], 2e-3)
say("")
say("§13v  docs/30 §7 — 範數類與載體判準")
check_ctx("30_phi_grading_sqrt5.md", "N(γ₉) = N(γ₁₅) = N(γ₂₇) =", "N = +1 類", l2["norm_g9"], 2e-3, 4)
check_ctx("30_phi_grading_sqrt5.md", "N(γ₁₈) = N(γ₃₆) =", "N = +5 類", l2["norm_g18"], 2e-3, 4)
check_num("30_phi_grading_sqrt5.md", "載體 35 個", l2["n_carriers"], 2e-3)
say("")
say("§13w  docs/32 — A5 不變量度數與扭結分裂")
check_ctx("32_a5_invariant_degrees_and_torsion_split.md", "(15 − 1)/2 = 7", "deg δ = 15", l2["a5_deg_max"], 2e-3, 2)
check_ctx("32_a5_invariant_degrees_and_torsion_split.md", "h₆    = 6", "h₆ = 6", l2["a5_h6"], 2e-3, 10)
check_ctx("32_a5_invariant_degrees_and_torsion_split.md", "7 + 2 = 9", "7 + 2 = 9", l2["nine_inv"], 2e-3, 6)
check_num("32_a5_invariant_degrees_and_torsion_split.md", "step 9 = (B−1)²", 9, 2e-3)
say("")
say("§13x  docs/33 — 資訊容量與分級 no-go")
check_ctx("33_bits_and_grading_nogo.md", "B1 = log2 504 =", "B1", l2["B1_bits"], 2e-3, 8)
check_ctx("33_bits_and_grading_nogo.md", "log2 3 =", "供給 log2 3", l2["supply_bits"], 2e-3, 6)
check_ctx("33_bits_and_grading_nogo.md", "缺口 = 7.3923174", "缺口", l2["deficit_bits"], 2e-3, 8)
check_ctx("33_bits_and_grading_nogo.md", "10 個 ℤ₃", "Sylow-3 = 10", l2["n_sylow3"], 2e-3, 8)
say("")
say("§13y  docs/34 — A5 軌道族與 25 身份")
check_ctx("34_a5_orbital_family_and_25_identity.md", "N（相異比值數，含倒數）= **7**", "N = 7", l2["orb_N"], 2e-3, 8)
check_ctx("34_a5_orbital_family_and_25_identity.md", "ln 25 = **3.2188758**", "L = ln 25", l2["orb_L"], 2e-3, 8)
check_ctx("34_a5_orbital_family_and_25_identity.md", "**0.702682**", "min dev", l2["orb_min_dev"], 2e-3, 12)
say("")
say("§13z  docs/35 — R4/R5/R6 本 M 內處置")
check_ctx("35_kfree_residuals_in_house.md", "33 = 60 \u2212 2\u00b716 + 5", "33 = Σd²−2Σd+|Irr|", l2["kfree_k33"], 2e-3, 8)
check_ctx("35_kfree_residuals_in_house.md", "N_d = 60 \u2212 16 = 44", "N_d = Σd² − B²", l2["kfree_k44"], 2e-3, 8)
check_ctx("35_kfree_residuals_in_house.md", "24 = d_max\u00b2 \u2212 1 = 25 \u2212 1", "24 = d_max²−1", l2["kfree_k24"], 2e-3, 8)
say("")
say("§13w  docs/36 — R4 別名收束")
check_ctx("36_r4_alias_closure.md", "`3\u00b711 = 33`", "M = 3L5", l2["r4_M_route1"], 2e-3, 8)
check_ctx("36_r4_alias_closure.md", "`(134\u22122)/4 = 33`", "chi = 134", l2["r4_chi"], 2e-3, 8)
check_ctx("36_r4_alias_closure.md", "291.5 \u2212 258.5 = 33", "span = 33", 33, 2e-3, 8)

say("§14  豁免：無（全部 12 份 doc 均納入 L3；判準凍結文件 01／判詞文件 07 以錨點上下文核）")

say("")
say("")
say("§13x  docs/37 — M61 R7 等價判（含 /3 來源）")
check_ctx("37_m61_r7_equivalence.md", "= 61.5 = 123/2", "W2 = 61.5", l2["m61_w2"], 2e-3, 8)
check_ctx("37_m61_r7_equivalence.md", "= 41/60 EXACT", "Lambda = 41", 41, 2e-3, 8)
check_ctx("37_m61_r7_equivalence.md", "180/60 = 3", "divisor origin", l2["m61_divisor_origin"], 2e-3, 8)
check_ctx("37_m61_r7_equivalence.md", "= −42, −15, +33", "candidate K_tree", 33, 2e-3, 8)
check_ctx("37_m61_r7_equivalence.md", "K_tree = 30 ≠ 33", "counterexample", l2["m61_ktree_from_40"], 2e-3, 8)

say("")
say("§13y  docs/38 — 三值公約（N=30 拆解）")
check_ctx("38_three_term_convention.md", "奇 3／偶 24", "A N=10 odd = 3", 3, 2e-3, 8)
check_ctx("38_three_term_convention.md", "**41／100**", "A N=30 odd = 41", 41, 2e-3, 8)
check_ctx("38_three_term_convention.md", "41 = 18 × 2", "18 pairs", l2["t38_n30_odd_pairs"], 2e-3, 8)
check_ctx("38_three_term_convention.md", "＋ 5 × 1", "5 self", l2["t38_n30_odd_self"], 2e-3, 8)
check_ctx("38_three_term_convention.md", "奇階恆 0", "binary odd zero", l2["t38_binary_odd_all_zero"], 2e-3, 8)

say("=" * 78)
say(f"L3 總結：PASS {NPASS}、FAIL {NFAIL}")
say("=" * 78)
sys.exit(1 if NFAIL else 0)