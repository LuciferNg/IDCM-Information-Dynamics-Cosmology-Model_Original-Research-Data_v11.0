#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M31 scripts/26 — S24：`m_h = 10.0629631`（層 C 舊值）三層作用域去重 ＋ 盯梢

與 S23（E_6）同一模板，換 token。來源：
  data/15_residue_lines.json —— 各記錄內 token `10.0629631` 之逐行清單（S12 產物）
  data/22_s20_registry_check.json —— m_h forbidden（賦值式）
分類（三層作用域，依 skill §3.5）：
  artifact  .json／.log（歷史執行紀錄，不可改）
  labeled   行級 ±6 行內有更正／作廢／Layer D；或檔級：檔首 40 行內已宣告
  defect    其餘
輸出：data/26_mh_final.json｜docs/10_mh_final_list.md｜data/26_mh_baseline.json｜data/26_mh_history.jsonl
"""
import datetime
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.join("/home/wsl/Projects/IDCM-Original", "IDCM-v11.0--Reality-Architecture")
TOK = "10.0629631"
LAB = re.compile(r"作廢|作废|已作廢|superseded|deprecated|已改|更正|78\.9157|Layer D|已廢")
FIXCTX = LAB


def load():
    rows = {}
    d15 = json.load(open(os.path.join(HERE, "data", "15_residue_lines.json"), encoding="utf-8"))
    for rec, toks in d15.items():
        for h in toks.get(TOK, []):
            rows[f"{h['file']}:{h['line']}"] = h["text"]
    d22 = json.load(open(os.path.join(HERE, "data", "22_s20_registry_check.json"), encoding="utf-8"))
    for h in d22["hits"].get("m_h", {}).get("forbidden", []):
        rows.setdefault(f"{h['file']}:{h['line']}", h["text"])
    return rows


def classify(key, text):
    f = key.rsplit(":", 1)[0]
    if f.endswith((".json", ".log")):
        return "artifact"
    p = os.path.join(ROOT, f)
    if not os.path.exists(p):
        return "defect"
    lines = open(p, encoding="utf-8", errors="replace").read().split("\n")
    i = int(key.rsplit(":", 1)[1]) - 1
    ctx = [ln for j, ln in enumerate(lines[max(0, i - 6):i + 7], start=max(0, i - 6)) if j != i]
    if any(LAB.search(c) for c in ctx):
        return "labeled"
    head = lines[:40]
    if any(LAB.search(c) and ("m_h" in c or TOK in c) for c in head):
        return "labeled"
    return "defect"


def watch(base):
    res = []
    for r in base:
        p = os.path.join(ROOT, r["file"])
        if not os.path.exists(p):
            res.append({**r, "status": "file-missing"}); continue
        lines = open(p, encoding="utf-8", errors="replace").read().split("\n")
        tgt = re.sub(r"\s+", " ", r["text"]).strip()[:60]
        hit = [i for i, ln in enumerate(lines) if re.sub(r"\s+", " ", ln).strip().startswith(tgt)]
        if not hit:
            res.append({**r, "status": "fixed"}); continue
        i = hit[0]
        ctx = [ln for j, ln in enumerate(lines[max(0, i - 12):i + 13], start=max(0, i - 12)) if j != i]
        ok = any(FIXCTX.search(c) and ("m_h" in c or TOK in c) for c in ctx)
        res.append({**r, "status": "corrected" if ok else "open", "now_line": i + 1})
    return res


def main():
    rows = load()
    print("=" * 80)
    print("M31 S24 — m_h = 10.0629631（層 C）三層作用域去重 ＋ 盯梢")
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
        per = {}
        for x in sub:
            rec = x["file"].split("/")[1] if x["file"].startswith("main_problems/") else "ROOT"
            per[rec] = per.get(rec, 0) + 1
        print(f"\n[{c}] {len(sub)}｜{per}")
        for x in sub[:8]:
            print(f"   {x['key']}  {x['text'][:100]}")
    defects = [{k: x[k] for k in ("key", "file", "line", "text")} for x in out if x["class"] == "defect"]
    base_path = os.path.join(HERE, "data", "26_mh_baseline.json")
    if not os.path.exists(base_path):
        json.dump({"frozen_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
                   "rows": defects}, open(base_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"\n基線建立：{len(defects)} 行 → {base_path}")
    base = json.load(open(base_path, encoding="utf-8"))["rows"]
    res = watch(base)
    cnt = {}
    for r in res:
        cnt[r["status"]] = cnt.get(r["status"], 0) + 1
    print("\n--- 盯梢（真殘留）---")
    for r in res[:14]:
        mark = {"open": "🔴", "corrected": "🟡", "fixed": "✅", "file-missing": "⚫"}[r["status"]]
        print(f"  {mark} {r['status']:9s} {r['key']}")
    done = cnt.get("fixed", 0) + cnt.get("corrected", 0)
    print(f"  進度 {done}/{len(res)}｜{cnt}")
    md = ["# M31 docs/10 — `m_h = 10.0629631`（層 C 舊值）最終清單（S24）", "",
          f"> 併集 {len(rows)} 行：defect {cls.get('defect', 0)}｜labeled {cls.get('labeled', 0)}｜artifact {cls.get('artifact', 0)}",
          "> 三層作用域：行級 ±6 行／檔級檔首 40 行／產物級 .json·.log 不可改（見 skill §3.5）", ""]
    for c in ("defect", "labeled", "artifact"):
        sub = [x for x in out if x["class"] == c]
        if not sub:
            continue
        md.append(f"## {c}（{len(sub)} 行）")
        md.append("")
        for x in sub:
            md.append(f"- `{x['key']}` — {x['text'][:150]}")
        md.append("")
    open(os.path.join(HERE, "docs", "10_mh_final_list.md"), "w", encoding="utf-8").write("\n".join(md))
    json.dump({"rows": out, "classes": cls, "watch": res, "counts": cnt},
              open(os.path.join(HERE, "data", "26_mh_final.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    with open(os.path.join(HERE, "data", "26_mh_history.jsonl"), "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"ts": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
                             "classes": cls, "watch": cnt}, ensure_ascii=False) + "\n")
    print("\nwritten: docs/10_mh_final_list.md｜data/26_mh_final.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())