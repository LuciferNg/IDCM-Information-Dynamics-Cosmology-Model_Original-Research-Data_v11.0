#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M35 scripts/37 — RA1：trace 孤兒分類（圓整顯示／跨記錄自報／未溯源）
產物: data/37_orphan_resolution.json

方法：
  1) 由 docs/*.md ＋ 四件套抽 token（≥4 位小數或科學記數）
  2) 池 = data/*.json（含 registry）＋ scripts/*.py 之數值字面
  3) 孤兒 = 未在池字面出現者
  4) 對每個孤兒：
     R  與 registry／池中某值在該顯示精度下相等（相對差 < 半個末位）⟹ 圓整顯示
     X  在本 M 以外之 v11 main_problems 文檔出現 ⟹ 跨記錄自報（外部）
     U  兩者皆非 ⟹ 未溯源（真殘留）
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
V11 = os.path.dirname(os.path.dirname(ROOT))
DATA, DOCS, SCRIPTS = (os.path.join(ROOT, x) for x in ("data", "docs", "scripts"))

TOK = re.compile(r"(?<![\d.])(\d+\.\d{4,}|\d\.\d+e[−-]\d+)(?![\d])")

texts = {}
for fn in sorted(os.listdir(DOCS)):
    if fn.endswith(".md"):
        texts["docs/" + fn] = open(os.path.join(DOCS, fn), encoding="utf-8").read()
for fn in ("README.md", "final_result.md", "SESSION_START.md", "01_problem_record.md"):
    p = os.path.join(ROOT, fn)
    if os.path.exists(p):
        texts[fn] = open(p, encoding="utf-8").read()

pool = []
for fn in sorted(os.listdir(DATA)):
    if fn.endswith(".json"):
        pool.append(open(os.path.join(DATA, fn), encoding="utf-8").read())
for fn in sorted(os.listdir(SCRIPTS)):
    if fn.endswith(".py"):
        pool.append(open(os.path.join(SCRIPTS, fn), encoding="utf-8").read())
POOL = "\n".join(pool)

# 池中全部數值（供圓整比對）
_raw = re.findall(r"\d+\.\d+(?:e[−-]?\d+)?", POOL)
nums = []
for x in _raw:
    try:
        nums.append(float(x.replace("−", "-")))
    except ValueError:
        pass

# 外部（其他 M）文本
ext_text = []
for d in sorted(os.listdir(V11 if os.path.isdir(V11) else ".")):
    pass
MP = os.path.join(V11, "main_problems")
if os.path.isdir(MP):
    for sub in sorted(os.listdir(MP)):
        if sub.endswith("m35_stage2_pair_extension_audit"):
            continue
        sp = os.path.join(MP, sub, "docs")
        if not os.path.isdir(sp):
            continue
        for fn in os.listdir(sp)[:40]:
            if fn.endswith(".md"):
                try:
                    ext_text.append(open(os.path.join(sp, fn), encoding="utf-8", errors="ignore").read())
                except Exception:
                    pass
EXT = "\n".join(ext_text)

orphans, seen = [], set()
for name, txt in texts.items():
    for m in TOK.finditer(txt):
        t = m.group(1)
        if t in seen:
            continue
        seen.add(t)
        if t in POOL:
            continue
        orphans.append((t, name))

def classify(tok, where):
    t = tok.replace("−", "-")
    try:
        v = float(t)
    except ValueError:
        return "U", None
    # 顯示精度（科學記數：容差 = 半個最末有效位，相對）
    if "e" in t or "E" in t:
        mant = t.split("e")[0].split("E")[0]
        expo = int(t.split("e")[1] if "e" in t else t.split("E")[1])
        digits = len(mant.replace("-", "").replace(".", "").lstrip("0"))
        tol = 0.5 * 10 ** (-(max(digits - 1, 0)))
        for y in nums:
            if y != 0 and abs(v - y) <= tol * abs(y) * 1.0000001:
                return "R", y
        return ("X" if tok in EXT else "U"), None
    dec = len(t.split(".")[1]) if "." in t else 0
    half = 0.5 * 10 ** (-dec)
    best = None
    for y in nums:
        if y == 0:
            continue
        if abs(v - y) <= half * 1.0000001:
            best = y
            break
    if best is not None:
        return "R", best
    if tok in EXT:
        return "X", None
    return "U", None

rows = []
for tok, where in orphans:
    cls, match = classify(tok, where)
    rows.append({"token": tok, "first_seen": where, "class": cls,
                 "rounded_from": match})

by = {"R": [], "X": [], "U": []}
for r in rows:
    by[r["class"]].append(r)

rep = {"orphans_total": len(rows),
       "R_rounding": len(by["R"]), "X_external": len(by["X"]), "U_untraced": len(by["U"]),
       "U_list": [r["token"] + " @" + r["first_seen"] for r in by["U"]],
       "X_list": [r["token"] + " @" + r["first_seen"] for r in by["X"]],
       "R_examples": [f"{r['token']} ← {r['rounded_from']}" for r in by["R"][:12]],
       "rule": "R：與池中值在顯示精度內相等（圓整顯示）；X：見於其他 M 文檔（跨記錄自報）；U：未溯源"}
with open(os.path.join(DATA, "37_orphan_resolution.json"), "w", encoding="utf-8") as f:
    json.dump(rep, f, ensure_ascii=False, indent=2)

print("=== scripts/37 — RA1 孤兒分類 ===")
print(f"孤兒總數 = {rep['orphans_total']}")
print(f"  R 圓整顯示 = {rep['R_rounding']}")
print(f"  X 跨記錄   = {rep['X_external']}")
print(f"  U 未溯源   = {rep['U_untraced']}")
print("R 樣本：" + "；".join(rep["R_examples"][:6]))
if rep["U_list"]:
    print("U 清單：")
    for x in rep["U_list"]:
        print("   " + x)
if rep["X_list"]:
    print("X 清單（前 10）：")
    for x in rep["X_list"][:10]:
        print("   " + x)
print(f"data -> {os.path.join(DATA,'37_orphan_resolution.json')}")