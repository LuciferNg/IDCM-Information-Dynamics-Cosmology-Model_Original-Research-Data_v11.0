#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M61 — scripts/audit_chain.py   （結構閘 A1–A14）
================================================
用途：把「腳本 ↔ log ↔ data ↔ docs ↔ 四件套」逐條閘起，確保全鏈一致無漂移。
硬規則：
  · 唯讀 docs／四件套（只讀不寫）
  · 唔掃 audit 自身（避免自我命中）
  · 檔案計數只計資料檔（*.json / *.md），唔計備份／臨時
輸出：data/audit_chain.json；stdout → logs/audit_chain.txt
"""

import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, os.pardir)
OUT = os.path.join(ROOT, "data", "audit_chain.json")

R = []


def chk(tag, cond, detail=""):
    ok = bool(cond)
    R.append({"tag": tag, "pass": ok, "detail": detail})
    print(("[PASS] " if ok else "[FAIL] ") + tag + (" :: " + detail if detail else ""))
    return ok


def info(tag, detail=""):
    print("[INFO] " + tag + (" :: " + detail if detail else ""))


def rd(p):
    return open(p, encoding="utf-8").read() if os.path.exists(p) else ""


def main():
    print("=" * 78)
    print("M61 audit_chain — 結構閘 A1–A14")
    print("=" * 78)

    scripts = sorted(glob.glob(os.path.join(ROOT, "scripts", "[0-9][0-9]_*.py")))
    nums = [os.path.basename(s)[:2] for s in scripts]
    docs = sorted(glob.glob(os.path.join(ROOT, "docs", "*.md")))
    dnames = [os.path.basename(d) for d in docs]

    # A1 canonical log 存在（log 檔名為簡寫；排除 run1／withfail 等非 canonical 檔）
    def canon_log(n):
        fs = [f for f in glob.glob(os.path.join(ROOT, "logs", n + "*.txt"))
              if "run1" not in os.path.basename(f) and "withfail" not in os.path.basename(f)]
        return sorted(fs)[0] if fs else None

    miss_log = [n for n in nums if canon_log(n) is None]
    chk("A1", not miss_log, "L1 腳本 %d 支，缺 log 者 = %s" % (len(nums), miss_log or "∅"))

    # A2 data JSON 存在且含 n_pass/n_total
    bad_data = []
    for n in nums:
        fs = glob.glob(os.path.join(ROOT, "data", n + "*.json"))
        if not fs:
            bad_data.append((n, "缺 JSON"))
            continue
        d0 = json.load(open(fs[0]))
        if "n_pass" not in d0 or "n_total" not in d0:
            bad_data.append((n, "缺 n_pass/n_total"))
    chk("A2", not bad_data, "缺／不合格式 = %s" % (bad_data or "∅"))

    # A3/A4 log↔data 一致
    bad34, rows = [], []
    for s, n in zip(scripts, nums):
        lf = canon_log(n)
        txt = rd(lf) if lf else ""
        m = re.findall(r"RESULT[: ]+(\d+)/(\d+)", txt) or re.findall(r"(\d+)/(\d+) (?:ALL PASS|PASS)", txt)
        jf = glob.glob(os.path.join(ROOT, "data", n + "*.json"))
        d0 = json.load(open(jf[0])) if jf else {}
        npass, ntot = d0.get("n_pass"), d0.get("n_total")
        ok3 = bool(m)
        ok4 = ok3 and (int(m[-1][0]) == npass == ntot and int(m[-1][1]) == ntot)
        rows.append((n, m[-1] if m else None, npass, ntot, ok3, ok4))
        if not (ok3 and ok4):
            bad34.append((n, m[-1] if m else None, npass, ntot))
    chk("A3", all(r[4] for r in rows), "log 內 RESULT 行齊 = %s" % [r[0] for r in rows])
    chk("A4", not bad34, "log n/m == data n_pass == n_total 全中；異者 = %s" % (bad34 or "∅"))

    # A5 每支 script 被 ≥1 doc 提及
    all_txt = "\n".join(rd(d) for d in docs) + "\n".join(
        rd(os.path.join(ROOT, f)) for f in
        ("01_problem_record.md", "SESSION_START.md", "README.md", "final_result.md"))
    miss_ref = [n for n in nums
                if not re.search(r"scripts/%s|scripts %s|`%s_|%s_" % (n, n, n, n), all_txt)]
    chk("A5", not miss_ref, "未被任何 doc 引用之腳本 = %s" % (miss_ref or "∅"))

    # A6 README ↔ docs 雙向引用
    readme = rd(os.path.join(ROOT, "README.md"))
    dangling = [dn for dn in dnames if ("docs/" + dn) in readme and not os.path.exists(os.path.join(ROOT, "docs", dn))]
    unreferenced = [dn for dn in dnames if ("docs/" + dn) not in readme]
    chk("A6", not dangling and not unreferenced,
        "dangling = %s；docs 未被 README 表列 = %s（docs 共 %d）"
        % (dangling or "∅", unreferenced or "∅", len(dnames)))

    # A7 四件套狀態同步
    four = {"01_problem_record.md": rd(os.path.join(ROOT, "01_problem_record.md")),
            "SESSION_START.md": rd(os.path.join(ROOT, "SESSION_START.md")),
            "README.md": readme,
            "final_result.md": rd(os.path.join(ROOT, "final_result.md"))}
    neg = {k: ("negative" in v) for k, v in four.items()}
    stale = {k: bool(re.search(r"^state:\s+registered", v, re.M)) for k, v in four.items()}
    chk("A7", all(neg.values()) and not any(stale.values()),
        "四件套皆含 negative = %s；殘留舊狀態 = %s" % (all(neg.values()), [k for k, v in stale.items() if v]))

    # A8 水位（檔案計數）
    n_scripts, n_docs, n_data = len(nums), len(dnames), len(glob.glob(os.path.join(ROOT, "data", "[0-9][0-9]_*.json")))
    claim_scripts = re.search(r"scripts\s*(\d+)", readme)
    chk("A8", n_scripts == 16 and n_docs == 21 and n_data == 16
        and str(n_scripts) in readme,
        "scripts=%d、docs=%d、data=%d；README 有宣稱 scripts %d = %s"
        % (n_scripts, n_docs, n_data, n_scripts, bool(claim_scripts)))

    # A9 L2/L3 通過
    l2 = json.load(open(os.path.join(ROOT, "data", "l2_independent_verify.json")))
    l3 = json.load(open(os.path.join(ROOT, "data", "l3_doc_crosscheck.json")))
    chk("A9", l2["n_pass"] == l2["n_total"] and l3["n_pass"] == l3["n_total"],
        "L2 %d/%d、L3 %d/%d" % (l2["n_pass"], l2["n_total"], l3["n_pass"], l3["n_total"]))

    # A10 L1 可重現性
    p = os.path.join(ROOT, "data", "l1_reproducibility.json")
    l1 = json.load(open(p)) if os.path.exists(p) else {}
    ok10 = bool(l1) and l1.get("n_scripts") == len(nums) and l1.get("n_fail") == 0 \
        and all(r0.get("identical") and r0.get("rc1") == 0 and r0.get("rc2") == 0
                for r0 in l1.get("rows", []))
    chk("A10", ok10, "L1 可重現：scripts=%s、fail=%s、全 identical=%s"
        % (l1.get("n_scripts"), l1.get("n_fail"),
           all(r0.get("identical") for r0 in l1.get("rows", []))))

    # A11 無 probe／臨時腳本殘留
    probe = [os.path.basename(s) for s in scripts if "_probe" in s]
    chk("A11", not probe, "probe 殘留 = %s" % (probe or "∅"))

    # A12 final_result 零歷史
    fr = four["final_result.md"]
    hist = [w for w in ("撤回", "更正", "首跑", "曾", "bug", "已被取代") if w in fr]
    chk("A12", not hist, "final_result 歷史字樣 = %s" % (hist or "∅"))

    # A13 final_result 四態標記
    chk("A13", ("🟢" in fr and "🟡" in fr), "final_result 含 🟢/🟡 四態標記")

    # A14 L3 claim 覆蓋每一份 doc
    l3f = json.load(open(os.path.join(ROOT, "data", "l3_doc_crosscheck.json")))
    covered = {c["tag"].split(":")[1] for c in l3f["claims"] if c["tag"].startswith("C:")}
    uncovered = [dn for dn in dnames if dn not in covered]
    chk("A14", not uncovered, "未被 L3 claim 覆蓋之 doc = %s" % (uncovered or "∅"))

    # A15–A17 文檔／腳本／data 之交叉引用不得斷鏈（全 doc 掃描）
    corpus = {os.path.basename(d): rd(d) for d in docs}
    for k in ("01_problem_record.md", "SESSION_START.md", "README.md", "final_result.md"):
        corpus[k] = four[k]
    allc = "\n".join(corpus.values())
    # 跨記錄／上游引用（M15 docs/..、M3 docs/..、v10 p11/data/..）不屬本 M 斷鏈，按前文 40 字判別
    def external(txt, end, name):
        pre = txt[max(0, end - 60):end]
        return any(k in pre for k in ("M15 ", "M3 ", "M4 ", "M57 ", "v10", "p11", "O137"))

    dang_doc = sorted({m0.group(1) for m0 in re.finditer(r"docs/([0-9]{2}_[A-Za-z0-9_]+\.md)", allc)
                       if not os.path.exists(os.path.join(ROOT, "docs", m0.group(1)))
                       and not external(allc, m0.start(), m0.group(1))})
    chk("A15", not dang_doc, "docs/*.md 引用斷鏈 = %s" % (dang_doc or "∅"))
    dang_scr = sorted({m0 for m0 in re.findall(r"scripts/([0-9A-Za-z_]+\.py)", allc)
                       if not os.path.exists(os.path.join(ROOT, "scripts", m0))})
    chk("A16", not dang_scr, "scripts/*.py 引用斷鏈 = %s" % (dang_scr or "∅"))
    dang_data = sorted({m0.group(1) for m0 in re.finditer(r"data/([0-9A-Za-z_]+\.json)", allc)
                        if not os.path.exists(os.path.join(ROOT, "data", m0.group(1)))
                        and not external(allc, m0.start(), m0.group(1))})
    chk("A17", not dang_data, "data/*.json 引用斷鏈 = %s" % (dang_data or "∅"))

    # A18：logs/MANIFEST.md 逐支對照（UY1 之機器閘）
    man = rd(os.path.join(ROOT, "logs", "MANIFEST.md"))
    miss_man = []
    for n in nums:
        if ("`%s_" % n) not in man:
            miss_man.append(n)
    chk("A18", not miss_man and "MANIFEST" in man,
        "logs/MANIFEST.md 覆蓋 L1 %d 支；缺者 = %s" % (len(nums), miss_man or "∅"))

    info("README 行數（skill 建議 ≤60，現況）", "%d 行" % len(readme.splitlines()))

    npass = sum(1 for r in R if r["pass"])
    json.dump({"gates": R, "n_pass": npass, "n_total": len(R),
               "counts": {"scripts": n_scripts, "docs": n_docs, "data": n_data}},
              open(OUT, "w"), indent=2, ensure_ascii=False)
    print("\naudit RESULT %d/%d %s" % (npass, len(R), "ALL PASS" if npass == len(R) else "HAS FAIL"))
    return 0 if npass == len(R) else 1


if __name__ == "__main__":
    sys.exit(main())
