#!/usr/bin/env bash
# M63 in-record autosave（紅線 16：接鏈頭 L0，防外部回滾；唔靠 agent 記性）
# 用法：bash scripts/00_snapshot.sh            （保留最近 5 份）
#       bash scripts/00_snapshot.sh 10         （保留最近 10 份）
# 產物：data/snapshots/<UTC ts>/ ＋ MANIFEST.sha256（逐檔 sha256）
# 四件套不齊 ⟹ exit 1（閘 B8 靠此）
set -u
KEEP="${1:-5}"
BASE="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
TS="$(date -u +%Y%m%dT%H%M%SZ)"
DEST="$BASE/data/snapshots/$TS"

FOUR=(01_problem_record.md SESSION_START.md README.md final_result.md)
for f in "${FOUR[@]}"; do
  if [ ! -s "$BASE/$f" ]; then
    echo "❌ 四件套不齊或缺檔：$f（snapshot 中止）" >&2
    exit 1
  fi
done

mkdir -p "$DEST/docs" "$DEST/scripts" "$DEST/data"
cp -p "$BASE"/01_problem_record.md "$BASE"/SESSION_START.md "$BASE"/README.md "$BASE"/final_result.md "$DEST"/
cp -p "$BASE"/docs/*.md "$DEST/docs"/ 2>/dev/null || true
cp -p "$BASE"/scripts/*.py "$BASE"/scripts/*.sh "$DEST/scripts"/ 2>/dev/null || true
cp -p "$BASE"/data/*.json "$DEST/data"/ 2>/dev/null || true

( cd "$DEST" && find . -type f ! -name MANIFEST.sha256 -print0 \
    | sort -z | xargs -0 sha256sum > MANIFEST.sha256 )

N=$(ls -1 "$BASE/data/snapshots" | wc -l)
if [ "$N" -gt "$KEEP" ]; then
  ls -1d "$BASE"/data/snapshots/*/ | sort | head -n $((N - KEEP)) | xargs -r rm -rf
fi
echo "✅ snapshot $TS（$(wc -l < "$DEST/MANIFEST.sha256") 檔；保留最近 $KEEP 份）"
