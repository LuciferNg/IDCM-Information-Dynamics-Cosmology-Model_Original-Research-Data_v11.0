#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M31 scripts/28 — S26：全庫殘留儀表板（三家族合一）

家族：
  N_d     11 行（S21／S22）—— 常數清單寫 N_d = 88
  m_h     13 行（S24）—— 層 C 舊值 10.0629631
  conv     3 行（S14）—— 除數 ↔ 鏈名 鏡像倒置（M6）
合計 27 行；每行三態 open／corrected／fixed（三層作用域，見 skill §3.5）
一跑即報總進度 k/27，並 append 歷史。
用法：python3 scripts/28_s26_dashboard.py [--selftest]
輸出：data/28_dashboard.json｜data/28_dashboard_history.jsonl
"""
import datetime
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.join("/home/wsl/Projects/IDCM-Original", "IDCM-v11.0--Reality-Architecture")
OUT = os.path.join(HERE, "data", "28_dashboard.json")
HIST = os.path.join(HERE, "data", "28_dashboard_history.jsonl")
BASE = os.path.join(HERE, "data", "28_dashboard_baseline.json")

FIX = re.compile(r"作廢|作废|已作廢|superseded|deprecated|已改|更正|屬誤|讀作|78\.9157|Layer D|倒置")
# ★ 更正記述必須【同時提及該家族之標的】，否則鄰段任何「更正」二字都會觸發（假 corrected）
REQ = {
    "N_d": (re.compile(r"N_?d"), re.compile(r"88|44")),
    "m_h": (re.compile(r"m_h"), re.compile(r"10\.06|78\.91")),
    "conv": (re.compile(r"除數|環鏈|Dirichlet"), re.compile(r"環鏈|Dirichlet|90|88")),
}


def load_families():
    """三支基線併成一個 dashboard 基線"""
    if os.path.exists(BASE):
        return json.load(open(BASE, encoding="utf-8"))
    rows = []
    nd = json.load(open(os.path.join(HERE, "data", "24_watchlist_baseline.json"), encoding="utf-8"))["rows"]
    for r in nd:
        rows.append({"family": "N_d", **{k: r[k] for k in ("file", "line", "text")}})
    mh = json.load(open(os.path.join(HERE, "data", "26_mh_baseline.json"), encoding="utf-8"))["rows"]
    for r in mh:
        rows.append({"family": "m_h", **{k: r[k] for k in ("file", "line", "text")}})
    conv = json.load(open(os.path.join(HERE, "data", "16_s14_mirror.json"), encoding="utf-8"))["found"]
    for r in conv:
        rows.append({"family": "conv", "file": r["file"], "line": r["line"], "text": r["text"]})
    base = {"frozen_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"), "rows": rows}
    json.dump(base, open(BASE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    return base


# 家族 → (模式, 必須全部出現之 token)。mode "line"＝標記行自身須含全部 token；"window"＝±3 行內
BLANKET_TOK = {"m_h": ("window", ("10.0629631", "4M₀/√123")),
               "N_d": ("line", ("N_d", "88")),
               "conv": ("line", ("除數", "鏈"))}
_bl_cache = {}


def blanket_clause(rec, family):
    """記錄級【一律條款】：某檔內有「一律/全部/凡 … 歷史值/作廢 … 且提及該 token」⟹ 全記錄視為已宣告"""
    key = (rec, family)
    if key in _bl_cache:
        return _bl_cache[key]
    d = os.path.join(ROOT, "main_problems", rec)
    hit = None
    if os.path.isdir(d):
        for dp, dn, fn in os.walk(d):
            dn[:] = [x for x in dn if x not in ("data", "_backup")]
            for f in fn:
                if not f.endswith(".md"):
                    continue
                try:
                    txt = open(os.path.join(dp, f), encoding="utf-8", errors="replace").read()
                except OSError:
                    continue
                lines = txt.split("\n")
                for idx, ln in enumerate(lines):
                    if not (re.search(r"一律|全部|凡|皆|均|一概|正名|讀作|读作", ln)
                            and re.search(r"歷史值|作廢|已作廢|舊值|正名|讀作|读作", ln)):
                        continue
                    mode, toks = BLANKET_TOK.get(family, ("line", ()))
                    scope = ln if mode == "line" else "\n".join(lines[max(0, idx - 3):idx + 4])
                    if toks and all(t in scope for t in toks):
                        hit = f"{f}: {ln.strip()[:110]}"
                        break
                if hit:
                    break
            if hit:
                break
    _bl_cache[key] = hit
    return hit


def status_of(r):
    p = os.path.join(ROOT, r["file"])
    if not os.path.exists(p):
        return "file-missing", None, None
    lines = open(p, encoding="utf-8", errors="replace").read().split("\n")
    tgt = re.sub(r"\s+", " ", r["text"]).strip()[:60]
    hit = [i for i, ln in enumerate(lines) if re.sub(r"\s+", " ", ln).strip().startswith(tgt)]
    if not hit:
        return "fixed", None, None
    i = hit[0]
    ctx = [ln for j, ln in enumerate(lines[max(0, i - 8):i + 9], start=max(0, i - 8)) if j != i]
    a, b = REQ[r["family"]]
    trig = next((c.strip()[:110] for c in ctx if FIX.search(c) and a.search(c) and b.search(c)), None)
    if trig:
        return "corrected", i + 1, trig
    rec = r["file"].split("/")[1] if r["file"].startswith("main_problems/") else "ROOT"
    bl = blanket_clause(rec, r["family"])
    if bl:
        return "blanket", i + 1, bl
    return "open", i + 1, None


def main():
    base = load_families()
    rows = base["rows"]
    print("=" * 84)
    print("M31 S26 — 全庫殘留儀表板（N_d 11 ＋ m_h 13 ＋ conv 3 = 27）")
    print("=" * 84)
    res, per_fam = [], {}
    for r in rows:
        st, now, trig = status_of(r)
        res.append({**r, "status": st, "now_line": now, "trigger": trig})
        d = per_fam.setdefault(r["family"], {})
        d[st] = d.get(st, 0) + 1
    for fam in ("N_d", "m_h", "conv"):
        sub = [x for x in res if x["family"] == fam]
        print(f"\n[{fam}] {per_fam.get(fam, {})}")
        for x in sub:
            mark = {"open": "🔴", "corrected": "🟡", "fixed": "✅", "blanket": "🟢",
                    "file-missing": "⚫"}[x["status"]]
            line = f"  {mark} {x['file'].split('/')[-1]}:{x.get('now_line') or x['line']}"
            if x["status"] in ("corrected", "blanket"):
                line += f"  ⟵ {x['trigger']}"
            print(line)
    cnt = {}
    for x in res:
        cnt[x["status"]] = cnt.get(x["status"], 0) + 1
    done = cnt.get("fixed", 0) + cnt.get("corrected", 0) + cnt.get("blanket", 0)
    print(f"\n{'=' * 84}\n總進度 {done}/{len(res)}｜{cnt}")
    json.dump({"ts": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
               "counts": cnt, "per_family": per_fam, "progress": f"{done}/{len(res)}", "rows": res},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with open(HIST, "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"ts": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
                             "progress": f"{done}/{len(res)}", "counts": cnt,
                             "per_family": per_fam}, ensure_ascii=False) + "\n")
    print("written:", OUT)
    return 0


def selftest():
    base = load_families()
    r = dict(base["rows"][0])
    r["text"] = "__M31_DASHBOARD_SELFTEST_不存在_7c1__"
    st, _, _ = status_of(r)
    print(f"[selftest] 注入不存在文字 ⟹ status={st}（期望 fixed）")
    return 0 if st == "fixed" else 2


if __name__ == "__main__":
    sys.exit(selftest() if "--selftest" in sys.argv else main())