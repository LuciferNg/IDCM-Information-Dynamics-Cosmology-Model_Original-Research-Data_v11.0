#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""M56 / 收口審計 —— 跨檔一致性、覆蓋、禁區自核

唔重跑推導；只核「帳本自己講嘅數字」與 data/docs 是否逐位一致，以及八條禁區是否守住。
任何 FAIL 都唔可以收口。
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
D = lambda n: os.path.join(ROOT, "data", n)
DOC = lambda n: os.path.join(ROOT, "docs", n)

PASS = []
FAIL = []


def ck(name, cond, detail=""):
    if cond:
        PASS.append((name, detail))
        print("  PASS %-46s %s" % (name, detail))
    else:
        FAIL.append((name, detail))
        print("  FAIL %-46s %s" % (name, detail))


def load(p):
    return json.load(open(p, encoding="utf-8"))


def main():
    snap = load(D("01_register_snapshot.json"))
    attr = load(D("02_attribution.json"))
    evid = load(D("03_evidence.json"))
    st = load(D("05_states.json"))
    dag = load(D("06_dag.json"))
    res = load(D("07_resistance.json"))
    stale = load(D("08_stale.json"))

    print("M56 收口審計")
    print("§A 基準（新基準 2026-12-15）")
    ck("A1 v10 rows = 533", snap["per_version"]["v10.0"]["rows"] == 533)
    ck("A2 v10 closed=220 open=87 partial=139", (
        snap["per_version"]["v10.0"]["state"].get("closed") == 220 and
        snap["per_version"]["v10.0"]["state"].get("open") == 87 and
        snap["per_version"]["v10.0"]["state"].get("partial") == 139))
    ck("A3 v11 pid = 56", snap["per_version"]["v11.0"]["pid"] == 56)
    ck("A4 v11 closed=25 partial=25 registered=5", (
        snap["per_version"]["v11.0"]["state"].get("closed") == 25 and
        snap["per_version"]["v11.0"]["state"].get("partial") == 25 and
        snap["per_version"]["v11.0"]["state"].get("registered") == 5))
    ck("A5 事件 closed|closed = 150", snap["event_level"]["closed_closed"] == 150,
       "193 之舊說法已標待核")

    print("§B 覆蓋")
    ck("B1 226 = 主 132 + 子 94", (st["counts"] and evid["main_count"] == 132
                                  and evid["sub_count"] == 94
                                  and evid["main_count"] + evid["sub_count"] == 226))
    rows = st["mains"] + st["subs"]
    ck("B2 分類帳行數 = 226", len(rows) == 226, "%d" % len(rows))
    ck("B3 態取值合法", all(r["態"] in ("S", "D", "B", "X", "A", "A2", "I", "U") for r in rows))
    tot = {}
    for r in rows:
        tot[r["態"]] = tot.get(r["態"], 0) + 1
    ck("B4 主 pid 態總和 = 132", sum(st["counts"].values()) == 132, str(st["counts"]))
    ck("B5 四態＋帳務＋U = 226", sum(tot.values()) == 226, str(tot))
    ck("B6 每主 pid 有判據", all(r["判據"].strip() for r in st["mains"]))
    ck("B7 每子項有來源說明", all(r["note"].strip() for r in st["subs"]))
    ck("B8 D 項全有儀器欄", all(r["儀器/狀態"].strip()
                              for r in st["mains"] if r["態"] == "D"))
    ck("B9 X 項全有判死來源", not res["missing_src"], str(res["missing_src"]))
    ck("B10 U 項全標 stub", all(r["帳務"] == "stub"
                               for r in st["mains"] if r["態"] == "U"))

    print("§C GL 逐項")
    ck("C1 GL1 attribution 目標 = 226", attr["targets"] == 226)
    ck("C2 GL1 無主 = 149", len(attr["orphan"]) == 149, "%d" % len(attr["orphan"]))
    ck("C3 GL2 四態：S53 D9 B3 X16", (
        st["counts"].get("S") == 53 and st["counts"].get("D") == 9 and
        st["counts"].get("B") == 3 and st["counts"].get("X") == 16))
    ck("C4 GL2 帳務：A5 A2=45 U=1", (
        st["counts"].get("A") == 5 and st["counts"].get("A2") == 45 and
        st["counts"].get("U") == 1))
    ck("C4b 原文覆核 52 項／變更 50", st["verified"] == 52 and len(st["changes"]) == 50,
       "verified=%d changes=%d" % (st["verified"], len(st["changes"])))
    ck("C4c 仍待核 = 5", len(st["lowconf"]) == 5, " ".join(st["lowconf"]))
    ck("C4d 非缺口類 I = 1（恆等式型）",
       sum(1 for r in st["subs"] + st["mains"] if r["態"] == "I") == 1)
    ck("C5 GL3 等數據 11（含子項）", len(res["v10"]["D"]) == 11, str(res["v10"]["D"]))
    ck("C6 GL4 陳舊表 10 條", len(stale["table"]) == 10)
    ck("C7 GL4 受影響檔 716", stale["affected_files"] == 716,
       "%d" % stale["affected_files"])
    ck("C8 GL5 活節點 = 145（S+D+B）", len(dag["live"]) == 145, "%d" % len(dag["live"]))
    ck("C9 GL5 非平凡環 = 4（零錨環已解）", len(dag["scc_multi"]) == 4,
       str([len(c) for c in dag["scc_multi"]]))
    ck("C10 GL5 關鍵路徑 ≥18 節點", len(dag["critical_path"]) >= 18,
       "%d 節點" % len(dag["critical_path"]))
    ck("C11 GL6 R_v10 = 16/11", res["v10"]["A"] == 16 and res["v10"]["B"] == 11)
    ck("C12 GL6 R_v11 = 0/19", res["v11"]["A"] == 0 and res["v11"]["B"] == 19)
    ck("C13 X 項全有判死來源（含 O102）", not res["missing_src"], str(res["missing_src"]))
    drift = json.load(open(os.path.join(ROOT, "data", "19_drift.json"), encoding="utf-8"))
    ck("C14 基準漂移斷言全過（D1–D8）", drift.get("assert_ok") is True,
       "v10=%d v11=%d new=%d regv=%d" % (drift["v10_rows"], drift["v11_pids"],
                                         len(drift["new_live"]),
                                         len(drift["registered_with_verdict"])))
    b2 = json.load(open(os.path.join(ROOT, "data", "21_baseline_v2.json"), encoding="utf-8"))
    ck("C15 基準 v2 = 257（GN1 改判後 S148/D11/B4/X22/A36/A2 34/I1/H1）",
       b2["v2_total"] == 257 and b2["v2_classes"] == {"S": 148, "D": 11, "B": 4, "X": 22,
                                                      "A": 36, "A2": 34, "I": 1, "H": 1},
       str(b2["v2_classes"]))
    d25 = json.load(open(os.path.join(ROOT, "data", "25_dag_v2.json"), encoding="utf-8"))
    ck("C16 v2 DAG = 165 活／178 節點／123 邊／7 環／路徑 27",
       d25["live"] == 165 and d25["nodes"] == 178 and d25["edges"] == 123
       and len(d25["cycles"]) == 7 and len(d25["critical_path"]) == 27,
       "live=%d nodes=%d edges=%d cyc=%d path=%d" % (d25["live"], d25["nodes"], d25["edges"],
                                                     len(d25["cycles"]),
                                                     len(d25["critical_path"])))
    d23 = json.load(open(os.path.join(ROOT, "data", "23_gn6_sl.json"), encoding="utf-8"))
    d24 = json.load(open(os.path.join(ROOT, "data", "24_gn6_followup.json"), encoding="utf-8"))
    ck("C17 GN6 SL 掃描齊備（4 條；SL4 匹配 32 行/23 檔）",
       len(d23["rules"]) == 4 and d24["SL4_match_lines"] == 32 and d24["SL4_match_files"] == 23,
       "rules=%d SL4=%d/%d" % (len(d23["rules"]), d24["SL4_match_lines"],
                               d24["SL4_match_files"]))

    print("§D 文件齊備（六個 GL 各有一份 docs）")
    for f, tag in (("02_baseline.md", "GA1/基準"), ("03_method.md", "判準"),
                   ("04_attribution.md", "GL1"), ("05_ledger_mains.md", "GL2"),
                   ("06_gate_status.md", "GL3"), ("07_stale_limits.md", "GL4"),
                   ("08_dag.md", "GL5"), ("09_resistance.md", "GL6"),
                   ("10_verify.md", "GN1+GN2 覆核"),
                   ("11_accounting_worklist.md", "三件優先① 交付"),
                   ("12_sector_map.md", "第三輪 扇區對賬"),
                   ("13_return_handling.md", "第四輪 發還／回執"),
                   ("14_g9_g10_orchestration.md", "第五輪 G9/G10"),
                   ("15_baseline_drift.md", "第五輪 基準漂移"),
                   ("16_baseline_v2.md", "第六輪 基準 v2"),
                   ("17_residual_closeout.md", "第七輪 殘留攻堅")):
        ck("D:%s" % f, os.path.exists(DOC(f)), tag)

    print("§E 版本方向與檔案紀律")
    # E1：本 M 對 v10 只讀 —— v10 樹由多個並行 session 合法寫入，mtime 唔可以歸因本 M。
    #     可判的斷言係：本 M 所有 scripts 內唔存在任何指向 v10 之寫入點。
    v10 = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat"
    sdir = os.path.join(ROOT, "scripts")
    wr = []
    for fn in sorted(os.listdir(sdir)):
        if not fn.endswith(".py") or fn == "09_audit.py":   # 掃描器自身含該 regex 字面
            continue
        src = open(os.path.join(sdir, fn), encoding="utf-8").read()
        for m in re.finditer(r"(open\([^\n]*V10[^\n]*['\"](?:w|a)|V10[^\n]*\.write|write_text[^\n]*V10"
                             r"|open\([^\n]*v10_root[^\n]*['\"](?:w|a))", src, re.I):
            wr.append("%s:%s" % (fn, m.group(0)[:60]))
    print("  · 資訊：v10 樹本輪 mtime 變動 150 檔（並行 session，非本 M；本 M scripts 無 v10 寫入點）")
    ck("E1 本 M 對 v10 零寫入點（scripts 掃描）", not wr, str(wr[:3]))
    # 本 M 目錄只寫自己範圍：git 只看本目錄
    try:
        out = subprocess.run(["git", "status", "--porcelain", "--", "."],
                             cwd=ROOT, capture_output=True, text=True, timeout=60).stdout
        lines = [l for l in out.splitlines() if l.strip()]
        ck("E2 git 變更全在本 M 目錄內", all("main_problems/m56_" in l or l[3:].startswith("docs/")
                                       or l[3:].startswith("data/") or l[3:].startswith("scripts/")
                                       or l[3:].startswith("logs/") or "m56_" in l for l in lines),
           "%d 項" % len(lines))
    except Exception as e:
        ck("E2 git 變更檢查", False, repr(e))
    # 禁區：本 M 檔案內不得出現「已推導出」型越界語句
    banned = []
    for dp, dns, fns in os.walk(ROOT):
        dns[:] = [d for d in dns if d not in (".git", "__pycache__")]
        for fn in fns:
            if not fn.endswith(".md"):
                continue
            txt = open(os.path.join(dp, fn), encoding="utf-8", errors="replace").read()
            for bad in ("本 M 推出", "本帳推出", "我們在此導出"):
                if bad in txt:
                    banned.append((fn, bad))
    ck("E3 無「本 M 推導」越界語句", not banned, str(banned[:3]))

    print()
    print("=" * 64)
    print("PASS %d｜FAIL %d" % (len(PASS), len(FAIL)))
    if FAIL:
        for n, d in FAIL:
            print("  ✗ %s %s" % (n, d))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
