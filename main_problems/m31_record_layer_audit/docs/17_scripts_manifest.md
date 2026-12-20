# M31 腳本清冊（scripts 01–38）

> 本檔由 `scripts/38_s38_chain_manifest.py` 生成，**更正請改生成器**，直接 append 會被下次重跑覆蓋。

> 分層：**全支皆正典（L1）** —— 本記錄無 `l1_`／`l2_`／`l3_` harness 支，亦無 `scripts/oneoff/` 或 `probes_*` 目錄；所有臨時探針（heredoc 探測）皆已升為正典支，逐見下表「對應掃描類」欄。

## 一、逐支清冊

| # | 腳本 | 產物 `data/` | log | PASS | 文檔引用 |
|:--|:--|:--|:--|:--:|:--|
| `01` | `01_scan_layer_tags.py` | `01_scan_layer_tags.json` | `run_01_scan.log, run_01_settle.log` | - | 02_scan_report.md, 04_reaudit_report.md, 17_scripts_manifest.md, 19_external_pending.md |
| `02` | `02_exact_identities.py` | `02_adjudication.json, 02_exact_identities.json` | `run_02_exact.log, run_02_settle.log` | - | 02_scan_report.md, 03_annotation_diffs.md, 04_reaudit_report.md, 05_handoff_adjudication.md |
| `03` | `03_build_annotation_diffs.py` | `03_diffs.json` | `run_03_diffs.log, run_03_settle.log` | - | 02_scan_report.md, 03_annotation_diffs.md, 04_reaudit_report.md, 05_handoff_adjudication.md |
| `04` | `04_adjudicate.py` | `-` | `run_04_adjudicate.log, run_04_settle.log` | - | 02_scan_report.md, 04_reaudit_report.md, 08_nd_final_list.md, 17_scripts_manifest.md |
| `05` | `05_verify_w3_88.py` | `05_w3_independent.json` | `run_05_settle.log, run_05_verify.log` | - | 04_reaudit_report.md, 17_scripts_manifest.md, README.md, 01_problem_record.md |
| `06` | `06_doc_data_audit.py` | `06_doc_data_audit.json` | `run_06_audit.log, run_06_chain.log, run_06_settle.log` | - | 04_reaudit_report.md, 05_handoff_adjudication.md, 06_residual_push.md, 17_scripts_manifest.md |
| `07` | `07_s5_defect_anchor.py` | `07_s5_defect_anchor.json, 07_snapshot.json` | `run_07_s5.log, run_07_settle.log` | - | 04_reaudit_report.md, 05_handoff_adjudication.md, 17_scripts_manifest.md, README.md |
| `08` | `08_handoff_scans.py` | `08_handoff_scans.json` | `run_08_scans.log, run_08_settle.log` | - | 03_annotation_diffs.md, 05_handoff_adjudication.md, 06_residual_push.md, 17_scripts_manifest.md |
| `09` | `09_divisor_census.py` | `09_divisor_census.json, 09_snapshot.json` | `run_09_census.log, run_09_settle.log` | - | 06_residual_push.md, 17_scripts_manifest.md, SESSION_START.md, 01_problem_record.md |
| `10` | `10_s8_supersede_scan.py` | `10_s8_supersede.json` | `run_10_s8.log, run_10_settle.log` | - | 06_residual_push.md, 17_scripts_manifest.md, SESSION_START.md, 01_problem_record.md |
| `11` | `11_s9_retired_propagation.py` | `11_s9_propagation.json` | `run_11_s9.log, run_11_settle.log` | - | 17_scripts_manifest.md, README.md, SESSION_START.md, 01_problem_record.md |
| `12` | `12_s10_fence_scan.py` | `12_s10_fence.json` | `run_12_s10.log, run_12_settle.log` | - | 06_residual_push.md, 17_scripts_manifest.md, 01_problem_record.md, final_result.md |
| `13` | `13_s11_generation_gate.py` | `13_s11_generation.json` | `run_13_s11.log, run_13_settle.log` | - | 05_handoff_adjudication.md, 06_residual_push.md, 17_scripts_manifest.md, SESSION_START.md |
| `14` | `14_s12_lifecycle.py` | `14_s12_lifecycle.json` | `run_14_s12.log, run_14_settle.log` | - | 06_residual_push.md, 17_scripts_manifest.md, README.md, SESSION_START.md |
| `15` | `15_s13_residue_lines.py` | `15_residue_lines.json` | `run_15_s13.log, run_15_settle.log` | - | 06_residual_push.md, 07_residue_line_lists.md, 08_nd_final_list.md, 17_scripts_manifest.md |
| `16` | `16_s14_convention_mirror.py` | `16_s14_mirror.json` | `run_16_s14.log, run_16_settle.log` | - | 06_residual_push.md, 17_scripts_manifest.md, README.md, SESSION_START.md |
| `17` | `17_s15_pair_mirror.py` | `17_s15_pair.json` | `run_17_s15.log, run_17_settle.log` | - | 06_residual_push.md, 17_scripts_manifest.md, README.md, SESSION_START.md |
| `18` | `18_s16_symbol_dual.py` | `18_s16_symbol_dual.json` | `run_18_s16.log, run_18_settle.log` | - | 06_residual_push.md, 17_scripts_manifest.md, 18_nd_residual_declared.md, SESSION_START.md |
| `19` | `19_s17_dynamic_gate.py` | `19_s17_baseline.json, 19_s17_gate.json` | `run_19_gate.log, run_19_selftest.log, run_19_settle.log` | - | 06_residual_push.md, 17_scripts_manifest.md, 18_nd_residual_declared.md, README.md |
| `20` | `20_s18_symbol_polysemy.py` | `20_s18_polysemy.json` | `run_20_s18.log, run_20_settle.log` | - | 06_residual_push.md, 17_scripts_manifest.md, README.md, 01_problem_record.md |
| `21` | `21_s19_symbol_registry.py` | `21_symbol_domain.json` | `run_21_chain.log, run_21_s19.log, run_21_settle.log` | - | 06_residual_push.md, 16_sigma_gamma_unknown_resolution.md, 17_scripts_manifest.md, README.md |
| `22` | `22_s20_registry_check.py` | `22_s20_registry_check.json` | `run_22_chain.log, run_22_s20.log, run_22_settle.log` | - | 06_residual_push.md, 13_nd_rename_pattern.md, 15_third_family_verdict.md, 17_scripts_manifest.md |
| `23` | `23_s21_nd_dedup.py` | `23_nd_final.json` | `run_23_s21.log, run_23_settle.log` | - | 06_residual_push.md, 17_scripts_manifest.md, final_result.md |
| `24` | `24_s22_watchlist.py` | `24_watchlist.json, 24_watchlist_baseline.json` | `run_24_s22.log, run_24_selftest.log, run_24_settle.log` | - | 06_residual_push.md, 17_scripts_manifest.md, README.md, SESSION_START.md |
| `25` | `25_s23_e6_watch.py` | `25_e6_baseline.json, 25_e6_final.json` | `run_25_s23.log, run_25_settle.log` | - | 17_scripts_manifest.md |
| `26` | `26_s24_mh_watch.py` | `26_mh_baseline.json, 26_mh_final.json` | `run_26_s24.log, run_26_settle.log` | - | 06_residual_push.md, 17_scripts_manifest.md, final_result.md |
| `27` | `27_s25_residual_tokens.py` | `27_tokens_baseline.json, 27_tokens_final.json` | `run_27_s25.log, run_27_settle.log` | - | 17_scripts_manifest.md |
| `28` | `28_s26_dashboard.py` | `28_dashboard.json, 28_dashboard_baseline.json` | `run_28_chain.log, run_28_dash.log, run_28_selftest.log, run_28_settle.log` | - | 06_residual_push.md, 13_nd_rename_pattern.md, 17_scripts_manifest.md, README.md |
| `29` | `29_s27_unknown_triage.py` | `29_unknown_triage.json` | `run_29_s27.log, run_29_settle.log` | - | 17_scripts_manifest.md |
| `30` | `30_s28_pattern_check.py` | `30_pattern_check.json` | `run_30_s28.log, run_30_settle.log` | - | 06_residual_push.md, 17_scripts_manifest.md, README.md, SESSION_START.md |
| `31` | `31_s29_chain_card.py` | `31_chain_card.json` | `run_31_s29.log, run_31_settle.log` | - | 06_residual_push.md, 17_scripts_manifest.md, README.md, SESSION_START.md |
| `32` | `32_s30_family3_scan.py` | `32_family3_scan.json` | `run_32_s30.log, run_32_settle.log` | - | 06_residual_push.md, 15_third_family_verdict.md, 17_scripts_manifest.md, 20_residual_and_new_open.md |
| `33` | `33_s31_family3_verdict.py` | `33_family3_verdict.json, 33_registry_before.json` | `run_33_s31.log, run_33_settle.log` | - | 15_third_family_verdict.md, 17_scripts_manifest.md, 01_problem_record.md, final_result.md |
| `34` | `34_s33_skill_code_sync.py` | `34_skill_code_sync.json` | `run_34_s33.log, run_34_settle.log` | - | 06_residual_push.md, 08_nd_final_list.md, 16_sigma_gamma_unknown_resolution.md, 17_scripts_manifest.md |
| `35` | `35_s34_divisor_value_collision.py` | `35_divisor_value_collision.json` | `run_35_s34.log, run_35_settle.log` | - | 06_residual_push.md, 14_chain_naming_card.md, 17_scripts_manifest.md, README.md |
| `36` | `36_s36_handoff_ledger.py` | `36_handoff_audit.json` | `run_36_s36.log, run_36_settle.log` | - | 17_scripts_manifest.md, README.md, 01_problem_record.md, final_result.md |
| `37` | `37_s37_regression_gate.py` | `37_baseline.json, 37_regression_gate.json` | `run_37_s37.log, run_37_settle.log` | - | 06_residual_push.md, 17_scripts_manifest.md, README.md, SESSION_START.md |
| `38` | `38_s38_chain_manifest.py` | `38_manifest.json` | `run_38_settle.log` | - | 06_residual_push.md, 17_scripts_manifest.md, 20_residual_and_new_open.md, README.md |

