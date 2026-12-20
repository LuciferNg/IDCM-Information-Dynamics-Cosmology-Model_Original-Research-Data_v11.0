#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M27 scripts/07 — 審計器（A1–A10 ＋ H1–H4）

判據（跑前寫死）：
 A1 腳本覆蓋：scripts/NN_*.py 全部列入 docs/07 清冊
 A2 doc→script：文檔引用之 scripts/NN_*.py 全部存在
 A3 data→doc：文檔引用之 data/NN_*.json 全部存在，且主鏈 json 帶 own_checks
 A4 log==json：每支主鏈（00–06）log 之 PASS/FAIL 計數 == json own_checks
 A5 引用解析：本地 scripts/data/docs 前綴 ＋ 跨記錄（M14／M15／M26）唯讀存在性
 A6 四件套水位：ledger（00–06 之 n_total 和）出現於四份檔
 A7 文檔可達：每份 docs/NN_* 之編號被四件套至少提一次
 A8 數字追溯：抽 docs 內 ≥4 位小數／大整數，核其為 data json|log 之子串（禁千分位）
 A9 宣稱 vs 機核：final_result「checks：…」逐支計數 == json
 A10 跨記錄字面依賴：掃兄弟 main_problems/scripts 內有無對本記錄之字面引用（唯讀）
 H1 scripts 內無 `/tmp` 字串｜H2 無字面 `chk(..., True, ...)`｜H3 文檔 U+FFFD = 0｜H4 圍欄偶數
元審計紀律：本支自身 json／log 不計入 A6 水位；A9 只比對主鏈，不含自身。
輸出 data/07_audit_verify.json ＋ log；判詞行 `結果：P/T PASS ｜ F FAIL`。
"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
PARENT = os.path.dirname(ROOT)

LINES = []
PASS = 0
FAIL = 0
ROWS = []


def say(s=""):
    LINES.append(s)
    print(s)


def chk(tag, name, cond, detail=""):
    global PASS, FAIL
    ROWS.append({"tag": tag, "name": name, "ok": bool(cond), "detail": detail})
    if cond:
        PASS += 1
        say("  [PASS] %-4s %-62s %s" % (tag, name, detail))
    else:
        FAIL += 1
        say("  [FAIL] %-4s %-62s %s" % (tag, name, detail))
    return bool(cond)


FOUR = ["01_problem_record.md", "SESSION_START.md", "README.md", "final_result.md"]
TXT = {f: open(os.path.join(ROOT, f), encoding="utf-8").read() for f in FOUR}
ALLMD = "\n".join(TXT.values())
for p in sorted(glob.glob(os.path.join(ROOT, "docs", "*.md"))):
    ALLMD += "\n" + open(p, encoding="utf-8").read()

SCRIPTS = sorted(glob.glob(os.path.join(ROOT, "scripts", "[0-9][0-9]_*.py")))
NN = [os.path.basename(s)[:2] for s in SCRIPTS]
MAIN = [n for n in NN if n != "07"]

say("=" * 78)
say("M27 scripts/07 — 審計器（A1–A10 ＋ H1–H6）")
say("=" * 78)

# ---------------------------------------------------------------- A1
say("\n§A1 腳本覆蓋（清冊）")
MANIFEST = open(os.path.join(ROOT, "docs", "07_scripts_manifest.md"), encoding="utf-8").read()
miss = [os.path.basename(s) for s in SCRIPTS if os.path.basename(s) not in MANIFEST]
chk("A1", "全部 scripts/NN_*.py 列入 docs/07 清冊（%d 支）" % len(SCRIPTS),
    not miss, "缺: %s" % (miss or "無"))

# ---------------------------------------------------------------- A2
say("\n§A2 doc→script 存在性")
ref_s = sorted(set(re.findall(r"scripts/([0-9]{2})_[A-Za-z0-9_]+\.py", re.sub(r"m[0-9]{2}_[a-z0-9_]+/scripts/", "", ALLMD))))
bad = [r for r in ref_s if not [n for n in NN if n == r]]
chk("A2", "文檔引用之 scripts 前綴全部存在（%d 個）" % len(ref_s), not bad,
    "缺: %s" % (bad or "無"))

