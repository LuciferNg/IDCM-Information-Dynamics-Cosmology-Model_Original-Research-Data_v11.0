#!/bin/bash
# scripts/run_chain.sh — M16 全鏈驅動：L1 → L2 → L3 → audit
# 用法：bash scripts/run_chain.sh            # 全跑
#       bash scripts/run_chain.sh --dry-run  # 只列步驟
set -uo pipefail
cd "$(dirname "$0")/.." || exit 1
export PYTHONDONTWRITEBYTECODE=1
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1

DRY=0
[ "${1:-}" = "--dry-run" ] && DRY=1

step() { echo "── $* ──"; }

run() { # run <log> <cmd...>
  local log="$1"; shift
  step "$* → $log"
  if [ "$DRY" = "1" ]; then return 0; fi
  ( "$@" ) > "$log" 2>&1 || { echo "FAIL: $*（見 $log）"; exit 1; }
}

# 全量掃描（重；~35 min）：scripts/02_gap_full_scan.g 經 11 分片驅動
# 只在 bash scripts/run_chain.sh --heavy 時跑；平時以 L1 之 md5 ≡ 入庫 作等價證明。
if [ "${1:-}" = "--heavy" ]; then
  run data/run_02_driver.log bash scripts/run_02_parallel.sh 11
fi

# 前置：GAP 部署（冪等）
run data/run_gap_setup.log bash scripts/gap_setup.sh

# GAP 側 canonical log（由 driver 重生成；L1 另以 stdout byte-identical 雙跑核）
run data/run_00_named_degrees.log bash scripts/gap_run.sh scripts/00_gap_named_degrees.g
run data/order_counts.txt bash scripts/gap_run.sh scripts/02c_order_counts.g
run data/run_04_gap_alt.log bash scripts/gap_run.sh scripts/04_gap_alternative_principles.g

# L1 重現性（雙跑）
run data/run_14.log /usr/bin/python3 scripts/14_m3_non_enumerative_uniqueness.py
run data/run_15.log /usr/bin/python3 scripts/15_na5_potential_symmetry.py
run data/run_16.log /usr/bin/python3 scripts/16_ob8_w_representation.py
run data/run_17.log /usr/bin/python3 scripts/17_premise_weakening.py
run data/run_18.log /usr/bin/python3 scripts/18_ob1_identification_scope.py
run data/run_19.log /usr/bin/python3 scripts/19_ob10_mean_and_balance.py
run data/run_20.log /usr/bin/python3 scripts/20_ob9_deep_count_window.py
run data/run_21.log /usr/bin/python3 scripts/21_band_structure_derivation.py
run data/run_22.log /usr/bin/python3 scripts/22_ob11_anchor_dissolution.py
run data/run_23.log /usr/bin/python3 scripts/23_ob4_spectrum_load_bearing.py
run data/run_24.log /usr/bin/python3 scripts/24_ob3_family_count_window.py
run data/run_25.log /usr/bin/python3 scripts/25_ob3_member_count_derivation.py
run data/run_26.log /usr/bin/python3 scripts/26_r9_rung_and_caxis.py
run data/run_27.log /usr/bin/python3 scripts/27_ob12_representability.py
run data/run_l1_boot.log /usr/bin/python3 scripts/11_l1_reproducibility.py

# L2 獨立重推導
run data/run_l2_boot.log /usr/bin/python3 scripts/l2_independent_verify.py

# L3 文檔交叉核
run data/run_l3_boot.log /usr/bin/python3 scripts/l3_doc_crosscheck.py

# 審計
run data/run_audit_boot.log /usr/bin/python3 scripts/10_audit_verify.py

if [ "$DRY" = "0" ]; then
  echo "── 摘要 ──"
  /usr/bin/python3 - <<'EOF'
import json, pathlib
d = pathlib.Path("data")
l1 = json.loads((d/"run_l1.json").read_text())
l2 = json.loads((d/"l2_independent_verify.json").read_text())["_summary"]
l3 = json.loads((d/"l3_doc_crosscheck.json").read_text())["_summary"]
au = json.loads((d/"audit_verify.json").read_text())["_summary"]
print(f"L1 {l1['pass']}/{l1['total']} ｜ L2 {l2['checks']-l2['fail']}/{l2['checks']} ｜ "
      f"L3 {l3['checks']-l3['fail']}/{l3['checks']} ｜ audit {au['checks']-au['fail']}/{au['checks']}")
EOF
fi
echo "done (dry=$DRY)"