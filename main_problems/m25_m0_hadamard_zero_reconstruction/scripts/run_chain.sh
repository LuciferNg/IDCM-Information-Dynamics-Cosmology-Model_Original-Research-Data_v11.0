#!/usr/bin/env bash
# M25 全鏈 driver。默認 dry-run；--run 才執行。
# 次序：00 → 01 → 02 → 03 → 04 → 05 → 06 → 08 → 07（審計最後，覆蓋全部產物）
# 每支之 stdout/stderr 寫入 logs/<name>.txt（單一 writer：本 driver 不另寫 data/run_*.log）
set -u
cd "$(dirname "$0")/.." || exit 1        # 記錄根目錄
CHAIN=(
  scripts/00_reproduction_gate.py
  scripts/01_zero_object.py
  scripts/02_moment_ladder.py
  scripts/03_forced_points.py
  scripts/04_scale_theorem.py
  scripts/05_audit_independent.py
  scripts/06_doc_crosscheck.py
  scripts/08_inbound_handoff_recompute.py
  scripts/09_m1_delta_co_propagation.py
  scripts/10_m0_category_impossibility.py
  scripts/11_inverse_taylor_stability.py
  scripts/12_chebyshev_square_factorisation.py
  scripts/13_reflection_parity_factorisation.py
  scripts/14_o38_anchor_alignment.py
  scripts/15_sector_moment_closed_form.py
  scripts/07_audit_verify.py
)
PY=/usr/bin/python3
[ -x "$PY" ] || PY=python3
if [ "${1:-}" != "--run" ]; then
  echo "DRY-RUN (pass --run to execute). Chain:"
  for f in "${CHAIN[@]}"; do echo "  $f"; done
  exit 0
fi
fail=0
for f in "${CHAIN[@]}"; do
  base=$(basename "$f" .py)
  echo "=== $base"
  PYTHONDONTWRITEBYTECODE=1 "$PY" -u "$f" > "logs/${base}.txt" 2>&1
  rc=$?
  line=$(grep -o 'RESULT: [0-9]*/[0-9]* PASS  (FAIL=[0-9]*)' "logs/${base}.txt" | tail -1)
  echo "    EXIT=$rc  ${line:-<no RESULT line>}"
  [ "$rc" -ne 0 ] && fail=$((fail+1))
done
echo "---- chain done, failures=$fail"
exit "$fail"
