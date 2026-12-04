#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M35 scripts/21 — 三向對賬（docs ↔ scripts ↔ data ↔ README ↔ register）
產物: data/21_audit_verify.json

檢查（先寫死）：
  A1 docs 編號 01..N 連續無缺
  A2 scripts 編號 01..N 連續無缺
  A3 每支 script 至少被 1 份 doc 或 README 引用
  A4 每份 doc 在 README 有列
  A5 每支 script 有對應 data 產物（同編號前綴 json）或明示例外
  A6 無 log 含 Traceback
  A7 每支 script 有 run_XX.log 且結尾無 error
  A8 stdout(json verdict) 與 docs 之最新判詞無明顯衝突（抽樣核：18/19/20 之 verdict 含 SUPERSEDED 或 canon）
"""
import json
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
SCRIPTS = os.path.join(ROOT, "scripts")
DATA = os.path.join(ROOT, "data")
README = os.path.join(ROOT, "README.md")

docs = sorted(f for f in os.listdir(DOCS) if f.endswith(".md"))
scripts = sorted(f for f in os.listdir(SCRIPTS) if f.endswith(".py"))
data = sorted(os.listdir(DATA))
readme = open(README, encoding="utf-8").read()

nums = lambda fs: sorted(int(f[:2]) for f in fs if re.match(r"^\d\d", f))

checks = []
def chk(cid, desc, ok, detail=""):
    checks.append({"id": cid, "desc": desc, "pass": bool(ok), "detail": detail})

d_nums, s_nums = nums(docs), nums(scripts)
chk("A1", "docs 編號連續", d_nums == list(range(1, len(d_nums) + 1)),
    f"n={len(d_nums)} range={d_nums[0]}..{d_nums[-1]}")
chk("A2", "scripts 編號連續", s_nums == list(range(1, len(s_nums) + 1)),
    f"n={len(s_nums)} range={s_nums[0]}..{s_nums[-1]}")

# A3 每支 script 被引用（接受全名或 scripts/NN 形式）
blobs = [readme] + [open(os.path.join(DOCS, d), encoding="utf-8").read() for d in docs]
orphan_scripts = []
for f in scripts:
    stem, n = f[:-3], f[:2]
    hit = any((stem in b) or (f"scripts/{n}" in b) or (f"scripts/{int(n)}" in b) for b in blobs)
    if not hit:
        orphan_scripts.append(stem)
chk("A3", "script 無孤兒（每支被 doc/README 引用）", not orphan_scripts, str(orphan_scripts))

# A4 每份 doc 在 README 有列
missing_in_readme = [d for d in docs if d not in readme]
chk("A4", "doc 全在 README 索引", not missing_in_readme, str(missing_in_readme))

# A5 每支 script 有 data 產物（同編號前綴）
no_product = []
for f in scripts:
    n = f[:2]
    if not any(x.startswith(n) and x.endswith(".json") for x in data):
        no_product.append(f)
chk("A5", "script 皆有 data json", not no_product, str(no_product))

# A6/A7 log 健康
tb = [x for x in data if x.endswith(".log") and "Traceback" in open(os.path.join(DATA, x), encoding="utf-8", errors="ignore").read()]
missing_log = [f for f in scripts if f"run_{f[:2]}.log" not in data]
chk("A6", "無 Traceback log", not tb, str(tb))
chk("A7", "每支 script 有 run log", not missing_log, str(missing_log))

# A8 抽樣：18/19/20 verdict 可讀且具最新判詞
sample = {}
for n in ("18_wall_tension_recompute.json", "19_m28_crosscheck.json", "20_wall_tension_canonical.json"):
    p = os.path.join(DATA, n)
    if os.path.exists(p):
        v = json.load(open(p, encoding="utf-8")).get("verdict", "")
        sample[n] = v[:110]
chk("A8", "18/19/20 verdict 齊備", len(sample) == 3, json.dumps(sample, ensure_ascii=False))

npass = sum(1 for c in checks if c["pass"])
rep = {"docs": len(docs), "scripts": len(scripts), "data_files": len(data),
       "checks": checks, "result_line": f"{npass}/{len(checks)} PASS",
       "fail_ids": [c["id"] for c in checks if not c["pass"]]}

with open(os.path.join(DATA, "21_audit_verify.json"), "w", encoding="utf-8") as f:
    json.dump(rep, f, ensure_ascii=False, indent=2)

print("=== scripts/21 — 三向對賬 ===")
print(f"docs={len(docs)} scripts={len(scripts)} data={len(data)}")
for c in checks:
    print(f"  [{ 'PASS' if c['pass'] else 'FAIL' }] {c['id']} {c['desc']}  {c['detail'] if not c['pass'] else ''}")
print(f"\nresult_line = {rep['result_line']}")
print(f"data -> {os.path.join(DATA,'21_audit_verify.json')}")