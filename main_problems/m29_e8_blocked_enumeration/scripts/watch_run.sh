#!/usr/bin/env bash
# M29 監看（只讀）：只在「塊數變化」時印一行；帳本齊 220 塊即退出
TAG="${1:-runA}"
NW="${2:-12}"
CK="/home/wsl/idcm_ckpt/M29/data/${TAG}"
REPO="$(cd "$(dirname "$0")/.." && pwd)"
last_n=-1
while true; do
  n=$(for w in $(seq 0 $((NW-1))); do
        f="$CK/led_w${w}.json"
        [ -f "$f" ] && /usr/bin/python3 -c "import json,sys;print(len(json.load(open('$f'))['done']))" || echo 0
      done | awk '{s+=$1} END{print s+0}')
  if [ "$n" != "$last_n" ]; then
    last=$(grep -h "完成" "$CK"/w*.err 2>/dev/null | tail -1)
    echo "[$(date '+%m-%d %H:%M')] $TAG 塊 $n/220 ｜$last"
    last_n=$n
  fi
  if [ "$n" -ge 220 ]; then echo "[$(date '+%m-%d %H:%M')] ALL_DONE $TAG"; exit 0; fi
  sleep 300
done
