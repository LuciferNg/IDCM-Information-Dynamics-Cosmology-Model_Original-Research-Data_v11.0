#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""M56 / 三件優先① 之交付物 — v10 帳務清理工作單（docs/11）

本 M 唔可以 close v10 pid（v11 → v10 禁推送，GN7）。所以交付 = **可執行清單**：
每個 A／A2 項一行：pid｜register 現況｜本帳判據（含原文引句）｜建議動作。
v10 session 或調律者按此單逐項 close／reopen 即可，唔需要再判一次。

輸出：docs/11_accounting_worklist.md（生成表）
"""
import json
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "docs", "11_accounting_worklist.md")
ST = os.path.join(ROOT, "data", "05_states.json")


def act(r):
    if r["態"] == "A":
        return "close（verdict=closed 已存在 ⟹ 補 state 即可）"
    j = r["判據"]
    if "🟢 已閉合" in j or "✅" in j or "已閉合" in j:
        return "close（原文自述已閉合 ⟹ 補 close）"
    if "部分閉合" in j or "🟡" in j:
        return "核殘項後 close；殘項另立（原文為部分閉合）"
    return "先核原文結論節再定"


def main():
    st = json.load(open(ST, encoding="utf-8"))
    rows = [r for r in st["mains"] + st["subs"] if r["態"] in ("A", "A2")]
    mains = [r for r in st["mains"] if r["態"] in ("A", "A2")]
    subs = [r for r in st["subs"] if r["態"] in ("A", "A2")]
    cnt = Counter(r["態"] for r in rows)
    print("M56 帳務工作單：%d 項（A %d／A2 %d；主 %d／子 %d）"
          % (len(rows), cnt["A"], cnt["A2"], len(mains), len(subs)))
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write("# M56 · 三件優先① 交付：v10 帳務清理工作單\n\n")
        fh.write("> 由 `scripts/14_worklist.py` 生成（重跑即重生）。\n")
        fh.write("> **執行權在 v10**：本 M 屬 v11，v11 → v10 禁推送（GN7），故呢份係清單唔係動作。\n")
        fh.write("> 每個 pid 只需按「建議動作」辦；判據已附原文引句，唔需要重新判。\n\n")
        fh.write("## 統計\n\n```text\n")
        fh.write("帳務總 %d ＝ A %d（state 滯後，verdict 已 closed）＋ A2 %d（原文自述閉合，register 從未 close）\n"
                 % (len(rows), cnt["A"], cnt["A2"]))
        fh.write("主 pid %d｜子項 %d（子項按父項一併 close 即可）\n```\n\n" % (len(mains), len(subs)))
        fh.write("## 主 pid（%d）\n\n" % len(mains))
        fh.write("| # | pid | register | 態 | 判據（原文引句） | 建議動作 |\n|:--|:--|:--|:--|:--|:--|\n")
        for i, r in enumerate(sorted(mains, key=lambda r: (r["態"], r["pid"])), 1):
            fh.write("| %d | `%s` | %s/%s | %s | %s | %s |\n"
                     % (i, r["pid"], r["state"], r["verdict"] or "-", r["態"],
                        r["判據"].replace("|", "/")[:170], act(r)))
        fh.write("\n## 子項（%d；父項 close 後一併處理）\n\n" % len(subs))
        fh.write("| pid | register | 態 | 來源 |\n|:--|:--|:--|:--|\n")
        for r in sorted(subs, key=lambda r: r["pid"]):
            fh.write("| `%s` | %s/%s | %s | %s |\n"
                     % (r["pid"], r["state"], r["verdict"] or "-", r["態"],
                        r["note"].replace("|", "/")[:140]))
        fh.write("\n## 預期效果\n\n```text\n")
        fh.write("v10 未閉合 226 → 真缺口 146（−80）；「open 87」內含 6 個已 verdict=closed。\n")
        fh.write("清零後 v10 之 open/partial 計數才可直接用於資源分配。\n```\n")
    print("docs → %s" % OUT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
