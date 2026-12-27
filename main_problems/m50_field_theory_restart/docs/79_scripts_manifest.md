# M50 — 腳本清冊（scripts manifest）

> 建立：2026-12-12（八步審計 ①）｜重建法：見 §四（可機核）
> 現況：canon 41 支＋庫 1 支｜data 41｜logs 41｜docs 79（含本檔與 `docs/78`）

---

## §一 分組

```
L1 正典（推導支）       scripts/[0-9][0-9]_*.py            41 支
庫／機具               scripts/m50lib.py                   1 支（R40 抽出；已被 41 支引用）
審計器                 scripts/audit_m50.py                1 支（不匹配 2 位數 glob ⟹ 不計入正典）
oneoff／probes          無 —— 本記錄全部探針為 `python3 -c`／heredoc，無檔案殘留
```

## §二 逐支對照（腳本 ↦ 產物 ↦ 文檔）

| # | 腳本 | 產物 data | 對應 docs |
|:--|:--|:--|:--|
| 01 | `01_r1_content_dof.py` | `01_r1_content_dof.json` | 01_r1_r2_prereg.md; 02_r1_r2_result.md |
| 02 | `02_r2_anomaly_lattice.py` | `02_r2_anomaly_lattice.json` | 01_r1_r2_prereg.md; 02_r1_r2_result.md |
| 03 | `03_r2_operator_inventory.py` | `03_r2_operator_inventory.json` | 01_r1_r2_prereg.md; 02_r1_r2_result.md |
| 04 | `04_r3_fixedpoint.py` | `04_r3_fixedpoint.json` | 03_r3_prereg.md; 04_r3_result.md |
| 05 | `05_r6_derivability.py` | `05_r6_derivability.json` | 05_r6_prereg.md; 06_r6_result.md |
| 06 | `06_r4_h4_index.py` | `06_r4_h4_index.json` | 07_r4_r5_prereg.md; 08_r4_r5_result.md |
| 07 | `07_r5_omega.py` | `07_r5_omega.json` | 07_r4_r5_prereg.md; 08_r4_r5_result.md |
| 08 | `08_r7_questions.py` | `08_r7_questions.json` | 09_r7_prereg.md; 10_r7_result.md |
| 09 | `09_r8_h6_test.py` | `09_r8_h6_test.json` | 11_r8_prereg.md; 12_r8_result.md |
| 10 | `10_r9_content_canonical.py` | `10_r9_content_canonical.json` | 13_r9_prereg.md; 14_r9_result.md |
| 11 | `11_r10_pin_integers.py` | `11_r10_pin_integers.json` | 15_r10_prereg.md; 16_r10_result.md |
| 12 | `12_r11_flavour_nogo.py` | `12_r11_flavour_nogo.json` | 17_r11_prereg.md; 18_r11_result.md |
| 13 | `13_r12_gauge_group.py` | `13_r12_gauge_group.json` | 19_r12_prereg.md; 20_r12_result.md |
| 14 | `14_r13_generative_tree.py` | `14_r13_generative_tree.json` | 21_r13_prereg.md; 22_r13_result.md |
| 15 | `15_r14_discrete_field.py` | `15_r14_discrete_field.json` | 23_r14_prereg.md; 24_r14_result.md |
| 16 | `16_r15_gauge_generators.py` | `16_r15_gauge_generators.json` | 25_r15_prereg.md; 26_r15_result.md |
| 17 | `17_r16_residuals.py` | `17_r16_residuals.json` | 27_r16_prereg.md; 28_r16_result.md |
| 18 | `18_r17_carrier_cost.py` | `18_r17_carrier_cost.json` | 29_r17_prereg.md; 30_r17_result.md |
| 19 | `19_r18_identity_of_88.py` | `19_r18_identity_of_88.json` | 31_r18_prereg.md; 32_r18_result.md |
| 20 | `20_r19_composite_null.py` | `20_r19_composite_null.json` | 33_r19_prereg.md; 34_r19_result.md |
| 21 | `21_r20_anchor_44.py` | `21_r20_anchor_44.json` | 35_r20_prereg.md; 36_r20_result.md |
| 22 | `22_r21_a5_identity.py` | `22_r21_a5_identity.json` | 37_r21_prereg.md; 38_r21_result.md |
| 23 | `23_r22_fork_resolution.py` | `23_r22_fork_resolution.json` | 39_r22_prereg.md; 40_r22_result.md |
| 24 | `24_r23_statecount_vs_sumd.py` | `24_r23_statecount_vs_sumd.json` | 41_r23_prereg.md; 42_r23_result.md |
| 25 | `25_r24_mechanism_reduction.py` | `25_r24_mechanism_reduction.json` | 43_r24_prereg.md; 44_r24_result.md |
| 26 | `26_r25_intersection_rules.py` | `26_r25_intersection_rules.json` | 45_r25_prereg.md; 46_r25_result.md |
| 27 | `27_r26_cyclic_canonical_fusion.py` | `27_r26_cyclic_canonical_fusion.json` | 47_r26_prereg.md; 48_r26_result.md |
| 28 | `28_r27_ngen_dmin.py` | `28_r27_ngen_dmin.json` | 49_r27_prereg.md; 50_r27_result.md |
| 29 | `29_r28_spurion.py` | `29_r28_spurion.json` | 51_r28_prereg.md; 52_r28_result.md |
| 30 | `30_r29_out_z2.py` | `30_r29_out_z2.json` | 53_r29_prereg.md; 54_r29_result.md |
| 31 | `31_r30_44_orbits.py` | `31_r30_44_orbits.json` | 55_r30_prereg.md; 56_r30_result.md |
| 32 | `32_r31_geometry.py` | `32_r31_geometry.json` | 57_r31_prereg.md; 58_r31_result.md |
| 33 | `33_r32_necessity.py` | `33_r32_necessity.json` | 59_r32_prereg.md; 60_r32_result.md |
| 34 | `34_r33_z2_discrimination.py` | `34_r33_z2_discrimination.json` | 62_r33_prereg.md; 63_r33_result.md |
| 35 | `35_r34_h21_bridge_test.py` | `35_r34_h21_bridge_test.json` | 64_r34_prereg.md; 65_r34_result.md |
| 36 | `36_r35_yukawa_param_count.py` | `36_r35_yukawa_param_count.json` | 66_r35_prereg.md; 67_r35_result.md |
| 37 | `37_r36_explicit_texture.py` | `37_r36_explicit_texture.json` | 68_r36_prereg.md; 69_r36_result.md |
| 38 | `38_r37_texture_explicit.py` | `38_r37_texture_explicit.json` | 70_r37_prereg.md; 71_r37_result.md |
| 39 | `39_r38_invariant_ring.py` | `39_r38_invariant_ring.json` | 72_r38_prereg.md; 73_r38_result.md |
| 40 | `40_r39_orbits.py` | `40_r39_orbits.json` | 74_r39_prereg.md; 75_r39_result.md |
| 41 | `41_r40_texture_on_axes.py` | `41_r40_texture_on_axes.json` | 76_r40_prereg.md; 77_r40_result.md |

