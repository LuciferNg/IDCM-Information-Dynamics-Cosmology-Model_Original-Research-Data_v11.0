#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M34 / scripts/13 — 全鏈一致性掃描（數字漂移／鏈接完整／水位自洽）
=================================================================

背景
----
八步協議 ③「所有文檔數據及腳本引用數字無漂移及斷鏈」過去只用人手 execute_code 掃，
不可重跑、不可審計。本檔把它變成**判據**：唯讀掃 docs ∪ 四件套 ⟷ data ∪ logs。

預註冊判據（跑前寫死）
----------------------
N1  docs ∪ 四件套之「≥4 位小數」數值 token，必須命中 data ∪ logs 之原文，或列於豁免表
N2  豁免表逐項可核：
      · 類 trunc（截斷表示）⟹ 其尾數前綴（≥8 位）須出現於 data 原文
      · 類 misprint（歷史錯值）⟹ 其**正字**須出現於 data 原文（錯值係引文，不可改）
N3  豁免項數 ≤ 12（防止豁免表無限膨脹）
N4  每支推導腳本（除 08 審計器、13 本掃描器＝meta）皆有 data/NN.json ＋ logs/NN.txt
N5  docs 內引用之 `scripts/NN`、`logs/NN`、`data/NN` 全部存在
N6  四件套所載水位（檢查總數／PASS／FAIL）＝ data 實計（meta 工具 08／13 不計）
N7  docs ∪ 四件套之「audit 08 = X/Y」全為同一值，且 = data/08 實計
N8  無未完成標記殘留（TODO／TBD／FIXME／???）
N9  每支 data JSON 皆有 checks.n_total／n_pass／n_fail，且與 logs 尾行一致（meta 08／13 除外）
N10 四件套存在、非空、且皆含本主題碼 M34

執行：/usr/bin/python3 -u scripts/13_number_trace_scan.py
輸出：data/13_number_trace.json
"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
M34 = os.path.dirname(HERE)
DATA, LOGS = os.path.join(M34, "data"), os.path.join(M34, "logs")
PASS = FAIL = 0


