#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M31 scripts/10 — S8：同檔自我否定掃描（N5）

問題（M28 final_result 實錄）：同檔內「X = a 作廢」與「裁定採用 X = a」並存，
後者無作廢標記 ⟹ 讀者無從判現行值。S1–S7 全部掃不到此類。

判準（寫死，跑前）：
1. 退役宣告行：含 作廢／作废／已廢止／撤回／不再採用／superseded／deprecated／obsolete，
   且該行（或同行 ±0）出現「符號 = 數值」或長精度數值（≥6 字元、含小數點）。
2. 抽出退役數值 token：長度 ≥6、含小數點、非年份（不匹配 20xx）、非行號引用（排除 `:1234`）。
3. 現行陳述行：同檔其他行含同一 token，且該行不含任何退役詞、不含「舊／曾／former／歷史／
   原值／對照」，且不以「作廢」所在表格列內出現。
4. 命中 = 檔內存在「退役 token 仍以現在式出現」且該行與任何退役詞距離 > 2 行。
   （距離 ≤2 行視為已就地標註 ⟹ 不計）
輸出：data/10_s8_supersede.json；只列風險，不改任何檔。
"""
import json
import os
import re

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = "/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture"
OUT = os.path.join(HERE, "data", "10_s8_supersede.json")
SELF = "main_problems/m31_record_layer_audit/"

RETIRE = re.compile(r"作廢|作废|已廢止|廢止|撤回|不再採用|superseded|deprecated|obsolete|已棄用")
SOFT = re.compile(r"舊|曾|former|歷史|原值|對照|替代約定|previous|前值|先前|早期|之前")
HIST = re.compile(r"觸發|提出|原稿|歷史|撤回|作廢|取代|更正|錯誤|誤寫|不再|已刪")
CURR = re.compile(r"現行|採用|裁定|正典|canon|定值|最終|result|⟹")
NUM = re.compile(r"\d+\.\d{4,}")
REPL = re.compile(r"→|⟹|改為|新值|取代|改稱|現為|now|becomes")


def read(p):
    with open(p, encoding="utf-8", errors="replace") as f:
        return f.read()


def tokens(line):
    out = []
    for m in NUM.finditer(line):
        t = m.group(0)
        if t.startswith(("20", "19")) and len(t.split(".")[0]) == 4:
            continue  # 年份
        out.append(t)
    return out


def scan(path, rel):
    lines = read(path).split("\n")
    retire = []  # (idx, token)
    for i, ln in enumerate(lines):
        if not RETIRE.search(ln):
            continue
        m = REPL.search(ln)
        retired_part = ln[:m.start()] if m else ln   # ★ 只取退役側，排除替換值
        for t in tokens(retired_part):
            retire.append((i, t))
    if not retire:
        return None
    hits = []
    for i, t in retire:
        others = [(j, lines[j]) for j, ln in enumerate(lines)
                  if j != i and t in ln]
        live, tierA = [], []
        for j, ln in others:
            if RETIRE.search(ln) or SOFT.search(ln):
                continue
            if any(abs(j - k) <= 2 for k, _ in retire):
                continue
            live.append(j + 1)
            if CURR.search(ln) and not HIST.search(ln):
                tierA.append(j + 1)
        if live:
            hits.append({"retired_at": i + 1, "token": t,
                         "live_lines": live[:6], "n_live": len(live),
                         "tierA": tierA[:6], "n_tierA": len(tierA),
                         "tierA_sample": (lines[tierA[0] - 1].strip()[:160] if tierA else ""),
                         "retire_line": lines[i].strip()[:160],
                         "live_sample": lines[live[0] - 1].strip()[:160]})
    if not hits:
        return None
    rec = rel.split("/")[1] if rel.startswith("main_problems/") else "ROOT"
    return {"file": rel, "record": rec, "hits": hits}


def main():
    found = []
    nfiles = 0
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in (".git", "_backup")]
        for f in fn:
            if not f.endswith(".md"):
                continue
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, ROOT)
            if rel.startswith(SELF):
                continue
            nfiles += 1
            r = scan(p, rel)
            if r:
                found.append(r)
    found.sort(key=lambda r: -sum(h["n_tierA"] for h in r["hits"]))
    print("=" * 78)
    print("M31 S8 — 同檔自我否定掃描（退役宣告 vs 仍現在式之值）")
    print("=" * 78)
    print(f"掃描 md = {nfiles}｜有退役宣告之檔 = ?（見下）｜命中檔 = {len(found)}")
    tot = sum(len(r["hits"]) for r in found)
    ta = sum(h["n_tierA"] for r in found for h in r["hits"])
    print(f"命中（檔 × 退役token）= {tot}｜Tier A（現行語氣且無歷史詞）= {ta}")
    from collections import Counter
    print("按記錄：", dict(Counter(r["record"] for r in found)))
    print()
    for r in found[:25]:
        print(f"── {r['file']}  ({len(r['hits'])} tokens)")
        for h in r["hits"][:5]:
            print(f"   {'★A' if h['n_tierA'] else '  B'} 退役 L{h['retired_at']} «{h['token']}» → 仍出現 {h['live_lines']}（{h['n_live']} 行；A={h['n_tierA']}）")
            print(f"      退役句: {h['retire_line'][:110]}")
            print(f"      現行句: {(h['tierA_sample'] or h['live_sample'])[:110]}")
    out = {"files": nfiles, "hit_files": len(found), "hits": tot, "tierA": ta, "found": found}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print()
    print("written:", OUT)


if __name__ == "__main__":
    main()