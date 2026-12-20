#!/usr/bin/env bash
# M38 全鏈 driver（idcm-audit-verify §3.1 ⑥）
# 用法：bash scripts/run_chain.sh [--dry]
# 任何一步非 0 ⟹ 整體 exit 1（唔會靜靜跳過）
set -uo pipefail

export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1

PY=/usr/bin/python3
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT" || exit 2

DRY=0
[ "${1:-}" = "--dry" ] && DRY=1
FAIL=0

run() {   # run <logfile> <script>
  local log="$1" script="$2"
  if [ "$DRY" = "1" ]; then
    echo "[dry] $PY scripts/$script > $log"
    return 0
  fi
  printf '=== %s ===\n' "$script"
  if timeout 600 "$PY" "scripts/$script" > "$log" 2>&1; then
    grep -E '^RESULT|^[0-9]+/[0-9]+ PASS' "$log" || echo "  (no RESULT line)"
  else
    echo "  ✗ FAIL: $script（見 $log）"
    FAIL=1
  fi
}

run logs/01.txt 01_reproduction_gate.py
run logs/02.txt 02_field_closure.py
run logs/03.txt 03_layer_gates.py
run logs/04.txt 04_naming_cost.py
run logs/05.txt 05_followup_probes.py
run logs/07.txt 07_singlesource_closure.py
run logs/08.txt 08_criterion_robustness.py
run logs/09.txt 09_power_limit.py
run logs/10.txt 10_residual_register.py
run logs/11.txt 11_k_not_invariant.py
run logs/12.txt 12_bits_provenance.py
run logs/13.txt 13_rb1_verify.py
run logs/14.txt 14_scope_and_height.py

run logs/l2.txt l2_independent_verify.py
run logs/l3.txt l3_doc_crosscheck.py

if [ "$DRY" = "1" ]; then
  echo "[dry] $PY scripts/06_audit_verify.py"
  exit 0
fi

printf '=== %s ===\n' "06_audit_verify.py"
timeout 900 "$PY" scripts/06_audit_verify.py 2>&1 | tee logs/06.txt | tail -20
if [ "${PIPESTATUS[0]}" -ne 0 ]; then
  FAIL=1
fi

if [ "$FAIL" -ne 0 ]; then
  echo "CHAIN FAIL"
  exit 1
fi
echo "CHAIN OK"