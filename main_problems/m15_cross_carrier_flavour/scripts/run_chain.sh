#!/bin/bash
# M15 全鏈 driver —— 依序跑 L1（01–05、07–28）→ L2 → L3 → audit（06）
# 用法：bash scripts/run_chain.sh
set -u
cd "$(dirname "$0")/.." || exit 1
export PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
PY=/usr/bin/python3
RC=0

run() {  # run <script> <log>
  echo "== $1 -> data/$2"
  $PY "scripts/$1" > "data/$2" 2>&1 || { echo "   FAIL rc=$?"; RC=1; }
}

run 01_label_theorems.py            run_01_label_theorems.log
run 02_a5_harmonic_multiplicity.py  run_02_a5_harmonic.log
run 03_count_census.py              run_03_count_census.log
run 04_adic_map_nogo.py             run_04_adic_map.log
run 05_cy3_generation_count.py      run_05_cy3.log
run 07_h11_minus_M_candidate.py     run_07_h11_M.log
run 08_ngen_equals_B_minus_1.py     run_08_ngen_B1.log
run 09_tenc_c_downgrade_audit.py    run_09_downgrade.log
run 10_ngen_provenance_scan.py      run_10_provenance.log
run 11_gate_count_candidate.py      run_11_gate_count.log
run 12_gate_budget_identity.py      run_12_budget.log
run 13_remaining_four.py            run_13_remaining.log
run 14_residual_push.py             run_14_residual.log
run 15_forced_recompute.py          run_15_forced_recompute.log
run 16_zero_mode_arbitration.py     run_16_zero_mode.log
run 17_minus_one_derivation.py      run_17_minus_one.log
run 18_q2_provenance_recheck.py     run_18_q2_recheck.log
run 19_handoff_m14_ids_and_z3.py    run_19_m14_ids.log
run 20_r2_composite_mods_push.py    run_20_r2_push.log
run 21_upstream_identity_reconcile.py  run_21_reconcile.log
run 22_capacity_vs_energy.py       run_22_capacity.log
run 23_capacity_saturation.py      run_23_saturation.log
run 24_abelian_branch_group.py     run_24_abelian.log
run 25_a5_sixty_uniqueness.py      run_25_a5.log
run 26_generation_count_family.py run_26_family.log
run 27_ktree_registration.py    run_27_ktree.log
run 28_budget_level_structure.py run_28_budget.log
run 29_measure_and_eta_circularity.py run_29_measure_eta.log
run 30_phi_grading_sqrt5.py      run_30_phi.log
run 31_norm_class_carrier_scan.py run_31_norms.log
run 32_a5_invariant_degrees.py  run_32_a5.log
run 33_bits_and_grading_nogo.py run_33_bits.log
run 34_a5_orbital_adjacency_family.py run_34_a5orb.log
run 35_kfree_reconstruction_scan.py run_35_kfree.log
run 36_r4_alias_closure.py run_36_r4.log
run 37_m61_r7_equivalence.py run_37_m61r7.log
run 38_three_term_convention.py run_38_three_term.log
run l2_independent_verify.py        run_l2_independent_verify.log
run l3_doc_crosscheck.py            run_l3_doc_crosscheck.log

echo "== 06_audit_verify.py（不入 L1；自行兩跑各 L1）"
$PY scripts/06_audit_verify.py > data/run_06_audit_verify.log 2>&1 || { echo "   FAIL rc=$?"; RC=1; }
$PY scripts/06_audit_verify.py > data/_audit_run2.log 2>&1
if cmp -s data/run_06_audit_verify.log data/_audit_run2.log; then
  echo "   審計自跑兩次 byte-identical"
else
  echo "   審計自跑兩次唔一致"; RC=1
fi
rm -f data/_audit_run2.log
tail -4 data/run_06_audit_verify.log

echo "== done rc=$RC"
exit $RC