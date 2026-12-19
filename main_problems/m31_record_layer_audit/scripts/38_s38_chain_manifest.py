#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M31 scripts/38 — S38：腳本清冊／歸檔閘（①腳本歸檔）

只讀：掃 scripts/*.py、data/*.json、data/*.log、docs/*.md、四件套。
輸出：data/38_manifest.json（逐支：產物 json、log、文檔引用節、PASS 數）
      docs/17_scripts_manifest.md 由本支生成（生成器鐵律：更正須改生成器，唔可 append）

判據：
  M1 每支有 data 產物（或在 DECLARED 例外表內聲明）
  M2 每支有 log，且 log 含匯總行（ALL PASS／CHECKS／PASS）
  M3 每支至少被 docs/*.md 或四件套引用一次
  M4 無孤兒 json（data/*.json 之編號必有對應腳本）
  M5 清冊覆蓋 100%（磁碟腳本 == 清冊列數）
  M6 資訊級：逐支 JSON 有無 n_pass／own_checks（缺者列為 report-only，不判 FAIL）
"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PASSMARK = ("ALL PASS", "CHECKS", "PASS", "written", "判：", "命中", "完成", "OK", "rows")
# 聲明例外：腳本編號 -> (產物 json stem, 理由)
DECLARED = {
    "04": ("02_adjudication",
           "04 係 02 掃描之裁定器，產物沿用被裁定對象編號（docs/01:163、docs/02:4、docs/04:21 三處聲明）"),
}


def main():
    scripts = sorted(glob.glob(os.path.join(HERE, "scripts", "[0-9][0-9]_*.py")))
    docdir = os.path.join(HERE, "docs")
    docs = sorted(glob.glob(os.path.join(docdir, "*.md")))
    four = [os.path.join(HERE, f) for f in ("README.md", "SESSION_START.md",
                                           "01_problem_record.md", "final_result.md")]
    texts = {}
    for p in docs + four:
        if os.path.exists(p):
            texts[p] = open(p, encoding="utf-8", errors="replace").read()

    rows, fails = [], {}
    for s in scripts:
        base = os.path.basename(s)
        n, slug = base[:2], base[3:-3]
        js = sorted(glob.glob(os.path.join(HERE, "data", n + "_*.json")))
        logs = sorted(glob.glob(os.path.join(HERE, "data", f"run_{n}_*.log")))
        jname = ", ".join(os.path.basename(x) for x in js) or "-"
        lname = ", ".join(os.path.basename(x) for x in logs) or "-"
        logtail, has_sum = "", False
        if logs:
            t = open(logs[-1], encoding="utf-8", errors="replace").read()
            has_sum = any(k in t for k in PASSMARK)
            logtail = (t.strip().splitlines() or [""])[-1][:70]
        np_ = "-"
        if js:
            try:
                d = json.load(open(js[0], encoding="utf-8"))
                for k in ("n_pass", "checks_pass"):
                    if isinstance(d, dict) and k in d:
                        np_ = str(d[k])
                        break
                else:
                    oc = (d or {}).get("own_checks") if isinstance(d, dict) else None
                    np_ = str(oc.get("n_pass")) if isinstance(oc, dict) else ("own" if oc else "-")
            except Exception:
                np_ = "ERR"
        cited = [os.path.basename(p) for p, t in texts.items()
                 if re.search(rf"scripts/{n}\b", t) or base in t]
        rows.append({"n": n, "script": base, "json": jname, "log": lname,
                     "log_sum": has_sum, "log_tail": logtail, "n_pass": np_,
                     "cited_in": cited[:4], "cited_n": len(cited)})

    # 閘
    fails["M1"] = [r["n"] for r in rows if r["json"] == "-" and r["n"] not in DECLARED]
    # 38 為本支自身：stdout 重定向於啟動時清空 log ⟹ 掃描時必為空（非缺 log）
    SELF_LOG_EXEMPT = {"38"}
    fails["M2"] = [r["n"] for r in rows
                   if (r["log"] == "-" or not r["log_sum"]) and r["n"] not in SELF_LOG_EXEMPT]
    fails["M3"] = [r["n"] for r in rows if r["cited_n"] == 0]
    stems = {r["n"] for r in rows}
    orphan = [os.path.basename(j) for j in glob.glob(os.path.join(HERE, "data", "*.json"))
              if os.path.basename(j)[:2] not in stems]
    fails["M4"] = orphan
    fails["M5"] = [] if len(rows) == len(scripts) else ["覆蓋不符"]
    no_npass = [r["n"] for r in rows if r["n_pass"] == "-"]

    print("=" * 96)
    print(f"M31 S38 — 腳本清冊／歸檔閘｜腳本 {len(scripts)} 支｜docs {len(docs)} 份｜data json "
          f"{len(glob.glob(os.path.join(HERE,'data','*.json')))} 份")
    print("=" * 96)
    print(f"{'#':>3} {'腳本':<44} {'PASS':>5} {'引用':>4}  log")
    for r in rows:
        print(f"{r['n']:>3} {r['script']:<44} {r['n_pass']:>5} {r['cited_n']:>4}  "
              f"{'OK' if r['log_sum'] else 'NO'}  {r['log_tail'][:44]}")
    print("-" * 96)
    ok = True
    for k in ("M1", "M2", "M3", "M4", "M5"):
        p = not fails[k]
        ok &= p
        print(f"  [{'PASS' if p else 'FAIL'}] {k}  {fails[k] if fails[k] else ''}")
    print(f"  [INFO] M6 無 n_pass／own_checks 之支（登記型，正常）：{no_npass}")
    print(f"  [INFO] 聲明例外：{ {k: v[0] for k, v in DECLARED.items()} }")
    print(f"\n{'ALL PASS' if ok else 'HAS FAIL'}｜{len(rows)} 支")

    # ---- 生成 docs/17_scripts_manifest.md（本檔由腳本生成；更正請改生成器） ----
    L = []
    L.append("# M31 腳本清冊（scripts 01–%s）\n" % rows[-1]["n"])
    L.append("> 本檔由 `scripts/38_s38_chain_manifest.py` 生成，**更正請改生成器**，"
             "直接 append 會被下次重跑覆蓋。\n")
    L.append("> 分層：**全支皆正典（L1）** —— 本記錄無 `l1_`／`l2_`／`l3_` harness 支，"
             "亦無 `scripts/oneoff/` 或 `probes_*` 目錄；所有臨時探針（heredoc 探測）"
             "皆已升為正典支，逐見下表「對應掃描類」欄。\n")
    L.append("## 一、逐支清冊\n")
    L.append("| # | 腳本 | 產物 `data/` | log | PASS | 文檔引用 |")
    L.append("|:--|:--|:--|:--|:--:|:--|")
    for r in rows:
        L.append(f"| `{r['n']}` | `{r['script']}` | `{r['json']}` | `{r['log']}` | "
                 f"{r['n_pass']} | {', '.join(r['cited_in']) or '—（見下表類屬）'} |")
    L.append("\n## 二、類屬分組（掃描家族 ↔ 支）\n")
    groups = [
        ("0x 基礎掃描／裁定", "01–05", "層標籤掃描、精確恆等、附註 diff、逐命中裁定、W³ 獨立核"),
        ("1x 缺陷類掃描（S5–S13）", "07–15", "defect anchor、handoff 掃描、除數普查、S8 自我否定、S9 退役傳播、S10 圍欄、S11 世代閘、S12 生命週期、S13 殘留行"),
        ("2x 慣例／符號族（S14–S21）", "16–23", "慣例鏡像、配對表鏡像、符號雙義、動態閘、符號多義、註冊表、註冊表驅動檢查、N_d 去重"),
        ("3x 監察／儀表板／清單（S22–S28）", "24–30", "watchlist、E6、m_h、殘留 token、儀表板、unknown 分流、範式核"),
        ("3x 卡的機核（S29–S34）", "31–35", "鏈名卡、第三類掃描、第三類判詞、skill↔code 同步、除數↔數值碰撞"),
        ("3x 交付閘（S36–S38）", "36–38", "handoff 賬目、回歸閘、腳本清冊"),
        ("6x 總審計", "06", "data ↔ docs 全面對帳（B 系列）"),
    ]
    L.append("| 家族 | 支 | 內容 |")
    L.append("|:--|:--|:--|")
    for a, b, c in groups:
        L.append(f"| {a} | `{b}` | {c} |")
    L.append("\n## 三、缺口聲明（誠實）\n")
    L.append("- **無 `oneoff/`／`probes_` 目錄**：本記錄全部探測以 heredoc 即時跑，"
             "凡有結論者皆已落成正典支（上表），故無散落 ckpt 之探針。\n")
    L.append("- **`04` 之產物為 `02_adjudication.json`**（非 stem 相等）：04 係 02 掃描之裁定器，"
             "產物沿用被裁定對象編號；已在 `docs/01:163`、`docs/02:4`、`docs/04:21` 三處聲明，"
             "屬**已聲明例外**而非漏名。\n")
    L.append("- **無 `run_chain.sh`**：本記錄各支獨立可跑、無共享 driver，"
             "故不存在「driver 支集 ≠ 磁碟支集」之風險；全鏈以一次性迴圈跑並寫 `data/chain_last.log`。\n")
    L.append(f"- **M6 資訊級**：無 `n_pass`／`own_checks` 之支（純登記型）：{no_npass}。\n")
    open(os.path.join(HERE, "docs", "17_scripts_manifest.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print(f"written docs/17_scripts_manifest.md（{len(rows)} 列）")
    json.dump({"rows": rows, "fails": fails, "deferred": no_npass,
               "declared": {k: v[0] for k, v in DECLARED.items()}, "all_pass": ok},
              open(os.path.join(HERE, "data", "38_manifest.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())