## §三 缺口誠實聲明

```
① 三支早期腳本之 data／log【stem 與腳本 basename 不一致】（非缺件）：
     01_r1_content_dof.py        → data/01_r1_content_dof.json
     02_r2_anomaly_lattice.py    → data/02_r2_anomaly_lattice.json
     03_r2_operator_inventory.py → data/03_r2_operator_inventory.json
   ⟹ 後果：以「stem 相等」核 producer 之審計器報 3 個假孤兒（`audit_m50.py` 首跑即如此）
   ⟹ 處置：不改名（改名會斷 docs 歷史引用與 log 之對照）；以本表作權威映射
② `m50lib.py` 無 data／log —— 係庫，非支（正確排除；其正確性由引用者之 A0 回歸閘保證）
③ `audit_m50.py` 寫 `audit/audit_report.json|txt` —— 不入 data／logs（非推導產物）
④ 本記錄【無】oneoff／probes 目錄：判別性探針（如 R40 之轉置作用診斷）已升為
   `audit_m50.py` 之閘與各支內之 gate，無殘留檔案
```

## §四 重建法（可機核，防假陽性）

```
· 抽取產物名【不可】用「引號包住檔名」之 regex（腳本多寫 data/ 相對路徑）⟹ 用 `data/([A-Za-z0-9_]+\.json)`
· docs 對應以【輪次 tag 精確匹配】（`r1` ≠ `r10`）；多輪共用 tag（`r1_r2`、`r4_r5`）按 parts 拆分
· 重建後須核：每一 canon 支皆有 (data, log, docs)；本表 41/41 通過（missing = 0）
```

