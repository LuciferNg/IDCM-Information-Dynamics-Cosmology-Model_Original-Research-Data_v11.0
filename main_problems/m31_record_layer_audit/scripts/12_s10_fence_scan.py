#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M31 scripts/12 — S10：圍欄完整性掃描（採 M27 之 H5 判據）

M27 自查（2026-12-04T01:42）：多次 append（以分隔線開頭、檔尾無換行）
令「圍欄」與「分隔線」黏連成單行（例：```---），渲染層出錯而「圍欄偶數」判據捉不到。

判準（H5）：每個 ``` 出現必須在行首且其後不接任何非空白字元（除語言標籤）
  ⟹ 違規 = 行內 ``` 之後（或之前）黏有 `---`、`**`、中文、表格符號等
掃描範圍：docs/ 加四件套（不止 docs）
輸出：data/12_s10_fence.json
"""
import json
import os
import re

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = "/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture"
OUT = os.path.join(HERE, "data", "12_s10_fence.json")
SELF = "main_problems/m31_record_layer_audit/"
FENCE = "```"
TOPF = ("problem_start.md", "SESSION_START.md", "README.md", "final_result.md", "01_problem_record.md")


def read(p):
    with open(p, encoding="utf-8", errors="replace") as f:
        return f.read()


def scan_file(p, rel):
    bad = []
    lines = read(p).split("\n")
    for i, ln in enumerate(lines):
        cnt = ln.count(FENCE)
        if cnt == 0:
            continue
        # 合法：行首 ```（可帶語言標籤，如 ```python）且其後無其他 ```
        stripped = ln.strip()
        # 允許 blockquote 前綴（> > ``` 屬合法）
        while stripped.startswith(">"):
            stripped = stripped[1:].lstrip()
        # 描述性文字（引用壞樣式作說明）不計
        if re.search(r"自查|已修|改為|例如|例：|原文|黏連|粘連", ln):
            continue
        # 行內提及（反引號包住三反引號，如 ` ``` `）不計
        if re.search(r"`\s*```\s*`", ln):
            continue
        ok = False
        if stripped.startswith(FENCE):
            rest = stripped[3:]
            # 允許語言標籤：字母／數字／+／-／_／{}
            m = re.match(r"^[A-Za-z0-9_+{}\-]*$", rest)
            ok = bool(m)
        if not ok:
            bad.append({"line": i + 1, "text": ln.strip()[:140]})
    return bad


def main():
    found, n = [], 0
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in (".git", "_backup")]
        for f in fn:
            if not f.endswith(".md"):
                continue
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, ROOT)
            if rel.startswith(SELF):
                continue
            parts = rel.split("/")
            is_top = parts[0] == "main_problems" and len(parts) == 3 and parts[2] in TOPF
            is_docs = parts[0] == "main_problems" and len(parts) >= 4 and parts[2] == "docs"
            if not (is_top or is_docs):
                continue
            n += 1
            bad = scan_file(p, rel)
            if bad:
                rec = parts[1] if len(parts) > 1 else "ROOT"
                found.append({"file": rel, "record": rec, "bad": bad})
    found.sort(key=lambda r: -len(r["bad"]))
    print("=" * 78)
    print("M31 S10 — 圍欄完整性（H5：三反引號行必為裸圍欄或語言標籤）")
    print("=" * 78)
    print(f"掃描檔（docs ＋ 四件套）= {n}｜違規檔 = {len(found)}｜違規行 = {sum(len(r['bad']) for r in found)}")
    from collections import Counter
    print("按記錄：", dict(Counter(r["record"] for r in found)))
    print()
    for r in found[:20]:
        print(f"── {r['file']}（{len(r['bad'])} 行）")
        for b in r["bad"][:4]:
            print(f"   L{b['line']}: {b['text'][:120]}")
    json.dump({"files": n, "bad_files": len(found),
               "bad_lines": sum(len(r["bad"]) for r in found), "found": found},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("written:", OUT)


if __name__ == "__main__":
    main()