#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M2/audit/audit.py — 鏈一致性審計（結構閘）

輸出: audit/audit_results.json
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SCRIPTS = os.path.join(ROOT, "scripts")
DATA = os.path.join(ROOT, "data")
DOCS = os.path.join(ROOT, "docs")
REG = "/home/wsl/Projects/IDCM-Original/problem_register/register.jsonl"

L1 = sorted(f for f in os.listdir(SCRIPTS) if re.match(r"^\d\d_.*\.py$", f))
DOC_FILES = [os.path.join(DOCS, f) for f in sorted(os.listdir(DOCS)) if f.endswith(".md")]
ROOT_DOCS = [os.path.join(ROOT, f) for f in ("01_problem_record.md", "SESSION_START.md", "README.md", "final_result.md")]
checks = {}


def rd(p):
    return open(p, encoding="utf-8").read() if os.path.exists(p) else ""


docs_all = {p: rd(p) for p in DOC_FILES + ROOT_DOCS}
alltext = "\n".join(docs_all.values())

# C1 腳本集對稱（磁碟 vs 文檔提及）
mentioned = set(re.findall(r"scripts/(\d\d_[a-z0-9_]+\.py)", alltext))
checks["C1_script_set_symmetric"] = (set(L1) == mentioned)
checks["C1_detail"] = {"disk": len(L1), "mentioned": len(mentioned),
                       "only_disk": sorted(set(L1) - mentioned)[:5],
                       "only_doc": sorted(mentioned - set(L1))[:5]}

# C2/C3/C4 產物綁定
prod, declared = {}, {}
for s in L1:
    src = rd(os.path.join(SCRIPTS, s))
    for o in set(re.findall(r"data/([0-9A-Za-z_.]+\.json)", src)):
        prod.setdefault(o, []).append(s)
        declared[s] = declared.get(s, set()) | {o}
data_disk = {f for f in os.listdir(DATA) if f.endswith(".json")}
orphan_data = sorted(d for d in data_disk if d not in prod and not d.startswith(("l2_", "l3_")))
missing_out = {s: sorted(o for o in outs if o not in data_disk) for s, outs in declared.items()}
checks["C2_data_has_producer"] = not orphan_data
checks["C2_detail"] = {"orphan_data": orphan_data}
checks["C3_script_outputs_exist"] = all(not v for v in missing_out.values())
checks["C3_detail"] = {k: v for k, v in missing_out.items() if v}
checks["C4_every_script_declares_output"] = all(declared.get(s) for s in L1)

# C5 路徑衛生
bad_paths = []
for f in os.listdir(SCRIPTS):
    if not f.endswith(".py"):
        continue
    for i, line in enumerate(rd(os.path.join(SCRIPTS, f)).splitlines(), 1):
        if re.search(r"(/tmp|/var/tmp|\.hermes|\.cache)", line):
            bad_paths.append(f"{f}:{i}")
checks["C5_path_hygiene"] = not bad_paths
checks["C5_detail"] = bad_paths[:10]

# C6 driver 覆蓋
drv = rd(os.path.join(SCRIPTS, "run_chain.sh"))
drv_set = {os.path.basename(x) for x in re.findall(r"^run\s+\S+\s+(\S+\.py)", drv, re.M)
           if re.match(r"^\d\d_", os.path.basename(x))}
checks["C6_driver_covers_all_l1"] = (drv_set == set(L1))
checks["C6_detail"] = {"missing_in_driver": sorted(set(L1) - drv_set), "extra": sorted(drv_set - set(L1))}

# C7 四件套狀態一致
def state_line(p):
    m = re.search(r"##\s*狀態[:：]\s*(.+)", rd(p))
    if not m:
        m = re.search(r"\*\*狀態\*\*[:：]\s*(.+)", rd(p))
    return (m.group(1).strip() if m else None)

states = {os.path.basename(p): state_line(p) for p in ROOT_DOCS}
def norm(s):
    if not s:
        return None
    if "partial" in s or "🟡" in s or "部分" in s:
        return "partial"
    if "closed" in s or "🟢" in s:
        return "closed"
    if "🔴" in s:
        return "open"
    return s[:20]

checks["C7_four_docs_state_consistent"] = (len({norm(v) for v in states.values()}) == 1 and all(states.values()))
checks["C7_detail"] = states

