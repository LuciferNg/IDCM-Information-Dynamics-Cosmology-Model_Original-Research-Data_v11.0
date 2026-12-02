#!/usr/bin/bash
# M5 全鏈審計 — 分段執行（抗 kill／抗負載；每段獨立輸出，可續跑）
# 用法：bash scripts/run_audit_chunks.sh
set -u
cd "$(dirname "$0")/.." || exit 1
export PYTHONDONTWRITEBYTECODE=1
export M5_AUDIT_TIMEOUT="${M5_AUDIT_TIMEOUT:-7200}"

run_chunk() {
  local a="$1" b="$2" tag="$3"
  local out_log="audit_chunks/run_12_full_audit_${tag}.log"
  local out_json="audit_chunks/12_full_audit_${tag}.json"
  if [ -s "$out_json" ] && grep -q '^\[' "$out_log" 2>/dev/null; then
    echo "[skip] ${tag} 已完成（$(grep -c '^  \[' "$out_log") 對）"
    return 0
  fi
  echo "[start] ${tag} range ${a}-${b} $(date '+%H:%M:%S')"
  M5_AUDIT_RANGE="${a}-${b}" M5_AUDIT_TAG="_${tag}" \
    /usr/bin/python3 scripts/12_full_audit.py > "$out_log" 2>&1
  echo "[done ] ${tag} exit=$? $(date '+%H:%M:%S') 對數=$(grep -c '^  \[' "$out_log") 違規=$(grep -m1 '^\[違規\]' "$out_log" | tr -dc '0-9')"
}

run_chunk 01 16 c1
run_chunk 17 32 c2
run_chunk 33 48 c3
run_chunk 49 63 c4
echo "[all chunks finished] $(date '+%H:%M:%S')"
