#!/usr/bin/env bash
# M3 全鏈 driver：L1（30 支）→ L2 → L3 → audit 20（A1–A17）
# 用法：bash scripts/run_chain.sh [--run]   （預設 dry-run）
set -u
cd "$(dirname "$0")/.."
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
PY=/usr/bin/python3
DO=${1:-}

run() {  # run <outfile> <script>
  if [ "$DO" = "--run" ]; then
    echo "== $2 -> data/$1"
    $PY "scripts/$2" > "data/$1" 2>&1 || { echo "FAIL $2"; exit 1; }
  else
    echo "run $1 <- $2"
  fi
}

run 01_round1.out 01_round1_spectral_identities.py
run 02_round2.out 02_round2_g3_assignment.py
run 03_round3.out 03_round3_r3_operatorization.py
run 04_round4.out 04_round4_oplus_legitimacy.py
run 05_round5.out 05_round5_chain_length_origin.py
run 06_round6.out 06_round6_f2_onedim.py
run 07_round7.out 07_round7_single_component.py
run 08_round8.out 08_round8_correction_k.py
run 09_round9.out 09_round9_gamma1_identity.py
run 10_round10.out 10_round10_omega_b_fork.py
run 11_round11.out 11_round11_g3_fork.py
run 12_round12.out 12_round12_g3a_p4.py
run 13_round13.out 13_round13_index_audit.py
run 14_round14.out 14_round14_r5_mc_null.py
run 15_round15.out 15_round15_r1_gate_identity.py
run 16_round16.out 16_round16_a3_scale_invariance.py
run 17_round17.out 17_round17_pythagoras_audit.py
run 19_round19.out 19_round19_m16_handoff.py
run 20_round20.out 20_round20_upstream_reframe.py
run 21_round21.out 21_round21_handoff_verify.py
run 22_round22.out 22_round22_residual_push.py
run 23_round23.out 23_round23_residual_final.py
run 24_round24.out 24_round24_joint_likelihood.py
run 25_round25.out 25_round25_handoff_projection.py
run 26_round26.out 26_round26_m16_m61_handoff.py
run 27_round27.out 27_round27_r9_three_layer.py
run 28_round28.out 28_round28_m61_uz1_cubic.py
run 29_round29.out 29_round29_m61_uz3_split.py
run 30_round30.out 30_round30_r2_decomposition.py
run 31_round31.out 31_round31_r7_o163_chi2.py

if [ "$DO" = "--run" ]; then
  echo "== L2"; $PY scripts/l2_independent_verify.py > data/run_l2_independent_verify.log 2>&1 || exit 1
  echo "== L3"; $PY scripts/l3_doc_crosscheck.py > data/run_l3_doc_crosscheck.log 2>&1 || exit 1
  echo "== audit"; $PY scripts/18_audit_verify.py > data/run_18_audit_verify.log 2>&1 || exit 1
  tail -2 data/run_18_audit_verify.log
else
  echo "run l2 <- l2_independent_verify.py"
  echo "run l3 <- l3_doc_crosscheck.py"
  echo "run audit <- 18_audit_verify.py"
fi