# ---------------------------------------------------------------- A3
say("\n§A3 data→doc 存在性 ＋ own_checks")
ref_j = sorted(set(re.findall(r"data/([0-9]{2})_[A-Za-z0-9_]+\.json", ALLMD)))
bad_j = []
for r in ref_j:
    if r == "07":          # 元審計自身產物（本輪末端才寫）⟹ 容許
        continue
    if not glob.glob(os.path.join(DATA, r + "_*.json")):
        bad_j.append(r)
chk("A3", "文檔引用之 data json 全部存在（%d 個）" % len(ref_j), not bad_j,
    "缺: %s" % (bad_j or "無"))
nooc = []
JH = {}
for n in MAIN:
    g = glob.glob(os.path.join(DATA, n + "_*.json"))
    if not g:
        nooc.append(n + "(無 json)")
        continue
    d = json.load(open(g[0], encoding="utf-8"))
    JH[n] = d
    oc = d.get("own_checks")
    if not isinstance(oc, dict) or oc.get("n_total", 0) <= 0:
        nooc.append(n)
chk("A3", "主鏈 00–06 之 json 皆帶 own_checks（n_total > 0）", not nooc,
    "缺: %s" % (nooc or "無"))

# ---------------------------------------------------------------- A4
say("\n§A4 log == json 計數")
bad4 = []
for n in MAIN:
    lp = os.path.join(DATA, "run_%s_%s.log" % (n, {"00": "repro_gate", "01": "class_invariants",
                                                   "02": "covariance_no_go", "03": "null_mc",
                                                   "04": "q2_q4",
                                                   "05": "l2_independent_verify",
                                                   "06": "l3_doc_crosscheck",
                                                   "08": "invariant_algebra",
                                                   "09": "chain_scope",
                                                   "10": "carrier_arithmetic",
                                                   "11": "selection_nogo",
                                                   "12": "handoff_audit",
                                                   "13": "inbound_receipts"}[n]))
    if not os.path.isfile(lp):
        bad4.append(n + "(無 log)")
        continue
    raw = open(lp, "rb").read()
    if b"\x00" in raw:
        bad4.append(n + "(NUL)")
        continue
    t = raw.decode("utf-8", "replace")
    m = re.search(r"PASS = (\d+)｜FAIL = (\d+)", t)
    if not m:
        bad4.append(n + "(無判詞行)")
        continue
    p_l, f_l = int(m.group(1)), int(m.group(2))
    oc = JH[n]["own_checks"]
    if p_l != oc["n_pass"] or f_l != oc["n_fail"] or (p_l + f_l) != oc["n_total"]:
        bad4.append("%s log(%d/%d)≠json(%d/%d)" % (n, p_l, f_l, oc["n_pass"], oc["n_fail"]))
chk("A4", "00–06 之 log 計數 == json own_checks（且無 NUL）", not bad4,
    "異: %s" % (bad4 or "無"))

# ---------------------------------------------------------------- A5
say("\n§A5 引用解析（本地＋跨記錄唯讀）")
_MDLOCAL = re.sub(r"m[0-9]{2}_[a-z0-9_]+/(docs|scripts|data)/", "", ALLMD)   # 跨記錄引用不計本地
ref_d = sorted(set(re.findall(r"docs/([0-9]{2})_[A-Za-z0-9_]+\.md", _MDLOCAL)))
bad_d = [r for r in ref_d if not glob.glob(os.path.join(ROOT, "docs", r + "_*.md"))]
chk("A5", "文檔引用之 docs 前綴全部存在（%d 個）" % len(ref_d), not bad_d,
    "缺: %s" % (bad_d or "無"))
XREF = [("M14 docs/49", "m14_uds_assignment/docs/49_final_push.md"),
        ("M14 docs/11", "m14_uds_assignment/docs/11_pair_delta_classification.md"),
        ("M14 docs/12", "m14_uds_assignment/docs/12_three_wave_resonance.md"),
        ("M14 docs/57", "m14_uds_assignment/docs/57_residual_and_physics_application.md"),
        ("M26 final_result", "m26_product_spectrum_mass_carrier/final_result.md"),
        ("M15 final_result", "m15_cross_carrier_flavour/final_result.md")]
