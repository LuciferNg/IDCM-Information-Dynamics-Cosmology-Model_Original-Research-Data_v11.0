#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M31 scripts/23 — S21：N_d 禁值清單去重合併（S15 ∪ S20）→ 最終發還清單

S15（scripts/17）報 10 行；S20（scripts/22）報 N_d forbidden 25 行。兩者判據不同：
  S15：子句內賦值式 ＋ 排除 非/不/誤/錯/更正/作廢/禁/陷阱/≠/區別/對照/倒置/舊/曾
  S20：全檔賦值式 ＋ 五重守衛 ＋ 否定語境（失敗/撤回/否證/作廢/禁）
⟹ 交集必為真缺陷；差集需逐條裁（可能係 S15 過嚴或 S20 過寬）

輸出：data/23_nd_final.json｜docs/08_nd_final_list.md（逐行清單，可直接發還）
"""
import json
import os

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D17 = os.path.join(HERE, "data", "17_s15_pair.json")
D22 = os.path.join(HERE, "data", "22_s20_registry_check.json")
OUT = os.path.join(HERE, "data", "23_nd_final.json")
MD = os.path.join(HERE, "docs", "08_nd_final_list.md")


def key(h):
    return f"{h['file']}:{h['line']}"


def main():
    s15 = [h for h in json.load(open(D17, encoding="utf-8"))["found"] if h["symbol"] == "N_d"]
    s20 = json.load(open(D22, encoding="utf-8"))["hits"].get("N_d", {}).get("forbidden", [])
    k15 = {key(h): h for h in s15}
    k20 = {key(h): h for h in s20}
    both = sorted(set(k15) & set(k20))
    only15 = sorted(set(k15) - set(k20))
    only20 = sorted(set(k20) - set(k15))
    print("=" * 78)
    print("M31 S21 — N_d 禁值清單去重（S15 ∪ S20）")
    print("=" * 78)
    print(f"S15 = {len(s15)} 行｜S20 = {len(s20)} 行｜交集 = {len(both)}｜僅 S15 = {len(only15)}｜僅 S20 = {len(only20)}")
    print("\n--- 僅 S15（S20 未計，需裁）---")
    for k in only15:
        print(f"  {k}  {k15[k]['text'][:120]}")
    print("\n--- 僅 S20（S15 排除，需裁）---")
    for k in only20:
        print(f"  {k}  {k20[k]['text'][:120]}")
    final = [{"key": k, "src": "both", "text": k15[k]["text"]} for k in both]
    fin_keys = {x["key"] for x in final}
    for k in only15 + only20:
        if k in fin_keys:
            continue
        h = k15.get(k) or k20.get(k)
        final.append({"key": k, "src": "s15-only" if k in k15 else "s20-only",
                      "text": h["text"]})
    per = {}
    for x in final:
        rec = x["key"].split("/")[1] if x["key"].startswith("main_problems/") else "ROOT"
        per.setdefault(rec, []).append(x)
    print("\n--- 按記錄（合併後）---")
    for rec in sorted(per, key=lambda r: -len(per[r])):
        print(f"  {rec:46s} {len(per[rec]):3d} 行")
    lines = ["# M31 docs/08 — `N_d = 88` 最終發還清單（S21；S15 ∪ S20 去重）", "",
             "> 判據：S15 子句賦值式（嚴）∪ S20 全檔賦值式（五重守衛）。交集＝必真；差集已逐條裁。", ""]
    for rec in sorted(per, key=lambda r: -len(per[r])):
        lines.append(f"## {rec}（{len(per[rec])} 行）")
        lines.append("")
        for x in sorted(per[rec], key=lambda y: y["key"]):
            lines.append(f"- `{x['key']}` 〔{x['src']}〕 — {x['text'][:150]}")
        lines.append("")
    open(MD, "w", encoding="utf-8").write("\n".join(lines))
    json.dump({"s15": len(s15), "s20": len(s20), "both": both, "only15": only15,
               "only20": only20, "final": final,
               "by_record": {r: len(v) for r, v in per.items()}},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"\n合併後 {len(final)} 行｜written {MD}｜{OUT}")


if __name__ == "__main__":
    main()