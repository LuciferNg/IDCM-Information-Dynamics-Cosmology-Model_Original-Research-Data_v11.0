#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M31 scripts/29 — S27：S20 剩餘 unknown 之三類分流（搵第二個註冊缺口）

背景：S20 掃 13 符號，餘 unknown 103 條。Σγ_odd 之第三值 88 正是由 unknown 反查發現。
本腳本把 unknown 逐 cluster 分三類：
  A 結構型   值屬「結構常數集」（1,2,3,4,5,8,11,12,13,16,20,22,29,36,40,41,42,43,44,45,46,47,
             55,60,61,76,78,87,88,90,98,123,134,176,178,180…）⟹ 可能係未註冊之合法替代 ⟹ 首要審
  B 衍生理   值係現行量之函數（如 M₀ 前綴之乘積、Σγ 之半）⟹ 多屬複合式誤配 ⟹ 次之
  C 雜訊型   其他（年份、位址、樣本數）⟹ 不計
輸出：data/29_unknown_triage.json｜docs/12_unknown_triage.md
"""
import collections
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "data", "29_unknown_triage.json")
MD = os.path.join(HERE, "docs", "12_unknown_triage.md")
STRUCT = {1, 2, 3, 4, 5, 8, 11, 12, 13, 16, 20, 22, 29, 36, 40, 41, 42, 43, 44, 45, 46, 47,
          55, 60, 61, 62, 74, 76, 78, 87, 88, 89, 90, 98, 120, 123, 132, 134, 137, 175, 176,
          178, 180, 200, 220, 245, 352, 3914}


def main():
    d = json.load(open(os.path.join(HERE, "data", "22_s20_registry_check.json"), encoding="utf-8"))
    clusters = collections.defaultdict(list)
    for sym, kinds in d["hits"].items():
        for h in kinds.get("unknown", []):
            clusters[(sym, h["value"])].append(h)
    rows = []
    for (sym, val), hs in clusters.items():
        try:
            v = float(val.replace("−", "-"))
        except ValueError:
            v = None
        is_struct = v is not None and abs(v - round(v)) < 1e-9 and int(round(v)) in STRUCT
        cls = "A-結構型" if is_struct else ("C-雜訊型" if not is_struct else "B-衍生理")
        recs = collections.Counter(h["file"].split("/")[1] for h in hs if h["file"].startswith("main_problems/"))
        rows.append({"sym": sym, "value": val, "n": len(hs), "class": cls,
                     "records": dict(recs.most_common(3)),
                     "example": f"{hs[0]['file']}:{hs[0]['line']}  {hs[0]['text'][:120]}"})
    rows.sort(key=lambda r: (r["class"], -r["n"]))
    print("=" * 84)
    print("M31 S27 — S20 unknown 三類分流")
    print("=" * 84)
    print(f"cluster = {len(rows)}｜合計 {sum(r['n'] for r in rows)} 條\n")
    for c in ("A-結構型", "B-衍生理", "C-雜訊型"):
        sub = [r for r in rows if r["class"] == c]
        if not sub:
            continue
        print(f"── {c}（{len(sub)} cluster／{sum(r['n'] for r in sub)} 條）")
        for r in sub[:14]:
            print(f"   {r['sym']:16s} = {r['value']:>14s} ×{r['n']:<3d} {r['records']}")
            print(f"      {r['example']}")
        print()
    md = ["# M31 docs/12 — S20 unknown 三類分流（S27）", "",
          f"> cluster {len(rows)}｜合計 {sum(r['n'] for r in rows)} 條；A 類＝首要審（可能係未註冊之合法替代）", ""]
    for c in ("A-結構型", "B-衍生理", "C-雜訊型"):
        sub = [r for r in rows if r["class"] == c]
        if not sub:
            continue
        md.append(f"## {c}（{len(sub)} cluster／{sum(r['n'] for r in sub)} 條）")
        md.append("")
        for r in sub:
            md.append(f"- `{r['sym']} = {r['value']}` ×{r['n']}｜{r['records']}")
            md.append(f"  - 例：{r['example']}")
        md.append("")
    open(MD, "w", encoding="utf-8").write("\n".join(md))
    json.dump({"clusters": rows,
               "by_class": {c: {"clusters": sum(1 for r in rows if r["class"] == c),
                                "hits": sum(r["n"] for r in rows if r["class"] == c)}
                            for c in ("A-結構型", "B-衍生理", "C-雜訊型")}},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("written:", MD)
    return 0


if __name__ == "__main__":
    sys.exit(main())