# C8/C9 四件套 + 水位
checks["C8_final_result_exists"] = os.path.exists(os.path.join(ROOT, "final_result.md"))
checks["C9_watermark_section"] = "檔案閉合水位" in rd(os.path.join(ROOT, "01_problem_record.md"))

# C10 README 引用 docs 存在
readme = rd(os.path.join(ROOT, "README.md"))
refs = set(re.findall(r"`((?:docs/)?[0-9A-Za-z_]+\.md)`", readme))
missing_refs = [r for r in refs if not os.path.exists(os.path.join(ROOT, r))]
checks["C10_readme_refs_exist"] = not missing_refs
checks["C10_detail"] = missing_refs

# C11/C12 L2/L3 產物
l2 = json.load(open(os.path.join(DATA, "l2_independent_verify.json"), encoding="utf-8")) if os.path.exists(os.path.join(DATA, "l2_independent_verify.json")) else {}
l3 = json.load(open(os.path.join(DATA, "l3_doc_crosscheck.json"), encoding="utf-8")) if os.path.exists(os.path.join(DATA, "l3_doc_crosscheck.json")) else {}
checks["C11_L2_keys_ge_30"] = l2.get("n_keys", 0) >= 30
checks["C12_L3_all_pass"] = bool(l3) and l3.get("pass") == l3.get("n_claims")
checks["C12_detail"] = {"L2_keys": l2.get("n_keys"), "L3": f"{l3.get('pass')}/{l3.get('n_claims')}"}

# C13 register 入向回執（M2）
try:
    E = [json.loads(l) for l in open(REG, encoding="utf-8")]
    inb = {e["pid"] for e in E if str(e.get("target_pid") or "").upper() == "M2" and e.get("kind") == "handed_off"}
    outb = {e.get("target_pid") for e in E if e.get("pid") == "M2" and e.get("kind") == "handed_off"}
    checks["C13_handoff_receipts_complete"] = not (inb - outb)
    checks["C13_detail"] = {"inb_sources": sorted(inb), "unreceipted": sorted(inb - outb)}
except Exception as exc:  # noqa: BLE001
    checks["C13_handoff_receipts_complete"] = False
    checks["C13_detail"] = str(exc)

# C14 doc 反向覆蓋（每 doc 至少一條 L2 claim 命中）
checks["C14_L3_doc_coverage_full"] = all(
    int(v.split("/")[0]) == int(v.split("/")[1]) for v in l3.get("doc_coverage", {}).values()) if l3 else False
checks["C14_detail"] = l3.get("doc_coverage", {})

# C15 docs 無 /tmp 路徑
checks["C15_docs_no_tmp_paths"] = not any("/tmp" in t for t in docs_all.values())

# C16 doc 引用之 script 編號存在
nums = {int(s[:2]) for s in L1}
bad_nums = sorted({int(n) for n in re.findall(r"scripts/(\d\d)_", alltext)} - nums)
checks["C16_doc_script_numbers_exist"] = not bad_nums
checks["C16_detail"] = bad_nums

# C17 錨標籤申報（M30 慣例：含 M₀ 之式 = -1 defect anchor；純無量綱 = 0）
_needle = "defect anchor"
_four = {f: docs_all.get(os.path.join(ROOT, f), "") for f in
         ("01_problem_record.md", "SESSION_START.md", "README.md", "final_result.md")}
checks["C17_anchor_label_declared"] = (
    _needle in docs_all.get(os.path.join(DOCS, "01_exchange_law.md"), "")
    and all(_needle in t for t in _four.values()))
checks["C17_detail"] = {k: (_needle in v) for k, v in _four.items()}

# C18 每支腳本有自寫 log 且含匯總行（補 log_12 型缺口）
_missing_log = []
for s in L1:
    lg = os.path.join(DATA, "log_" + s[:2] + ".txt")
    if not os.path.exists(lg) or "ALL_PASS = True" not in rd(lg):
        _missing_log.append(s)
checks["C18_every_script_has_log"] = not _missing_log
checks["C18_detail"] = _missing_log

PASS = {k: v for k, v in checks.items() if not k.endswith("_detail")}
npass = sum(1 for v in PASS.values() if v is True)
out = {"checks": checks, "n": len(PASS), "pass": npass, "detail": "C1–C18"}
with open(os.path.join(HERE, "audit_results.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=2)
for k, v in PASS.items():
    print(("PASS " if v is True else "FAIL ") + k)
print(f"---\naudit {npass}/{len(PASS)}")
sys.exit(0 if npass == len(PASS) else 1)