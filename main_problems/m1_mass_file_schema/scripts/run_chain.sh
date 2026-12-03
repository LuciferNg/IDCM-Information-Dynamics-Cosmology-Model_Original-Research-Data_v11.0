#!/usr/bin/env bash
# M1 推導鏈 driver
#   用法： ./scripts/run_chain.sh              # dry-run（只列步驟）
#          ./scripts/run_chain.sh --run        # 逐支執行（不含 L1 雙跑）
#          ./scripts/run_chain.sh --run --full # 含 L1（每支兩跑、byte-identical 閘）
set -u
cd "$(dirname "$0")/.." || exit 1
export PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
PY=/usr/bin/python3
STEPS=(
  "l1_reproducibility.py"
  "00_layer_perturbation.py"
  "01_multiplicity_engine.py"
  "02_mc_null.py"
  "03_canonical_form.py"
  "04_three_chain_presets.py"
  "06_multiquantum.py"
  "07_downstream_propagation.py"
  "08_handoff_adjudication.py"
  "11_residual_push.py"
  "12_reference_values.py"
  "13_residual_push2.py"
  "14_coverage_tail.py"
  "15_nq_capacity.py"
  "09_canon_table.py"
  "10_doc_index.py"
  "l2_independent_verify.py"
  "l3_doc_crosscheck.py"
  "05_doc_consistency.py"
  "audit_chain.py"
)
RUN=0; FULL=0
for a in "$@"; do
  [ "$a" = "--run" ] && RUN=1
  [ "$a" = "--full" ] && FULL=1
done
mkdir -p data
for s in "${STEPS[@]}"; do
  if [ "$s" = "l1_reproducibility.py" ] && [ "$FULL" -eq 0 ]; then
    [ "$RUN" -eq 0 ] && echo "[dry-run] $PY scripts/$s  （--full 才跑）"
    continue
  fi
  if [ "$RUN" -eq 0 ]; then
    echo "[dry-run] $PY scripts/$s"
  else
    log="data/run_${s%.py}.log"
    echo "[run] scripts/$s -> $log"
    "$PY" "scripts/$s" > "$log" 2>&1
    rc=$?
    echo "      exit=$rc"
    [ $rc -ne 0 ] && { echo "CHAIN STOPPED at $s"; exit $rc; }
  fi
done
[ "$RUN" -eq 0 ] && echo "[dry-run] 完（用 --run 真跑；--full 加 L1）"
exit 0
