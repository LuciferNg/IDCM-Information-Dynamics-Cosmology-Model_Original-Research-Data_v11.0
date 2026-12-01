#!/bin/bash
# M2 全鏈 driver：L1 → L2 → L3 → audit（預設 dry-run 只列；--run 才執行）
# 每行格式: run <out-log> <script>
set -u
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
cd "$(dirname "$0")/.." || exit 1
PY=/usr/bin/python3
DRY=1
[ "${1:-}" = "--run" ] && DRY=0

while read -r _ out script; do
  [ -z "${script:-}" ] && continue
  if [ "$DRY" = "1" ]; then
    echo "run $out $script"
  else
    if "$PY" "$script" > "$out" 2>&1; then
      printf 'PASS %-42s → %s\n' "$script" "$out"
    else
      printf 'FAIL %-42s → %s\n' "$script" "$out"; FAILED=1
    fi
  fi
done <<'LIST'
run data/log_01.txt scripts/01_ledger_exact.py
run data/log_02.txt scripts/02_exchange_operator.py
run data/log_03.txt scripts/03_null_rigidity.py
run data/log_04.txt scripts/04_uniqueness_scaleblind.py
run data/log_05.txt scripts/05_beat_duality.py
run data/log_06.txt scripts/06_rate_bound.py
run data/log_07.txt scripts/07_phase_slip_link.py
run data/log_08.txt scripts/08_p4_c2_position.py
run data/log_09.txt scripts/09_p3_frozen_split.py
run data/log_10.txt scripts/10_p_family_completeness.py
run data/log_11.txt scripts/11_domain_and_literal_reading.py
run data/log_12.txt scripts/12_operator_form_and_orbit_doubling.py
run data/log_13.txt scripts/13_all_mask_exclusion_theorem.py
run data/log_14.txt scripts/14_cross_record_registry.py
run data/log_15.txt scripts/15_weakest_violation_mim.py
run data/log_16.txt scripts/16_m7_receipt_20261201.py
run data/log_17.txt scripts/17_ob1_p_single_count_nogo.py
run data/log_18.txt scripts/18_second_moment_closed_form.py
run data/log_19.txt scripts/19_oa1prime_103_verdict.py
run data/log_20.txt scripts/20_ob1b_mixing_superselection.py
run data/log_21.txt scripts/21_sigma45_reachable.py
LIST

for step in "data/log_l1.txt audit/l1_run.py" "data/log_l2.txt audit/l2_recompute.py" \
            "data/log_l3.txt audit/l3_docs.py" "data/log_audit.txt audit/audit.py"; do
  set -- $step
  if [ "$DRY" = "1" ]; then
    echo "run $1 $2"
  else
    if "$PY" "$2" > "$1" 2>&1; then printf 'PASS %-42s → %s\n' "$2" "$1"
    else printf 'FAIL %-42s → %s\n' "$2" "$1"; FAILED=1; fi
  fi
done

[ "$DRY" = "1" ] && exit 0
echo "---- 四數 ----"
grep -E '^L1 ' data/log_l1.txt || true
grep -E '^L2 keys' data/log_l2.txt || true
grep -E '^L3 ' data/log_l3.txt || true
grep -E '^audit ' data/log_audit.txt || true
exit "${FAILED:-0}"