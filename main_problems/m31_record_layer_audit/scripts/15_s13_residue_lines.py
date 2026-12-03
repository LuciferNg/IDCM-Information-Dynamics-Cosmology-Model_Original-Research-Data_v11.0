#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M31 scripts/15 — S13：殘留逐行清單產生器（供各記錄一次過 patch）

輸入：data/14_s12_lifecycle.json（S12 生命週期）
輸出：
  ① data/15_residue_lines.json —— 逐 token × 記錄 × 行（file / line / text / marked）
  ② docs/07_residue_line_lists.md —— 人可讀清單（每記錄一節，供 handoff 引用）
只列不改。
"""
import json
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = "/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture"
SELF = "main_problems/m31_record_layer_audit/"
REFUTE = ["否證", "高於", "真最小", "其值", "反例", "原列", "層 C", "曾報", "自報"]
MARKCTX = ["作廢", "作废", "撤回", "已廢", "不再採用", "舊", "曾", "前值", "former",
           "superseded", "deprecated", "obsolete"]


def main():
    s12 = json.load(open(os.path.join(HERE, "data", "14_s12_lifecycle.json"), encoding="utf-8"))
    per = {}
    for r in s12["rows"]:
        t = r["token"]
        recs = [r["src"].split("/")[1]] + list(r["cross_residue"])
        for rec in dict.fromkeys(recs):
            per.setdefault(rec, {}).setdefault(t, [])
    # 掃描
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in (".git", "_backup")]
        for f in fn:
            if not (f.endswith(".md") or f.endswith(".json") or f.endswith(".log")):
                continue
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, ROOT)
            if rel.startswith(SELF):
                continue
            if f.endswith((".json", ".log")) and os.path.getsize(p) > 4_000_000:
                continue
            rec = rel.split("/")[1] if rel.startswith("main_problems/") else "ROOT"
            if rec not in per:
                continue
            try:
                lines = open(p, encoding="utf-8", errors="replace").read().split("\n")
            except OSError:
                continue
            for i, ln in enumerate(lines):
                for t in per[rec]:
                    if t not in ln:
                        continue
                    ctx = "\n".join(lines[max(0, i - 2):i + 3])
                    marked = any(k in ctx for k in MARKCTX) or any(k in ctx for k in REFUTE)
                    per[rec][t].append({"file": rel, "line": i + 1,
                                        "marked": marked, "text": ln.strip()[:170]})
    # 只留未標
    out = {}
    for rec, toks in per.items():
        keep = {t: [h for h in hs if not h["marked"]] for t, hs in toks.items()}
        keep = {t: hs for t, hs in keep.items() if hs}
        if keep:
            out[rec] = keep
    md = ["# M31 docs/07 — 殘留逐行清單（S13；只列不改）", "",
          "> 用途：各記錄可據此一次過 patch。判定式見 `docs/06 §十七`（S12）與 `docs/01 §九`（S5）。",
          "> 「未標」= 該行 ±2 行內無 作廢／舊／曾／前言／否證 等標記。", ""]
    tot = 0
    for rec in sorted(out, key=lambda x: -sum(len(v) for v in out[x].values())):
        n = sum(len(v) for v in out[rec].values())
        tot += n
        md.append(f"## {rec}（{n} 行）")
        md.append("")
        for t, hs in sorted(out[rec].items(), key=lambda kv: -len(kv[1])):
            md.append(f"### token `{t}`（{len(hs)} 行）")
            md.append("")
            for h in hs:
                md.append(f"- `{h['file']}:{h['line']}` — {h['text']}")
            md.append("")
    open(os.path.join(HERE, "docs", "07_residue_line_lists.md"), "w", encoding="utf-8").write("\n".join(md))
    json.dump(out, open(os.path.join(HERE, "data", "15_residue_lines.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("記錄數 =", len(out), "｜未標行總數 =", tot)
    for rec in sorted(out, key=lambda x: -sum(len(v) for v in out[x].values())):
        print(f"   {rec:44s} {sum(len(v) for v in out[rec].values()):4d} 行｜tokens {list(out[rec])}")
    print("written: docs/07_residue_line_lists.md｜data/15_residue_lines.json")


if __name__ == "__main__":
    main()