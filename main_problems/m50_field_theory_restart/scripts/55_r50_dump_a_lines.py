#!/usr/bin/env python3
"""
M50 scripts/55 — R50 第一步：倒出 A 類（真算子候選）86 行原文，零裁決
"""
import os
import re
import io
import glob
import json

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
V10 = os.path.normpath(os.path.join(ROOT, "..", "..", "..", "IDCM-v10.0--It-From-Beat"))

CL = re.compile("算子身份")
A_MARK = ["Tr(", "trace", "λ_", "譜", "核", "ĥ", "Û", "高斯整數範數", "強迫", "投影"]
C_MARK = ["φ^{", "φ^"]
D_MARK = ["🔴", "未有", "未閉合", "FAIL", "未解"]
B_RE = re.compile(r"=\s*[^=]{0,80}\b(B|L[₀-₉0-9]|F[₀-₉0-9]|N_d|N_gen|μ²|M₀|F₁|L₄|F₇)\b")


def classify(line):
    if any(m in line for m in C_MARK):
        return "C"
    if any(m in line for m in A_MARK):
        return "A"
    if B_RE.search(line):
        return "B"
    if any(m in line for m in D_MARK):
        return "D"
    return "?"


files = []
for ext in ("md", "py"):
    files += glob.glob(os.path.join(V10, "**", f"*.{ext}"), recursive=True)
files = [f for f in files if os.path.isfile(f)]

rows = []
for f in files:
    rel = os.path.relpath(f, V10)
    try:
        for i, line in enumerate(io.open(f, encoding="utf-8", errors="ignore"), 1):
            if CL.search(line):
                rows.append((rel, i, line.strip(), classify(line)))
    except Exception:
        pass


def rec_of(rel):
    m = re.search(r"(?:^|/)([opm])(\d+)_", rel)
    if m:
        return (m.group(1) + m.group(2)).upper() if m.group(1) in "op" else m.group(0).upper()
    return "—"


A = [r for r in rows if r[3] == "A"]
A.sort(key=lambda r: (rec_of(r[0]), r[0], r[1]))
print(f"總行 {len(rows)}｜A 類 {len(A)}")

out_lines, cur = [], None
for rel, i, text, c in A:
    k = rec_of(rel)
    if k != cur:
        out_lines += ["", f"########## {k} ##########"]
        cur = k
    out_lines.append(f"{k:>6s} | {rel}:{i} | {re.sub(r'  +', ' ', text)[:210]}")

with io.open(os.path.join(ROOT, "data", "55_r50_dump_a_lines.txt"), "w", encoding="utf-8") as fh:
    fh.write("\n".join(out_lines))
with open(os.path.join(ROOT, "data", "55_r50_dump_a_lines.json"), "w") as fh:
    json.dump({"total": len(rows), "A": len(A),
               "rows": [{"record": rec_of(r[0]), "file": r[0], "line": r[1], "text": r[2]} for r in A]},
              fh, indent=1, ensure_ascii=False)
print("data/55_r50_dump_a_lines.txt|json written")
raise SystemExit(0)