#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""M56 / GN1+GN2 — 待核項原文覆核（只讀 v10；零寫入他記錄）

目的：把 docs/05 之 53 個「置信中／低」主項，逐一取該記錄之
      ① `狀態` 行 ② 結論句 ③ `殘留／剩餘` 行，
以原文為判據升級置信或改態。**唔可以憑 title 判。**

規則：v10 目錄名 = pid 小寫 + '_'（p8 → p8_...；o102 → o102_...）。
      檔案優先序：final_result.md → docs/final*.md → 01_problem_record.md → README.md。
輸出：data/12_verify.json（含原文片段）＋ stdout 分批摘要。
"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
V10 = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat"
STATES = os.path.join(ROOT, "data", "05_states.json")
OUT = os.path.join(ROOT, "data", "12_verify.json")

KEY = re.compile(r"狀態|結論|殘留|剩餘|未閉|未解|verdict|判詞|★")
CJK = re.compile(r"[，。；：、]")


def find_dir(pid):
    low = pid.lower()
    for base in ("main_problems", "open_problems_fresh"):
        cands = glob.glob(os.path.join(V10, base, "%s_*" % low))
        cands = [c for c in cands if os.path.isdir(c)]
        if cands:
            return sorted(cands, key=len)[0]
        # 主題式資料夾（如 main_problems/p1_...）
        cands = [c for c in glob.glob(os.path.join(V10, base, "*"))
                 if os.path.isdir(c) and os.path.basename(c).split("_")[0] == low]
        if cands:
            return sorted(cands, key=len)[0]
    return None


def pick_file(d):
    for name in ("final_result.md", "FINAL_RESULT.md", "RESULT.md"):
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p
    g = sorted(glob.glob(os.path.join(d, "docs", "final*")))
    if g:
        return g[-1]
    for name in ("01_problem_record.md", "README.md"):
        p = os.path.join(d, name)
        if os.path.exists(p):
            return p
    g = sorted(glob.glob(os.path.join(d, "docs", "*.md")))
    if g:
        return g[-1]
    g = sorted(glob.glob(os.path.join(d, "*.md")))
    return g[0] if g else None


def digest(path, limit_lines=3000):
    lines = []
    with open(path, encoding="utf-8", errors="replace") as fh:
        for i, ln in enumerate(fh):
            if i >= limit_lines:
                break
            lines.append(ln.rstrip("\n"))
    key = [(i, l) for i, l in enumerate(lines) if KEY.search(l) and l.strip()]
    return lines, key


def main():
    st = json.load(open(STATES, encoding="utf-8"))
    todo = [r for r in st["mains"] if r["置信"] != "高"]
    print("M56/GN1+GN2 — 待核 %d 項原文覆核（只讀）" % len(todo))
    out = []
    miss = []
    for r in todo:
        pid = r["pid"]
        d = find_dir(pid)
        rec = {"pid": pid, "態_初判": r["態"], "置信_初判": r["置信"],
               "dir": d, "file": None, "state_line": None,
               "concl": [], "resid": [], "n_key": 0}
        if not d:
            miss.append(pid)
            rec["note"] = "目錄未找到"
            out.append(rec)
            continue
        f = pick_file(d)
        rec["file"] = os.path.relpath(f, V10) if f else None
        if not f:
            rec["note"] = "無 md 檔"
            out.append(rec)
            continue
        lines, key = digest(f)
        rec["n_key"] = len(key)
        # 狀態行：首 3 個含「狀態」者
        for i, l in key:
            if "狀態" in l and rec["state_line"] is None:
                rec["state_line"] = l.strip()[:220]
        # 結論：含「結論／判詞」之最短 2 行
        concl = [l.strip()[:260] for i, l in key if ("結論" in l or "判詞" in l)]
        rec["concl"] = concl[:3]
        # 殘留：含 殘留/剩餘/未閉/未解 者，最多 6 行
        resid = []
        for i, l in key:
            if re.search(r"殘留|剩餘|未閉|未解", l) and l.strip():
                t = l.strip()[:220]
                if t not in resid:
                    resid.append(t)
            if len(resid) >= 6:
                break
        rec["resid"] = resid
        out.append(rec)

    print()
    for rec in out:
        print("### %s  [%s/%s]" % (rec["pid"], rec["態_初判"], rec["置信_初判"]))
        print("  F: %s  (key lines %d)" % (rec["file"] or "—", rec["n_key"]))
        if rec.get("state_line"):
            print("  S: " + rec["state_line"])
        for c in rec["concl"][:1]:
            print("  C: " + c)
        for x in rec["resid"][:3]:
            print("  R: " + x)
        if rec.get("note"):
            print("  ! " + rec["note"])
    print()
    print("目錄未找到：%s" % (" ".join(miss) or "無"))
    json.dump({"todo": len(todo), "rows": out, "missing": miss},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("data → %s" % OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
