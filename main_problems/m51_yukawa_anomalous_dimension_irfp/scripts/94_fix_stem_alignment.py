#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M51 收尾修正 ①：stem 對齊（腳本 basename = data basename = log basename）

問題（由 scripts/10_audit_verify.py 之 A1 抓到）：
  scripts/07_r8_ward_check.py      但 data/log 叫 07_r8_ward.*
  scripts/09_r10_routeA_consequence.py 但 data/log 叫 09_r10_routeA.*
修法：統一到【腳本】basename（正典），並同步腳本內之輸出路徑與文檔指針。
禁止：改任何結論文字；只改檔名與指針。
"""
import os
import re
import shutil
from pathlib import Path

ROOT = Path("/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture/main_problems/m51_yukawa_anomalous_dimension_irfp")

PAIRS = [
    ("07_r8_ward", "07_r8_ward_check"),
    ("09_r10_routeA", "09_r10_routeA_consequence"),
]

# ── 1. 改腳本內之輸出路徑 ─────────────────────────────────────
for old, new in PAIRS:
    for fn in [f"scripts/{new}.py"]:
        p = ROOT / fn
        t = p.read_text()
        t2 = t.replace(f'"{old}.json"', f'"{new}.json"')
        if t2 == t:
            print("already patched:", fn)
            continue
        p.write_text(t2)
        print("patched output path:", fn)

# ── 2. 改檔名（data ＋ logs，含 frozen）────────────────────────
for old, new in PAIRS:
    for sub, ext in [("data", ".json"), ("logs", ".txt")]:
        for suffix in ["", ".run1_FROZEN"]:
            src = ROOT / sub / f"{old}{suffix}{ext}"
            dst = ROOT / sub / f"{new}{suffix}{ext}"
            if src.exists():
                shutil.move(str(src), str(dst))
                print("renamed:", src.name, "->", dst.name)

# ── 3. 改文檔指針（只改檔名字串，不動結論）──────────────────
DOC_FIX = [("07_r8_ward.json", "07_r8_ward_check.json"), ("07_r8_ward.txt", "07_r8_ward_check.txt"),
           ("09_r10_routeA.json", "09_r10_routeA_consequence.json"),
           ("09_r10_routeA.txt", "09_r10_routeA_consequence.txt"),
           ("09_r10_routeA.run1_FROZEN", "09_r10_routeA_consequence.run1_FROZEN")]
changed = []
for p in sorted(ROOT.glob("*.md")) + sorted(ROOT.glob("docs/*.md")):
    t = p.read_text()
    t2 = t
    for a, b in DOC_FIX:
        t2 = t2.replace(a, b)
    if t2 != t:
        p.write_text(t2)
        changed.append(p.name)
print("docs updated:", changed or "無")

# ── 4. 驗收：三件 stem 逐字相等 ───────────────────────────────
ok = True
for f in sorted((ROOT / "scripts").glob("[0-9][0-9]_*.py")):
    stem = f.stem
    if stem.startswith(("94_", "95_", "96_", "97_", "98_", "99_", "10_")):
        continue
    has_d = (ROOT / "data" / (stem + ".json")).exists()
    has_l = (ROOT / "logs" / (stem + ".txt")).exists()
    if not (has_d and has_l):
        ok = False
        print("STILL MISSING:", stem, "data", has_d, "log", has_l)
print("STEM-ALIGNED:", ok)
