#!/bin/bash
# M32 全鏈重跑（六支腳本依序；記錄 exit code；輸出一律覆寫 logs/NN.log）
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
for script in scripts/00_reproduction_gate.py \
              scripts/01_exact_dim_span.py \
              scripts/02_structural_identity.py \
              scripts/03_object_identification.py \
              scripts/04_monotone_recheck.py \
              scripts/05_provenance_scan.py; do
  tag=$(basename "$script" .py)
  $PY "$script" > "logs/${tag%%_*}.log" 2>&1
  rc=$?
  gates=$(grep -c '^  \[PASS\] G' "logs/${tag%%_*}.log")
  fails=$(grep -c '^  \[FAIL\]' "logs/${tag%%_*}.log")
  echo "$tag  EXIT=$rc  PASS=$gates  FAIL=$fails" >> "$out"
  [ "$rc" -ne 0 ] && fail=1
done
echo "# chain_fail=$fail" >> "$out"
cat "$out"
exit "$fail"
