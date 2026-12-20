# M24 docs/29 — 全鏈腳本↔文檔索引（八步第 1 項之機核對照表）

> 用途：八步協定第 1 項「所有腳本是否已存於 `/scripts`，所有推導過程與結果是否記錄於文檔」之可核對清單。
> 生成方式：逐檔實讀 `scripts/`、`docs/`、`data/`、`logs/`（非憑記憶）。
> 本表為**索引**，內容判詞以各 doc 原文為準。

## §一 索引（47 支腳本；`00`–`46`）

| # | 腳本 | 對應文檔（前綴） | data json | log | PASS |
|:-:|:--|:--|:--|:--|:--:|
| 00 | `00_reproduction_gate.py` | `docs/00` | `00_reproduction_gate.json` | `logs/00.txt` | 17/17 |
| 01 | `01_l2_label_algebra.py` | `docs/00`,`01` | `01_l2_label_algebra.json` | ✓ | 19/19 |
| 02 | `02_l1_hodge_functor.py` | `docs/02`,`05` | ✓ | ✓ | 18/18 |
| 03 | `03_l3_measure_transport.py` | `docs/03`,`19` | ✓ | ✓ | 10/10 |
| 04 | `04_l0_meta_language.py` | `docs/01`,`04`,`06`,`07` | ✓ | ✓ | 3/3 |
| 05 | `05_interdependence_ledger.py` | `docs/05` | ✓ | ✓ | 9/9 |
| 06 | `06_uniform_rule_search.py` | `docs/06`,`07`,`17` | ✓ | ✓ | 7/7 |
| 07 | `07_arithmetic_field_obstruction.py` | `docs/08` | ✓ | ✓ | 9/9 |
| 08 | `08_t3_dof_quantification.py` | `docs/09` | ✓ | ✓ | 7/7 |
| 09 | `09_induced_module_search.py` | `docs/10`,`11` | ✓ | ✓ | 3/3 |
| 10 | `10_rank_modular_statistics.py` | `docs/12` | ✓ | ✓ | 4/4 |
| 11 | `11_2B_forcing_test.py` | `docs/13` | ✓ | ✓ | 7/7 |
| 12 | `12_l0_stress_test.py` | `docs/14`,`17` | ✓ | ✓ | 4/4 |
| 13 | `13_character_induced_search.py` | `docs/15`,`16` | ✓ | ✓ | 2/2 |
| 14 | `14_audit_verify.py` | `docs/17` | `14_audit_verify.json`（meta） | `logs/14.txt` | 9/9 |
| 15 | `15_highdim_multiplicative.py` | `docs/18` | ✓ | ✓ | 5/5 |
| 16 | `16_98_uniqueness_chain_general.py` | `docs/01`,`05`,`19` | ✓ | ✓ | 6/6 |
| 17 | `17_r4_no_go_conditional.py` | `docs/20` | ✓ | ✓ | 8/8 |
| 18 | `18_r5_equivariant_transport.py` | `docs/21` | ✓ | ✓ | 10/10 |
| 19 | `19_n6_three_bits_identity.py` | `docs/09`,`14`,`21`,`22` | ✓ | ✓ | 7/7 |
| 20 | `20_incoming_handoff_verification.py` | `docs/23` | ✓ | ✓ | 9/9 |
| 21 | `21_n7_chain_symmetry_unification.py` | `docs/24` | ✓ | ✓ | 6/6 |
| 22 | `22_n7b_normalizer_closure.py` | `docs/25` | ✓ | ✓ | 6/6 |
| 23 | `23_n9_joint_automorphism.py` | `docs/26` | ✓ | ✓ | 6/6 |
| 24 | `24_l1b_2B_forcing.py` | `docs/27` | ✓ | ✓ | 4/4 |
| 25 | `25_n10_mode_aut_solvable.py` | `docs/28` | ✓ | ✓ | 6/6 |
| 26 | `26_ab3_l0_s1_verdict.py` | `docs/30` | `26_ab3_l0_s1_verdict.json` | `logs/26.txt` | 5/5 |
| 27 | `27_r4c_affine_invariant_dims.py` | `docs/31` | `27_r4c_affine_invariant_dims.json` | `logs/27.txt` | 3/3 |
| 28 | `28_36_reading_nonuniqueness.py` | `docs/32` | `28_36_reading_nonuniqueness.json` | `logs/28.txt` | 3/3 |
| 29 | `29_three_targets_selectivity.py` | `docs/33` | `29_three_targets_selectivity.json` | `logs/29.txt` | 3/3 |
| 30 | `30_selectivity_full_spectrum.py` | `docs/34` | `30_selectivity_full_spectrum.json` | `logs/30.txt` | 2/2 |
| 31 | `31_hodge_combination_reachability.py` | `docs/35` | `31_hodge_combination_reachability.json` | `logs/31.txt` | 4/4 |
| 32 | `32_pair_selection_equivariance.py` | `docs/36` | `32_pair_selection_equivariance.json` | `logs/32.txt` | 5/5 |
| 33 | `33_r5_category_and_choice_cost.py` | `docs/38` | `33_r5_category_and_choice_cost.json` | `logs/33.txt` | 7/7 |
| 34 | `34_gamma_ratio_family_reproduction.py` | `docs/39` | `34_gamma_ratio_family_reproduction.json` | `logs/34.txt` | 5/5 |
| 35 | `35_degree3_choice_free.py` | `docs/40` | `35_degree3_choice_free.json` | `logs/35.txt` | 5/5 |
| 36 | `36_43_prime_obstruction.py` | `docs/41` | `36_43_prime_obstruction.json` | `logs/36.txt` | 5/5 |
| 37 | `37_canonical_pairing_swap.py` | `docs/42` | `37_canonical_pairing_swap.json` | `logs/37.txt` | 5/5 |
| 38 | `38_n9_cycle_automorphism.py` | `docs/43` | `38_n9_cycle_automorphism.json` | `logs/38.txt` | 5/5 |
| 39 | `39_defect_symmetry.py` | `docs/44` | `39_defect_symmetry.json` | `logs/39.txt` | 4/4 |
| 40 | `40_2B_dof_theorem.py` | `docs/45` | `40_2B_dof_theorem.json` | `logs/40.txt` | 7/7 |
| 41 | `41_s1_mechanisation.py` | `docs/46` | `41_s1_mechanisation.json` | `logs/41.txt` | 9/9 |
| 42 | `42_multiplicity_criterion.py` | `docs/47` | `42_multiplicity_criterion.json` | `logs/42.txt` | 6/6 |
| 43 | `43_schur_scan.py` | `docs/48` | `43_schur_scan.json` | `logs/43.txt` | 4/4 |
| 44 | `44_cross_layer_dictionary.py` | `docs/49` | `44_cross_layer_dictionary.json` | `logs/44.txt` | 3/3 |
| 45 | `45_criterion_extrapolation.py` | `docs/50` | `45_criterion_extrapolation.json` | `logs/45.txt` | 4/4 |
| 46 | `46_tr1_verification.py` | `docs/53` | `46_tr1_verification.json` | `logs/46.txt` | 20/20 |
| — | （收官索引，無腳本） | `docs/51_closeout_register.md` | — | — | — |
| — | （M39 開檔包，無腳本） | `docs/52_m39_launch_package.md` | — | — | — |
| — | （無腳本） | `docs/37`（假閘審計：46 站點分離） | `scripts/_backup_vack_20261203/` | `logs/00–32`（重建） | — |

