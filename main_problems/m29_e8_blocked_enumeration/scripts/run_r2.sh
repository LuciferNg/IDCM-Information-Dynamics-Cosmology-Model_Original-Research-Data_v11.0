#!/usr/bin/env bash
# M29 §02 啟動器：12 worker × 220 塊（未剪枝 (3,1) 全枚舉）
# 用法：bash scripts/run_r2.sh <run_tag> [nworker]
# 產物：~/idcm_ckpt/m29/<tag>/{acc_w*, led_w*, dig_w*, w*.out, w*.err, PLAN.json, RESUME.md}
set -euo pipefail

TAG="${1:?run_tag 必填（run1/run2）}"
NW="${2:-12}"
REPO="$(cd "$(dirname "$0")/.." && pwd)"
CK="/home/wsl/idcm_ckpt/M29/data/${TAG}"
mkdir -p "$CK"

export PYTHONDONTWRITEBYTECODE=1
export CH="${CH:-100000}"
export M29_KERNEL="${M29_KERNEL:-rankfast}"
SCRIPT="$REPO/scripts/02_r2_blocked_enum.py"

# plan 凍結（供續跑／審計核對）
/usr/bin/python3 - "$CK/PLAN.json" <<'PY'
import json, sys
from math import comb
NQ9, BLK = comb(52, 9), 1 << 24
blocks, lo = [], 0
while lo < NQ9:
    hi = min(lo + BLK, NQ9)
    blocks.append([lo, hi]); lo = hi
json.dump({"NQ9": NQ9, "BLK": BLK, "blocks": blocks}, open(sys.argv[1], "w"), indent=1)
print(f"plan {len(blocks)} 塊 cover={sum(b-a for a,b in blocks):,}")
PY

cat > "$CK/RESUME.md" <<EOF
# M29 R2 續跑指令（$TAG）

\`\`\`
CH=${CH} bash $REPO/scripts/run_r2.sh $TAG $NW
\`\`\`

- kernel 凍結：\`scripts/e7chain_frozen.py\`（sha256 見 data/00_reproduction_gate.json）
- 幅度律／rank 實作：\`M29_KERNEL=rankfast\`（rank 整數前綴分解；G11 證 ≡ counts ≡ 正典，逐位相同）
- 只準同一 \`CH\`／同一 \`NW\`／同一 \`M29_KERNEL\`／同一 plan；改任一項 ⟹ accumulator 之累加次序變 ⟹ 結果唔再逐位可比
- acc 完整性：\`python3 scripts/07_status.py $TAG\`（逐片 size + ledger 覆蓋）
- 塊界：2^24 態／塊，220 塊；末塊 4,865,096
EOF

for ((w=0; w<NW; w++)); do
  if screen -ls | grep -q "\.m29_${TAG}_w${w}[[:space:]]"; then
    echo "skip w$w（screen 已存在）"; continue
  fi
  screen -dmS "m29_${TAG}_w${w}" bash -c \
    "/usr/bin/python3 $SCRIPT $w $NW $TAG > $CK/w${w}.out 2> $CK/w${w}.err"
done

sleep 20
echo "== 啟動檢查 =="
for ((w=0; w<NW; w++)); do
  printf "w%-2d " "$w"
  tail -1 "$CK/w${w}.err" 2>/dev/null | tr -d '\n'
  printf " | out: "
  head -1 "$CK/w${w}.out" 2>/dev/null | tr -d '\n'
  echo
done
screen -ls | grep "m29_${TAG}" | wc -l
