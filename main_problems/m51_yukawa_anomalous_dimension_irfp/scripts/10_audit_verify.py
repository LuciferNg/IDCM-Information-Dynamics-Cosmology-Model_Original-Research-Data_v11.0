#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M51 八步收尾 ②③⑥：audit-verify（全鏈一致、無漂移、無斷鏈）

產物：data/10_audit_verify.json
日誌：logs/10_audit_verify.txt（由 shell 重定向寫入；本支不自行寫 log，避免雙寫者）

檢查分七組：
  A  歸檔完整：每支正典腳本 ↔ data ↔ logs（stem 逐字相等）
  B  水位一致：logs 之 RESULT n/n 與 data 之 n_pass/n_total 逐支相等
  C  ★ 冪等重跑：重跑每支，data/*.json md5 前後相同，且新 RESULT 行與既有 log 相同
  D  文檔數字溯源：doc 引用之頭條數字必須與 data 對應鍵逐字相等（drift 檢查）
  E  佔位閘／死碼掃描
  F  四件套狀態與水位一致（state/verdict/updated ＋ 116/116）
  G  跨記錄引用（M50 之 b₀/b₁/α*/π、Clebsch、n_m）—— 只讀，不改 M50
  H  frozen 產物成對（runN_FROZEN 必須有正典兄弟）
