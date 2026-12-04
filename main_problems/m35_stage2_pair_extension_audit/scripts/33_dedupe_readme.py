#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M35 scripts/33 — README 索引去重（同一 docs 路徑只留首次出現）；冪等
產物: data/33_dedupe.json
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(ROOT, "README.md")
lines = open(p, encoding="utf-8").read().splitlines(keepends=True)

seen, out, removed = set(), [], []
rx = re.compile(r"^\|\s*`(docs/[^`]+)`")
for ln in lines:
    m = rx.match(ln)
    if m:
        key = m.group(1)
        if key in seen:
            removed.append(key)
            continue
        seen.add(key)
    out.append(ln)

open(p, "w", encoding="utf-8").write("".join(out))
rep = {"docs_rows": len(seen), "removed_duplicates": len(removed), "removed": removed}
with open(os.path.join(ROOT, "data", "33_dedupe.json"), "w", encoding="utf-8") as f:
    json.dump(rep, f, ensure_ascii=False, indent=2)
print(json.dumps(rep, ensure_ascii=False, indent=2))