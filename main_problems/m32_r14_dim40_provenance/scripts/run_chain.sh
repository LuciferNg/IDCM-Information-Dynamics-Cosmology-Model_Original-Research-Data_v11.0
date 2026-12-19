#!/bin/bash
# M32 全鏈重跑（十一支腳本依序；記錄 exit code；輸出一律覆寫 logs/NN.log）
set -u
cd "$(dirname "$0")/.." || exit 1
export PYTHONDONTWRITEBYTECODE=1
PY=/usr/bin/python3
out=logs/_chain_rerun.txt
{
  echo "# M32 全鏈重跑 $(date -Iseconds)"
  echo "# interpreter: $($PY -VV 2>&1 | head -1)"
} > "$out"
fail=0
run() {                      # run <log名> <script> [args...]
  local logname="$1"; shift
  local script="$1"; shift
  $PY "$script" "$@" > "logs/${logname}.log" 2>&1
  local rc=$?
  local gates fails
  gates=$(grep -c '^  \[PASS\]' "logs/${logname}.log")
  fails=$(grep -c '^  \[FAIL\]' "logs/${logname}.log")
  echo "$logname  EXIT=$rc  PASS=$gates  FAIL=$fails" >> "$out"
  [ "$rc" -ne 0 ] && fail=1
}
run 00 scripts/00_reproduction_gate.py
run 01 scripts/01_exact_dim_span.py
run 02 scripts/02_structural_identity.py
run 03 scripts/03_object_identification.py
run 04 scripts/04_monotone_recheck.py
run 05 scripts/05_provenance_scan.py
run 06 scripts/06_offset_machine_reproduction.py 45 60 88 90 176 180
run 07A scripts/07A_structural_predictors.py
run 08 scripts/08_blind_test.py
run 09 scripts/09_rank_analysis.py
run 10 scripts/10_czero_extension.py
run 12 scripts/12_eq_collision_count.py
run 13 scripts/13_coincidence_anatomy.py
run 14 scripts/14_relation_density.py
run 15 scripts/15_merge_relation_decomposition.py
run 16 scripts/16_merge_type_law.py
run 17 scripts/17_mutual_containment.py
run 18 scripts/18_partner_containment.py
run 19 scripts/19_convention_dependence.py
run 20 scripts/20_value_set_and_true_merges.py
run 21 scripts/21_full_valueset_delta.py
run 22 scripts/22_parity_law_blind.py
run 23 scripts/23_channel_attribution.py
run 24 scripts/24_involution_merges.py
run 25 scripts/25_six_term_density.py
run 26 scripts/26_argmin_structure_recon.py
run 27 scripts/27_support_bound.py
run 28 scripts/28_five_squares.py
run 29 scripts/29_cosine_identity.py
run 30 scripts/30_exact_zero_test.py
run 31 scripts/31_trace_condition.py
run 32 scripts/32_criterion_A.py
run 33 scripts/33_lemma_check.py
run 34 scripts/34_offset_patterns.py
run 35 scripts/35_c2_clique.py
run 36 scripts/36_r2_blocks.py
run 37 scripts/37_index_invariants.py
run 38 scripts/38_galois_covariance.py
run 39 scripts/39_delta_min_scaling.py
run 40 scripts/40_random_null.py
run 41 scripts/41_mx7_asymptotics.py
run 42 scripts/42_regime_split.py
run 43 scripts/43_scaling2d.py
run 44 scripts/44_scaling_blind.py
run 45 scripts/45_kappa_bridge.py
run 46 scripts/46_odd_m_blind.py
run 47 scripts/47_poisson_local.py
run 48 scripts/48_density_exponent.py
run 49 scripts/49_density_wide.py
run 50 scripts/50_family_density.py
run 51 scripts/51_rigidity_scatter.py
run 52 scripts/52_shape_universality.py
run 53 scripts/53_residual_shape.py
run 55 scripts/55_exponential_model.py
run 56 scripts/56_fixed_window.py
run 57 scripts/57_identifiability.py
run 58 scripts/58_beta_curve.py
run 59 scripts/59_pooled_fit.py
run 60 scripts/60_cq1_bootstrap.py
run 61 scripts/61_tail_mixture.py
run 62 scripts/62_cs1_bootstrap.py
run 63 scripts/63_ct1_fisher.py
run 64 scripts/64_cu1a_inhomog.py
run 65 scripts/65_cu1b_slope.py
run 66 scripts/66_cu1c_number_variance.py
run 67 scripts/67_cu1c_v2_distinct.py
run 68 scripts/68_cu1d_ratio.py
run 69 scripts/69_cu1e_unfolded.py
run 70 scripts/70_cu1f_stratified.py
run 71 scripts/71_cu1g_scaling.py
run 72 scripts/72_cu2_scale.py
run 73 scripts/73_cu2b_oos.py
run 74 scripts/74_cu3_order.py
run 75 scripts/75_cu3b_gap.py
run 76 scripts/76_cu4_gap_accept.py
run 77 scripts/77_cu4b_shape_ci.py
run 78 scripts/78_cu4c_r2r1.py
run 79 scripts/79_cu5_gap_amplify.py
run 80 scripts/80_cu5b_null_rep.py
run 81 scripts/81_cu6_per_n.py
run 82 scripts/82_cu6b_null_fixed.py
run 83 scripts/83_cu6c_joint.py
run 84 scripts/84_cu6d_obsmin_check.py
run 85 scripts/85_cu6e_gtail.py
run 86 scripts/86_cu7_decomp.py
run 87 scripts/87_cu7b_decomp.py
run 88 scripts/88_cu8_max_mode.py
run 89 scripts/89_theorems.py
run 90 scripts/90_cu10_reach.py
run 91 scripts/91_cu10b_odd.py
run 92 scripts/92_cu11_bounds.py
run 93 scripts/93_cu12_profile.py
run 94 scripts/94_cu12b_half.py
/usr/bin/python3 scripts/normalise_canonical.py > logs/_normalise.out 2>&1
run 54 scripts/54_audit_verify.py
echo "# chain_fail=$fail" >> "$out"
cat "$out"
exit "$fail"
