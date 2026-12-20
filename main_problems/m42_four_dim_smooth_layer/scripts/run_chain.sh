#!/bin/bash
# M42 run_chain.sh — 全鏈驅動（預設 dry-run；加 --run 實跑並寫 data/run_*.log）
set -u
cd "$(dirname "$0")/.." || exit 1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1

DRY=1
[ "${1:-}" = "--run" ] && DRY=0

fail=0
run () {
  log="$1"; shift
  if [ "$DRY" -eq 1 ]; then
    echo "[dry] $*  ->  data/$log"
    return 0
  fi
  echo "=== $* ==="
  /usr/bin/python3 "$@" 2>&1 | tee "data/$log"
  rc=${PIPESTATUS[0]}
  if [ "$rc" -ne 0 ]; then
    echo "!! FAIL rc=$rc : $*"
    fail=1
  fi
}

run run_01.log scripts/01_constants_exact.py
run run_02.log scripts/02_signed_pair_sector.py
run run_03.log scripts/03_signed_pair_field.py
run run_04.log scripts/04_route_scan.py
run run_05.log scripts/05_gap_chain_ledger.py
run run_06.log scripts/06_audit_verify.py

if [ "$DRY" -eq 1 ]; then
  echo "[dry] 6 scripts listed (05 前為產出鏈，06 為審計終點)"
else
  echo "chain done, fail=$fail"
fi
exit $fail