#!/usr/bin/env python3
"""R7 系對外索引 ＋ 庫內漂移偵測 —— data/68_r7_index.json

做兩件事
    ① 由 docs/12（狀態唯一正典）抽出全部 R 代碼行，偵測**同一代碼出現多次而狀態衝突**
       （closed vs 未做）⟹ 這正是庫內漂移，須修正
    ② 產出 R7 系索引（代碼 → 狀態、正典 docs、data），供 docs/60 使用
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE) if os.path.basename(HERE) == "oneoff" else HERE
if not os.path.isdir(os.path.join(ROOT, "data")):
    ROOT = os.path.dirname(ROOT)

path = os.path.join(ROOT, "docs", "12_open_problems_inventory.md")
lines = open(path, encoding="utf-8").read().splitlines()

CODE = re.compile(r"R7[′‴⁗⁵⁶⁷⁸⁹⁰¹²³⁴⁵⁶⁷⁸⁹]*[-\u2010-\u2015]?[a-z]?|R7[′‴⁗]*-[a-z]|R7[¹²³⁴⁵⁶⁷⁸⁹⁰]+-[a-z]|R7-[a-z]")
DOCREF = re.compile(r"`?(docs/\d+[^`）)| ]*)`?")
DATAREF = re.compile(r"`?(data/\d+[^`）)| ]*)`?")

rows = []
for i, ln in enumerate(lines, 1):
    if not ln.startswith("|"):
        continue
    cells = [c.strip() for c in ln.strip().strip("|").split("|")]
    if len(cells) < 2:
        continue
    head = cells[0]
    m = re.match(r"^\*\*(R7[^*]*?)\*\*", head)
    if not m:
        continue
    code = m.group(1).strip()
    body = " | ".join(cells[1:])
    status = ("closed" if ("✅" in body or "閉" in body) else
              "open" if ("🟡" in body or "未做" in body) else "other")
    rows.append({"line": i, "code": code, "status": status,
                 "docs": DOCREF.findall(body), "data": DATAREF.findall(body),
                 "text": body[:220]})

# 同一 code 之狀態衝突
from collections import defaultdict
byc = defaultdict(list)
for r in rows:
    byc[r["code"]].append(r)
conflict = {c: [(x["line"], x["status"]) for x in v]
            for c, v in byc.items() if len({x["status"] for x in v}) > 1}

print(f"[INFO] docs/12 抽出 R 代碼行 {len(rows)} 條，唯一代碼 {len(byc)} 個")
print(f"[INFO] ★ 同碼狀態衝突 {len(conflict)} 個：")
for c, v in sorted(conflict.items()):
    print(f"   {c:<12} → {v}")
dups = {c: [x["line"] for x in v] for c, v in byc.items() if len(v) > 1}
print(f"[INFO] 同碼多行（即使狀態一致）{len(dups)} 個：{ {k: v for k, v in dups.items() if k not in conflict} }")

out = {
    "kind": "r7_index",
    "source": "docs/12_open_problems_inventory.md",
    "n_rows": len(rows), "n_codes": len(byc),
    "status_conflicts": conflict,
    "multi_line_codes": dups,
    "rows": rows,
}
with open(os.path.join(ROOT, "data", "68_r7_index.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)
print(f"RESULT 衝突 {len(conflict)}｜重複 {len(dups)}")
raise SystemExit(0)