## §五 更新節（2026-12-15 收尾；append-only，原 §二 41 列保留不動）

```
★ 原 §二 只列至 41 ⟹ 本節補列 42–60 共 19 支（§二 之計數【不改】；權威支數見 §五）。
★ 逐支三件（腳本 ↦ 產物 ↦ 文檔）由 scripts/61_audit_doc_coverage.py 之 C1/C3 機核。
```

| # | 腳本 | 產物 data | 文檔節 |
|:--|:--|:--|:--|
| 42 | `42_r41_z1_adjudication.py` | `42_r41_z1_adjudication.json` | 81_r41_result.md |
| 43 | `43_r42_trifold_branch.py` | `43_r42_trifold_branch.json` | 83_r42_result.md |
| 44 | `44_r43_sderive_nogo.py` | `44_r43_sderive_nogo.json` | 85_r43_result.md |
| 45 | `45_r44_commutator_cp.py` | `45_r44_commutator_cp.json` | 87_r44_result.md |
| 46 | `46_r45_two_flavon_potential.py` | `46_r45_two_flavon_potential.json` | 89_r45_result.md |
| 47 | `47_r46_number_provenance_audit.py` | `47_r46_number_provenance_audit.json` | 106_audit_8step.md; 91_r46_result.md |
| 48 | `48_r47_zm2_identity.py` | `48_r47_zm2_identity.json` | 93_r47_result.md |
| 49 | `49_r48_123_identity_and_176_withdrawal.py` | `49_r48_123_identity_and_176_withdrawal.json` | 106_audit_8step.md; 95_r48_result.md |
| 50 | `50_r49_v10_operator_identity_triage.py` | `50_r49_v10_operator_identity_triage.json` | 109_v10_operator_audit_verdict.md; 97_r49_result.md |
| 51 | `51_r51_pool_enumeration.py` | `51_r51_pool_enumeration.json` | 109_v10_operator_audit_verdict.md; 99_r51_result.md |
| 52 | `52_r52_phi_power_kill.py` | `52_r52_phi_power_kill.json` | 101_r52_result.md; 109_v10_operator_audit_verdict.md |
| 53 | `53_r53_dump_question_lines.py` | `53_r53_dump_question_lines.json` | 103_r53_result.md; 109_v10_operator_audit_verdict.md; 114_r56_alias_closure.md |
| 54 | `54_r53_question_refined.py` | `54_r53_question_refined.json` | 103_r53_result.md; 109_v10_operator_audit_verdict.md; 114_r56_alias_closure.md |
| 55 | `55_r50_dump_a_lines.py` | `55_r50_dump_a_lines.json` | 105_r50_result.md; 109_v10_operator_audit_verdict.md; 114_r56_alias_closure.md |
| 56 | `56_r50_a_asset_table.py` | `56_r50_a_asset_table.json` | 105_r50_result.md; 109_v10_operator_audit_verdict.md |
| 57 | `57_r54_residual_adjudication.py` | `57_r54_residual_adjudication.json` | 108_r54_result.md; 109_v10_operator_audit_verdict.md |
| 58 | `58_drift_and_link_audit.py` | `58_drift_and_link_audit.json` | 101_r52_result.md; 106_audit_8step.md; 111_audit_8step_round2.md; 114_r56_alias_closure.md |
| 59 | `59_r55_asset_information_accounting.py` | `59_r55_asset_information_accounting.json` | 113_r55_result.md |
| 60 | `60_r56_alias_stem_closure.py` | `60_r56_alias_stem_closure.json` | 114_r56_alias_closure.md |
| 61 | `61_audit_doc_coverage.py` | `61_audit_doc_coverage.json` | 111_audit_8step_round2.md §十二 |
| 62 | `62_r58_r42_axis_correction.py` | `62_r58_r42_axis_correction.json` | 117_r58_r42_axis_correction.md |
| 63 | `63_r59_handoff_verification.py` | `63_r59_handoff_verification.json` | 118_r59_handoff_round.md |
| 64 | `64_r60_handoff_receipts.py` | `64_r60_handoff_receipts.json` | 120_r60_handoff_receipts.md |
| 65 | `65_r62_m51_beta_recompute.py` | `65_r62_m51_beta_recompute.json` | 123_r62_five_inbound_receipts.md §一 |
| 66 | `66_r62_axis_labeling.py` | `66_r62_axis_labeling.json` | 124_r62_texture_map_dual_branch.md §二 |
| 67 | `67_r62_k2_invariant_count.py` | `67_r62_k2_invariant_count.json` | 125_r62_k2_invariant_count.md §二 |
| 68 | `68_r62_k2b_axis_stab_rank.py` | `68_r62_k2b_axis_stab_rank.json` | 126_r63_texture_equivariance_root_cause.md §二 |
| 69 | `69_r63_texture_equivariance_fix.py` | `69_r63_texture_equivariance_fix.json` | 126_r63_texture_equivariance_root_cause.md §二 |
| 70 | `70_r63_ak7_correct_basis.py` | `70_r63_ak7_correct_basis.json` | 127_r63_ak7_correct_basis.md §二 |
| 71 | `71_r63_zt1_branch_discriminator.py` | `71_r63_zt1_branch_discriminator.json` | 128_r63_zt1_branch_discriminator.md §一 |
| 72 | `72_r65_m51_m52_definitions.py` | `72_r65_m51_m52_definitions.json` | 130_r65_inbound_definitions_and_corrections.md §一 |
| 73 | `73_r66_basis_free_and_vw1.py` | `73_r66_basis_free_and_vw1.json` | 131_r66_basis_free_and_vw1.md §一 |
| 74 | `74_r67_axis_type_completeness.py` | `74_r67_axis_type_completeness.json` | 132_r67_axis_type_completeness.md §一 |
| 75 | `75_r68_zx1_potential_axis_selection.py` | `75_r68_zx1_potential_axis_selection.json` | 133_r68_zx1_potential_axis_selection.md §一 |
| 76 | `76_r69_zy1_radial_modulus_and_axis_forced.py` | `76_r69_zy1_radial_modulus_and_axis_forced.json` | 134_r69_zy1_radial_modulus_and_axis_forced.md §一 |
| 77 | `77_r70_zz1_sixth_order_robustness.py` | `77_r70_zz1_sixth_order_robustness.json` | 135_r70_zz1_sixth_order_robustness.md §一 |
| 78 | `78_r71_za1_odd_term_origin_nogo.py` | `78_r71_za1_odd_term_origin_nogo.json` | 136_r71_za1_odd_term_no_go.md §一 |
| 79 | `79_r74_bc_z2_vs_multiplicity_z2.py` | `79_r74_bc_z2_vs_multiplicity_z2.json` | 139_r74_bc_z2_vs_multiplicity_z2.md §一 |
| 80 | `80_r75_v4_family_dimension.py` | `80_r75_v4_family_dimension.json` | 140_r75_zb1_closed_v4_family_dim.md §一 |
| 81 | `81_r76_zy2_complex_ring_axis_failure.py` | `81_r76_zy2_complex_ring_axis_failure.json` | 141_r76_zy2_complex_axis_failure.md §一 |
| 82 | `82_r77_zy3_single_field_cannot_force.py` | `82_r77_zy3_single_field_cannot_force.json` | 142_r77_zy3_verdict.md §一 |
| 83 | `83_r78_zy4_dim_vs_rank_identity.py` | `83_r78_zy4_dim_vs_rank_identity.json` | 143_r78_zy4_identity.md §一 |
| 84 | `84_r79_zy5_identity_closed_form.py` | `84_r79_zy5_identity_closed_form.json` | 144_r79_zy5_closed_form.md §一 |
| 85 | `85_r80_complex_two_flavon_potential.py` | `85_r80_complex_two_flavon_potential.json` | 145_r80_complex_two_flavon_potential.md §一 |
| 86 | `86_r81_single_flavon_complex_vacuum_class.py` | `86_r81_single_flavon_complex_vacuum_class.json` | 146_r81_vacuum_class_and_ck3.md §一 |
| 87 | `87_r81_ck3_potential_texture_interface.py` | `87_r81_ck3_potential_texture_interface.json` | 146_r81_vacuum_class_and_ck3.md §二 |
| 88 | `88_r82_zy6_stab2_region.py` | `88_r82_zy6_stab2_region.json` | 147_r82_zy6_stab2_region.md §一 |
| 89 | `89_r83_q7_reopen_eh_loophole.py` | `89_r83_q7_reopen_eh_loophole.json` | 148_r83_q7_reopen_eh_loophole.md §一 |
| 90 | `90_r84_qr1_xi_fixed_or_cw.py` | `90_r84_qr1_xi_fixed_or_cw.json` | 149_r84_qr1_xi_fixed_or_cw.md §一 |
| 91 | `91_r85_two_z2_comparison.py` | `91_r85_two_z2_comparison.json` | 150_r85_two_z2_comparison.md §一 |
| 92 | `92_r86_summary_table.py` | `92_r86_summary_table.json` | 151_r86_summary_table.md §一 |
| 93 | `93_r87_zw1_basis_annotation.py` | `93_r87_zw1_basis_annotation.json` | 152_r87_zw1_basis_annotation.md §一 |
| 94 | `94_r88_dk4_discriminant_recompute.py` | `94_r88_dk4_discriminant_recompute.json` | 153_r88_dk4_discriminant_recompute.md §一 |
| 95 | `95_r89_dw1_p_stab_class.py` | `95_r89_dw1_p_stab_class.json` | 154_r89_dw1_p_stab_class.md §一 |
| 96 | `96_r90_dv1_hsphere_vacuum_class.py` | `96_r90_dv1_hsphere_vacuum_class.json` | 155_r90_dv1_hsphere_vacuum_class.md §一 |
| 97 | `97_r91_bk2_no_z2_criteria.py` | `97_r91_bk2_no_z2_criteria.json` | 156_r91_bk2_no_z2_criteria.md §一 |
| 98 | `98_r92_zk2_m64_receipt.py` | `98_r92_zk2_m64_receipt.json` | 157_r92_zk2_m64_receipt.md §一 |
| 99 | `99_r93_m64_r35_adjudication.py` | `99_r93_m64_r35_adjudication.json` | 158_r93_m64_r35_adjudication.md §二 |
| 100 | `100_r94_m65_r17_receipt.py` | `100_r94_m65_r17_receipt.json` | 159_r94_m65_r17_receipt.md §二 |
| 101 | `101_r95_m65_r18_rc_permanent.py` | `101_r95_m65_r18_rc_permanent.json` | 160_r95_m65_r18_rc_permanent.md §一 |
