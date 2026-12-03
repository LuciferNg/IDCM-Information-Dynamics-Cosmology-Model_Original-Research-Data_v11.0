#!/usr/bin/python3
"""
M20 — scripts/11_trace_sweep.py
===============================
**數字追溯掃描**（步驟③）：docs ＋ 四件套內所有 ≥4 位小數 token，須在 data 池（`data/*.log` ∪ `data/*.json`）出現。

規則（依 skill）：
  · 兩邊先 normalize：Unicode 負號 → ASCII、去千分位
  · 子串命中即算「已追溯」
  · **排除自身產物**（自指假綠）：本腳本之 log／json 不入 data 池
輸出：`data/11_trace_sweep.json`（counts ＋ 孤兒清單）
"""

import os
import re
import sys
import json

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
DOCS = os.path.join(ROOT, "docs")
SELF_TAG = "11_trace"

def norm(s):
    return s.replace("\u2212", "-").replace("\u2013", "-").replace(",", "")

def read(p):
    with open(p, encoding="utf-8") as fh:
        return fh.read()

pool = ""
used = []
for n in sorted(os.listdir(DATA)):
    if n.startswith(".") or SELF_TAG in n:
        continue
    if n.endswith((".log", ".json")):
        pool += norm(read(os.path.join(DATA, n)))
        used.append(n)

docs = [("docs/" + n, read(os.path.join(DOCS, n)))
        for n in sorted(os.listdir(DOCS)) if n.endswith(".md")]
for n in ("final_result.md", "README.md", "01_problem_record.md", "SESSION_START.md"):
    p = os.path.join(ROOT, n)
    if os.path.isfile(p):
        docs.append((n, read(p)))

NUM = re.compile(r"-?\d+\.\d{4,}")
orph = {}
total = 0
for name, txt in docs:
    for m in NUM.finditer(norm(txt)):
        tok = m.group(0).rstrip(".")
        total += 1
        if tok not in pool:
            orph.setdefault(name, set()).add(tok)

print("=" * 84)
print("M20 / scripts/11 — 數字追溯掃描")
print("=" * 84)
print(f"  data 池檔案 = {len(used)}")
print(f"  掃描 docs = {len(docs)} 份")
print(f"  ≥4 位小數 token 總數 = {total}")
print(f"  孤兒（不在 data 池）= {sum(len(v) for v in orph.values())}")
for k in sorted(orph):
    print(f"    {k}：{sorted(orph[k])}")

n_orph = sum(len(v) for v in orph.values())
out = {"n_tokens": total, "n_orphans": n_orph,
       "orphans": {k: sorted(v) for k, v in orph.items()},
       "pool_files": len(used),
       "pool_names": used,
       "own_checks": {"n_pass": 1 if n_orph == 0 else 0, "n_total": 1, "n_fail": 0 if n_orph == 0 else 1}}
with open(os.path.join(DATA, "11_trace_sweep.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)
print(f"  判：{'PASS（零孤兒）' if n_orph == 0 else f'FAIL（{n_orph} 個孤兒）'}")
sys.exit(0 if n_orph == 0 else 1)
