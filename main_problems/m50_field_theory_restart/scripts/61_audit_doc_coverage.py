#!/usr/bin/env python3
"""
M50 文檔覆蓋審計（② 之機具；不污染 canon glob 以外任何檔）
用法：/usr/bin/python3 scripts/61_audit_doc_coverage.py
  C1 每支 canon 腳本皆列於 docs/79 清冊（§二 ∪ §五）
  C2 每支 canon 腳本於 docs ∪ 四件套 至少一處被引用（stem 或 scripts/<stem>）
  C3 每個 data/*.json 基名被 docs ∪ 四件套 引用（自身產物除外）
  C4 每個 logs/*.txt 對應 canon stem，或屬審計輪（audit_8step_run*）
  C5 docs 編號 1..max 無缺口
  C6 四件套（README／SESSION_START／01_problem_record／final_result）皆載現水位
     （checks = Σ 其餘 canon logs ＋ 自身 data json n_total；次序無關；audit_report 只作交叉核）
  C7 canon 支之 data／log stem 三者相等（腳本 basename ≡ json ≡ logs）
輸出：data/61_audit_doc_coverage.json（含 n_pass／n_fail／n_total）
"""
import glob
import json
import os
import re

REC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(REC)

FOUR = ["README.md", "SESSION_START.md", "01_problem_record.md", "final_result.md"]
SELF_JSON = "61_audit_doc_coverage.json"

canon = sorted(os.path.basename(p) for p in glob.glob("scripts/[0-9]*_*.py") if re.fullmatch(r"\d{2,3}_.*\.py", os.path.basename(p)))
stems = [c[:-3] for c in canon]
docs = sorted(glob.glob("docs/*.md"))
texts = {}
for d in docs + FOUR:
    with open(d, encoding="utf-8") as fh:
        texts[d] = fh.read()
four_text = "\n".join(texts[f] for f in FOUR)
all_text = four_text + "\n" + "\n".join(texts[d] for d in docs)

npass = nfail = 0


def gate(name, ok, detail=""):
    global npass, nfail
    if ok:
        npass += 1
        print(f"[PASS] {name}  | {detail}")
    else:
        nfail += 1
        print(f"[FAIL] {name}  | {detail}")


# C1 清冊覆蓋
man = texts.get("docs/79_scripts_manifest.md", "")
listed = set(re.findall(r"`([0-9]{2,3}_[A-Za-z0-9_]+)\.py`", man))
c1_missing = [s for s in stems if s not in listed]
gate("C1 清冊覆蓋全部 canon 支", not c1_missing,
     f"canon {len(stems)}｜清冊命中 {len(listed)}｜缺 {c1_missing}")

# C2 每支被文檔引用
c2_missing = [s for s in stems if s not in all_text]
gate("C2 每支 canon 皆被 docs／四件套 引用", not c2_missing, f"缺 {c2_missing}")

# C3 每個 json 被引用
jsons = sorted(os.path.basename(p) for p in glob.glob("data/*.json"))
c3_missing = [j for j in jsons if j != SELF_JSON and j not in all_text]
gate("C3 每個 data json 基名被引用", not c3_missing,
     f"json {len(jsons)}｜孤兒 {c3_missing}")

# C4 log 對應
logs = sorted(os.path.basename(p)[:-4] for p in glob.glob("logs/*.txt"))
c4_bad = [l for l in logs if l not in stems and not l.startswith("audit_8step_run")]
gate("C4 每個 log 有對應 canon 支或屬審計輪", not c4_bad,
     f"log {len(logs)}｜無主 {c4_bad}")

# 水位用之 log 數：只計 canon 支（審計輪檔案每跑一輪就多一個 ⟹ 唔可以入水位，否則自我漂移）
logs_canon = [l for l in logs if not l.startswith("audit_8step_run")]

# C5 docs 編號連續
nums = sorted(int(os.path.basename(d).split("_")[0]) for d in docs)
gaps = [n for n in range(1, nums[-1] + 1) if n not in nums]
gate("C5 docs 編號 1..max 無缺口", not gaps and len(nums) == nums[-1],
     f"docs {len(nums)}｜max {nums[-1]}｜缺口 {gaps}")

# C6 四件套水位（checks 取 audit/audit_report.json 之 live total；
# 自身 log 於本腳本執行中被 shell 重定向寫入 ⟹ 不可由自身 log 求和，否則自我排除）
rep = "audit/audit_report.json"
live = None
if os.path.exists(rep):
    try:
        live = json.load(open(rep, encoding="utf-8")).get("total_checks")
    except Exception:
        live = None
tot_p = tot_f = 0
OWN = "61_audit_doc_coverage"
for s in stems:
    if s == OWN:
        continue
    lg = os.path.join("logs", s + ".txt")
    if os.path.exists(lg):
        t = open(lg, encoding="utf-8").read()
        tot_p += len(re.findall(r"^\[PASS\]", t, re.M))
        tot_f += len(re.findall(r"^\[FAIL\]", t, re.M))
# 自身：由上一輪之 data json 取 n_total（本支 log 於執行中被 shell 重定向 ⟹ 不可讀）
own_total = npass + nfail
if os.path.exists(os.path.join("data", SELF_JSON)):
    try:
        own_total = json.load(open(os.path.join("data", SELF_JSON), encoding="utf-8")).get("n_total", own_total)
    except Exception:
        pass
checks = tot_p + tot_f + own_total
xcheck = "" if live is None else f"｜audit_report {live}（Δ {checks - live}）"
want = {"checks": checks, "docs": len(docs), "data": len(jsons), "logs": len(logs_canon)}
c6_bad = []
for f in FOUR:
    t = texts[f]
    if not re.search(rf"checks\s*=?\s*{checks}\b|\b{checks}\b\s*checks", t):
        c6_bad.append(f + ":checks")
    if not re.search(rf"docs\s*{len(docs)}\b|\b{len(docs)}\s*份", t):
        c6_bad.append(f + ":docs")
    if not re.search(rf"logs\s*{len(logs_canon)}\b|\b{len(logs_canon)}\s*（canon", t):
        c6_bad.append(f + ":logs")
gate("C6 四件套水位＝實算值", not c6_bad, f"checks {checks}（源：logs 求和＋自身 json{xcheck}）／"
     f"docs {len(docs)}／data {len(jsons)}／logs {len(logs_canon)}（canon；審計輪 {len(logs)-len(logs_canon)} 不計）｜不符 {c6_bad}")

# C7 stem 三者相等
c7_bad = [s for s in stems
          if not os.path.exists(f"data/{s}.json") or not os.path.exists(f"logs/{s}.txt")]
gate("C7 canon 支 stem ≡ data json ≡ logs", not c7_bad, f"缺件 {c7_bad}")

out = {"schema": "m50/61_audit_doc_coverage",
       "n_pass": npass, "n_fail": nfail, "n_total": npass + nfail,
       "canon": len(stems), "docs": len(docs), "data_json": len(jsons), "logs": len(logs_canon),
       "watermark": want, "c1_missing": c1_missing, "c2_missing": c2_missing,
       "c3_orphan_json": c3_missing, "c4_unmatched_log": c4_bad, "c5_gaps": gaps,
       "c6_not_synced": c6_bad, "c7_missing_stem": c7_bad,
       "total": "PASS" if nfail == 0 else "FAIL"}
with open("data/61_audit_doc_coverage.json", "w", encoding="utf-8") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)
print(f"\nTOTAL: PASS={npass} FAIL={nfail} checks={npass+nfail} → data/61_audit_doc_coverage.json written")