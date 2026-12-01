#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""probe — 孤兒上下文報表（唯讀）：file | line | token | 該行文句 | 候選 data 串"""
import glob
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
DATA = os.path.join(ROOT, "data")
DOCS = os.path.join(ROOT, "docs")

poold = {}
_SKIP = ("08_audit_verify", "probe_orphan", "run_08")
for p in sorted(glob.glob(os.path.join(DATA, "*.json"))) + sorted(glob.glob(os.path.join(DATA, "*.log"))):
    if any(s in os.path.basename(p) for s in _SKIP):
        continue
    t = open(p, encoding="utf-8", errors="replace").read().replace(",", "").replace("\u2212", "-")
    for m in re.finditer(r"-?\d+\.\d+|-?\d+(?:\.\d+)?[eE][+-]?\d+", t):
        s = m.group(0)
        try:
            poold.setdefault(float(s), set()).add(s)
        except ValueError:
            pass

orph = json.load(open(os.path.join(DATA, "08_audit_verify.json")))["orphans"]
FOUR = ["01_problem_record.md", "README.md", "final_result.md", "SESSION_START.md"]
paths = {}
for p in glob.glob(os.path.join(DOCS, "*.md")) + [os.path.join(ROOT, f) for f in FOUR]:
    paths[os.path.basename(p)] = p

for o in orph:
    f, tok = o.split(":", 1)
    p = paths.get(f)
    if not p:
        print("?? %s %s" % (f, tok))
        continue
    lines = open(p, encoding="utf-8", errors="replace").read().splitlines()
    hit = [i for i, ln in enumerate(lines) if tok in ln]
    try:
        v = float(tok)
    except ValueError:
        v = None
    cands = []
    if v is not None:
        for pv, ss in poold.items():
            if pv == v or (v and abs(pv - v) / abs(v) <= 5e-4):
                cands.extend(ss)
    cands = sorted(set(cands), key=lambda s: (-len(s), s))[:2]
    ctx = (" || ".join(lines[i].strip()[:110] for i in hit[:2])) if hit else "(未在文檔中找到該串)"
    print("%-30s L%-4s %-14s" % (f, ",".join(str(i + 1) for i in hit[:2]) or "-", tok))
    print("    ctx: " + ctx)
    print("    can: " + (" | ".join(cands) if cands else "—"))
