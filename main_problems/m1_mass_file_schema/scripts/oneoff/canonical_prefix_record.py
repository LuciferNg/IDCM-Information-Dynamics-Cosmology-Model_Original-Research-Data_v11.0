#!/usr/bin/env python3
"""docs/03 正規形見證：修正前之存檔（可追溯）—— data/63_canonical_prefix_record.json

用途
    docs/03 §1 之舊見證與舊 dev 值在根因修正後已由 data/03 更新；
    為令舊值仍可追溯（append-only 附註所引），此處由**修正前備份**逐字讀出並記 hash。
輸入
    backups/03_canonical.json.prepatch.bak（git show HEAD 導出，pre-patch）
"""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE) if os.path.basename(HERE) == "oneoff" else HERE
if not os.path.isdir(os.path.join(ROOT, "data")):
    ROOT = os.path.dirname(ROOT)

BAK = os.path.join(ROOT, "backups", "03_canonical.json.prepatch.bak")
raw = open(BAK, "rb").read()
d = json.loads(raw.decode("utf-8"))

rows = {}
for name, rec in d["rows"].items():
    rows[name] = {k: rec.get(k) for k in ("t_units", "p", "k", "encoding", "sum_units", "dev",
                                         "degeneracy", "n_q", "sigma44")
                  if k in rec}

out = {
    "kind": "canonical_prefix_record",
    "purpose": "docs/03 修正前見證與 dev 值之可追溯存檔（供 docs/55 與 docs/03 附註三引用）",
    "backup_file": "backups/03_canonical.json.prepatch.bak",
    "backup_sha256": hashlib.sha256(raw).hexdigest(),
    "backup_bytes": len(raw),
    "pre_patch_rows": rows,
}
with open(os.path.join(ROOT, "data", "63_canonical_prefix_record.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print(f"[INFO] 備份 {os.path.basename(BAK)}｜{len(raw)} B｜sha256 {out['backup_sha256'][:16]}…")
for n, r in rows.items():
    if r.get("encoding"):
        print(f"{n:>3} k={r['k']} deg={r['degeneracy']} enc={r['encoding']} dev={r['dev']} sum={r['sum_units']}")
print("RESULT 1/1 PASS（讀檔 ＋ hash 記錄）")
