#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""M56 / GN6 續：SL4「匹配句」候選 ＋ SL8「上限斷言」候選 計數（唯讀 v10）"""
import json
import os

V10 = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat"
SKIP = {"data", "logs", "__pycache__", ".git", "backups", "figures", "plots",
        ".handoff_backup_2026-10-02"}
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "data", "24_gn6_followup.json")

import re
pat4 = re.compile(r"73\.04|72\.4\s*±|H0\s*=\s*72|H₀\s*=\s*72")
match = re.compile(r"0\.12|0\.120|匹配|吻合|符合")
pat8 = re.compile(r"SPT[\-\s]?3G|ACT\s*DR6")
cap = re.compile(r"2000|ℓ_?max|上限")


def main():
    c4 = c8 = 0
    f4, f8 = set(), set()
    ex4, ex8 = [], []
    for dp, dns, fns in os.walk(V10):
        dns[:] = [d for d in dns if d not in SKIP]
        for fn in sorted(fns):
            if not fn.endswith((".md", ".py", ".txt", ".tex")):
                continue
            p = os.path.join(dp, fn)
            try:
                t = open(p, encoding="utf-8", errors="replace").read()
            except OSError:
                continue
            for i, l in enumerate(t.splitlines(), 1):
                if pat4.search(l) and match.search(l):
                    c4 += 1
                    f4.add(p)
                    if len(ex4) < 5:
                        ex4.append([os.path.relpath(p, V10), i, l.strip()[:160]])
                if pat8.search(l) and cap.search(l):
                    c8 += 1
                    f8.add(p)
                    if len(ex8) < 5:
                        ex8.append([os.path.relpath(p, V10), i, l.strip()[:160]])
    print("SL4 命中+匹配詞：%d 行／%d 檔" % (c4, len(f4)))
    for e in ex4:
        print("   ", e)
    print("SL8 命中+上限詞：%d 行／%d 檔" % (c8, len(f8)))
    for e in ex8:
        print("   ", e)
    json.dump({"SL4_match_lines": c4, "SL4_match_files": len(f4), "SL4_examples": ex4,
               "SL8_cap_lines": c8, "SL8_cap_files": len(f8), "SL8_examples": ex8},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("data → %s" % OUT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
