#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""probe — 孤兒數值溯源診斷（唯讀）

對 08_audit_verify.json 之 orphans 逐個，在 data（json ∪ log）數字池找同值（相對差 ≤ 5e-4）
之最長字串，供文檔改成 data 前段逐字抄。
"""
import glob
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
DATA = os.path.join(ROOT, "data")

poold = {}          # float -> set(exact strings)
# ★ 自指排除：審計產物／探針 log 唔可以入池（否則孤兒清單自己成「來源」）
_SKIP = ("08_audit_verify", "probe_orphan", "run_08")
for p in sorted(glob.glob(os.path.join(DATA, "*.json"))) + sorted(glob.glob(os.path.join(DATA, "*.log"))):
    if any(s in os.path.basename(p) for s in _SKIP):
        continue
    t = open(p, encoding="utf-8", errors="replace").read().replace(",", "").replace("\u2212", "-")
    for m in re.finditer(r"-?\d+\.\d+|-?\d+(?:\.\d+)?[eE][+-]?\d+", t):
        s = m.group(0)
        try:
            v = float(s)
        except ValueError:
            continue
        poold.setdefault(v, set()).add(s)

orph = json.load(open(os.path.join(DATA, "08_audit_verify.json")))["orphans"]
print("孤兒 %d 個\n" % len(orph))
no_match, matched = [], []
for o in orph:
    f, tok = o.split(":", 1)
    try:
        v = float(tok.replace("\u2212", "-"))
    except ValueError:
        no_match.append((f, tok, "非數字"))
        continue
    cands = []
    for pv, ss in poold.items():
        if pv == v:
            cands.extend(ss)
        elif v != 0 and abs(pv - v) / abs(v) <= 5e-4:
            cands.extend(ss)
    if cands:
        best = sorted(set(cands), key=lambda s: (-len(s), s))[:3]
        matched.append((f, tok, best))
    else:
        no_match.append((f, tok, "無同值"))
print("=== 可映射（改文檔精度）%d ===" % len(matched))
for f, tok, best in matched:
    print("  %-28s %-16s -> %s" % (f, tok, " | ".join(best)))
print("\n=== 無對應（需腳本落 JSON 或指路）%d ===" % len(no_match))
for f, tok, why in no_match:
    print("  %-28s %-16s %s" % (f, tok, why))