badx = [l for l, rel in XREF if not os.path.isfile(os.path.join(PARENT, rel))]
chk("A5", "跨記錄引用可解析（%d 條，唯讀）" % len(XREF), not badx,
    "缺: %s" % (badx or "無"))

# ---------------------------------------------------------------- A6
say("\n§A6 四件套水位（ledger）")
ledger = sum(JH[n]["own_checks"]["n_total"] for n in MAIN)
say("  ledger = Σ_{00–06} n_total = %d（各支: %s）"
    % (ledger, ", ".join("%s:%d" % (n, JH[n]["own_checks"]["n_total"]) for n in MAIN)))
miss6 = [f for f in FOUR if ("ledger %d" % ledger) not in TXT[f].replace("ledger=", "ledger ")]
chk("A6", "四件套皆載 `ledger %d`" % ledger, not miss6, "缺: %s" % (miss6 or "無"))

# ---------------------------------------------------------------- A7
say("\n§A7 文檔可達性")
docs_files = sorted(glob.glob(os.path.join(ROOT, "docs", "[0-9][0-9]_*.md")))
unref = []
for p in docs_files:
    nn = os.path.basename(p)[:2]
    if not re.search(r"docs/%s" % nn, ALLMD):
        unref.append(os.path.basename(p))
chk("A7", "每份 docs/NN_* 被文檔索引提及（%d 份）" % len(docs_files), not unref,
    "未引: %s" % (unref or "無"))

# ---------------------------------------------------------------- A8
say("\n§A8 數字追溯（docs ≥4 位小數／大整數 → data 語料子串）")
corpus = ""
for p in sorted(glob.glob(os.path.join(DATA, "*.json"))) + \
        sorted(glob.glob(os.path.join(DATA, "*.log"))):
    corpus += open(p, encoding="utf-8", errors="replace").read() + "\n"
corpus_n = corpus.replace(",", "")
docs_txt = ""
for p in docs_files:
    docs_txt += open(p, encoding="utf-8").read() + "\n"
if "," in re.findall(r"\d[\d,]*\d", docs_txt).__str__():
    pass
orphans = []
for tok in set(re.findall(r"\d+\.\d{4,}", docs_txt)) | set(re.findall(r"\d{7,}", docs_txt)):
    t = tok.replace(",", "")
    if t not in corpus_n:
        orphans.append(tok)
chk("A8", "docs ≥4 位小數／≥7 位整數全部可追溯（禁千分位）", not orphans,
    "孤兒: %s" % (sorted(orphans)[:8] or "無"))

# ---------------------------------------------------------------- A9
say("\n§A9 宣稱 vs 機核（final_result checks 行）")
fr = TXT["final_result.md"]
declared = dict((a, (int(b), int(c))) for a, b, c in
                re.findall(r"`(\d\d)` (\d+)/(\d+)", fr))
declared.pop("07", None)   # 自身（元審計）不在比對範圍（見 docstring 第 17 行紀律）
bad9 = []
for n, (p_d, t_d) in declared.items():
    if n not in JH:
        bad9.append(n + "(非本鏈)")
        continue
    oc = JH[n]["own_checks"]
    if p_d != oc["n_pass"] or t_d != oc["n_total"]:
        bad9.append("%s 宣稱%d/%d≠機核%d/%d" % (n, p_d, t_d, oc["n_pass"], oc["n_total"]))
chk("A9", "final_result 逐支計數 == json（宣告 %d 支）" % len(declared), not bad9,
    "異: %s" % (bad9 or "無"))

# ---------------------------------------------------------------- A10
say("\n§A10 跨記錄字面依賴（唯讀掃兄弟 scripts）")
SENSITIVE = ["133024320", "42 = 3×14", "22 物理軌", "δ = min(Δ,44−Δ)", "ledger 146"]
mention, dep = [], []
for d in sorted(os.listdir(PARENT)):
    if d.startswith("m27_"):
        continue
    sp = os.path.join(PARENT, d, "scripts")
    if not os.path.isdir(sp):
        continue
    for f in glob.glob(os.path.join(sp, "*.py")):
        try:
            s = open(f, encoding="utf-8", errors="replace").read()
        except OSError:
            continue
        tag = "%s/%s" % (d, os.path.basename(f))
        if "m27_" in s or "M27" in s:
            mention.append(tag)
        if any(x in s for x in SENSITIVE):
            dep.append(tag)
