#!/bin/bash
# M29 收尾重跑鏈（2026-12-03）：補 own_checks + 03 本地 json；判據一字不改
set -u
cd "$(dirname "$0")/../.." || exit 1
export PYTHONDONTWRITEBYTECODE=1
PY=/usr/bin/python3
run() {  # run <logstem> <cmd...>
  local stem="$1"; shift
  local t0=$(date +%s)
  "$@" > "data/${stem}.log" 2> "data/${stem}.err"
  local rc=$?
  echo "[$(date '+%H:%M')] ${stem} rc=${rc} $(( $(date +%s) - t0 ))s" >> data/rerun_chain.progress
  return $rc
}

: > data/rerun_chain.progress
run 00_reproduction_gate $PY scripts/00_reproduction_gate.py
run 01_r1_small_case    $PY scripts/01_r1_small_case.py
run 05_resume_gate      $PY scripts/05_resume_gate.py
run 03_combine_runA     $PY scripts/03_combine_compare.py runA
run 03_combine_runA2    $PY scripts/03_combine_compare.py runA2
run 03_combine_runA_vs_runA2 $PY scripts/03_combine_compare.py runA runA2
run 06_audit_runA       $PY scripts/06_audit_independent.py runA
run 06_audit_runA2      $PY scripts/06_audit_independent.py runA2
run 04_q3_tail_runA     $PY scripts/04_q3_tail_compare.py runA
run 04_q3_tail_runA2    $PY scripts/04_q3_tail_compare.py runA2
echo "CHAIN_DONE $(date '+%F %H:%M')" >> data/rerun_chain.progress