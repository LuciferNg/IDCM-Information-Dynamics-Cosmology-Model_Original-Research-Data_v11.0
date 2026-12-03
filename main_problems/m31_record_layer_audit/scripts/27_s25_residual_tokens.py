#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M31 scripts/27 — S25：S12 剩餘 token 批量三層掃描（E_7／E_8／93.510317／5.2472222222）

S23（E_6）與 S24（m_h）證實：三層作用域（行級／檔級／產物級）可將「看似數十處」收窄至數處。
本腳本把同一模板套落 S12 尚未處理之 token：
    0.006584778229912735（E_7 GPU 污染值）
    199887.348002301500（E_8 舊值）
    93.510317（m22）
    5.2472222222（m2）
輸出：data/27_tokens_final.json｜docs/11_residual_tokens_list.md｜data/27_tokens_baseline.json
"""
import datetime
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.join("/home/wsl/Projects/IDCM-Original", "IDCM-v11.0--Reality-Architecture")
TOKENS = ["0.006584778229912735", "199887.348002301500", "93.510317", "5.2472222222"]
LAB = re.compile(r"作廢|作废|已作廢|superseded|deprecated|已改|更正|舊值|屬誤|錯值|legacy|polluted|"
                 r"10325\.58|−631\.57|78\.9157")


def load():
    rows = {}
    d15 = json.load(open(os.path.join(HERE, "data", "15_residue_lines.json"), encoding="utf-8"))
    for rec, toks in d15.items():
        for t in TOKENS:
            for h in toks.get(t, []):
                rows[f"{h['file']}:{h['line']}"] = {"text": h["text"], "token": t}
    d22 = json.load(open(os.path.join(HERE, "data", "22_s20_registry_check.json"), encoding="utf-8"))
    for sym, kinds in d22["hits"].items():
        for kind in ("forbidden", "unknown"):
            for h in kinds.get(kind, []):
                for t in TOKENS:
                    if h["value"].startswith(t[:10]) or t.startswith(h["value"][:10]):
                        rows.setdefault(f"{h['file']}:{h['line']}", {"text": h["text"], "token": t})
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
    if any(LAB.search(c) for c in head) and text[:20].split()[0] in "\n".join(head):
        return "labeled"
    return "defect"


def main():
    rows = load()
    print("=" * 80)
    print("M31 S25 — S12 剩餘 token 批量三層掃描")
    print("=" * 80)
    out, per_tok = [], {}
    for k, v in sorted(rows.items()):
        c = classify(k, v["text"])
        out.append({"key": k, "file": k.rsplit(":", 1)[0], "line": int(k.rsplit(":", 1)[1]),
                    "text": v["text"], "token": v["token"], "class": c})
        d = per_tok.setdefault(v["token"], {})
        d[c] = d.get(c, 0) + 1
    print(f"併集 {len(rows)} 行")
    for t in TOKENS:
        d = per_tok.get(t, {})
        print(f"  {t:22s} {d}")
    for c in ("defect", "labeled", "artifact"):
        sub = [x for x in out if x["class"] == c]
        if not sub:
            continue
        print(f"\n[{c}] {len(sub)}")
        for x in sub[:12]:
            print(f"   {x['key']}  {x['text'][:105]}")
    defects = [{k: x[k] for k in ("key", "file", "line", "text", "token")} for x in out if x["class"] == "defect"]
    base_path = os.path.join(HERE, "data", "27_tokens_baseline.json")
    if not os.path.exists(base_path):
        json.dump({"frozen_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
                   "rows": defects}, open(base_path, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"\n基線建立：{len(defects)} 行 → {base_path}")
    md = ["# M31 docs/11 — S12 剩餘 token 三層清單（S25）", "",
          f"> 併集 {len(rows)} 行；token：{', '.join(TOKENS)}", ""]
    for t in TOKENS:
        md.append(f"## token `{t}`（{per_tok.get(t, {})}）")
        md.append("")
        for x in [y for y in out if y["token"] == t]:
            md.append(f"- `{x['key']}` 〔{x['class']}〕 — {x['text'][:150]}")
        md.append("")
    open(os.path.join(HERE, "docs", "11_residual_tokens_list.md"), "w", encoding="utf-8").write("\n".join(md))
    json.dump({"rows": out, "per_token": per_tok,
               "classes": {c: sum(1 for x in out if x["class"] == c) for c in ("defect", "labeled", "artifact")}},
              open(os.path.join(HERE, "data", "27_tokens_final.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("\nwritten: docs/11_residual_tokens_list.md｜data/27_tokens_final.json")
    return 0


if __name__ == "__main__":
    sys.exit(main())