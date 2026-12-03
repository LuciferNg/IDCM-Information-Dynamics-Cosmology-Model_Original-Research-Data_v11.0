#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M31 scripts/17 — S15：同型「配對表」鏡像掃描（符號 ↔ 數值身份誤配）

S14 只管「除數 ↔ 鏈名」一對；S15 推廣至其他成對之結構量：
    三層 λ（λ_C = 2/123｜λ_B = 1.46352549…｜λ_P = 0.03125 = 1/32）
    N_d = 44（≠ 88）
    三份額（Ω_b = 1/20 = 3/60｜Ω_DM = 16/60 = 4/15｜Ω_Λ = 41/60）
    E_6 = −631.576826694853（≠ −546.319…）｜E_7 = +10325.58894（≠ 199887.348… = E_8 舊值）

三律（依 skill idcm-record-layer-scans §1）：
  ① 子句內配對（先切 ；;｜／），非共現、非全行鄰近
  ② 只認符號之【文字型】（λ_C／lambda_C 等），不用單字母
  ③ 覆蓋 .md ＋ .py（慣例陳述常藏於註解）

排除：否定／更正／陷阱／區別語（非/不/誤/更正/作廢/撤回/禁/陷阱/≠/不可互換/勿混/區別/對照）
輸出：data/17_s15_pair.json ＋ data/17_s15_history.jsonl（append）
"""
import datetime
import json
import os
import re
from collections import Counter

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = "/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture"
SELF = "main_problems/m31_record_layer_audit/"
OUT = os.path.join(HERE, "data", "17_s15_pair.json")
HIST = os.path.join(HERE, "data", "17_s15_history.jsonl")

# (名稱, 符號 pattern, 正典, 禁配 pattern)
# ★ 只用【賦值式】pattern：符號 = 禁用值（純共現必爆 FP，如「Ω_b=3/60、Ω_dm=16/60」）
RULES = [
    ("λ_C", re.compile(r"λ_?C\s*[=＝:]\s*(?:2\s*/\s*90|1\s*/\s*32|0\.03125|1\.4635)"),
     "2/123 = 0.01626016"),
    ("λ_B", re.compile(r"λ_?B\s*[=＝:]\s*(?:2\s*/\s*123|0\.03125|1\s*/\s*32)"),
     "5/8 + (3/8)√5 = 1.46352549"),
    ("λ_P", re.compile(r"λ_?P\s*[=＝:]\s*(?:2\s*/\s*123|1\.4635)"),
     "0.03125 = 1/32"),
    ("N_d", re.compile(r"(?<![0-9])N_?d\s*[=＝]\s*88\b"), "44（88 = 2N_d）"),
    ("Ω_b", re.compile(r"Ω_?b\s*[=＝:]\s*(?:16\s*/\s*60|41\s*/\s*60|4\s*/\s*15)"), "1/20 = 3/60"),
    ("Ω_DM", re.compile(r"Ω_?DM\s*[=＝:]\s*(?:41\s*/\s*60|1\s*/\s*20|3\s*/\s*60)"), "16/60 = 4/15"),
    ("Ω_Λ", re.compile(r"Ω_?Λ\s*[=＝:]\s*(?:16\s*/\s*60|1\s*/\s*20|3\s*/\s*60)"), "41/60"),
    ("E_6", re.compile(r"E_6\s*[=＝]\s*[−-]?546\.319"), "−631.576826694853"),
    ("E_7", re.compile(r"E_7\s*[=＝]\s*[+]?(?:199887\.348|546\.319)"), "+10325.58894"),
]
EXCL = re.compile(r"非|不|誤|錯|更正|作廢|撤回|禁|陷阱|≠|不可互換|勿混|區別|對照|倒置|鏡像|舊|曾|作废")


def main():
    hits, n = [], 0
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in (".git", "_backup")]
        for f in fn:
            if not (f.endswith(".md") or f.endswith(".py")):
                continue
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, ROOT)
            if rel.startswith(SELF):
                continue
            n += 1
            try:
                lines = open(p, encoding="utf-8", errors="replace").read().split("\n")
            except OSError:
                continue
            for i, ln in enumerate(lines):
                if EXCL.search(ln):
                    continue
                for cl in re.split(r"[；;｜|／、]", ln):
                    for name, bad, canon in RULES:
                        mb = bad.search(cl)
                        if not mb:
                            continue
                        # 守衛：捕獲值後緊接運算子或斜線 ⟹ 屬算式而非賦值（如 N_d = 88/2 = 44）
                        tail = cl[mb.end():mb.end() + 1]
                        if tail and (tail[0] in "／·×+−*^" or tail[0] == chr(47)):
                            continue
                        rec = rel.split("/")[1] if rel.startswith("main_problems/") else "ROOT"
                        hits.append({"file": rel, "record": rec, "line": i + 1,
                                     "symbol": name, "canon": canon,
                                     "bad": mb.group(0).strip(),
                                     "text": ln.strip()[:165]})
                        break
    print("=" * 78)
    print("M31 S15 — 同型配對表鏡像（符號 ↔ 數值身份誤配）")
    print("=" * 78)
    print(f"掃描檔 = {n}｜可疑行 = {len(hits)}｜按符號 {dict(Counter(h['symbol'] for h in hits))}")
    print(f"按記錄 {dict(Counter(h['record'] for h in hits))}")
    print()
    for h in hits[:30]:
        print(f"{h['file']}:{h['line']}  [{h['symbol']} ← {h['bad']}  正典 {h['canon']}]")
        print(f"   {h['text'][:150]}")
    json.dump({"files": n, "hits": len(hits), "found": hits},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    with open(HIST, "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"ts": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
                             "files": n, "hits": len(hits),
                             "records": sorted({h["record"] for h in hits})},
                            ensure_ascii=False) + "\n")
    print()
    print("written:", OUT)


if __name__ == "__main__":
    main()