> **註（2026-12-03）**：`logs/14.txt` 係 `scripts/14` 之**自我 tee**（stdout 同時寫檔）⟹
> 任何重跑 harness 之 diff 對其必然「相同」；其可重現性改以「連跑兩次兩份 /tmp 互 diff」驗（已做，逐字相同）。
> 本表 PASS 欄已按 2026-12-03 假閘分離後之實測全部更新（該時點 ledger = 182；其後輪次續加，**現行 Σ = 251**，見 §二）。

```
Σ 判據 = **271**（47 支，排除 audit meta）＋ 10（audit 自身，A1–A10 含索引閘）= **281**
ledger（排除 audit meta）= **251 PASS / 0 FAIL**
logs/ 內另有 1 個元檔 `upstream_snapshot_meta.txt`（scripts/00 之基線檔數，非腳本 log）
```

## §二 覆蓋判定

```
· 46 支腳本全部在 scripts/：✅
· 每支皆有 data json（除 00 為重現閘、其 json 亦存在）：✅ 46/46
· 每支皆有 log：✅ 46/46
· 每支皆有文檔承接（00 由 docs/00 之「重現閘」節承接；其餘逐篇）：✅ 46/46
· docs 共 54 篇（00–53）；`docs/53` 為 TR1（Π 於 𝒞 內否證）新增，其餘見各檔次目錄
```

## §三 ★ 非 hermetic 項（**已於 docs/31 §一 修復**；以下為歷史記錄）

```
scripts/00 之首行輸出「上游 data 樹基線快照：[…] 檔」係**即時讀取**上游目錄之檔數
⟹ 該行隨上游寫入而變（本輪重跑：[40,65,8]；原記錄：[26,41,8]）
⟹ 屬**時間性基線**（用作偵測上游於本跑期間被改），非判據
⟹ 其餘 17 項判據與全部輸出逐字一致；「重跑 byte-identical」之說法應理解為
   「除 00 之基線快照行外逐字一致」（本檔為此口徑之正式記錄）
```

## §四 附註

```
· 本檔為新增索引，不改任何既有 doc 之判詞
· 索引只映射「哪支腳本 → 哪篇 doc」，不重述數字；數字以各 doc 與 data json 為準
```