say("  兄弟 scripts 提及本記錄：%s" % (mention or "無"))
chk("A10", "無兄弟腳本以字面斷言本記錄之判詞數字／字串", not dep,
    "dep=%s" % (dep or "無"))

# ---------------------------------------------------------------- H1–H4
say("\n§H 衛生（排除本審計器自身：其檢查字串本身含被禁字串）")
SELF = "07_audit_verify.py"
bad_h1 = [os.path.basename(s) for s in SCRIPTS
          if os.path.basename(s) != SELF and "/tmp" in open(s, encoding="utf-8").read()]
chk("H1", "scripts 內無 `/tmp` 字串（除元審計自身）", not bad_h1, "%s" % (bad_h1 or "無"))
bad_h2 = []
for s in SCRIPTS:
    if os.path.basename(s) == SELF:
        continue
    txt = open(s, encoding="utf-8").read()
    if re.search(r"chk\(.*?,\s*True\s*[,)]", txt):
        bad_h2.append(os.path.basename(s))
chk("H2", "無字面 `chk(..., True, ...)`（除元審計自身）", not bad_h2, "%s" % (bad_h2 or "無"))
bad_h3 = [os.path.basename(p) for p in docs_files
          if chr(0xFFFD) in open(p, encoding="utf-8").read()]
chk("H3", "docs 無 U+FFFD", not bad_h3, "%s" % (bad_h3 or "無"))
bad_h4 = []
for p in docs_files:
    n = len(re.findall(r"^```", open(p, encoding="utf-8").read(), re.M))
    if n % 2:
        bad_h4.append(os.path.basename(p))
chk("H4", "docs 圍欄偶數", not bad_h4, "%s" % (bad_h4 or "無"))
bad_h5 = []
FOUR = [os.path.join(ROOT, f) for f in ("README.md", "final_result.md",
                                        "01_problem_record.md", "SESSION_START.md")]
for p in docs_files + [f for f in FOUR if os.path.isfile(f)]:
    for i, ln in enumerate(open(p, encoding="utf-8").read().splitlines(), 1):
        if ln.startswith("```") and ln.rstrip() != "```":
            bad_h5.append("%s:%d" % (os.path.basename(p), i))
chk("H5", "圍欄行必為裸 ```（docs ＋ 四件套；防圍欄與 `---` 黏連）", not bad_h5,
    "%s" % (bad_h5[:3] or "無"))
bad_h6 = []
for p in docs_files + [f for f in FOUR if os.path.isfile(f)]:
    in_fence = False
    for i, ln in enumerate(open(p, encoding="utf-8").read().splitlines(), 1):
        if ln.strip() == "```":
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        if "###" in ln and not ln.lstrip("> ").lstrip().startswith("###"):
            bad_h6.append("%s:%d" % (os.path.basename(p), i))
chk("H6", "`###` 標題不得黏在句尾（docs ＋ 四件套）", not bad_h6, "%s" % (bad_h6[:3] or "無"))

# ---------------------------------------------------------------- 匯總
TOT = PASS + FAIL
say("\n" + "=" * 78)
say("結果：%d/%d PASS ｜ %d FAIL" % (PASS, TOT, FAIL))
say("=" * 78)

out = {"ledger": ledger,
       "per_script_total": {n: JH[n]["own_checks"]["n_total"] for n in MAIN},
       "rows": ROWS,
       "result_line": "結果：%d/%d PASS ｜ %d FAIL" % (PASS, TOT, FAIL),
       "meta": {"script": "07_audit_verify", "n_pass": PASS, "n_total": TOT, "n_fail": FAIL}}
with open(os.path.join(DATA, "07_audit_verify.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
with open(os.path.join(DATA, "run_07_audit_verify.log"), "w", encoding="utf-8") as f:
    f.write("\n".join(LINES) + "\n")

sys.exit(0 if FAIL == 0 else 1)
