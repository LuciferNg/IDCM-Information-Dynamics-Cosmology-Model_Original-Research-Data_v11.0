#!/usr/bin/env bash
# M29 runA2 期間之 CPU 禮讓守衛（只降權限，永不 kill）
# 規則：任何 python3 進程，其 cmdline 唔含 m29_e8_blocked_enumeration、nice==0、且瞬時 CPU>25% ⟹ nice 19
# 退出：當 runA2 的 02_r2_blocked_enum 進程全部消失即自動結束
LOG=/home/wsl/idcm_ckpt/M29/logs/renice_guard.log
echo "[$(date '+%F %T')] guard 啟動" >> "$LOG"
while true; do
  alive=$(ps -eo cmd | grep -c "[0]2_r2_blocked_enum.py .* runA2" || true)
  if [ "${alive:-0}" -lt 1 ]; then echo "[$(date '+%F %T')] runA2 已無 worker ⟹ guard 結束" >> "$LOG"; exit 0; fi
  # 只處理 nice==0 之 python3
  for pid in $(ps -eo pid,nice,comm --no-headers | awk '$2==0 && $3 ~ /^python3/ {print $1}'); do
    cmd=$(tr '\0' ' ' < "/proc/$pid/cmdline" 2>/dev/null | cut -c1-200)
    case "$cmd" in *m29_e8_blocked_enumeration*) continue;; esac
    # 瞬時 CPU：兩次取樣
    a=$(awk '{print $14+$15}' "/proc/$pid/stat" 2>/dev/null) || continue
    sleep 2
    b=$(awk '{print $14+$15}' "/proc/$pid/stat" 2>/dev/null) || continue
    pct=$(( (b-a)/2 ))
    if [ "$pct" -gt 25 ]; then
      renice -n 19 -p "$pid" >/dev/null 2>&1 && \
        echo "[$(date '+%F %T')] renice 19 ← pid $pid (${pct}% core) $cmd" >> "$LOG"
    fi
  done
  sleep 60
done
