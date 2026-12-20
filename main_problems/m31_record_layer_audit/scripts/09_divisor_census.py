#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M31 scripts/09 — S7：corpus-wide γ 除數普查（殘留 RA3 之推廣）

目的：把 M14 專項（scripts/08 S4b）推廣至全 v11 語料，列出
  ① 每記錄之 /90 與 /88 使用次數（md＋py）
  ② 「用 /90 而未在檔內標鏈名」之檔（= 下游誤讀風險）
  ③ 每記錄是否在四件套內宣告約定（關鍵詞：Dirichlet／環鏈／Σγ）
判準（docs/01 §八 ④ 之延伸）：/90 = Dirichlet Z₉₀（Σγ=88）；/88 = 環鏈（Σγ=90，正典）
輸出：data/09_divisor_census.json
"""
import json
import os
import re

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = "/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture"
OUT = os.path.join(HERE, "data", "09_divisor_census.json")
SELF = "main_problems/m31_record_layer_audit/"
EXCL = (".git/", "_backup/", "data/gap/", "/data/snapshots/")

# 2026-12-21★：分「除數標籤」與「數值除法」（回應 M1：`⌈t/90⌉` 係除以數值 90，非除數 90 標籤）
LAB_D90 = re.compile(r"除數\s*90|除數90|Z₉₀|π\s*n\s*/\s*90|n\s*π\s*/\s*90")
LAB_D88 = re.compile(r"除數\s*88|除數88|Z₈₈|π\s*n\s*/\s*88|n\s*π\s*/\s*88")
VAL_D90 = re.compile(r"(?<![\d.])/\s*90\b|÷\s*90")
VAL_D88 = re.compile(r"(?<![\d.])/\s*88\b|÷\s*88")
RE_D90 = LAB_D90        # 別名（下游引用不變）
RE_D88 = LAB_D88
# ★ 只計「γ 上下文」之行（避免 1/90 Gram 前置因子、1/88 等假陽性）
RE_GAM = re.compile(r"γ|sin²|sin\^2|sin\(")
NAMED90 = ("Dirichlet", "環鏈", "環側", "世界側", "Z₉₀", "Σγ = 88", "Σγ=88", "Σγ = 88.0")
NAMED = ("Dirichlet", "環鏈", "環側", "世界側", "Σγ", "Σ γ", "Z₉₀", "Z₈₈")


def read(p):
    with open(p, encoding="utf-8", errors="replace") as f:
        return f.read()


def main():
    per_rec = {}
    files = []
    value_use = []
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if not any(x in os.path.join(dp, d) for x in (".git", "_backup"))]
        for f in fn:
            if not (f.endswith(".md") or f.endswith(".py")):
                continue
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, ROOT)
            if rel.startswith(SELF) or any(x in "/" + rel for x in EXCL):
                continue
            txt = read(p)
            n90 = n88 = v90 = v88 = 0
            for ln in txt.split("\n"):
                if not RE_GAM.search(ln):
                    continue
                n90 += len(LAB_D90.findall(ln))
                n88 += len(LAB_D88.findall(ln))
                v90 += len(VAL_D90.findall(ln))
                v88 += len(VAL_D88.findall(ln))
            if n90 + n88 == 0:
                # 只以「數值 90／88」參與除法（非除數標籤）⟹ 不入除數普查，另記 value_use
                if v90 or v88:
                    value_use.append({"file": rel, "v90": v90, "v88": v88})
                continue
            named = (any(k in txt for k in NAMED90) if (n90 and not n88)
                     else any(k in txt for k in NAMED))
            rec = rel.split("/")[1] if rel.startswith("main_problems/") else "ROOT"
            rec = rec.split("/")[0]
            d = per_rec.setdefault(rec, {"d90": 0, "d88": 0, "files": 0,
                                         "files_d90_only_named": 0, "files_d90_only_unnamed": 0,
                                         "unnamed_d90_files": []})
            d["d90"] += n90
            d["d88"] += n88
            d["files"] += 1
            if n90 and not n88:
                if named:
                    d["files_d90_only_named"] += 1
                else:
                    d["files_d90_only_unnamed"] += 1
                    d["unnamed_d90_files"].append(rel)
            files.append({"file": rel, "d90": n90, "d88": n88, "named": named})

    print("=" * 78)
    print("M31 S7 — corpus-wide γ 除數普查（/90 Dirichlet ‖ /88 環鏈正典）")
    print("=" * 78)
    print(f"命中檔 = {len(files)}｜記錄 = {len(per_rec)}")
    print()
    print(f"{'記錄':38s} {'d90':>5s} {'d88':>5s} {'僅90且已標':>10s} {'僅90未標':>9s}")
    tot90 = tot88 = 0
    for rec, d in sorted(per_rec.items(), key=lambda kv: -(kv[1]["d90"] + kv[1]["d88"])):
        if d["d90"] + d["d88"] < 2:
            continue
        print(f"{rec:38s} {d['d90']:5d} {d['d88']:5d} {d['files_d90_only_named']:10d} {d['files_d90_only_unnamed']:9d}")
        tot90 += d["d90"]
        tot88 += d["d88"]
    print(f"{'合計（≥2 命中之記錄）':38s} {tot90:5d} {tot88:5d}")
    print()
    risky = [(r, d) for r, d in per_rec.items() if d["files_d90_only_unnamed"]]
    print(f"★ 僅用 /90 且檔內無鏈名之記錄 = {len(risky)}")
    for rec, d in sorted(risky, key=lambda kv: -kv[1]["files_d90_only_unnamed"]):
        print(f"  {rec}: {d['files_d90_only_unnamed']} 檔（例：{d['unnamed_d90_files'][0]}）")
    # 正典宣告（四件套內是否提及兩鏈）
    canon = {}
    for rec in per_rec:
        base = os.path.join(ROOT, "main_problems", rec)
        txt = ""
        for fn in ("final_result.md", "README.md", "01_problem_record.md", "SESSION_START.md"):
            fp = os.path.join(base, fn)
            if os.path.exists(fp):
                txt += read(fp)
        canon[rec] = ("Dirichlet" in txt) or ("環鏈" in txt) or ("Σγ" in txt)
    n_decl = sum(1 for v in canon.values() if v)
    print(f"四件套內宣告約定之記錄 = {n_decl}/{len(canon)}")
    out = {"per_record": per_rec, "files": files, "canon_declared": canon,
           "summary": {"files": len(files), "records": len(per_rec),
                       "records_risky": len(risky), "canon_declared": n_decl}}
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print("written:", OUT)


if __name__ == "__main__":
    main()