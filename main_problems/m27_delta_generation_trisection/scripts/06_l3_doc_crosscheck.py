#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M27 scripts/06 — L3 文檔交叉核（doc ↔ L2 ↔ data）

內容：
  C 系列  CLAIMS：文檔內判詞級數字/字串 ↔ `05` 之 `_derived` 鍵（機核）
  R 系列  引用解析：文檔內 `scripts/NN_*`、`data/NN_*`、`docs/NN_*` 全部存在；
          跨記錄引用（M14／M26）以唯讀路徑核（缺失即斷鏈）
  H 系列  衛生：U+FFFD = 0、Markdown 圍欄偶數
輸出 data/06_l3_doc_crosscheck.json（含 own_checks）＋ log。
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
PARENT = os.path.dirname(ROOT)          # main_problems/

LINES = []
PASS = 0
FAIL = 0
CHECKS = []


def say(s=""):
    LINES.append(s)
    print(s)


def chk(tag, name, cond, detail=""):
    global PASS, FAIL
    CHECKS.append({"tag": tag, "name": name, "ok": bool(cond), "detail": detail})
    if cond:
        PASS += 1
        say("  [PASS] %-5s %-58s %s" % (tag, name, detail))
    else:
        FAIL += 1
        say("  [FAIL] %-5s %-58s %s" % (tag, name, detail))
    return bool(cond)


DOCS = ["docs/01_repro_gate_and_conventions.md", "docs/02_r1_inventory_and_na1.md",
        "docs/03_covariance_no_go.md", "docs/04_null_mc_and_criteria.md",
        "docs/05_q2_q4_singleton.md", "docs/06_verdict.md",
        "README.md", "final_result.md", "01_problem_record.md", "SESSION_START.md"]

TEXT = {}
for d in DOCS:
    p = os.path.join(ROOT, d)
    TEXT[d] = open(p, encoding="utf-8").read() if os.path.isfile(p) else ""

L2 = json.load(open(os.path.join(DATA, "05_l2_independent_verify.json"), encoding="utf-8"))

# 文檔語料聯集（引用解析範圍）
say("=" * 78)
say("M27 scripts/06 — L3 文檔交叉核")
say("=" * 78)

# ---------------------------------------------------------------- C 系列
say("\n§A C 系列：文檔判詞數字 ↔ L2（`05_l2_independent_verify.json`）")
CLAIMS = [
    ("docs/01_repro_gate_and_conventions.md", "946 = C(44,2)", "n_pairs", "946"),
    ("docs/01_repro_gate_and_conventions.md", "Σγ = 90", "sum_gamma88", "90"),
    ("docs/01_repro_gate_and_conventions.md", "22 軌", "n_orbits_burnside", "22"),
    ("docs/03_covariance_no_go.md", "43 = 2·21 + 1", "dual_identity", "43=2*21+1"),
    ("docs/02_r1_inventory_and_na1.md", "14/14/14", "delta_mod3_sizes", "14/14/14"),
    ("docs/03_covariance_no_go.md", "14/21", "split_43", "14"),
    ("docs/03_covariance_no_go.md", "133024320", "n_cov_trisections", "133024320"),
    ("docs/04_null_mc_and_criteria.md", "0.5416615", "p_A_ge", "0.5416615"),
    ("docs/04_null_mc_and_criteria.md", "0.9995224", "p_F", "0.9995224"),
    ("docs/04_null_mc_and_criteria.md", "2.10624", "sd_A_exact_dependent", "2.10624"),
    ("docs/05_q2_q4_singleton.md", "4 + γ_1", "gamma44_exact", "4"),
    ("docs/05_q2_q4_singleton.md", "21/21", "parity_42", "21/21"),
    ("docs/06_verdict.md", "133024320", "n_cov_trisections", "133024320"),
    ("final_result.md", "14/21", "split_43", "14"),
    ("final_result.md", "10000000", "n_mc", "10000000"),
    ("01_problem_record.md", "43 = 2·21+1", "dual_identity", "43=2*21+1"),
]
for doc, needle, key, expect in CLAIMS:
    txt = TEXT[doc]
    have_needle = needle in txt
    l2val = str(L2[key])
    chk("C", "%s 含『%s』且 L2[%s] = %s" % (os.path.basename(doc)[:22], needle[:18], key, expect),
        have_needle and l2val == expect,
        "needle=%s｜L2=%s" % (have_needle, l2val))

# ---------------------------------------------------------------- R 系列
say("\n§B R 系列：引用解析（本地存在性）")
ALLMD = "\n".join(TEXT.values())
pat_script = re.compile(r"(?<![A-Za-z0-9_/])scripts/([0-9]{2})_[A-Za-z0-9_]+\.py")
pat_json = re.compile(r"data/([0-9]{2})_[A-Za-z0-9_]+\.json")
pat_log = re.compile(r"data/run_([0-9]{2})_[A-Za-z0-9_]+\.log")
pat_doc = re.compile(r"docs/([0-9]{2})_[A-Za-z0-9_]+\.md")

for pat, sub, label in ((pat_script, "scripts", "script"),
                        (pat_json, "data", "json"),
                        (pat_log, "data", "log"),
                        (pat_doc, "docs", "doc")):
    refs = sorted(set(pat.findall(ALLMD)))
    missing = []
    for r in refs:
        d = os.path.join(ROOT, sub)
        hit = [f for f in os.listdir(d) if f.startswith(r + "_")]
        if not hit:
            missing.append(r)
    chk("R", "全部 %s/NN_* 引用存在（%d 個前綴）" % (label, len(refs)),
        not missing, "缺: %s" % (missing or "無"))

# 跨記錄（唯讀路徑核）
XREF = [("M14 docs/49", "m14_uds_assignment/docs/49_final_push.md"),
        ("M14 docs/11", "m14_uds_assignment/docs/11_pair_delta_classification.md"),
        ("M14 docs/12", "m14_uds_assignment/docs/12_three_wave_resonance.md"),
        ("M26 final_result", "m26_product_spectrum_mass_carrier/final_result.md"),
        ("M15 final_result", "m15_cross_carrier_flavour/final_result.md")]
for label, rel in XREF:
    ok = os.path.isfile(os.path.join(PARENT, rel))
    chk("R", "跨記錄 %s 可解析（唯讀）" % label, ok, rel)

# ---------------------------------------------------------------- H 系列
say("\n§C H 系列：衛生")
for d, t in TEXT.items():
    if not t:
        continue
    n_fence = len(re.findall(r"^```", t, re.M))
    chk("H", "%s 圍欄偶數" % os.path.basename(d)[:26], n_fence % 2 == 0, "n=%d" % n_fence)
    chk("H", "%s 無 U+FFFD" % os.path.basename(d)[:26], chr(0xFFFD) not in t)

say("\n" + "=" * 78)
say("PASS = %d｜FAIL = %d" % (PASS, FAIL))
say("=" * 78)

out = {"claims": [{"doc": c[0], "needle": c[1], "key": c[2], "expect": c[3]}
                  for c in CLAIMS],
       "checks": CHECKS,
       "own_checks": {"script": "06_l3_doc_crosscheck", "n_pass": PASS,
                      "n_total": PASS + FAIL, "n_fail": FAIL},
       "result_line": "P=%d T=%d F=%d" % (PASS, PASS + FAIL, FAIL)}
with open(os.path.join(DATA, "06_l3_doc_crosscheck.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
with open(os.path.join(DATA, "run_06_l3_doc_crosscheck.log"), "w", encoding="utf-8") as f:
    f.write("\n".join(LINES) + "\n")

sys.exit(0 if FAIL == 0 else 1)
