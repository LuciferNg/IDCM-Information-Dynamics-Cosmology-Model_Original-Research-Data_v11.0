#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""M56 / GA3-prep — 逐項證據抽取（帳務層 L1）

由 register.jsonl 抽每個 pid 之：state／verdict／flags／owner／title／created／last_ts
＋最後 3 條事件之 (kind, ts, note, ref, target_pid)（＝該項自報狀態，非我推測）
＋父 pid（sub-item 歸戶）＋ v11 足跡（併入 GA2）

輸出：data/03_evidence.json；stdout 只印摘要（全量在 json，避免污染 context）。
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
REG = "/home/wsl/Projects/IDCM-Original/problem_register/register.jsonl"
SNAP = os.path.join(ROOT, "data", "01_register_snapshot.json")
ATTR = os.path.join(ROOT, "data", "02_attribution.json")
OUT = os.path.join(ROOT, "data", "03_evidence.json")


def main():
    snap = json.load(open(SNAP, encoding="utf-8"))
    attr = json.load(open(ATTR, encoding="utf-8"))
    attr_by = {r["pid"]: r for r in attr["rows"]}
    probs = {p["pid"]: p for p in snap["problems"]}

    events = {}
    with open(REG, encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            r = json.loads(line)
            pid = r.get("pid")
            if not pid:
                continue
            events.setdefault(pid, []).append(r)

    targets = [p for p in snap["problems"]
               if p["version"] == "v10.0" and p["state"] in ("open", "partial")]
    rows = []
    for p in targets:
        pid = p["pid"]
        ev = events.get(pid, [])
        tail = [{"kind": e.get("kind"), "ts": e.get("ts"),
                 "note": (e.get("note") or "")[:300],
                 "verdict": e.get("verdict"), "state": e.get("state"),
                 "ref": e.get("ref"), "target_pid": e.get("target_pid")}
                for e in ev[-3:]]
        # 收件：他人向本 pid 之 handoff（未回應者＝真依賴）
        inbox = [{"from": e.get("pid"), "ts": e.get("ts"), "kind": e.get("kind"),
                  "note": (e.get("note") or "")[:200], "ref": e.get("ref")}
                 for e in events_all(events).get(pid, [])
                 if e.get("target_pid") == pid and e.get("pid") != pid][-4:]
        parent = pid.split("/")[0] if "/" in pid else None
        a = attr_by.get(pid)
        if a is None and parent:
            a = attr_by.get(parent)
        rows.append({
            "pid": pid, "parent": parent, "kind": "sub" if parent else "main",
            "state": p["state"], "verdict": p["verdict"], "flags": p["flags"],
            "owner": p["owner"], "title": (p["title"] or ""),
            "created": (p["created_ts"] or "")[:10],
            "last_ts": p["last_ts"], "n_events": len(ev),
            "tail": tail, "inbox": inbox,
            "v11_footprint": None if a is None else {
                "mentions": a["mentions"], "by_m": a["by_m"],
                "dead_m": a["dead_m"], "live_m": a["live_m"],
                "via_parent": bool(parent and attr_by.get(pid) is None)},
        })

    mains = [r for r in rows if r["kind"] == "main"]
    subs = [r for r in rows if r["kind"] == "sub"]
    print("M56/GA3-prep — 逐項證據")
    print("v10 未閉合 %d = 主 pid %d ＋ 子項 %d" % (len(rows), len(mains), len(subs)))
    print()
    print("主 pid 清單（%d）：" % len(mains))
    print("  " + " ".join(sorted(r["pid"] for r in mains)))
    print()
    par = {}
    for r in subs:
        par[r["parent"]] = par.get(r["parent"], 0) + 1
    print("子項歸戶：")
    for k in sorted(par, key=lambda x: -par[x]):
        print("  %-8s %d 子項  (state/verdict = %s/%s)"
              % (k, par[k], probs[k]["state"], probs[k]["verdict"]))
    print()
    stale = [r["pid"] for r in rows if r["verdict"] == "closed" and r["state"] != "closed"]
    print("帳務異常 A：verdict=closed 但 state≠closed（%d）%s" % (len(stale), " ".join(stale)))
    nover = [r["pid"] for r in rows if r["verdict"] is None]
    print("帳務異常 B：verdict 空（%d）%s" % (len(nover), " ".join(nover)))
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump({"rows": rows, "main_count": len(mains), "sub_count": len(subs),
                   "stale_state": stale, "no_verdict": nover}, fh,
                  ensure_ascii=False, indent=1)
    print()
    print("data → %s" % OUT)
    return 0


def events_all(events):
    return events


if __name__ == "__main__":
    sys.exit(main())
