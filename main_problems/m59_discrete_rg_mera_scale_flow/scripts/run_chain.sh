#!/bin/bash
# M59 全鏈重跑（canonical）：scripts/01..09 → logs/01..09；任何一支非零即中止
set -e
cd "$(dirname "$0")/.."
export PYTHONDONTWRITEBYTECODE=1
for s in 01_inputs 02_ladder_capacity 03_depth_scan 04_finegraining 05_bond_dimension \
         06_sector_union 07_q3_capacity_forms 08_L3_doc_crosscheck 09_L2_independent; do
  echo "=== $s ==="
  /usr/bin/python3 -u "scripts/$s.py" > "logs/${s%%_*}_${s#*_}.txt" 2>&1 || { echo "❌ FAIL $s"; exit 1; }
  grep -E '^RESULT' "logs/${s%%_*}_${s#*_}.txt"
done
echo "=== 全鏈完成 ==="
