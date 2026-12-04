#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M35 scripts/31 — 一次性：把 final_result.md 之 §終態（四）由插入位置移至檔尾（append-only 時序）
產物: data/31_move_block.json（冪等：已移動則 no-op）
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
p = os.path.join(ROOT, "final_result.md")
t = open(p, encoding="utf-8").read()

HEAD = "## §終態（四）：M28 入向更正採納（append-only，2026-12-03）"
res = {"state": "unchanged"}

if HEAD in t:
    i = t.index(HEAD)
    # 區塊結束於下一個 "## §終態（三）" 之前
    nxt = t.index("## §終態（三）", i)
    block = t[i:nxt]
    # 去掉尾隨分隔線
    block = re.sub(r"\n---\s*\n*$", "\n", block).rstrip() + "\n"
    t2 = t[:i] + t[nxt:]
    if not t2.endswith("\n"):
        t2 += "\n"
    t2 = t2.rstrip() + "\n\n---\n\n" + block
    open(p, "w", encoding="utf-8").write(t2)
    res = {"state": "moved", "block_head": HEAD}

with open(os.path.join(ROOT, "data", "31_move_block.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2)
print(json.dumps(res, ensure_ascii=False))