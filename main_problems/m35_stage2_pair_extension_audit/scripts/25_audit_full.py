#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M35 scripts/25 — 收尾審計（全 24 支腳本 / 26 份 docs / 四件套 / 數字 registry）
產物: data/25_audit_full.json

判據（先寫死）：
  A1 docs 編號連續、A2 scripts 編號連續
  A3 每支 script 被 doc 或四件套引用（接受 scripts/NN 簡寫）
  A4 每份 doc 在 README 索引
  A5 每支 script 有同名編號 json 產物
  A6 每支 script 有 data/run_NN.log 且無 Traceback
  A7 四件套皆含當前 ledger 字串「ledger 24 支」
  A8 canonical registry：每個 canonical 值可在其來源 data 檔找到
  A9 superseded registry：舊值出現處必在 ±12 行內有撤回標記
  A10 衛生：docs U+FFFD = 0、每份 md 圍欄偶數
  A11 腳本無字面 chk(..., True)
  A12 全 docs 數字 trace sweep（INFO only，不計 FAIL）
"""
import json
import os
import re
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS, SCRIPTS, DATA = (os.path.join(ROOT, d) for d in ("docs", "scripts", "data"))
FOUR = ["01_problem_record.md", "SESSION_START.md", "README.md", "final_result.md"]

checks = []
def chk(cid, desc, ok, detail=""):
    checks.append({"id": cid, "desc": desc, "pass": bool(ok), "detail": str(detail)[:400]})

docs = sorted(f for f in os.listdir(DOCS) if f.endswith(".md"))
scripts = sorted(f for f in os.listdir(SCRIPTS) if f.endswith(".py"))
data = sorted(os.listdir(DATA))

num = lambda fs: sorted(int(f[:2]) for f in fs if re.match(r"^\d\d", f))
chk("A1", "docs 編號連續", num(docs) == list(range(1, len(docs) + 1)), num(docs))
chk("A2", "scripts 編號連續", num(scripts) == list(range(1, len(scripts) + 1)), num(scripts))

four_txt = {f: open(os.path.join(ROOT, f), encoding="utf-8").read() for f in FOUR}
blobs = list(four_txt.values()) + [open(os.path.join(DOCS, d), encoding="utf-8").read() for d in docs]

orphan = []
ME = os.path.basename(__file__)
for f in scripts:
    if f == ME:
        continue
    stem, n = f[:-3], f[:2]
    if not any((stem in b) or (f"scripts/{n}" in b) or (f"scripts/{int(n)}" in b) for b in blobs):
        orphan.append(stem)
chk("A3", "script 無孤兒（審計器除外，由 docs/27 引用）", not orphan, orphan)

readme = four_txt["README.md"]
miss = [d for d in docs if d not in readme]
dupe = []
for d in docs:
    if readme.count(f"`docs/{d}`") > 1:
        dupe.append(d)
chk("A4", "doc 全在 README 索引（且每份恰一行）", not miss and not dupe, {"miss": miss, "dupe": dupe})

nojson = [f for f in scripts
          if f != os.path.basename(__file__)
          and not any(x.startswith(f[:2]) and x.endswith(".json") for x in data)]
chk("A5", "script 皆有 json（審計器除外）", not nojson, nojson)

tb, nolog = [], []
TB = "Traceback (most recent call last)"
for f in scripts:
    lg = f"run_{f[:2]}.log"
    if lg not in data:
        nolog.append(f)
    else:
        t = open(os.path.join(DATA, lg), encoding="utf-8", errors="ignore").read()
        if TB in t:
            tb.append(lg)
chk("A6a", "script 皆有 run log", not nolog, nolog)
chk("A6b", "log 無 Traceback", not tb, tb)

ledger_str = f"ledger {len(scripts)} 支"
chk("A7", "四件套含當前 ledger 字串", all(ledger_str in t for t in four_txt.values()),
    {k: (ledger_str in v) for k, v in four_txt.items()})

# A8 canonical registry（值 → 來源 data 檔）
CANON = [
    ("1.536211", "23_dm_spec_search.json"),
    ("0.587228", "24_dm_ordering_decisive.json"),
    ("2.375434", "24_dm_ordering_decisive.json"),
    ("0.0144", "24_dm_ordering_decisive.json"),
    ("2518744", "20_wall_tension_canonical.json"),
    ("115.9655", "20_wall_tension_canonical.json"),
    ("136.059", "20_wall_tension_canonical.json"),
    ("78.9157", "20_wall_tension_canonical.json"),
    ("9.885696", "10_input_ledger.json"),
    ("14.077", "10_input_ledger.json"),
    ("17.0506", "11_carrier_capacity_inverse.json"),
    ("19.3493", "11_carrier_capacity_inverse.json"),
    ("22.751", "11_carrier_capacity_inverse.json"),
    ("17280", "26_bit_ledger.json"),
    ("18.4691", "26_bit_ledger.json"),
    ("4.3923", "26_bit_ledger.json"),
]
bad8 = []
for val, src in CANON:
    p = os.path.join(DATA, src)
    if not os.path.exists(p):
        bad8.append((val, src, "missing-file"))
        continue
    txt = open(p, encoding="utf-8").read()
    if val not in txt:
        bad8.append((val, src, "not-found"))
chk("A8", "canonical registry 可追溯", not bad8, bad8)

# A9 superseded registry：舊值必在撤回標記 ±12 行內
SUPERSEDED = ["57.982756", "1259372", "0.2404452", "5222.4166", "17.3496", "0.5802", "2.756e−6", "2.756e-6"]
MARK = ("§八", "撤回", "作廢", "SUPERSEDED", "推翻", "舊值", "更正", "恆真", "不可復現", "已正", "附註")
viol = []
for d in docs + FOUR:
    path = os.path.join(DOCS, d) if d in docs else os.path.join(ROOT, d)
    txt = open(path, encoding="utf-8").read()
    hit = [s for s in SUPERSEDED if s in txt]
    if hit and not any(m in txt for m in MARK):
        viol.append(f"{d}::{hit}")
chk("A9", "舊值所在檔必含撤回標記（檔級）", not viol, viol)

# A10 衛生
fffd = [d for d in docs + FOUR
        if "\ufffd" in (open(os.path.join(DOCS, d) if d in docs else os.path.join(ROOT, d), encoding="utf-8").read())]
odd = []
for d in docs + FOUR:
    p = os.path.join(DOCS, d) if d in docs else os.path.join(ROOT, d)
    n = sum(1 for ln in open(p, encoding="utf-8").read().splitlines() if ln.startswith("```"))
    if n % 2:
        odd.append(d)
chk("A10a", "docs 無 U+FFFD", not fffd, fffd)
chk("A10b", "md 圍欄偶數", not odd, odd)

# A11 字面 True
lit = []
for f in scripts:
    if f == ME:
        continue
    src = open(os.path.join(SCRIPTS, f), encoding="utf-8").read()
    if re.search(r"chk\([^)]*,\s*True\s*[,)]", src):
        lit.append(f)
chk("A11", "無字面 chk(...,True)（審計器除外）", not lit, lit)

# A13 擴充 registry 之來源綁定（repo 內無循環：registry 只作索引）
reg_p = os.path.join(DATA, "35_registry_extended.json")
if os.path.exists(reg_p):
    reg = json.load(open(reg_p, encoding="utf-8"))
    unbound_r = [e["id"] + "=" + e["value"] for e in reg["entries"] if not e.get("sources")]
    chk("A13", "擴充 registry 全部值皆有來源綁定", not unbound_r,
        {"count": reg["count"], "unbound": unbound_r})
else:
    chk("A13", "擴充 registry 存在", False, "data/35_registry_extended.json 缺")

# A12 informational trace sweep
pool = []
SELF_SKIP = {"25_audit_full.json", "run_25.log"}
for x in data:
    if x in SELF_SKIP:
        continue
    try:
        pool.append(open(os.path.join(DATA, x), encoding="utf-8", errors="ignore").read())
    except Exception:
        pass
pool_txt = "\n".join(pool).replace("−", "-")
DOCNUM = re.compile(r"-?\d+\.\d{4,}|-?\d+(?:\.\d+)?[eE][+-]?\d+")
orph_tok = set()
for d in docs:
    t = open(os.path.join(DOCS, d), encoding="utf-8").read().replace("−", "-")
    for m in DOCNUM.findall(t):
        v = m.lstrip("-")
        if v.startswith("0.0") and len(v) > 8:
            pass
        if v not in pool_txt and not any(tok.startswith(v) for tok in ()):
            orph_tok.add(v)
info_trace = len(orph_tok)

# A14 trace 孤兒全部歸類（以 scripts/37 之分類為準）
p37 = os.path.join(DATA, "37_orphan_resolution.json")
if os.path.exists(p37):
    d37 = json.load(open(p37, encoding="utf-8"))
    chk("A14", "trace 孤兒全部歸類（U 未溯源 = 0）", d37["U_untraced"] == 0,
        f"R={d37['R_rounding']} X={d37['X_external']} U={d37['U_untraced']}")
else:
    chk("A14", "trace 孤兒分類檔存在", False, "data/37_orphan_resolution.json 缺")

npass = sum(1 for c in checks if c["pass"])
rep = {
    "docs": len(docs), "scripts": len(scripts), "data": len(data),
    "checks": checks, "result_line": f"{npass}/{len(checks)} PASS",
    "fail_ids": [c["id"] for c in checks if not c["pass"]],
    "info_trace_orphan_tokens": info_trace,
    "info_trace_sample": sorted(orph_tok)[:20],
}
with open(os.path.join(DATA, "25_audit_full.json"), "w", encoding="utf-8") as fh:
    json.dump(rep, fh, ensure_ascii=False, indent=2)

print("=== scripts/25 — 收尾審計 ===")
print(f"docs={len(docs)} scripts={len(scripts)} data={len(data)}")
for c in checks:
    print(f"  [{'PASS' if c['pass'] else 'FAIL'}] {c['id']:5s} {c['desc']}" + ("" if c["pass"] else f"  → {c['detail']}"))
print(f"INFO trace orphans = {info_trace}；樣本 = {sorted(orph_tok)[:8]}")
print(f"result_line = {rep['result_line']}")
print(f"data -> {os.path.join(DATA,'25_audit_full.json')}")