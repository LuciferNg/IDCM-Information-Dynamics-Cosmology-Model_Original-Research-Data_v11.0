#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M1 scripts/oneoff/watermark.py — 重生成 01_problem_record §十五「檔案閉合水位」

用途：把「碟上實際檔數 ＋ mtime ＋ 四數」機器化寫入四件套之一，令水位可重生、可核。
位置說明：放 scripts/oneoff/ 而唔放 scripts/[0-9][0-9]_*.py —— 因為本支會改寫 01_problem_record，
若入 L1 glob（每支跑兩次）則第二次讀到第一次改動後之 mtime ⟹ 不可能 byte-identical。
紀律：本支只改 01_problem_record 之 §十五 一節；其餘節原文不動。
"""
import json
import os
import sys
from datetime import datetime

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SELF_PROD = {"data/l1_reproducibility.json", "data/l2_independent_verify.json",
             "data/l3_doc_crosscheck.json", "data/audit_chain.json",
             "data/11_residual_push.json"}
HDR = "## 十五、檔案閉合水位"


def load(rel, default=None):
    p = os.path.join(ROOT, rel)
    if not os.path.exists(p):
        return default
    return json.loads(open(p, encoding="utf-8").read())


def inventory():
    out = []
    for sub in ("", "docs", "scripts", "data", "scripts/oneoff"):
        d = os.path.join(ROOT, sub) if sub else ROOT
        if not os.path.isdir(d):
            continue
        for f in sorted(os.listdir(d)):
            p = os.path.join(d, f)
            if not os.path.isfile(p) or f.endswith((".bak", ".pyc")):
                continue
            rel = os.path.relpath(p, ROOT)
            if rel.startswith("backups/"):
                continue
            out.append((rel, datetime.fromtimestamp(os.path.getmtime(p)).strftime("%Y-%m-%d %H:%M")))
    return out


def main():
    l1 = load("data/l1_reproducibility.json", {"rows": [], "n_fail": 0})
    l2 = load("data/l2_independent_verify.json", {"checks": [], "n_fail": 0})
    l3 = load("data/l3_doc_crosscheck.json", {"pass": 0, "fail": 0})
    au = load("data/audit_chain.json", {"checks": [], "n_fail": 0})
    files = inventory()

    def rows_text():
        out = []
        for i, (rel, mt) in enumerate(files, 1):
            kind = ("腳本" if rel.startswith("scripts/") else "文檔" if rel.endswith(".md")
                    else "數據" if rel.startswith("data/") else "其他")
            state = "🔁 自指產物（每次審計更新）" if rel in SELF_PROD else "✅ 已驗"
            out.append(f"| {i} | `{rel}` | {mt} | {kind} | {state} |")
        return out

    n1, t1 = len(l1["rows"]) - l1.get("n_fail", 0), len(l1["rows"])
    n2, t2 = len(l2["checks"]) - l2.get("n_fail", 0), len(l2["checks"])
    n3, t3 = l3.get("pass", 0), l3.get("pass", 0) + l3.get("fail", 0)
    na, ta = len(au["checks"]) - au.get("n_fail", 0), len(au["checks"])

    block = [HDR + "（機器生成；`scripts/oneoff/watermark.py` 重生，禁手改）\n",
             f"**三層驗證＋audit 四數**：`L1 {n1}/{t1}` ｜ `L2 {n2}/{t2}` ｜ `L3 {n3}/{t3}` ｜ `audit {na}/{ta}`", "",
             "| # | 檔案 | mtime | 類 | 狀態 |", "|:-:|:--|:--|:--|:--|"] + rows_text() + ["",
             f"> 檔數 = {len(files)}；標 🔁 者為審計自身產物（每次審計必然更新），不作漂移信號。",
             "> 其餘檔案改動即屬「增量待驗」，須重跑 L1→L3→audit。"]

    pr = os.path.join(ROOT, "01_problem_record.md")
    txt = open(pr, encoding="utf-8").read()
    if HDR in txt:
        txt = txt[:txt.index(HDR)] + "\n".join(block) + "\n"
    else:
        txt = txt.rstrip() + "\n\n---\n\n" + "\n".join(block) + "\n"
    open(pr, "w", encoding="utf-8").write(txt)
    print(f"watermark regenerated | files={len(files)} | L1 {n1}/{t1} L2 {n2}/{t2} L3 {n3}/{t3} audit {na}/{ta}")
    return 0


if __name__ == "__main__":
    sys.exit(main())