#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M35 scripts/35 — RA3：canonical registry 擴充（≥30 結構常數，逐一綁定來源檔）
產物: data/35_registry_extended.json

規則：
  每個值必須在本 M 之 docs/*.md 或 data/*.json 找到**字面**出現（≥1 來源，且不得只自指本檔）
  ⟹ registry 只做索引，不作來源（防循環）
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
DATA = os.path.join(ROOT, "data")
SELF = "35_registry_extended.json"

# (id, 字面值, 類別)
CONST = [
    ("S01", "946", "結構"), ("S02", "43", "結構"), ("S03", "44", "結構"),
    ("S04", "22", "結構"), ("S05", "176", "結構"), ("S06", "88", "結構"),
    ("S07", "90", "結構"), ("S08", "45", "結構"), ("S09", "21", "結構"),
    ("S10", "61.5", "結構"), ("S11", "123", "結構"), ("S12", "27.900915", "錨"),
    ("S14", "6.4419", "結構"), ("S15", "2.3219", "結構"),
    ("S16", "9.8856964", "資訊"), ("S17", "14.0768156", "資訊"), ("S18", "4.3923174", "資訊"),
    ("S19", "18.4691330", "資訊"), ("S20", "17280", "資訊"), ("S21", "362880", "資訊"),
    ("S22", "5.4262648", "資訊"), ("S23", "5.4594316", "資訊"), ("S24", "4.4594316", "資訊"),
    ("S25", "115.9655", "壁張力"), ("S26", "2518744.9243", "壁張力"), ("S27", "78.9157", "壁張力"),
    ("S28", "39.4578", "壁張力"), ("S29", "2.7726341", "壁張力"),
    ("S31", "1.536211", "|dm|"), ("S32", "0.587228", "|dm|"), ("S33", "0.0144", "|dm|"),
    ("S34", "0.0126", "|dm|"), ("S35", "0.9303", "|dm|"), ("S36", "4.3822", "|dm|"),
    ("S37", "12.0064264", "資訊"), ("S38", "0.2006964", "資訊"), ("S39", "4.1913036", "資訊"),
    ("S40", "2.066858083763371", "RA2"), ("S41", "0.014363", "RA2"), ("S42", "0.006949", "RA2"),
    ("S43", "1.2578976", "M28"), ("S44", "1.594", "M28"), ("S45", "5.23264", "M28"),
]

pool = []
for fn in sorted(os.listdir(DOCS)):
    if fn.endswith(".md"):
        pool.append(("docs/" + fn, open(os.path.join(DOCS, fn), encoding="utf-8").read()))
for fn in sorted(os.listdir(DATA)):
    if fn.endswith(".json") and fn != SELF:
        pool.append(("data/" + fn, open(os.path.join(DATA, fn), encoding="utf-8").read()))

entries, unbound = [], []
for cid, val, kind in CONST:
    srcs = [name for name, txt in pool if val in txt]
    e = {"id": cid, "value": val, "kind": kind, "sources": srcs, "bound": bool(srcs)}
    entries.append(e)
    if not srcs:
        unbound.append(f"{cid}={val}")

rep = {"entries": entries,
       "count": len(entries),
       "bound": len(entries) - len(unbound),
       "unbound": unbound,
       "rule": "每個值須在 docs/*.md 或 data/*.json（除本檔）字面出現 ≥1 次；registry 只作索引不作來源"}
with open(os.path.join(DATA, SELF), "w", encoding="utf-8") as f:
    json.dump(rep, f, ensure_ascii=False, indent=2)

print("=== scripts/35 — RA3 registry 擴充 ===")
for e in entries:
    print(f"  {e['id']} {e['value']:>14s} [{e['kind']}] src={len(e['sources'])}  {e['sources'][:2]}")
print(f"count={rep['count']}｜bound={rep['bound']}｜unbound={unbound}")
print(f"data -> {os.path.join(DATA, SELF)}")