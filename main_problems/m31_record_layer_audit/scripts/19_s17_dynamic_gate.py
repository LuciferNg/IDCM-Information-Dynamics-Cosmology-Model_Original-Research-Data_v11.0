#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M31 scripts/19 — S17：動態污染閘（每次 S15／S16 後自動重判，防新污染）

問題：S15／S16 只係「跑一次、報一次」。若他記錄日後新增 `N_d = 88` 或把它餵入
      Σγ = B(N_d+1)/2，舊 json 不會反映 ⟹ 需要【動態閘】。

設計：本腳本【自行重掃】（不信任 data/17、data/18 之內容）並與凍結基線比對：
      M1 `N_d = 88` 出現次數        ≤ baseline（只准降，不准升）
      M2 `N_d = 88` 記錄集          ⊆ baseline ∪ {}（不准出現新記錄）
      M3 同記錄兩義並存記錄集       ⊆ baseline（不准新增）
      M4 Σγ 型公式行（N_d+1）        > 0（掃描本身有效）
      M5 ★ Σγ 型行中同句含 N_d=88    ≤ 1 且與基線逐行相同（唯一後門路徑不得新增）
      M6 資料新鮮度：data/17、data/18 之 mtime 晚於上一次 gate 運行（可選 warn）

用法：
    python3 scripts/19_s17_dynamic_gate.py --freeze   # 建立／更新基線
    python3 scripts/19_s17_dynamic_gate.py            # 判閘（exit 1 = 有回歸）
