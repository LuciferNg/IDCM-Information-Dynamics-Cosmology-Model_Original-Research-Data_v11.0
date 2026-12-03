#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M31 scripts/25 — S23：`E_6 = −546.319…` 清單去重 ＋ 盯梢

來源三路併集：S12（data/15 之 m14 token）∪ S15（data/17 E_6）∪ S20（data/22 E_6 forbidden）
自動分類：
  artifact  .json／.log —— 歷史執行紀錄（不可改）
  labeled   同檔／±6 行內有「更正／作廢／標度錯／舊值／superseded」⟹ 已標
  defect    其餘 ⟹ 真殘留
真殘留寫入基線 data/25_e6_baseline.json，並以三態（open／corrected／fixed）盯梢。
用法：python3 scripts/25_s23_e6_watch.py [--selftest]
輸出：data/25_e6_final.json｜docs/09_e6_final_list.md｜data/25_e6_watch.json｜data/25_e6_history.jsonl
"""
import datetime
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.join("/home/wsl/Projects/IDCM-Original", "IDCM-v11.0--Reality-Architecture")
LAB = re.compile(r"更正|作廢|作废|標度錯|标度错|舊值|superseded|deprecated|已改|錯值")
FIXCTX = re.compile(r"更正|作廢|標度錯|舊值|已改|superseded|deprecated|屬誤")
TOK = "546.319"


def load():
    rows = {}
    d15 = json.load(open(os.path.join(HERE, "data", "15_residue_lines.json"), encoding="utf-8"))
    for h in d15.get("m14_uds_assignment", {}).get("546.319250994", []):
        rows[f"{h['file']}:{h['line']}"] = h["text"]
    for h in json.load(open(os.path.join(HERE, "data", "17_s15_pair.json"), encoding="utf-8"))["found"]:
        if h["symbol"] == "E_6":
            rows.setdefault(f"{h['file']}:{h['line']}", h["text"])
    for h in json.load(open(os.path.join(HERE, "data", "22_s20_registry_check.json"),
                            encoding="utf-8"))["hits"]["E_6"]["forbidden"]:
        rows.setdefault(f"{h['file']}:{h['line']}", h["text"])
    return rows


def classify(key, text):
    f = key.rsplit(":", 1)[0]
    if f.endswith((".json", ".log")):
        return "artifact"
    p = os.path.join(ROOT, f)
    if os.path.exists(p):
        lines = open(p, encoding="utf-8", errors="replace").read().split("\n")
        i = int(key.rsplit(":", 1)[1]) - 1
        ctx_lines = [ln for j, ln in enumerate(lines[max(0, i - 6):i + 7], start=max(0, i - 6)) if j != i]
        if any(LAB.search(c) for c in ctx_lines):
            return "labeled"
        # ★ 檔案級宣告：檔首 40 行內若已聲明作廢／更正（且提及 E_6 或標的），全文視為已標
        head = lines[:40]
        if any(LAB.search(c) and ("E_6" in c or TOK in c) for c in head):
            return "labeled"
    return "defect"


def watch(base):
    print("\n--- 盯梢（真殘留）---")
    res = []
    for r in base:
        p = os.path.join(ROOT, r["file"])
        if not os.path.exists(p):
            res.append({**r, "status": "file-missing"}); continue
        lines = open(p, encoding="utf-8", errors="replace").read().split("\n")
        tgt = re.sub(r"\s+", " ", r["text"]).strip()
        hit = [i for i, ln in enumerate(lines) if re.sub(r"\s+", " ", ln).strip().startswith(tgt[:60])]
        if not hit:
            res.append({**r, "status": "fixed"}); continue
        i = hit[0]
        ctx = [ln for j, ln in enumerate(lines[max(0, i - 20):i + 21], start=max(0, i - 20)) if j != i]
        ok = any(FIXCTX.search(c) and ("E_6" in c or TOK in c) for c in ctx)
        res.append({**r, "status": "corrected" if ok else "open", "now_line": i + 1})
    for r in res:
        mark = {"open": "🔴", "corrected": "🟡", "fixed": "✅", "file-missing": "⚫"}[r["status"]]
        print(f"  {mark} {r['status']:9s} {r['file']}:{r.get('now_line', r['line'])}")
    cnt = {}
    for r in res:
        cnt[r["status"]] = cnt.get(r["status"], 0) + 1
    done = cnt.get("fixed", 0) + cnt.get("corrected", 0)
    print(f"  進度 {done}/{len(res)}｜{cnt}")
    return res, cnt


def main():
    rows = load()
    print("=" * 80)
    print("M31 S23 — E_6 = −546.319… 去重 ＋ 盯梢")
    print("=" * 80)
    cls, out = {}, []
    for k, t in sorted(rows.items()):
        c = classify(k, t)
        cls[c] = cls.get(c, 0) + 1
        out.append({"key": k, "file": k.rsplit(":", 1)[0], "line": int(k.rsplit(":", 1)[1]),
                    "text": t, "class": c})
    print(f"併集 {len(rows)} 行 ⟹ {cls}")
    for c in ("defect", "labeled", "artifact"):
        sub = [x for x in out if x["class"] == c]
        if not sub:
            continue
        print(f"\n[{c}] {len(sub)}")
        for x in sub:
            print(f"   {x['key']}  {x['text'][:110]}")
    base_path = os.path.join(HERE, "data", "25_e6_baseline.json")
    defects = [{k: x[k] for k in ("key", "file", "line", "text")} for x in out if x["class"] == "defect"]
    if not os.path.exists(base_path):
        json.dump({"frozen_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
                   "rows": defects}, open(base_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"\n基線建立：{len(defects)} 行 → {base_path}")
    base = json.load(open(base_path, encoding="utf-8"))["rows"]
    res, cnt = watch(base)
    md = ["# M31 docs/09 — `E_6 = −546.319…` 最終清單（S23；三路併集）", "",
          f"> 併集 {len(rows)} 行：defect {cls.get('defect', 0)}｜labeled {cls.get('labeled', 0)}｜artifact {cls.get('artifact', 0)}",
          "> artifact = 歷史執行紀錄（.json／.log，不可改）；labeled = 同檔 ±6 行內有更正／作廢／標度錯記述。", ""]
    for c in ("defect", "labeled", "artifact"):
        sub = [x for x in out if x["class"] == c]
        if not sub:
            continue
        md.append(f"## {c}（{len(sub)} 行）")
        md.append("")
        for x in sub:
            md.append(f"- `{x['key']}` — {x['text'][:150]}")
        md.append("")
    open(os.path.join(HERE, "docs", "09_e6_final_list.md"), "w", encoding="utf-8").write("\n".join(md))
    json.dump({"rows": out, "classes": cls, "watch": res, "counts": cnt, "baseline": len(base)},
              open(os.path.join(HERE, "data", "25_e6_final.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    with open(os.path.join(HERE, "data", "25_e6_history.jsonl"), "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"ts": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
                             "classes": cls, "watch": cnt}, ensure_ascii=False) + "\n")
    print("\nwritten: docs/09_e6_final_list.md｜data/25_e6_final.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())