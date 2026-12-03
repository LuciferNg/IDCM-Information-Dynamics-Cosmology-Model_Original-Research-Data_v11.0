#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M31 scripts/18 — S16：`N_d` 符號雙義之影響面量化（命名衝突 vs 數值錯）

背景：S15 報 10 行 `N_d = 88`。本輪判明兩義並存：
    義 A（正典）：N_d = 44 = N/2（Σγ = B(N_d+1)/2 = 90）
    義 B（實用）：N_d 當「鏈長」= 88（m4 l2、m11 C8 剛性測試皆如此用）
本腳本量化：① 兩義在各記錄之分佈 ② 有無任何公式把 N_d=88 餵入 Σγ 型公式
輸出：data/18_s16_symbol_dual.json
"""
import collections
import json
import os
import re

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join("/home/wsl/Projects/IDCM-Original")
ROOT = os.path.join(BASE, "IDCM-v11.0--Reality-Architecture")
SELF = "main_problems/m31_record_layer_audit/"

RE_88 = re.compile(r"(?<![0-9])N_?d\s*=\s*88\b")
RE_44 = re.compile(r"(?<![0-9])N_?d\s*=\s*44\b")
RE_SG = re.compile(r"N_?d\s*\+\s*1")
RE_B = re.compile(r"\bB\b\s*\(?\s*N_?d")


def main():
    dist = collections.defaultdict(lambda: [0, 0])
    sg_lines, mixed = [], []
    nfiles = 0
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in (".git", "_backup")]
        for f in fn:
            if not (f.endswith(".md") or f.endswith(".py")):
                continue
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, ROOT)
            if rel.startswith(SELF):
                continue
            nfiles += 1
            try:
                txt = open(p, encoding="utf-8", errors="replace").read()
            except OSError:
                continue
            rec = rel.split("/")[1] if rel.startswith("main_problems/") else "ROOT"
            a, b = len(RE_88.findall(txt)), len(RE_44.findall(txt))
            if a or b:
                dist[rec][0] += a
                dist[rec][1] += b
                if a and b:
                    mixed.append(rec)
            for i, ln in enumerate(txt.split("\n")):
                if RE_SG.search(ln):
                    sg_lines.append({"file": rel, "line": i + 1, "text": ln.strip()[:150],
                                     "has88": bool(RE_88.search(ln)),
                                     "has44": bool(RE_44.search(ln))})
    print("=" * 78)
    print("M31 S16 — N_d 符號雙義影響面量化")
    print("=" * 78)
    print(f"掃描檔 = {nfiles}")
    print()
    print(f"{'記錄':46s} {'N_d=88':>7s} {'N_d=44':>7s}")
    for rec, ab in sorted(dist.items(), key=lambda kv: -(kv[1][0] + kv[1][1])):
        a, b = ab
        flag = "  ← 同記錄兩義並存" if rec in mixed else ""
        print(f"  {rec:44s} {a:7d} {b:7d}{flag}")
    print()
    print(f"Σγ 型公式（N_d + 1）出現行 = {len(sg_lines)}；其中同句含 N_d=88 者 =",
          sum(1 for x in sg_lines if x["has88"]))
    for x in sg_lines[:10]:
        print(f"  {x['file']}:{x['line']}  {x['text'][:120]}")
    json.dump({"files": nfiles,
               "dist": {k: {"nd88": v[0], "nd44": v[1]} for k, v in dist.items()},
               "mixed_records": sorted(set(mixed)),
               "sg_lines": sg_lines,
               "sg_with_88": sum(1 for x in sg_lines if x["has88"])},
              open(os.path.join(HERE, "data", "18_s16_symbol_dual.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("\nwritten: data/18_s16_symbol_dual.json")


if __name__ == "__main__":
    main()