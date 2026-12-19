#!/usr/bin/env bash
# M22 driver — 全鏈重跑（依序；任何一支非 0 即停）
set -u
cd "$(dirname "$0")"
export PYTHONDONTWRITEBYTECODE=1
PY=/usr/bin/python3
fail=0
for s in scripts/00_reproduction_gate.py scripts/01_a5_invariants.py \
         scripts/02_amplitude_nogo.py scripts/03_comb_field_stats.py \
         scripts/04_null_and_sensitivity.py scripts/05_chirality.py \
         scripts/07_mr0_carrier.py scripts/08_mr1_partition.py \
         scripts/09_mr2_chirality_test.py scripts/10_mr3_lcdm_baseline.py \
         scripts/11_mr0_r7.py scripts/12_mr1_equivariance.py scripts/13_shape_invariants.py scripts/14_shape_invariants_r10.py scripts/15_r11_covariance_and_density.py scripts/16_r12_regime_b.py scripts/17_r13_estimator_robustness.py scripts/18_r14_end_to_end.py scripts/19_r15_frame_freedom.py scripts/20_r16_kappa4_L_odd.py scripts/21_m21_adjudication_check.py scripts/22_ab4_bits_bound.py scripts/23_hs5_kappa3_42_59.py scripts/24_nr2_kappa5_odd.py scripts/25_hs6_exact_basis.py scripts/26_kappa3_to_58.py scripts/27_t3_final.py scripts/28_kappa3_discrepancy.py scripts/29_kappa3_spec_example.py scripts/30_cross_record_quotes.py scripts/31_multiplicity_staircase.py scripts/32_semigroup_support.py scripts/33_kappa4_power_z4.py scripts/34_t4_nogo_check.py; do
  echo "=== $s ==="
  $PY "$s" > "data/$(basename "${s%.py}").log" 2>&1
  rc=$?
  tail -1 "data/$(basename "${s%.py}").log"
  echo "rc=$rc"
  [ $rc -ne 0 ] && fail=1 && break
done
echo "CHAIN_EXIT=$fail"
exit $fail
