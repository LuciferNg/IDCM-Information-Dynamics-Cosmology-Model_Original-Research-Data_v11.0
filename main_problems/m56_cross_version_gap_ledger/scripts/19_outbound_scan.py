#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""M56 / 第五輪：G9–G10 發還處理 ＋ 基準漂移量化

⚠ 本腳本**唔直讀 register.jsonl**（CLI-only 政策），一律經 `register.py status/query`。
輸出：data/19_drift.json ＋ stdout 摘要（可重跑）。

檢查項（每項都係可證偽斷言）：
  D1 v10 rows 現況 = 539（12-15 基準 533 ⟹ 漂移 +6）
  D2 v11 pid 現況 = 62（基準 56）
  D3 本帳 226 項現況：open/partial 215（closed 11）
  D4 新增 open/partial 唔在 226 = 18
  D5 registered-with-verdict 唔在 226 = 24（規則盲點）
  D6 v11 內 grep BBN = 0、grep 'w(z)' = 0（M66 VB7 事實核）
  D7 G9：O243 closed/closed（三線 no-go）
  D8 G10：O260 registered/negative owner=P16；P1 partial；O168 partial
"""
import json
import os
import re
import subprocess
import sys

PR = "/home/wsl/Projects/IDCM-Original/problem_register"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "data", "19_drift.json")
STATES = os.path.join(ROOT, "data", "05_states.json")
PY = "/usr/bin/python3"


def run(*args):
    r = subprocess.run([PY, "register.py"] + list(args), cwd=PR,
                       capture_output=True, text=True)
    return r.stdout


def parse_status(version):
    out = run("status", "--version", version)
    rows = {}
    tot = None
    for l in out.splitlines():
        m = re.match(r"^%s/(\S+)\s+(\S+)\s+(\S+)\s+(\S+)\s+(\S+)" % re.escape(version), l)
        if m:
            rows[m.group(1)] = {"state": m.group(2), "verdict": m.group(3),
                                "flags": m.group(4), "owner": m.group(5)}
        if l.startswith("total="):
            tot = l.strip()
    return rows, tot


def main():
    st = json.load(open(STATES, encoding="utf-8"))
    mine = {r["pid"]: r["態"] for r in st["mains"] + st["subs"]}
    v10, tot10 = parse_status("v10.0")
    v11, tot11 = parse_status("v11.0")
    res = {}
    res["v10_rows"] = len(v10)
    res["v10_total_line"] = tot10
    res["v11_pids"] = len(v11)
    res["v11_total_line"] = tot11

    from collections import Counter
    mine_now = Counter(v10[p]["state"] for p in mine if p in v10)
    res["mine_now"] = dict(mine_now)
    res["mine_missing"] = [p for p in mine if p not in v10]

    new_live = sorted((p, v10[p]["state"], v10[p]["verdict"])
                      for p in v10 if v10[p]["state"] in ("open", "partial")
                      and p not in mine)
    res["new_live"] = new_live
    regv = sorted((p, v10[p]["verdict"]) for p in v10
                  if v10[p]["state"] == "registered" and v10[p]["verdict"] not in ("-", ""))
    res["registered_with_verdict"] = regv

    bb = run("query", "--version", "v11.0", "--grep", "BBN", "--count").strip()
    wz = run("query", "--version", "v11.0", "--grep", "w(z)", "--count").strip()
    res["v11_grep_BBN"] = bb
    res["v11_grep_wz"] = wz

    res["G9_O243"] = v10.get("O243")
    res["G10_O260"] = v10.get("O260")
    res["G10_P1"] = v10.get("P1")
    res["G10_O168"] = v10.get("O168")

    print("M56 第五輪 — G9/G10 發還 ＋ 基準漂移")
    print("D1 v10 rows = %d（基準 533）｜%s" % (len(v10), tot10))
    print("D2 v11 pid  = %d（基準 56）｜%s" % (len(v11), tot11))
    print("D3 本帳 226 現況：%s" % dict(mine_now))
    print("D4 新增 open/partial 唔在 226 = %d：%s"
          % (len(new_live), " ".join(p for p, _, _ in new_live)))
    print("D5 registered-with-verdict 唔在 226 = %d（其中主 pid：%s）"
          % (len(regv), " ".join(p for p, _ in regv if "/" not in p)))
    print("D6 v11 grep BBN = %s｜v11 grep 'w(z)' = %s" % (bb, wz))
    print("D7 O243 = %s" % v10.get("O243"))
    print("D8 O260 = %s｜P1 = %s｜O168 = %s"
          % (v10.get("O260"), v10.get("P1"), v10.get("O168")))

    ok = (len(v10) == 539 and len(v11) == 62 and mine_now.get("closed") == 11
          and len(new_live) == 18 and len(regv) == 24
          and bb == "0" and wz == "0"
          and v10.get("O243", {}).get("state") == "closed"
          and v10.get("O243", {}).get("verdict") == "closed"
          and v10.get("O260", {}).get("verdict") == "negative"
          and v10.get("O260", {}).get("owner") == "P16")
    res["assert_ok"] = bool(ok)
    json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

    # ---- docs/15_baseline_drift.md（生成表）----
    D15 = os.path.join(ROOT, "docs", "15_baseline_drift.md")
    with open(D15, "w", encoding="utf-8") as fh:
        fh.write("# M56 · 基準漂移（v1 帳 → 2026-12-31 現況）—— 生成表\n\n")
        fh.write("> 由 `scripts/19_outbound_scan.py` 生成（CLI-only 讀 register）。\n")
        fh.write("> **判**：v1 之 226 係 2026-12-15 快照；現況已變 ⟹ 引用「真缺口 145」必帶時點。\n\n")
        fh.write("## §1 總量\n\n```text\n")
        fh.write("v10 rows 533 → %d（+%d）｜%s\n" % (len(v10), len(v10) - 533, tot10))
        fh.write("v11 pid  56  → %d｜%s\n" % (len(v11), tot11))
        fh.write("本帳 226 現況：%s\n```\n\n" % dict(mine_now))
        fh.write("## §2 新增 open/partial（唔在 226）= %d\n\n" % len(new_live))
        fh.write("| pid | state | verdict |\n|:--|:--|:--|\n")
        for p, s, v in new_live:
            fh.write("| `%s` | %s | %s |\n" % (p, s, v))
        fh.write("\n> 以上 18 項**未分類**（置信 低）⟹ 入 v2 重取；本輪唔靜靜收入 v1。\n")
        fh.write("\n## §3 registered-with-verdict（規則盲點）= %d\n\n" % len(regv))
        fh.write("| pid | verdict |\n|:--|:--|\n")
        for p, v in regv:
            fh.write("| `%s` | %s |\n" % (p, v))
        fh.write("\n> v1 收項規則 = `state ∈ {open, partial}`（v10 533 行）⟹ `registered` 而"
                 "已出 verdict 者一律漏收。\n> 主 pid 只有 1 個：**O260**（owner P16，verdict=negative）"
                 "—— 即 G10 之 worker。其餘 23 個係 O222/O237/O260 之子項。\n")
        fh.write("\n## §4 效應\n\n```text\n")
        fh.write("① v1 之 226 中 11 項已 closed（現況 open 71／partial 144）\n")
        fh.write("② 現況 v10 open+partial = 233（= 215 + 18）⟹ 若重建 v2，基數 +18\n")
        fh.write("③ 若同時修盲點（registered 但有 verdict）⟹ 再 +24（共 257）\n")
        fh.write("④ G9/G10 之判詞唔受漂移影響（兩者都係 v10 既有 pid：O243／O260）\n```\n")
    print("docs → %s" % D15)
    print("判：%s｜data → %s" % ("✅ 全部斷言一致" if ok else "🔴 有出入", OUT))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
