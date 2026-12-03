#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M31 scripts/11 — S9：退役值「跨檔」傳播掃描（N5 之第二層）

S8 只查【同檔】自我否定。真正的風險係：某檔宣告值作廢後，**其他記錄仍引用該值**。

輸入：data/10_s8_supersede.json 之退役 token（只取顯著位數 ≥7 者，避免 2.5600 型泛值）
判準：
  ① 對每 token，掃全庫 md（排除 m31）
  ② 命中行分三類：已標（行內或 ±2 行含 作廢／舊／曾／撤回／前值／former）
                  未標（其餘）
                  源檔（S8 原檔，已由 S8 裁定）
  ③ 報表：token → 使用記錄／檔數／未標行數（未標 > 0 即「傳播風險」）
輸出：data/11_s9_propagation.json
"""
import json
import os
import re

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = "/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture"
OUT = os.path.join(HERE, "data", "11_s9_propagation.json")
SELF = "main_problems/m31_record_layer_audit/"
MARK = re.compile(r"作廢|作废|撤回|已廢|不再採用|舊|曾|前值|former|superseded|deprecated|obsolete")
NUMTOK = re.compile(r"\d+\.\d+")


def sig(t):
    return len([c for c in t if c.isdigit()]) - len(t.split(".")[0].lstrip("0") or "0") + len(t.split(".")[0].lstrip("0") or "0")


def ndigits(t):
    return len(re.sub(r"\D", "", t))


def read(p):
    with open(p, encoding="utf-8", errors="replace") as f:
        return f.read()


MK2 = re.compile(r"作廢|作废|撤回|已廢止|不再採用|superseded|deprecated|obsolete")
POSAFTER = re.compile(r"(?:作廢|作废|撤回)[：:\s]*([-+]?\d+\.\d+)")
NOTRET = re.compile(r"生效值|真值|新值|改為|取代為|正典")
COND2 = re.compile(r"v1|v2|約定|分支|條件|僅對|若|固定符號")


def extract_tokens(s8):
    """鄰近規則抽取退役 token（v2）：不再信 S8 之切分。"""
    out = {}
    for f in s8["found"]:
        p = os.path.join(ROOT, f["file"])
        if not os.path.exists(p):
            continue
        for ln in read(p).split("\n"):
            if not MK2.search(ln) or COND2.search(ln):
                continue
            cand = []
            m = POSAFTER.search(ln)
            if m:
                cand.append(m.group(1))
            for k in (x.start() for x in MK2.finditer(ln)):
                seg = ln[max(0, k - 40):k]
                if NOTRET.search(seg):
                    continue
                nums = NUMTOK.findall(seg)
                if nums:
                    cand.append(nums[-1])
            for t in cand:
                t = t.lstrip("+")
                if ndigits(t) < 8:
                    continue
                if t.startswith(("20", "19")) and len(t.split(".")[0]) == 4:
                    continue
                out.setdefault(t, {"src": f["file"]})
    return out


def main():
    s8 = json.load(open(os.path.join(HERE, "data", "10_s8_supersede.json"), encoding="utf-8"))
    tokens = extract_tokens(s8)
    print("=" * 80)
    print("M31 S9 — 退役值跨檔傳播掃描（N5 第二層；token 顯著位數 ≥7）")
    print("=" * 80)
    print(f"退役 token（≥8 位、非條件式）= {len(tokens)}")

    # 掃全庫
    hits = {t: [] for t in tokens}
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
            lines = read(p).split("\n")
            for i, ln in enumerate(lines):
                for t in tokens:
                    if t not in ln:
                        continue
                    ctx = "\n".join(lines[max(0, i - 2):i + 3])
                    marked = bool(MARK.search(ctx))
                    rec = rel.split("/")[1] if rel.startswith("main_problems/") else "ROOT"
                    hits[t].append({"file": rel, "line": i + 1, "record": rec,
                                    "marked": marked,
                                    "is_src": rel == tokens[t]["src"],
                                    "text": ln.strip()[:150]})
    print(f"掃描 md = {nfiles}")
    print()
    rows = []
    for t, hs in hits.items():
        ext = [h for h in hs if not h["is_src"]]
        unmarked_ext = [h for h in ext if not h["marked"]]
        recs = sorted({h["record"] for h in ext})
        rows.append({"token": t, "src": tokens[t]["src"],
                     "n_all": len(hs), "n_ext": len(ext), "n_ext_unmarked": len(unmarked_ext),
                     "records": recs, "examples": unmarked_ext[:4]})
    rows.sort(key=lambda r: -r["n_ext_unmarked"])
    print(f"{'token':22s} {'源':36s} {'外檔':>4s} {'未標':>4s}  記錄")
    for r in rows:
        print(f"{r['token']:22s} {r['src'].split('/')[-1][:34]:36s} {r['n_ext']:4d} {r['n_ext_unmarked']:4d}  {','.join(x.split('_')[0] for x in r['records'])[:60]}")
    risk = [r for r in rows if r["n_ext_unmarked"]]
    print()
    print(f"★ 跨檔傳播風險（未標 > 0）= {len(risk)}")
    for r in risk[:8]:
        print(f"── {r['token']}（源 {r['src']}）未標 {r['n_ext_unmarked']} 行")
        for e in r["examples"]:
            print(f"     {e['file']}:{e['line']}  {e['text'][:100]}")
    json.dump({"files": nfiles, "tokens": len(tokens), "rows": rows,
               "risk_tokens": len(risk)}, open(OUT, "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("written:", OUT)


if __name__ == "__main__":
    main()