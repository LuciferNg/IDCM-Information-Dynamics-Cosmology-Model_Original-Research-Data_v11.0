#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M31 scripts/24 — S22：`N_d = 88` 真缺陷盯梢器（watchlist）

基線：S21（docs/08_nd_final_list.md／data/23_nd_final.json）之【真缺陷 11 行／4 記錄】
      （m12 之 2 行已判結案，不入 watchlist）

每行狀態三態：
  open      原文仍在，且 ±25 行內【無】更正記述
  corrected 原文仍在（append-only 不得刪），但 ±25 行內有更正（誤寫／更正／正典／N = 88）
  fixed     原文已不存在（整行被改寫或刪除）

行號漂移以【文字比對】處理（正規化空白後全文搜尋），不靠行號。
輸出：data/24_watchlist.json｜data/24_watchlist_history.jsonl（append，供趨勢）
"""
import datetime
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.join("/home/wsl/Projects/IDCM-Original", "IDCM-v11.0--Reality-Architecture")
SRC = os.path.join(HERE, "data", "23_nd_final.json")
BASE = os.path.join(HERE, "data", "24_watchlist_baseline.json")
OUT = os.path.join(HERE, "data", "24_watchlist.json")
HIST = os.path.join(HERE, "data", "24_watchlist_history.jsonl")
FIXCTX = re.compile(r"誤寫|更正|正典|已改|補正|讀作|屬誤")


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def selftest():
    """注入一行必然不存在之文字 ⟹ 期望 status == fixed（證明偵測有效）"""
    base = json.load(open(BASE, encoding="utf-8"))
    r = dict(base["rows"][0])
    r["text"] = "__M31_SELFTEST_不存在之文字_9f3a__"
    p = os.path.join(ROOT, r["file"])
    lines = open(p, encoding="utf-8", errors="replace").read().split("\n")
    target = norm(r["text"])
    hit = [i for i, ln in enumerate(lines) if norm(ln)[:len(target)] == target]
    print(f"[selftest] 注入不存在文字 ⟹ 命中 {len(hit)}（期望 0）⟹ status {'fixed' if not hit else 'open'}")
    return 0 if not hit else 2


def main():
    if not os.path.exists(BASE):
        src = json.load(open(SRC, encoding="utf-8"))["final"]
        rows = [r for r in src if not r["key"].startswith("main_problems/m12_")]
        base = [{"key": r["key"], "file": r["key"].rsplit(":", 1)[0],
                 "line": int(r["key"].rsplit(":", 1)[1]), "text": norm(r["text"])} for r in rows]
        json.dump({"frozen_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
                   "rows": base}, open(BASE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"基線已建立：{len(base)} 行 → {BASE}")
    base = json.load(open(BASE, encoding="utf-8"))
    rows = base["rows"]
    print("=" * 80)
    print("M31 S22 — N_d = 88 真缺陷盯梢器")
    print("=" * 80)
    print(f"基線 {len(rows)} 行（{base['frozen_at']}）\n")
    res = []
    for r in rows:
        p = os.path.join(ROOT, r["file"])
        if not os.path.exists(p):
            res.append({**r, "status": "file-missing"})
            continue
        lines = open(p, encoding="utf-8", errors="replace").read().split("\n")
        target = norm(r["text"])
        hit = [i for i, ln in enumerate(lines) if norm(ln)[:len(target)] == target]
        if not hit:
            res.append({**r, "status": "fixed"})
            continue
        i = hit[0]
        # 更正記述須在【其他行】（±25 行內），排除目標行自身
        ctx_lines = [ln for j, ln in enumerate(lines[max(0, i - 25):i + 26], start=max(0, i - 25))
                     if j != i]
        # 更正記述必須【同句提及標的】（N_d 或 88）才算，否則只係附近無關文字
        status = "corrected" if any(FIXCTX.search(c) and ("N_d" in c or "88" in c) for c in ctx_lines) else "open"
        res.append({**r, "status": status, "now_line": i + 1})
    cnt = {}
    for r in res:
        cnt[r["status"]] = cnt.get(r["status"], 0) + 1
    for r in res:
        rec = r["file"].split("/")[1] if r["file"].startswith("main_problems/") else "ROOT"
        mark = {"open": "🔴", "corrected": "🟡", "fixed": "✅", "file-missing": "⚫"}[r["status"]]
        print(f"  {mark} {r['status']:9s} {rec:42s} {r['file'].split('/')[-1]}:{r.get('now_line', r['line'])}")
    done = cnt.get("fixed", 0) + cnt.get("corrected", 0)
    print(f"\n進度：{done}/{len(rows)}（fixed {cnt.get('fixed', 0)}｜corrected {cnt.get('corrected', 0)}｜open {cnt.get('open', 0)}）")
    json.dump({"ts": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
               "rows": res, "counts": cnt, "progress": f"{done}/{len(rows)}"},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with open(HIST, "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"ts": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
                             "counts": cnt, "progress": f"{done}/{len(rows)}"},
                            ensure_ascii=False) + "\n")
    print("written:", OUT)
    return 0


if __name__ == "__main__":
    sys.exit(selftest() if "--selftest" in sys.argv else main())