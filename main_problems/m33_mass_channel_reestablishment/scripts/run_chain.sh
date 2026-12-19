#!/usr/bin/env bash
# M33 全鏈重跑：01–05 ＋ L2 獨立重算 ＋ L3 文檔核，log 落 logs/，最後機械計數 [PASS]/[FAIL]
set -u
cd "$(dirname "$0")/.."
mkdir -p logs
EXPECT="15 9 7 6 5 6 9 55 18"
tp=0; tf=0; i=0
for s in 01_reproduction_gate 02_dof_ledger 03_carrier_closure 04_scheme_audit 05_verdict 07_support_k_capacity l2_independent_verify l3_doc_crosscheck 06_audit_verify; do
  i=$((i+1))
  PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 "scripts/${s}.py" > "logs/${s}.log" 2>&1
  rc=$?
  p=$(grep -c "^\[PASS\]" "logs/${s}.log")
  f=$(grep -c "^\[FAIL\]" "logs/${s}.log")
  tp=$((tp+p)); tf=$((tf+f))
  printf '%-24s rc=%d  %2d PASS  %2d FAIL  (expect %s)\n' "$s" "$rc" "$p" "$f" "$(echo $EXPECT | cut -d' ' -f$i)"
done
echo "------------------------------------------------------------"
echo "TOTAL: ${tp} PASS  ${tf} FAIL"
[ "$tf" -eq 0 ] || { echo "🔴 FAIL 存在"; exit 1; }
echo "✅ 全鏈 0 FAIL"
