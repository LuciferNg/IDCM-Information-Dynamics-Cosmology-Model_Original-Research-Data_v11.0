#!/bin/bash
# M30 全鏈 driver —— 預設 dry-run；`--run` 才執行。
# 用法：bash scripts/run_chain.sh [--run]
set -u
cd "$(dirname "$0")/.." || exit 1
export PYTHONDONTWRITEBYTECODE=1
PY=/usr/bin/python3
SCRIPTS=(
  00_reproduction_gate.py
  01_route_transcription.py
  02_route_A_operator_identity.py
  03_route_D_time_anchor.py
  04_route_C_vacuum_bridge.py
  05_dof_purity_audit.py
  07_robustness_multiplier.py
  08_L2_independent_verifier.py
  06_verdict_assembly.py
  09_L3_doc_crosscheck.py
  10_cross_record_absorption.py
  11_defect_anchor_record.py
)

if [ "${1:-}" != "--run" ]; then
  echo "DRY-RUN：將依序執行 ${#SCRIPTS[@]} 支腳本（次序：00→05→07→08→06→09）"
  for s in "${SCRIPTS[@]}"; do echo "  $PY scripts/$s > logs/${s%%_*}.log"; done
  echo "加 --run 才真正執行。"
  exit 0
fi

mkdir -p logs data
fail=0
for s in "${SCRIPTS[@]}"; do
  tag="${s%%_*}"
  echo "── scripts/$s"
  $PY "scripts/$s" > "logs/${tag}.log" 2>&1
  rc=$?
  tail -1 "logs/${tag}.log"
  if [ $rc -ne 0 ]; then echo "  ⟹ EXIT=$rc"; fail=1; fi
done
echo "== M30 全鏈：$([ $fail -eq 0 ] && echo '全綠' || echo '有 FAIL') =="
exit $fail
