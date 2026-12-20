#!/usr/bin/env bash
# M41 driver — 全鏈 L1（01–14 計算｜16 輸入暴露）＋ 尾閘 15 審計
#   dry-run（預設）：bash scripts/run_chain.sh
#   真跑：          RUN=1 bash scripts/run_chain.sh
# 鎖 BLAS 線程（WSL 多線程互搶會 timeout）；任一 FAIL ⟹ exit 1。
set -uo pipefail
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export PYTHONDONTWRITEBYTECODE=1
cd "$(dirname "$0")/.." || exit 1
PY=/usr/bin/python3
DRY=1; [ "${RUN:-0}" = "1" ] && DRY=0     # 預設 dry-run；RUN=1 才真跑
fail=0

run () {
  local script="$1" log="$2"
  if [ "$DRY" != "1" ]; then
    printf '== %-32s -> logs/%s\n' "$script" "$log"
    "$PY" "scripts/$script" > "logs/$log" 2>&1 || { echo "   FAIL(rc) $script"; fail=1; return 1; }
    grep -qE '^RESULT [0-9]+/[0-9]+ PASS' "logs/$log" \
      || { echo "   FAIL(no-RESULT) $script"; fail=1; return 1; }
  else
    printf 'dry-run: %-32s -> logs/%s\n' "$script" "$log"
  fi
}

run 01_reproduce.py 01.txt
run 02_freeze.py 02.txt
run 03_span_ladder.py 03.txt
run 04_ratio_scan.py 04.txt
run 05_family_closure.py 05.txt
run 06_verdict.py 06.txt
run 07_t4_degeneracy.py 07.txt
run 08_word_theorem.py 08.txt
run 09_dichotomy.py 09.txt
run 10_r5b_and_t4_mechanism.py 10.txt
run 11_r7_near_degeneracy.py 11.txt
run 12_weighted_words.py 12.txt
run 13_r7_squarefree.py 13.txt
run 14_residuals.py 14.txt
run 16_inputs_exposure.py 16.txt
run 17_highprec_span_certify.py 17.txt
run 18_channel_dichotomy.py 18.txt
run 19_176_sector_and_r7.py 19.txt
run 20_capacity_iff.py 20.txt
run 21_m38_round4_verify.py 21.txt
run 22_structural_reals.py 22.txt
run 23_m38_round5_verify.py 23.txt
run 24_push_residuals.py 24.txt
run 25_mass_algebraic_probe.py 25.txt
run 26_h1_ceiling.py 26.txt
run 27_e1_algebraic_id.py 27.txt
run 28_condR_compression.py 28.txt
run 29_h1prime_family.py 29.txt
run 30_mq7_bridge.py 30.txt
run 31_t3_significance_zones.py 31.txt
run 32_t3_closure.py 32.txt
run 33_f2c_span.py 33.txt
run 34_f1c_f2c_scan.py 34.txt
run 35_negbranch_scan.py 35.txt
run 36_n4_degeneracy.py 36.txt
run 37_c8_c9_diff.py 37.txt

if [ "$DRY" = "1" ]; then
  echo "dry-run: 15_audit.py（尾閘，不重定向 log；腳本自寫 logs/15.txt）"
  exit 0
fi

echo "== 15_audit.py（尾閘）"
"$PY" scripts/15_audit.py || fail=1
exit "$fail"