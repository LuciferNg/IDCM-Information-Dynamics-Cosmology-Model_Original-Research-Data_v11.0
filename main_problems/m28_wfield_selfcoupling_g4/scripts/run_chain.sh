#!/usr/bin/env bash
# M28 run_chain.sh — L1→L2→L3→audit 全鏈驅動（預設 dry-run；--go 才執行）
# 用法： bash scripts/run_chain.sh          # 只印計劃
#        bash scripts/run_chain.sh --go     # 實跑，任一 FAIL 傳播 exit 1
set -u
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1
cd "$(dirname "$0")/.." || exit 1
PY=/usr/bin/python3
GO=0
[ "${1:-}" = "--go" ] && GO=1
FAILED=0

run() {  # run <log> <script>
  local log="$1" script="$2"
  if [ "$GO" = "0" ]; then
    echo "  [dry-run] $PY $script  > $log"
    return 0
  fi
  echo "== $script"
  $PY "$script" > "$log" 2>&1 || { echo "   ✗ FAIL ($script) → 見 $log"; FAILED=1; }
  tail -1 "$log" | sed 's/^/   /'
}

run data/run_00_repro_gate.log          scripts/00_repro_gate.py
run data/run_01_mdelta_provenance.log   scripts/01_mdelta_provenance.py
run data/run_02_amplitude_sigma.log     scripts/02_amplitude_sigma.py
run data/run_03_channels.log            scripts/03_channels.py
run data/run_04_b2_branch.log           scripts/04_b2_branch.py
run data/run_05_final_audit.log         scripts/05_final_audit.py
run data/run_07_sector_twist.log        scripts/07_sector_twist.py
run data/run_08_p8_population.log       scripts/08_p8_population.py
run data/run_09_wall_tension.log        scripts/09_wall_tension.py
run data/run_10_p5_uniqueness.log       scripts/10_p5_uniqueness.py
run data/run_11_string_tension.log      scripts/11_string_tension.py
run data/run_12_p11_slip_rate.log       scripts/12_p11_slip_rate.py
run data/run_13_residual_adjudication.log scripts/13_residual_adjudication.py
run data/run_14_layer_rederivation.log  scripts/14_layer_rederivation.py
run data/run_15_threshold_degeneracy.log scripts/15_threshold_degeneracy.py
run data/run_16_ban_audit.log           scripts/16_ban_audit.py
run data/run_l2.log                     scripts/l2_independent_verify.py
run data/run_l3.log                     scripts/l3_doc_crosscheck.py
run data/run_06_audit.log               scripts/06_audit_verify.py

[ "$GO" = "0" ] && echo "(dry-run 完；加 --go 執行)"
[ "$FAILED" = "0" ] || exit 1
exit 0