## 二、類屬分組（掃描家族 ↔ 支）

| 家族 | 支 | 內容 |
|:--|:--|:--|
| 0x 基礎掃描／裁定 | `01–05` | 層標籤掃描、精確恆等、附註 diff、逐命中裁定、W³ 獨立核 |
| 1x 缺陷類掃描（S5–S13） | `07–15` | defect anchor、handoff 掃描、除數普查、S8 自我否定、S9 退役傳播、S10 圍欄、S11 世代閘、S12 生命週期、S13 殘留行 |
| 2x 慣例／符號族（S14–S21） | `16–23` | 慣例鏡像、配對表鏡像、符號雙義、動態閘、符號多義、註冊表、註冊表驅動檢查、N_d 去重 |
| 3x 監察／儀表板／清單（S22–S28） | `24–30` | watchlist、E6、m_h、殘留 token、儀表板、unknown 分流、範式核 |
| 3x 卡的機核（S29–S34） | `31–35` | 鏈名卡、第三類掃描、第三類判詞、skill↔code 同步、除數↔數值碰撞 |
| 3x 交付閘（S36–S38） | `36–38` | handoff 賬目、回歸閘、腳本清冊 |
| 6x 總審計 | `06` | data ↔ docs 全面對帳（B 系列） |

## 三、缺口聲明（誠實）

- **無 `oneoff/`／`probes_` 目錄**：本記錄全部探測以 heredoc 即時跑，凡有結論者皆已落成正典支（上表），故無散落 ckpt 之探針。

- **`04` 之產物為 `02_adjudication.json`**（非 stem 相等）：04 係 02 掃描之裁定器，產物沿用被裁定對象編號；已在 `docs/01:163`、`docs/02:4`、`docs/04:21` 三處聲明，屬**已聲明例外**而非漏名。

- **無 `run_chain.sh`**：本記錄各支獨立可跑、無共享 driver，故不存在「driver 支集 ≠ 磁碟支集」之風險；全鏈以一次性迴圈跑並寫 `data/chain_last.log`。

- **M6 資訊級**：無 `n_pass`／`own_checks` 之支（純登記型）：['01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17', '18', '19', '20', '21', '22', '23', '24', '25', '26', '27', '28', '29', '30', '31', '32', '33', '34', '35', '36', '37', '38']。

