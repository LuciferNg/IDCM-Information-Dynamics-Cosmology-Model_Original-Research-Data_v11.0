#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""M56 / GN6 — GL4 四條「須逐條判」規則逐條判（SL4 SL6 SL8 SL10）

方法：重掃 v10 corpus（同 scripts/08 之範圍），對每條命中「行」分類：
  弱化詞（合法對照／預言／等實驗）：「等」「假設」「若」「預言」「預測」「將」「未來」「對照」
      「vs」「相較」「比較」「靈敏度」「sensitivity」「預期」「pipeline」「尚未」「未達」
  否則計為「斷言式」（須改候選）
輸出：data/23_gn6_sl.json；stdout：每規則 檔/行 數、弱化比例、樣本 5 條。
附註：只作判別統計，唔改 v10 檔。
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
V10 = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat"
OUT = os.path.join(ROOT, "data", "23_gn6_sl.json")

TEXT_EXT = (".md", ".py", ".tex", ".txt", ".json", ".csv")
SKIP = {"data", "logs", "__pycache__", ".git", "backups", "figures", "plots"}
MAXB = 4_000_000

RULES = {
    "SL4": re.compile(r"73\.04|72\.4\s*±|H0\s*=\s*72|H₀\s*=\s*72"),
    "SL6": re.compile(r"m_\{?ββ\}?|0νββ|neutrinoless"),
    "SL8": re.compile(r"SPT[\-\s]?3G|ACT\s*DR6"),
    "SL10": re.compile(r"m_u\s*=\s*2\.14|m_u\s*=\s*2\.15"),
}
WEAK = ("等", "假設", "若", "預言", "預測", "將", "未來", "對照", " vs ", "相較", "比較",
        "靈敏度", "sensitivity", "預期", "pipeline", "尚未", "未達", "如", "可測", "測試")


def main():
    lines = {k: [] for k in RULES}   # (relfile, lineno, text)
    files = 0
    for dp, dns, fns in os.walk(V10):
        dns[:] = sorted(d for d in dns if d not in SKIP)
        for fn in sorted(fns):
            if not fn.endswith(TEXT_EXT):
                continue
            p = os.path.join(dp, fn)
            try:
                if os.path.getsize(p) > MAXB:
                    continue
                txt = open(p, encoding="utf-8", errors="replace").read()
            except OSError:
                continue
            files += 1
            if not any(r.search(txt) for r in RULES.values()):
                continue
            for i, line in enumerate(txt.splitlines(), 1):
                for k, r in RULES.items():
                    if r.search(line):
                        lines[k].append((os.path.relpath(p, V10), i, line.strip()[:220]))

    out = {"files_scanned": files, "rules": {}}
    print("M56/GN6 — SL4 SL6 SL8 SL10 逐條判（v10 corpus；掃 %d 檔）" % files)
    for k in RULES:
        ls = lines[k]
        weak = sum(1 for _, _, t in ls if any(w in t for w in WEAK))
        fset = len({f for f, _, _ in ls})
        out["rules"][k] = {
            "files": fset, "lines": len(ls), "weak": weak,
            "weak_frac": round(weak / max(len(ls), 1), 3),
            "sample_assert": [[f, n, t] for f, n, t in ls if not any(w in t for w in WEAK)][:5],
            "sample_weak": [[f, n, t] for f, n, t in ls if any(w in t for w in WEAK)][:3],
        }
        print("\n%s：檔 %d｜行 %d｜弱化 %d（%.1f%%）"
              % (k, fset, len(ls), weak, 100.0 * weak / max(len(ls), 1)))
        for f, n, t in out["rules"][k]["sample_assert"]:
            print("   [斷言?] %s:%d  %s" % (f, n, t[:130]))
        for f, n, t in out["rules"][k]["sample_weak"]:
            print("   [弱化 ] %s:%d  %s" % (f, n, t[:120]))
    json.dump(out, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("\ndata → %s" % OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
