#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M31 scripts/14 — S12：退役值生命週期總表（S8／S9 合併）

目的：一支腳本報出全庫「退役值」之完整生命週期，取代逐輪分開跑 S8（同檔）＋S9（跨檔）。

欄位：
  ① token／源檔／退役行
  ② 同檔（源記錄內）殘留：未標之行數
  ③ 跨檔殘留：記錄 → 未標行數
  ④ 回執狀態：該記錄最後一次「→ M31」事件之時間（供判斷是否已回覆）
  ⑤ 生命週期判定：closed（同檔＋跨檔殘留皆 0）／open（有殘留）
輸出：data/14_s12_lifecycle.json
"""
import json
import os
import re

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = "/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture"
REG = "/home/wsl/Projects/IDCM-Original/problem_register/register.jsonl"
OUT = os.path.join(HERE, "data", "14_s12_lifecycle.json")
SELF = "main_problems/m31_record_layer_audit/"

MK = re.compile(r"作廢|作废|撤回|已廢止|不再採用|superseded|deprecated|obsolete")
POSAFTER = re.compile(r"(?:作廢|作废|撤回)[：:\s]*([-+]?\d+\.\d+)")
NOTRET = re.compile(r"生效值|真值|新值|改為|取代為|正典")
COND = re.compile(r"v1|v2|約定|分支|條件|僅對|若|固定符號")
MARKCTX = re.compile(r"作廢|作废|撤回|已廢|不再採用|舊|曾|前值|former|superseded|deprecated|obsolete")
# 引用／否證型上下文（他方正確引用本值並加以否定）⟹ 不計殘留
REFUTE = re.compile(r"否證|高於|真最小|其值|反例|原列|舊（本檔|層 ?C|曾 ?報")
NUMTOK = re.compile(r"[-+]?\d+\.\d+")


def ndigits(t):
    return len(re.sub(r"\D", "", t))


def read(p):
    with open(p, encoding="utf-8", errors="replace") as f:
        return f.read()


def extract_all():
    """★ v2：自行掃全庫找退役宣告（不再依賴 data/10_s8）。"""
    out = {}
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in (".git", "_backup")]
        for f in fn:
            if not f.endswith(".md"):
                continue
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, ROOT)
            if rel.startswith(SELF):
                continue
            for i, ln in enumerate(read(p).split("\n")):
                if not MK.search(ln) or COND.search(ln):
                    continue
                cand = []
                m = POSAFTER.search(ln)
                if m:
                    cand.append(m.group(1))
                for k in (x.start() for x in MK.finditer(ln)):
                    # ★ 緊鄰判定：token 之「結束位置」距退役詞 ≤12 字；視窗取 40 字以保留完整數值
                    base = max(0, k - 40)
                    seg = ln[base:k]
                    if NOTRET.search(seg):
                        continue
                    for m2 in NUMTOK.finditer(seg):
                        if k - (base + m2.end()) <= 12:
                            cand.append(m2.group(0))
                for t in cand:
                    t = t.lstrip("+")
                    if ndigits(t) < 8 or (t.startswith(("20", "19")) and len(t.split(".")[0]) == 4):
                        continue
                    out.setdefault(t, {"src": rel, "retire_line": i + 1,
                                       "retire_text": ln.strip()[:140]})
    return out


def receipts():
    """topic → 該 pid 最後一次「→ M31」之 ts"""
    last = {}
    if not os.path.exists(REG):
        return last
    for line in open(REG, encoding="utf-8"):
        try:
            r = json.loads(line)
        except Exception:
            continue
        if r.get("target_pid") == "M31":
            p = r.get("pid")
            for path in (r.get("ref") or "").split():
                key = path.split("/")[-2] if path.endswith(".md") else path
            if p:
                last[p] = max(last.get(p, ""), str(r.get("ts"))[:19])
    return last


def main():
    tokens = extract_all()
    rc = receipts()
    print("=" * 80)
    print("M31 S12 — 退役值生命週期總表（token → 同檔殘留 ／ 跨檔殘留 ／ 回執）")
    print("=" * 80)
    print(f"token = {len(tokens)}")

    # 掃全庫一次
    use = {t: [] for t in tokens}
    n = 0
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in (".git", "_backup")]
        for f in fn:
            if not (f.endswith(".md") or f.endswith(".json") or f.endswith(".log")):
                continue
            if f.endswith((".json", ".log")):
                try:
                    if os.path.getsize(p) > 4_000_000:
                        continue
                except OSError:
                    continue
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, ROOT)
            if rel.startswith(SELF):
                continue
            n += 1
            lines = read(p).split("\n")
            for i, ln in enumerate(lines):
                for t in tokens:
                    if t not in ln:
                        continue
                    ctx = "\n".join(lines[max(0, i - 2):i + 3])
                    rec = rel.split("/")[1] if rel.startswith("main_problems/") else "ROOT"
                    use[t].append({"file": rel, "record": rec, "line": i + 1,
                                   "marked": bool(MARKCTX.search(ctx) or REFUTE.search(ctx))})
    rows = []
    for t, hs in use.items():
        src_rec = tokens[t]["src"].split("/")[1]
        unmarked = [h for h in hs if not h["marked"]]
        same = [h for h in unmarked if h["record"] == src_rec]
        cross = {}
        for h in unmarked:
            if h["record"] == src_rec:
                continue
            cross.setdefault(h["record"], []).append(h["line"])
        rows.append({"token": t, "src": tokens[t]["src"], "retire_line": tokens[t]["retire_line"],
                     "n_same_residue": len(same), "cross_residue": {k: len(v) for k, v in cross.items()},
                     "n_cross_residue": sum(len(v) for v in cross.values()),
                     "status": "closed" if not unmarked else "open"})
    rows.sort(key=lambda r: -(r["n_same_residue"] + r["n_cross_residue"]))
    print(f"掃描 md = {n}")
    print()
    hdr = f"{'token':20s} {'同檔':>4s} {'跨檔':>4s}  跨檔記錄（行數）｜狀態"
    print(hdr)
    for r in rows:
        cr = "、".join(f"{k.split('_')[0]}:{v}" for k, v in sorted(r["cross_residue"].items(), key=lambda kv: -kv[1]))
        print(f"{r['token']:20s} {r['n_same_residue']:4d} {r['n_cross_residue']:4d}  {cr[:44]:44s}｜{r['status']}")
    print()
    print("回執（該記錄最後一次 → M31）：")
    for r in rows:
        recs = [r["src"].split("/")[1]] + list(r["cross_residue"])
        for rec in recs:
            pid = rec.split("_")[0].upper()
            print(f"   {r['token']:18s} {rec.split('_')[0]:5s} 回執 ts = {rc.get(pid, '—')}")
    op = [r for r in rows if r["status"] == "open"]
    print()
    print(f"★ 未閉合 token = {len(op)}／{len(rows)}")
    json.dump({"files": n, "tokens": len(tokens), "rows": rows,
               "open": len(op), "receipts": rc},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("written:", OUT)


if __name__ == "__main__":
    main()