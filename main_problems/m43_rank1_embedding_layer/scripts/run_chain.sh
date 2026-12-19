#!/bin/bash
# M43 driver of record — 預設 dry-run；加 --run 才真跑。
# 用法：bash scripts/run_chain.sh          （列出將跑之鏈）
#       bash scripts/run_chain.sh --run    （真跑，逐支覆寫 logs/NN_*.txt）
set -u
cd "$(dirname "$0")/.." || exit 1
EXEC=0
[ "${1:-}" = "--run" ] && EXEC=1

fail=0
run () {
  log="$1"; shift
  printf '%-22s %s\n' "$log" "$*"
  if [ "$EXEC" -eq 1 ]; then
    PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 "$@" > "logs/$log" 2>&1
    rc=$?
    tail -1 "logs/$log"
    [ "$rc" -ne 0 ] && fail=$((fail+1))
  fi
}

run 00_curv_lib.txt        scripts/00_curv_lib.py
run 01_t1.txt              scripts/01_t1_rank_ladder.py
run 02_t2.txt              scripts/02_t2_flatness.py
run 03_t3.txt              scripts/03_t3_dimension_mod_diff.py
run 04_t4.txt              scripts/04_t4_l4_consistency.py
run 05_t5.txt              scripts/05_t5_variable_barrier.py
run 06_t6.txt              scripts/06_t6_route_table.py
run 07_audit.txt           scripts/07_audit_independent.py
# ---- R2：殘留 AF1／AF2 攻堅（docs/08 預註冊）
run 08_af1.txt             scripts/08_af1_exact_frame.py
run 09_af1.txt             scripts/09_af1_equivalence.py
run 10_af2.txt             scripts/10_af2_spectral_dim.py
run 11_af2.txt             scripts/11_af2_equivariance.py
run 12_audit_r2.txt        scripts/12_audit_r2.py
# ---- R3：殘留 AF3 攻堅（docs/12 預註冊）
run 13_af3.txt             scripts/13_af3_conformal_sector.py
run 14_af3.txt             scripts/14_af3_l4_ledger.py
run 15_audit_r3.txt        scripts/15_audit_r3.py
# ---- R4：場層 5 函數之深化（docs/15 預註冊）
run 16_af4.txt             scripts/16_af4_dichotomy.py
run 17_audit_r4.txt        scripts/17_audit_r4.py
# ---- R5：交叉裁決（M50 Q7 ⟷ M43 二分法；docs/18 預註冊）
run 18_r5.txt              scripts/18_r5_power_counting.py
run 19_audit_r5.txt        scripts/19_audit_r5.py
# ---- handoff M63→M43：ζ 之量綱身份（docs/20）
run 20_z4.txt              scripts/20_z4_sector_purity.py

if [ "$EXEC" -eq 1 ]; then
  echo "fail=$fail"
  exit "$fail"
else
  echo "(dry-run; 加 --run 執行)"
fi