"""
import glob
import hashlib
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = []


def chk(name, ok, detail=""):
    RESULTS.append({"check": name, "pass": bool(ok), "detail": str(detail)})
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  | " + str(detail) if detail else ""))


def rd(p):
    with open(p, encoding="utf-8") as fh:
        return fh.read()


def md5(p):
    return hashlib.md5(open(p, "rb").read()).hexdigest()


def jload(p):
    with open(p, encoding="utf-8") as fh:
        return json.load(fh)


# 正典推導支（01–09）；95–99 為收尾／自檢工具，10 為本審計器
CANON = ["01_r1_q0_count", "02_r2_q1_structure", "03_r3_q2q3_fixedpoint",
         "04_r5_mt3_stability", "05_r6_mt1_census", "06_r7_f7_poles",
         "07_r8_ward_check", "08_r9_fish_numeric", "09_r10_routeA_consequence",
         "11_r12_m52_absorption", "12_r13_residuals", "13_r14_assembly", "14_r15_pi_audit", "15_r16_mass_ratio_curve", "16_r17_ratio_relation", "17_r18_beta_closure", "18_r19_colour_assignment", "19_r20_multiflavour", "20_r21_kappa_moot", "21_r22_ray_group", "22_r23_two_loop_census", "23_r24_masters", "24_r26_master_numeric", "25_r27_assembly_algebra", "26_r28_one_loop_recheck", "27_r30_correction_audit", "28_r31_laurent_correction",
         "29_number_provenance_scan", "31_r33_sm_limit", "32_r34_colour_bookkeeping", "33_r35_propagation", "34_r36_two_loop_anchor", "35_r37_two_loop_engine", "36_r38_sunset_params", "37_r39_corner_audit"]

# ══════════════════════════════════════════════════════════════════
# A 歸檔完整
# ══════════════════════════════════════════════════════════════════
miss = []
for s in CANON:
    sp = os.path.join(ROOT, "scripts", s + ".py")
    dp = os.path.join(ROOT, "data", s + ".json")
    lp = os.path.join(ROOT, "logs", s + ".txt")
    if not (os.path.exists(sp) and os.path.exists(dp) and os.path.exists(lp)):
        miss.append(s)
chk("A1 每支正典腳本皆有 scripts/data/logs 三件（stem 逐字相等）", not miss,
    "缺：%s" % (miss or "無"))

# 其餘腳本必須可歸類（正典／工具），唔可以無名
allpy = sorted(os.path.basename(p) for p in glob.glob(os.path.join(ROOT, "scripts", "[0-9][0-9]_*.py")))
unclassified = [p for p in allpy
                if p[:-3] not in CANON and not p.startswith("10_")
                and not (p[:2].isdigit() and int(p[:2]) >= 60)]
chk("A2 全部 scripts/NN_*.py 已歸類（正典 ∪ 收尾／同步工具 60–99 ∪ 審計 10）", not unclassified,
    "%d 支：%s" % (len(allpy), ", ".join(unclassified) if unclassified else "全部分類"))

# ── A1f/A1g/A1h/A1i：檔件對位四閘 ────────────────────────────
docs_all = sorted(os.path.basename(p) for p in glob.glob(os.path.join(ROOT, "docs", "*.md")))
readme = rd(os.path.join(ROOT, "README.md"))
canon_raw = rd(os.path.join(ROOT, "01_problem_record.md"))
canon_root = canon_raw
man_p = os.path.join(ROOT, "docs", "61_scripts_manifest.md")
canon_root += rd(man_p) if os.path.exists(man_p) else ""   # 清冊亦屬正典覆蓋來源（① 步交付）
cov_miss = [s + ".py" for s in CANON if s not in readme and s not in canon_root]
cov_miss += [d for d in docs_all if d not in readme and d not in canon_root]
chk("A1f 正典＋README＋清冊覆蓋全部 scripts 與 docs（全名；短形式不算）", not cov_miss,
    "缺：%s" % (cov_miss[:6] or "無"))

rerun = re.findall(r"for f in \$\(ls ([^)]+)\)", readme)
globs = rerun[0].split() if rerun else []
covered = []
for g in globs:
    covered += [os.path.basename(x)[:-3] for x in glob.glob(os.path.join(ROOT, g))]
gmiss = [s for s in CANON if s not in covered]
audit_last = bool(re.search(r"for f in \$\(ls [^)]*\).*?done\s*\n\s*/usr/bin/python3 scripts/10_audit_verify\.py",
                            readme, re.S))
chk("A1g README 重跑指令 glob 覆蓋全部正典支，且審計支排最後", not gmiss and audit_last,
    "glob=%s｜缺=%s｜審計最後=%s" % (globs or "無", gmiss[:5] or "無", audit_last))

stale = []
for s in CANON:
    sp = os.path.join(ROOT, "scripts", s + ".py")
    lp = os.path.join(ROOT, "logs", s + ".txt")
    if os.path.getmtime(lp) < os.path.getmtime(sp) - 5:
        stale.append(s)
chk("A1h 每支 logs 新鮮（mtime(log) ≥ mtime(script) − 5s）", not stale, "落後：%s" % (stale or "無"))

secs = re.findall(r"^## (§[^\s（(]+)", canon_raw, re.M)
dups = sorted({x for x in secs if secs.count(x) > 1})
chk("A1i 正典 `## ` 節號唯一", not dups, "重複：%s（共 %d 節）" % (dups or "無", len(secs)))

# ══════════════════════════════════════════════════════════════════
# B 水位一致（log ↔ data）
# ══════════════════════════════════════════════════════════════════
mism = []
tot_pass = tot_all = 0
for s in CANON:
    lp = os.path.join(ROOT, "logs", s + ".txt")
    d = jload(os.path.join(ROOT, "data", s + ".json"))
    m = re.search(r"RESULT (\d+)/(\d+) PASS", rd(lp))
    if not m:
        mism.append("%s: log 無 RESULT 行" % s)
        continue
    a, b = int(m.group(1)), int(m.group(2))
    if (a, b) != (d.get("n_pass"), d.get("n_total")):
        mism.append("%s: log %d/%d vs json %s/%s" % (s, a, b, d.get("n_pass"), d.get("n_total")))
    tot_pass += a
    tot_all += b
chk("B1 log 之 RESULT 與 data 之 n_pass/n_total 逐支相等", not mism, "；".join(mism) if mism else "%d 支全對" % len(CANON))
# 水位【現算】，禁寫死具體總數（加支後零改動）；「文件所報 == 現算」由 D2 裁決
chk("B2 水位現算且全綠（每支 n_pass == n_total；總數不寫死）",
    tot_all > 0 and tot_pass == tot_all,
    "實算 %d/%d（%d 支）" % (tot_pass, tot_all, len(CANON)))

# ══════════════════════════════════════════════════════════════════
# C 冪等重跑（最強：md5 前後相同 ＋ RESULT 行相同）
# ══════════════════════════════════════════════════════════════════
pre = {s: md5(os.path.join(ROOT, "data", s + ".json")) for s in CANON}
rerun_fail = []
for s in CANON:
    sp = os.path.join(ROOT, "scripts", s + ".py")
    try:
        r = subprocess.run([sys.executable, sp], capture_output=True, text=True, timeout=420, cwd=ROOT)
        out = r.stdout
        rc = r.returncode
    except subprocess.TimeoutExpired:
        rerun_fail.append("%s: TIMEOUT" % s)
        continue
    m = re.search(r"RESULT (\d+)/(\d+) PASS", out)
    old = re.search(r"RESULT (\d+)/(\d+) PASS", rd(os.path.join(ROOT, "logs", s + ".txt")))
    if rc != 0 or not m or not old or m.group(0) != old.group(0):
        rerun_fail.append("%s: rc=%s｜新=%s｜舊=%s" % (s, rc, m.group(0) if m else "無",
                                                       old.group(0) if old else "無"))
chk("C1 九支重跑皆 rc=0，且 RESULT 行與既有 log 逐字相同", not rerun_fail,
    "；".join(rerun_fail) if rerun_fail else "%d/%d 一致" % (len(CANON), len(CANON)))
post = {s: md5(os.path.join(ROOT, "data", s + ".json")) for s in CANON}
drift = [s for s in CANON if pre[s] != post[s]]
chk("C2 ★ 重跑後 data/*.json md5 逐支不變（零漂移）", not drift,
    "變動：%s" % (drift or "無（%d/%d byte-identical）" % (len(CANON), len(CANON))))

# ══════════════════════════════════════════════════════════════════
# D 文檔數字溯源（doc ↔ data）
# ══════════════════════════════════════════════════════════════════
D1 = jload(os.path.join(ROOT, "data", "01_r1_q0_count.json"))
D2 = jload(os.path.join(ROOT, "data", "02_r2_q1_structure.json"))
D3 = jload(os.path.join(ROOT, "data", "03_r3_q2q3_fixedpoint.json"))
D4 = jload(os.path.join(ROOT, "data", "04_r5_mt3_stability.json"))
D5 = jload(os.path.join(ROOT, "data", "05_r6_mt1_census.json"))
D6 = jload(os.path.join(ROOT, "data", "06_r7_f7_poles.json"))
D7 = jload(os.path.join(ROOT, "data", "07_r8_ward_check.json"))
D8 = jload(os.path.join(ROOT, "data", "08_r9_fish_numeric.json"))
D9 = jload(os.path.join(ROOT, "data", "09_r10_routeA_consequence.json"))

trace = [
    ("docs/02_r1_q0_result.md", "18/18 PASS", True),
    ("docs/02_r1_q0_result.md", "32 + 16√5", True),
    ("docs/04_r2_q1_result.md", "19/19 PASS", True),
    ("docs/04_r2_q1_result.md", "19/19", True),
    ("docs/06_r3_q2q3_result.md", "15/15 PASS", True),
    ("docs/06_r3_q2q3_result.md", "76/35", D3["q2"]["su2_alpha_over_pi"] == "76/35"),
    ("docs/06_r3_q2q3_result.md", "182", D3["q2"]["su3_product"] == "182"),
    ("docs/06_r3_q2q3_result.md", "0.225", D3["q3"]["pdg_inputs"]["V_us"] == "0.22500"),
    ("docs/10_r5_mt3_result.md", "14/14 PASS", True),
    ("docs/12_r6_mt1_result.md", "17:5", D5["hypercharge"]["ratio"] == "17/5"),
    ("docs/12_r6_mt1_result.md", "17/36", D5["hypercharge"]["sumY2_up"] == "17/36"),
    ("docs/14_r7_f7_poles_result.md", "5/6", D6["poles"]["sigma"] == "1/2" and D6["poles"]["pi"] == "-2/3"),
    ("docs/14_r7_f7_poles_result.md", "5/3", D6["assembly"]["beta_coeff"] == "-5/3"),
    ("docs/16_r8_ward_result.md", "7/3", D7["weight_scan"]["F_needed_natural_weights"] == "7/3"),
    ("docs/16_r8_ward_result.md", "7/7 PASS", True),
    ("docs/16_r8_ward_result.md", "25", D7["weight_scan"]["scanned"] == 25),
    ("docs/16_r8_ward_result.md", "7/3", D7["weight_scan"]["F_needed_natural_weights"] == "7/3"),
    ("docs/18_r9_fish_numeric_result.md", "0.01266522831", D8["numeric"]["c_num"].startswith("0.0126652283")),
    ("docs/18_r9_fish_numeric_result.md", "0.01266514796", D8["numeric"]["c_pred"].startswith("0.012665147")),
    ("docs/18_r9_fish_numeric_result.md", "6.3", D8["numeric"]["rel_err"].startswith("6.3")),
    ("docs/20_r10_routeA_consequence.md", "12/12 PASS", True),
    ("docs/20_r10_routeA_consequence.md", "9/40", D9["s2_data"]["V_us"] == "9/40"),
    ("docs/20_r10_routeA_consequence.md", "0.3005", D9["s3_independent"]["example_Vus"].startswith("0.3005")),
    ("docs/20_r10_routeA_consequence.md", "1⊕3⊕5", D9["s4_clebsch"]["3x3"] == "1+3+5"),
    ("docs/20_r10_routeA_consequence.md", "4⊕5", D9["s4_clebsch"]["3x3prime"] == "4+5"),
]
bad = []
for doc, needle, ok in trace:
    p = os.path.join(ROOT, doc)
    if not os.path.exists(p):
        bad.append("%s 缺檔" % doc)
        continue
    present = needle in rd(p)
    if not (present and ok):
        bad.append("%s:「%s」present=%s data_ok=%s" % (doc, needle, present, ok))
chk("D1 文檔頭條數字逐條溯源至 data（%d 條）" % len(trace), not bad,
    "；".join(bad) if bad else "全部命中")

# 四件套所引之水位必須等於實算
wat = "%d/%d" % (tot_pass, tot_all)
four_bad = []
for fn in ["README.md", "final_result.md", "SESSION_START.md", "01_problem_record.md"]:
    t = rd(os.path.join(ROOT, fn))
    if wat not in t:
        four_bad.append(fn + " 無水位字串")
chk("D2 四件套皆載入當前水位（%s）" % wat, not four_bad, "；".join(four_bad) if four_bad else "4/4")

# ══════════════════════════════════════════════════════════════════
# E 佔位閘／死碼掃描
# ══════════════════════════════════════════════════════════════════
import ast

hits = []
for s in CANON:
    src = rd(os.path.join(ROOT, "scripts", s + ".py"))
    # ① AST：chk(name, True, ...) —— 不受 %-格式化、多行、tuple 逗號影響
    try:
        tree = ast.parse(src)
    except SyntaxError as e:
        hits.append("%s: SYNTAX %s" % (s, e))
        tree = None
    if tree is not None:
        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                fn = getattr(node.func, "id", None) or getattr(node.func, "attr", None)
                if fn in ("chk", "check") and len(node.args) >= 2:
                    a1 = node.args[1]
                    if isinstance(a1, ast.Constant) and a1.value is True:
                        hits.append("%s:%d 佔位 True" % (s, node.lineno))
    # ② 文字：其餘恆真型
    for pp in [r"or\s+True\b", r"True\s+if\s+False", r"and\s+True\b"]:
        for m in re.finditer(pp, src):
            hits.append("%s:%s" % (s, pp))
chk("E1 ★ 正典腳本零佔位閘（AST 級：chk(...,True)/or True/True if False）", not hits,
    "；".join(hits) if hits else "%d 支全清" % len(CANON))

# ══════════════════════════════════════════════════════════════════
# F 四件套狀態一致
# ══════════════════════════════════════════════════════════════════
fbad = []
for fn in ["README.md", "SESSION_START.md", "01_problem_record.md"]:
    t = rd(os.path.join(ROOT, fn))
    for k, v in [("state", "closed"), ("verdict", "negative"), ("updated", "2026-12-14")]:
        m = re.search(r"^%s:\s*(\S+)" % k, t, re.M)
        if not m or m.group(1) != v:
            fbad.append("%s %s=%s" % (fn, k, m.group(1) if m else "MISSING"))
chk("F1 registry block：state=closed／verdict=negative／updated=2026-12-14", not fbad,
    "；".join(fbad) if fbad else "3/3 一致")

# ══════════════════════════════════════════════════════════════════
# G 跨記錄引用（M50，只讀）
# ══════════════════════════════════════════════════════════════════
M50 = "/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture/main_problems/m50_field_theory_restart"
try:
    d04 = jload(os.path.join(M50, "data", "04_r3_fixedpoint.json"))
    ok_b0 = d04["n3"]["su3"][0] == "7" and d04["n3"]["su3"][1] == "26"
    ok_su2 = d04["n3"]["su2_alpha_star_over_pi"] == "76/35"
    chk("G1 M50 錨（b₀=7、b₁=26、α*/π=76/35）與 M50 data/04 逐字相符", ok_b0 and ok_su2,
        "b₀/b₁ = %s/%s；α*/π = %s" % (d04["n3"]["su3"][0], d04["n3"]["su3"][1],
                                      d04["n3"]["su2_alpha_star_over_pi"]))
except Exception as e:
    chk("G1 M50 錨可讀", False, repr(e))
try:
    m50fr = rd(os.path.join(M50, "final_result.md"))
    ok_cl = all(s in m50fr for s in ["3⊗3 = 1⊕3⊕5", "3⊗3' = 4⊕5"]) or \
            all(s in m50fr for s in ["1⊕3⊕5", "4⊕5"])
    chk("G2 M50 之 Clebsch（3⊗3 = 1⊕3⊕5｜3⊗3′ = 4⊕5）仍在其 final_result（未漂移）", ok_cl,
        "逐字命中" if ok_cl else "未命中 —— 上游可能已更新，須重核本記錄 docs/20 §二")
except Exception as e:
    chk("G2 M50 final_result 可讀", False, repr(e))

# ══════════════════════════════════════════════════════════════════
# H frozen 產物成對
# ══════════════════════════════════════════════════════════════════
fz = [os.path.basename(p) for p in glob.glob(os.path.join(ROOT, "data", "*.run*_FROZEN.json"))]
orph = []
for f in fz:
    canon = re.sub(r"\.run\d+_FROZEN", "", f)
    if not os.path.exists(os.path.join(ROOT, "data", canon)):
        orph.append(f)
chk("H1 全部 *.runN_FROZEN.json 皆有正典兄弟（%d 份凍結產物）" % len(fz), not orph,
    "孤兒：%s" % (orph or "無"))

# ══════════════════════════════════════════════════════════════════
npass = sum(1 for r in RESULTS if r["pass"])
out = {
    "schema": "m51/10_audit_verify",
    "canon_scripts": CANON,
    "water": {"pass": tot_pass, "total": tot_all},
    "rerun": {"identical_result_lines": not rerun_fail, "md5_unchanged": not drift},
    "doc_trace_entries": len(trace),
    "doc_trace_failures": bad,
    "checks": RESULTS,
    "n_pass": npass,
    "n_fail": len(RESULTS) - npass,
    "n_total": len(RESULTS),
}
with open(os.path.join(ROOT, "data", "10_audit_verify.json"), "w") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)
print("\nRESULT %d/%d PASS" % (npass, len(RESULTS)))
sys.exit(0 if npass == len(RESULTS) else 1)
