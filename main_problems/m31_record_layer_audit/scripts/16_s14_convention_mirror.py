#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M31 scripts/16 — S14：慣例「鏡像錯誤」掃描（除數 ↔ 鏈名 配對倒置）

正典配對（M31 D8 §51.2／M26 docs/02 §三 裁定）：
    除數 88 = 環鏈（88-cycle Laplacian；γ_k = 4sin²(πk/88)；Σγ = 90）
    除數 90 = Dirichlet（ℓ²(Z₉₀)；γ_n = 4sin²(πn/90)；Σγ = 88）

常見錯法（實錄 M6 scripts/17 之標註）：
    「除數 90 ⟹ 環鏈正典之 Σγ=90；除數 88 ⟹ Dirichlet 鏈（Σγ=88）」← 兩半皆倒置
即：divisor 與 chain-name 之配對被鏡像；Σγ 值與 chain-name 之配對亦倒置。

判準（行級）：
  R1 同行出現〔除數 90｜/90｜divisor 90〕與〔環鏈〕⟹ 可疑倒置
  R2 同行出現〔除數 88｜/88｜divisor 88〕與〔Dirichlet〕⟹ 可疑倒置
  R3 同行出現〔Σγ = 90〕與〔Dirichlet〕⟹ 可疑
  R4 同行出現〔Σγ = 88〕與〔環鏈〕⟹ 可疑
排除：該行同時含「倒置」「鏡像」「誤」「反」等自述更正詞，或含「非」「不」否定式
輸出：data/16_s14_mirror.json
"""
import json
import os
import re

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = "/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture"
OUT = os.path.join(HERE, "data", "16_s14_mirror.json")
SELF = "main_problems/m31_record_layer_audit/"

# ★ R1／R2 只用【文字型】除數（「除數 N」）；「/N」型太泛（如「4sin²(nπ/88) ⟹ 43 站 Dirichlet」屬另一個物件）
D90 = re.compile(r"除數\s*90|divisor\s*90")
D88 = re.compile(r"除數\s*88|divisor\s*88")
RING = re.compile(r"環鏈|環\s*鏈|88 站環")
DIRI = re.compile(r"Dirichlet")
SG90 = re.compile(r"Σ\s*γ\s*=\s*90|Σγ\s*=\s*90|Σ_gamma.*90")
SG88 = re.compile(r"Σ\s*γ\s*=\s*88|Σγ\s*=\s*88")
EXCL = re.compile(r"倒置|鏡像|誤|反|非|不|更正|作廢|撤回|陷阱|注意|禁|必須|凡引|須帶|標範圍|已分列")


def main():
    hits, n = [], 0
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in (".git", "_backup")]
        for f in fn:
            if not (f.endswith(".md") or f.endswith(".py")):
                continue   # ★ 加 .py：慣例陳述亦藏於註解（M6 scripts/17:65 即根因）
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, ROOT)
            if rel.startswith(SELF):
                continue
            n += 1
            lines = open(p, encoding="utf-8", errors="replace").read().split("\n")
            for i, ln in enumerate(lines):
                def near(a, b, w=16):
                    """★ 先切子句（；;｜|），再在同一子句內比對（避免跨子句誤配）"""
                    for cl in re.split(r"[；;｜|／]", ln):
                        if not (a.search(cl) and b.search(cl)):
                            continue
                        for ma in a.finditer(cl):
                            for mb in b.finditer(cl):
                                if abs(ma.start() - mb.start()) <= w:
                                    return True
                    return False

                rules = []
                if near(D90, RING):
                    rules.append("R1 除數90↔環鏈")
                if near(D88, DIRI):
                    rules.append("R2 除數88↔Dirichlet")
                if near(SG90, DIRI):
                    rules.append("R3 Σγ=90↔Dirichlet")
                if near(SG88, RING):
                    rules.append("R4 Σγ=88↔環鏈")
                if not rules or EXCL.search(ln):
                    continue
                # ★ 正確成對守衛（2026-12-04 新增）：同一行若【兩對皆正確】，屬陳述正典而非倒置
                #   實錄：m6 01:892「環鏈正典（N=88、Σγ=90）與 Dirichlet 鏈（N=90、Σγ=88）」被判 R3 假陽性
                ok_ring = re.search(r"(環鏈|环链)[^；;。]{0,24}Σγ\s*=\s*90|Σγ\s*=\s*90[^；;。]{0,24}(環鏈|环链)", ln)
                ok_diri = re.search(r"(Dirichlet)[^；;。]{0,24}Σγ\s*=\s*88|Σγ\s*=\s*88[^；;。]{0,24}(Dirichlet)", ln)
                if ok_ring and ok_diri:
                    continue
                rec = rel.split("/")[1] if rel.startswith("main_problems/") else "ROOT"
                hits.append({"file": rel, "record": rec, "line": i + 1,
                             "rules": rules, "text": ln.strip()[:170]})
    from collections import Counter
    print("=" * 78)
    print("M31 S14 — 慣例鏡像錯誤掃描（除數 ↔ 鏈名 配對倒置）")
    print("=" * 78)
    print(f"掃描 md = {n}｜可疑行 = {len(hits)}｜按記錄 {dict(Counter(h['record'] for h in hits))}")
    print()
    for h in hits[:25]:
        print(f"{h['file']}:{h['line']}  [{','.join(h['rules'])}]")
        print(f"   {h['text'][:150]}")
    json.dump({"files": n, "hits": len(hits), "found": hits},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    # ★ 掃描歷史（append）：供追蹤對方修正進度
    import datetime
    hist = os.path.join(HERE, "data", "16_s14_history.jsonl")
    with open(hist, "a", encoding="utf-8") as fh:
        fh.write(json.dumps({"ts": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
                             "files": n, "hits": len(hits),
                             "records": sorted({h["record"] for h in hits})},
                            ensure_ascii=False) + "\n")
    print("history:", hist)
    print()
    print("written:", OUT)


if __name__ == "__main__":
    main()