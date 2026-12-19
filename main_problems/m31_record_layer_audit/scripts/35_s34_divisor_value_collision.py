#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M31 scripts/35 — S34：「除數 N」之標籤／數值語義碰撞

來源：M25 自查（2026-12-04）自報其 docs/04／05／07／08 曾寫「除數 90 = Σ_{1..44} γ_n」
      —— 用「除數 N」指【數值 90】，而正典「除數 N」係【譜約定標籤】（除數 88 ↔ 環鏈、除數 90 ↔ Dirichlet）
      M25 已自行改為「分母 90 = Σ_{1..44} γ_n」。
本掃描：全庫找 `除數 N = 值` 型，N 與值相等者即語義碰撞（標籤當數值用）
輸出：data/35_divisor_value_collision.json
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _cov import covered  # 2026-12-20：更正語境／檔級宣告判別

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = "/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture"
SELF = "main_problems/m31_record_layer_audit/"
OUT = os.path.join(HERE, "data", "35_divisor_value_collision.json")

PAT = re.compile(r"除數\s*(\d{1,3})\s*[=＝]\s*(Σ|∑|[0-9]+(?:\.[0-9]+)?)")
SKIP_DIRS = {".git", "_backup", "__pycache__", "node_modules"}
NEG = re.compile(r"作廢|誤|更正|讀作|已改|補正|陷阱|倒置|非|不")


def main():
    hits, nfiles = [], 0
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in SKIP_DIRS]
        for f in fn:
            if not (f.endswith(".md") or f.endswith(".py")):
                continue
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, ROOT)
            if rel.startswith(SELF):
                continue
            nfiles += 1
            try:
                lines = open(p, encoding="utf-8", errors="replace").read().split("\n")
            except OSError:
                continue
            fence = False   # 2026-12-20：代碼塊內之日誌原文屬引述（實錄 m25 docs/08:228 由尾註聲明）
            for i, ln in enumerate(lines, 1):
                if ln.lstrip().startswith("```"):
                    fence = not fence
                    continue
                for m in PAT.finditer(ln):
                    div, val = m.group(1), m.group(2)
                    if div not in ("88", "90"):
                        continue
                    cls = "B-標籤指和" if val in ("Σ", "∑") else None
                    if cls is None:
                        if float(val) != float(div):
                            continue
                        cls = "A-標籤指數值"
                    hits.append({"file": rel, "line": i, "divisor": div, "value": val, "class": cls,
                                 "neg_ctx": bool(NEG.search(ln)) or fence or covered(lines, i - 1),
                                 "text": ln.strip()[:150]})
    print("=" * 80)
    print(f"M31 S34 — 「除數 N」標籤／數值碰撞｜掃 {nfiles} 檔（.md/.py，排除自身）")
    print("=" * 80)
    live = [h for h in hits if not h["neg_ctx"]]
    print(f"命中 {len(hits)} 條；其中無否定語境（真碰撞候選）{len(live)} 條\n")
    for h in hits:
        tag = "否定語境" if h["neg_ctx"] else "★候選"
        print(f"  [{tag}] 除數 {h['divisor']} = {h['value']}  {h['file']}:{h['line']}")
        print(f"      {h['text']}")
    by_rec = {}
    for h in live:
        rec = h["file"].split("/")[1] if h["file"].startswith("main_problems/") else "ROOT"
        by_rec.setdefault(rec, []).append(h)
    print(f"\n按記錄（真碰撞）：{ {k: len(v) for k, v in by_rec.items()} }")
    json.dump({"files": nfiles, "hits": hits, "live": live,
               "by_record": {k: len(v) for k, v in by_rec.items()}},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"\nwritten {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())