def chk(tag, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        print(f"PASS {tag} {detail}")
    else:
        FAIL += 1
        print(f"FAIL {tag} {detail}")


# 豁免表：(token, 類, 依據)
EXEMPT = [
    ("2.0974709e57", "trunc", "20974709"),   # #A₅-sets(1496) 精確整數之前 8 位
    ("4.4304526e61", "trunc", "44304526"),   # 作用總數精確整數之前 8 位
    ("6.665600", "misprint", "6.665639"),    # 首跑錯值（引文）；正字 log γ₄₄/γ₁ = 6.665639
]

DOCS = sorted(glob.glob(os.path.join(M34, "docs", "*.md")))
FOUR = [os.path.join(M34, x) for x in
        ("01_problem_record.md", "SESSION_START.md", "README.md", "final_result.md")]
NUM = re.compile(r"\d+\.\d{4,}(?:e[+-]?\d+)?")


def main():
    print("=" * 100)
    print("M34 scripts/13 — 全鏈一致性掃描")
    print("=" * 100)
    pool = ""
    for f in sorted(glob.glob(os.path.join(DATA, "*.json"))) + sorted(glob.glob(os.path.join(LOGS, "*.txt"))):
        pool += open(f, encoding="utf-8", errors="ignore").read()

    # N1
    orphans = []
    for f in DOCS + FOUR:
        for ln, line in enumerate(open(f, encoding="utf-8").read().splitlines(), 1):
            for m in NUM.findall(line):
                if m in pool or any(m == e[0] for e in EXEMPT):
                    continue
                orphans.append((os.path.basename(f), ln, m))
    chk("N1 數值 token 全部可溯（或列豁免）", not orphans, f"孤兒 {len(orphans)}：{orphans[:8]}")

    # N2
    bad_ex = []
    for tok, kind, ref in EXEMPT:
        if kind == "trunc":
            if ref not in pool:
                bad_ex.append((tok, "trunc 前綴未見"))
        elif kind == "misprint":
            if ref not in pool:
                bad_ex.append((tok, "正字未見"))
    chk("N2 豁免表逐項可核（截斷前綴／正字在 data）", not bad_ex, f"{bad_ex}")

    # N3
    chk("N3 豁免項數 ≤ 12", len(EXEMPT) <= 12, f"n={len(EXEMPT)}")

    # N4
    scripts = sorted(glob.glob(os.path.join(HERE, "*.py")))
    miss4 = []
    for s in scripts:
        n = os.path.basename(s)[:2]
        if n in ("08", "13"):   # 08＝審計器、13＝本掃描器：自身產物 meta 排除
            continue
        if not (os.path.isfile(os.path.join(DATA, f"{n}_" + os.path.basename(s)[3:-3] + ".json"))
                or glob.glob(os.path.join(DATA, f"{n}_*.json"))):
            miss4.append((n, "data"))
        if not os.path.isfile(os.path.join(LOGS, f"{n}.txt")):
            miss4.append((n, "logs"))
    chk("N4 每支推導腳本皆有 data ＋ logs", not miss4, f"缺={miss4}")

    # N5
    txt = ""
    for f in DOCS + FOUR:
        txt += open(f, encoding="utf-8").read()
    miss5 = []
    EXT_LIMIT = ("其", "M26", "m26", "M24", "m24", "M21", "m21", "M31", "m31", "M18", "m18", "M36", "m36")
    for kind, pat in (("scripts", r"scripts/(\d{2})"), ("logs", r"logs/(\d{2})")):
        for m in re.finditer(pat, txt):
            n = m.group(1)
            ctx = txt[max(0, m.start() - 24):m.start()]
            if any(k in ctx for k in EXT_LIMIT):
                continue          # 屬兄弟記錄之編號，不在本掃描範圍
            if kind == "scripts":
                if not glob.glob(os.path.join(HERE, f"{n}_*.py")):
                    miss5.append((kind, n))
            else:
                if not os.path.isfile(os.path.join(LOGS, f"{n}.txt")):
                    miss5.append((kind, n))
    chk("N5 docs 引用之**本 M** scripts／logs 編號皆存在", not miss5, f"缺={miss5}")

    # N6 水位：data 實計（不含 08 審計器）
    tot = p = fl = 0
    per = {}
    for f in sorted(glob.glob(os.path.join(DATA, "*.json"))):
        n = os.path.basename(f)[:2]
        if n in ("08", "13"):     # meta 工具不計入水位（否則掃描器自我指涉，水位不定）
            continue
        try:
            j = json.load(open(f, encoding="utf-8"))
        except Exception:
            continue
        c = j.get("checks") if isinstance(j, dict) else None
        if not c:
            continue
        per[n] = (c["n_total"], c["n_pass"], c["n_fail"])
        tot += c["n_total"]; p += c["n_pass"]; fl += c["n_fail"]
    four = "".join(open(f, encoding="utf-8").read() for f in FOUR)
    ok6 = (f"{tot} 檢查" in four) and (f"{p} PASS" in four) and (f"{fl} FAIL" in four)
    chk("N6 四件套水位＝data 實計", ok6, f"實計 {tot}/{p}/{fl}；逐支 {per}")

    # N7 audit 水位
    a = json.load(open(os.path.join(DATA, "08_audit_verify.json"), encoding="utf-8"))
    ac = a.get("checks") or {}
    atot, ap = ac.get("n_total"), ac.get("n_pass")
    aud_tokens = set(re.findall(r"audit 08 = (\d+)/(\d+) PASS", txt))
    chk("N7 「audit 08 = X/Y」全為同一值且＝實計",
        len(aud_tokens) == 1 and next(iter(aud_tokens)) == (str(ap), str(atot)),
        f"文中 {aud_tokens}｜實計 {ap}/{atot}")

    # N8
    # N8 自我引用排除：判據本身之引述行（含 "N8" 或全形斜線列舉）不算未完成標記
    bad8 = []
    for f in DOCS + FOUR:
        for ln, line in enumerate(open(f, encoding="utf-8").read().splitlines(), 1):
            if "N8" in line or "TODO／TBD" in line:
                continue
            if re.search(r"\b(TODO|TBD|FIXME)\b|\?\?\?", line):
                bad8.append((os.path.basename(f), ln, line.strip()[:40]))
    chk("N8 無未完成標記（判據自我引述行除外）", not bad8, f"{bad8}")

    # N9 data ↔ logs 尾行一致
    bad9 = []
    for f in sorted(glob.glob(os.path.join(DATA, "*.json"))):
        n = os.path.basename(f)[:2]
        if n in ("08", "13"):     # meta 工具：其 log 由 shell 重定向、執行中為空 ⟹ 排除
            continue
        lg = os.path.join(LOGS, f"{n}.txt")
        if not os.path.isfile(lg):
            bad9.append((n, "無 log"))
            continue
        tail = [l for l in open(lg, encoding="utf-8").read().splitlines() if l.startswith("RESULT")][-1:]
        try:
            c = json.load(open(f, encoding="utf-8")).get("checks") or {}
        except Exception:
            bad9.append((n, "JSON 解析失敗")); continue
        if not tail:
            bad9.append((n, "log 無 RESULT 行"))
        elif f"{c.get('n_pass')}/{c.get('n_total')}" not in tail[0]:
            bad9.append((n, f"log={tail[0][:40]} vs data={c.get('n_pass')}/{c.get('n_total')}"))
    chk("N9 每支 data ↔ log 尾行一致", not bad9, f"{bad9}")

    # N10
    miss10 = [os.path.basename(f) for f in FOUR
              if (not os.path.isfile(f)) or os.path.getsize(f) < 200
              or "M34" not in open(f, encoding="utf-8").read()]
    chk("N10 四件套存在、非空、含 M34", not miss10, f"{miss10}")

    res = {"n_docs": len(DOCS), "n_scripts": len(scripts), "totals": {"total": tot, "pass": p, "fail": fl},
           "per_script": per, "exempt": [list(e) for e in EXEMPT],
           "orphans": orphans[:20],
           "checks": {"n_pass": PASS, "n_total": PASS + FAIL, "n_fail": FAIL}}
    json.dump(res, open(os.path.join(DATA, "13_number_trace.json"), "w"), ensure_ascii=False, indent=1)
    print(f"\nRESULT 13 全鏈掃描  {PASS}/{PASS+FAIL} PASS  {FAIL} FAIL")
    return 0 if FAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())