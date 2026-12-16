#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""oneoff：M15 待承接清單（register 語義，含終端標記）。跑完即刪。"""
import json

REG = "/home/wsl/Projects/IDCM-Original/problem_register/register.jsonl"
ME = "M15"
rows = [json.loads(l) for l in open(REG, encoding="utf-8") if l.strip()]


def norm(x):
    return str(x or "").strip().upper().replace("V11.0/", "").replace("V10.0/", "")


def answered(r):
    return any(norm(e.get("pid")) == ME and norm(e.get("target_pid")) == norm(r.get("pid"))
               and (e.get("ts") or "") >= (r.get("ts") or "")
               and e.get("kind") in ("handed_off", "handoff_withdrawn") for e in rows)


pend = [r for r in rows if norm(r.get("target_pid")) == ME and r.get("kind") == "handed_off" and not answered(r)]
cur = {}
for r in pend:
    s = norm(r.get("pid"))
    if s not in cur or r["ts"] > cur[s]["ts"]:
        cur[s] = r
print("待承接來源:", len(cur))
for s, r in sorted(cur.items(), key=lambda kv: kv[1]["ts"]):
    print("=" * 95)
    print(f"[{r['ts'][:19]}] {s} :: ref={r.get('ref')}")
    print(r.get("note"))