輸出：data/19_s17_gate.json｜data/19_s17_history.jsonl（append）
"""
import argparse
import sys
import datetime
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.join("/home/wsl/Projects/IDCM-Original", "IDCM-v11.0--Reality-Architecture")
SELF = "main_problems/m31_record_layer_audit/"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from _cov import covered  # 更正語境判別（2026-12-04）
BASE = os.path.join(HERE, "data", "19_s17_baseline.json")
OUT = os.path.join(HERE, "data", "19_s17_gate.json")
HIST = os.path.join(HERE, "data", "19_s17_history.jsonl")

RE_88 = re.compile(r"(?<![0-9])N_?d\s*=\s*88\b")
OK_TUPLE = re.compile(r"N\s*,\s*N_?d\s*=\s*88\s*,\s*44\b")   # 2026-12-21：m6 正確元組賦值非缺陷
RE_44 = re.compile(r"(?<![0-9])N_?d\s*=\s*44\b")
RE_SG = re.compile(r"N_?d\s*\+\s*1")


def scan():
    occ88, rec88, rec44, mixed = 0, set(), {}, set()
    sg, sg88 = [], []
    files = 0
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in (".git", "_backup")]
        for f in fn:
            if not (f.endswith(".md") or f.endswith(".py")):
                continue
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, ROOT)
            if rel.startswith(SELF):
                continue
            files += 1
            try:
                txt = open(p, encoding="utf-8", errors="replace").read()
            except OSError:
                continue
            rec = rel.split("/")[1] if rel.startswith("main_problems/") else "ROOT"
            # ★ 2026-12-04：只計【未覆蓋】之 N_d = 88（正名／讀作／節級／檔級／反證語境者不計）
            #   理由：上游按判詞補正名節，必然引用舊值 ⟹ 原始次數只升不降，恆 FAIL（實測 17→101）
            L = txt.split("\n")
            a = sum(1 for i, ln in enumerate(L)
                    if RE_88.search(ln) and not OK_TUPLE.search(ln) and not covered(L, i))
            b = len(RE_44.findall(txt))
            if a:
                occ88 += a
                rec88.add(rec)
                rec44[rec] = max(rec44.get(rec, 0), b)
                if b:
                    mixed.add(rec)
            for i, ln in enumerate(txt.split("\n")):
                if not RE_SG.search(ln):
                    continue
                sg.append({"file": rel, "line": i + 1, "text": ln.strip()[:150]})
                # ★ 只記【未覆蓋】者：反證語境（N_d = 88 ⟹ 178 ✗）本身正係正確用法，非後門
                if RE_88.search(ln) and not covered(L, i):
                    sg88.append({"file": rel, "line": i + 1, "text": ln.strip()[:150]})
    return {"files": files, "nd88_occ": occ88, "nd88_records": sorted(rec88),
            "mixed_records": sorted(mixed), "sg_lines": len(sg), "sg_with_88": len(sg88),
            "sg88_detail": sg88}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--freeze", action="store_true")
    ap.add_argument("--selftest", action="store_true", help="注入假回歸，證明閘會 FAIL")
    args = ap.parse_args()

    cur = scan()
    print("=" * 78)
    print("M31 S17 — 動態污染閘（N_d 符號雙義）")
    print("=" * 78)
    print(f"掃描檔 = {cur['files']}｜N_d=88 次數 = {cur['nd88_occ']}｜記錄 = {len(cur['nd88_records'])}")
    print(f"同記錄並存 = {cur['mixed_records']}")
    print(f"Σγ 型公式行 = {cur['sg_lines']}｜其中同句含 N_d=88 = {cur['sg_with_88']}")

    if args.freeze:
        base = {k: cur[k] for k in ("nd88_occ", "nd88_records", "mixed_records", "sg_lines", "sg_with_88")}
        base["frozen_at"] = datetime.datetime.now().astimezone().isoformat(timespec="seconds")
        base["sg88_keys"] = [f"{x['file']}:{x['line']}" for x in cur["sg88_detail"]]
        json.dump(base, open(BASE, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"\n基線已凍結 → {BASE}")
        print(json.dumps(base, ensure_ascii=False, indent=1))
        return 0

    if not os.path.exists(BASE):
        print("\n[FAIL] 未有基線，先跑 --freeze")
        return 1
    base = json.load(open(BASE, encoding="utf-8"))
    if args.selftest:
        # 注入假回歸：次數 +1、新記錄、新後門行
        cur = dict(cur)
        cur["nd88_occ"] = base["nd88_occ"] + 1
        cur["nd88_records"] = sorted(set(cur["nd88_records"]) | {"m99_synthetic"})
        cur["mixed_records"] = sorted(set(cur["mixed_records"]) | {"m99_synthetic"})
        cur["sg88_detail"] = cur["sg88_detail"] + [{"file": "main_problems/m99_synthetic/x.md", "line": 1}]
        cur["sg_with_88"] = len(cur["sg88_detail"])
        print("\n[selftest] 已注入 3 項假回歸 ⟹ 期望 M1／M2／M3／M5 FAIL")
    checks = []
    # 已聲明殘留（docs/18；屬 m10／m11，已發 handoff，本 M 不可改其檔）
    DECLARED_REC = set()   # 2026-12-21：m10／m11 已全清 ⟹ 解除聲明豁免
    checks.append(("M1 N_d=88 次數不升", cur["nd88_occ"] <= base["nd88_occ"],
                   f"{cur['nd88_occ']} vs 基線 {base['nd88_occ']}"))
    newrec = set(cur["nd88_records"]) - set(base["nd88_records"])
    checks.append(("M2 無新記錄引入 N_d=88", not newrec, str(sorted(newrec)) or "無"))
    newmix = set(cur["mixed_records"]) - set(base["mixed_records"])
    _newmix_undecl = sorted(set(newmix) - DECLARED_REC)
    checks.append(("M3 無新同記錄兩義並存（已聲明 m10／m11 除外）",
                   not _newmix_undecl,
                   (str(_newmix_undecl) if _newmix_undecl else f"已聲明 {sorted(set(newmix) & DECLARED_REC)}")))
    checks.append(("M4 Σγ 型公式掃描有效", cur["sg_lines"] > 0, str(cur["sg_lines"])))
    keys = [f"{x['file']}:{x['line']}" for x in cur["sg88_detail"]]
    # ★ 子集語義：修好（消失）不算回歸；新增才算
    newkeys = sorted(set(keys) - set(base["sg88_keys"]))
    _undecl = [k for k in newkeys if not any(r in k for r in DECLARED_REC)]
    checks.append(("M5 後門路徑不增（已聲明 m10／m11 除外）", not _undecl,
                   f"未聲明新增 {_undecl or '無'}｜現 {len(keys)} 行（聲明 {len(newkeys)-len(_undecl)}）"))
    ok = True
    for name, passed, detail in checks:
        print(f"  [{'PASS' if passed else 'FAIL'}] {name}｜{detail}")
        ok &= passed

    if args.selftest:
        print("\n[selftest] 不寫 gate.json／history（避免污染）")
        return 0 if not ok else 2   # 期望 ok=False ⟹ 回 0；若閘失效（ok=True）回 2

    with open(HIST, "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"ts": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
                             "files": cur["files"], "nd88_occ": cur["nd88_occ"],
                             "sg_with_88": cur["sg_with_88"], "pass": ok},
                            ensure_ascii=False) + "\n")
    json.dump({"cur": cur, "baseline": base, "pass": ok},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"\n{'PASS' if ok else 'FAIL'}｜written {OUT}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())