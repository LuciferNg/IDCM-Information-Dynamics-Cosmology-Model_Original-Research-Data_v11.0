#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M9 scripts/08 — audit-verify（自寫審計器；八步協議 §②）

判據（A1–A10 ＋ H1–H4 ＋ G1–G4 ＋ T1），全部唯讀、零 git。
判詞行：`結果：P/T PASS ｜ F FAIL`（供 ledger 一行彙總）。

A1  腳本歸檔：scripts/[0-9][0-9]_*.py 全數存在、非空；每支（除本支）至少被一份文檔引用
A2  文檔 → 腳本引用可解析（scripts/NN_*.py；跳過兄弟 pid 前綴引用）
A3  data → 文檔：每個 data/*.json 與 run_NN.log 至少被一份文檔／四件套提及
A4  log ↔ json 計數一致（pass/total）；log 無 NUL 位元組；log 含 `PASS p/t` 匯總行
A5  文檔 → 文檔引用可解析（docs/NN_*）；跨記錄引用只報數
A6  四件套水位一致（29/29、52/52、18/18、12/12、ledger 111 全出現）
A7  每份 docs/NN 至少被 README 提及一次
A8  關鍵常數：文檔字串 ↔ data 檔逐字出現（子串核）
A9  判詞 ↔ 數據：文檔判詞與 json 之 verdict／hits／sigma 一致
A10 跨記錄字面依賴：掃 v11 兄弟 scripts 有無引用本記錄路徑／專屬字串（只報，不改對方）
H1  scripts 無 `/tmp` 字串（排除本支）
H2  scripts 無字面 `chk(..., True)` 永久 PASS 洞
H3  文檔無 U+FFFD
H4  每份 md 圍欄（```）數為偶數
G1  宣告集全部檔在磁碟（取代 git ls-files）
G2  data/*.log 無 NUL（雙寫者偵測）
G3  每份 docs 可達（README ∪ 01 ∪ SESSION_START）
G4  全鏈零 git 依賴（scripts 無 git 子命令）
T1  全 docs 數值追溯：≥4 位小數／科學記號值必須在 data（json ∪ log）出現（子串核）
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
DOCS = os.path.join(ROOT, "docs")
FOUR = ["01_problem_record.md", "README.md", "final_result.md", "SESSION_START.md"]
SELF = os.path.basename(os.path.abspath(__file__))

CHECKS = []


class Tee:
    def __init__(self, path):
        self.f = open(path, "w", encoding="utf-8")

    def __call__(self, s=""):
        print(s)
        self.f.write(str(s) + "\n")

    def close(self):
        self.f.close()


OUT = Tee(os.path.join(DATA, "run_08.log"))
P = OUT


def chk(name, cond, detail=""):
    CHECKS.append({"name": name, "pass": bool(cond), "detail": str(detail)})
    P(("[PASS] " if cond else "[FAIL] ") + name + (("  " + str(detail)) if detail else ""))


def rd(path):
    return open(path, encoding="utf-8", errors="replace").read()


def scripts():
    return sorted(p for p in glob.glob(os.path.join(ROOT, "scripts", "[0-9][0-9]_*.py"))
                  if os.path.basename(p) != SELF)


def docfiles():
    return sorted(glob.glob(os.path.join(DOCS, "*.md"))) + \
        [os.path.join(ROOT, f) for f in FOUR if os.path.exists(os.path.join(ROOT, f))]


P("=" * 78)
P("M9 scripts/08 — audit-verify（八步 §②／⑥；零 git）")
P("=" * 78)

SC = scripts()
DOCS_ALL = docfiles()
ALL_MD = "\n".join(rd(p) for p in DOCS_ALL)
ALL_DATA_TXT = "\n".join(rd(p) for p in sorted(glob.glob(os.path.join(DATA, "*.json")))
                         + sorted(glob.glob(os.path.join(DATA, "*.log"))))

# ── A1 ───────────────────────────────────────────────────────────────
P("\n[A1] 腳本歸檔覆蓋")
missing_empty = [os.path.basename(p) for p in SC if os.path.getsize(p) == 0]
chk("A1a scripts/[0-9][0-9]_*.py 全數存在且非空（%d 支）" % len(SC),
    bool(SC) and not missing_empty, ",".join(missing_empty))
unref = []
for p in SC:
    b = os.path.basename(p)
    stem = b[:-3]
    if stem not in ALL_MD and b not in ALL_MD:
        unref.append(b)
chk("A1b 每支正典腳本至少被一份文檔／四件套引用", not unref, ",".join(unref))

# ── A2 ───────────────────────────────────────────────────────────────
P("\n[A2] 文檔 → 腳本引用解析")
refs = set()
for m in re.finditer(r"scripts/([0-9]{2})_([A-Za-z0-9_]+)\.py", ALL_MD):
    pre = ALL_MD[max(0, m.start() - 60):m.start()]
    _line_start = ALL_MD.rfind("\n", 0, m.start()) + 1
    _line_pre = ALL_MD[_line_start:m.start()]
    if (re.search(r"[MOPmop]\d+[\s`/]*$", pre[-14:])          # 兄弟 pid 緊貼前綴
            or "IDCM-v" in pre or "open_problems" in pre       # 兄弟版本絕對／相對路徑
            or re.search(r"[MOPmop]\d+", _line_pre)):         # 同一行前面提過兄弟 pid
        continue
    refs.add("scripts/%s_%s.py" % (m.group(1), m.group(2)))
bad = [r for r in sorted(refs) if not os.path.isfile(os.path.join(ROOT, r))]
chk("A2a 文檔引用之 scripts/NN_*.py 全部存在（%d 條）" % len(refs), not bad, ",".join(bad))
ext = [r for r in refs if not os.path.isfile(os.path.join(ROOT, r))]
P("      引用集: " + ", ".join(sorted(refs)))

# ── A3 ───────────────────────────────────────────────────────────────
P("\n[A3] data → 文檔可達")
META = ("08_audit_verify", "run_08")          # 審計自身產物：meta 排除（固定點程序）
jsons = [p for p in sorted(glob.glob(os.path.join(DATA, "*.json")))
         if not any(s in os.path.basename(p) for s in META)]
logs = [p for p in sorted(glob.glob(os.path.join(DATA, "run_*.log")))
        if not any(s in os.path.basename(p) for s in META)]
unreach = []
for p in jsons + logs:
    b = os.path.basename(p)
    if b not in ALL_MD:
        unreach.append(b)
chk("A3a 每個 data 檔（%d json ＋ %d log）被文檔／四件套提及" % (len(jsons), len(logs)),
    not unreach, ",".join(unreach))

# ── A4 ───────────────────────────────────────────────────────────────
P("\n[A4] log ↔ json 計數一致 ＋ 無 NUL")
bad4 = []
rows = []
for p in SC:
    stem = os.path.basename(p)[:-3]          # e.g. 01_p1_p2_sigma
    nn = stem[:2]
    jcand = glob.glob(os.path.join(DATA, "%s_*.json" % nn))
    jcand = [c for c in jcand if os.path.basename(c) != "08_audit_verify.json"]
    lg = os.path.join(DATA, "run_%s.log" % nn)
    if not jcand:
        bad4.append("%s 無 json" % nn)
        continue
    d = json.load(open(sorted(jcand)[0], encoding="utf-8"))
    jp, jt = d.get("pass"), d.get("total")
    if not os.path.isfile(lg):
        bad4.append("%s 無 log" % nn)
        continue
    raw = open(lg, "rb").read()
    if b"\x00" in raw:
        bad4.append("%s log 含 NUL" % nn)
    m = re.findall(r"PASS (\d+)/(\d+)", raw.decode("utf-8", "replace"))
    lp, lt = (int(m[-1][0]), int(m[-1][1])) if m else (None, None)
    rows.append((nn, jp, jt, lp, lt))
    if (jp, jt) != (lp, lt):
        bad4.append("%s json %s/%s vs log %s/%s" % (nn, jp, jt, lp, lt))
for r in rows:
    P("      %s: json %s/%s  log %s/%s" % r)
chk("A4a 每支 log↔json 計數一致、無 NUL（%d 支核）" % len(rows), not bad4, "; ".join(bad4))

# ── A5 ───────────────────────────────────────────────────────────────
P("\n[A5] 文檔 → 文檔引用解析")
drefs = set()
for m in re.finditer(r"docs/([0-9]{2})_([A-Za-z0-9_]+)\.md", ALL_MD):
    pre = ALL_MD[max(0, m.start() - 60):m.start()]
    _line_start = ALL_MD.rfind("\n", 0, m.start()) + 1
    _line_pre = ALL_MD[_line_start:m.start()]
    if (re.search(r"[MOPmop]\d+[\s`/]*$", pre[-14:])
            or "IDCM-v" in pre or "open_problems" in pre
            or re.search(r"[MOPmop]\d+", _line_pre)):
        continue
    drefs.add("docs/%s_%s.md" % (m.group(1), m.group(2)))
bad5 = [r for r in sorted(drefs) if not os.path.isfile(os.path.join(ROOT, r))]
chk("A5a 文檔引用之 docs/NN_*.md 全部存在（%d 條）" % len(drefs), not bad5, ",".join(bad5))
cross = len(re.findall(r"[MOP]\d+\s*(docs|scripts)/", ALL_MD))
P("      跨記錄引用（兄弟 pid 前綴）%d 處（只報，不改對方檔）" % cross)

# ── A6 ───────────────────────────────────────────────────────────────
P("\n[A6] 四件套水位一致")
TOKENS = ["29/29", "52/52", "18/18", "12/12"]
per_script_total = sum(json.load(open(p, encoding="utf-8")).get("total", 0) for p in jsons
                       if os.path.basename(p) != "08_audit_verify.json")
P("      ledger（01–07 各支 total 之和）= %d" % per_script_total)
miss = []
for f in FOUR:
    txt = rd(os.path.join(ROOT, f))
    lack = [t for t in TOKENS if t not in txt]
    if lack:
        miss.append("%s 缺 %s" % (f, "/".join(lack)))
chk("A6a 四件套皆載 29/29・52/52・18/18・12/12 四水位", not miss, "; ".join(miss))
lackL = [f for f in FOUR if str(per_script_total) not in rd(os.path.join(ROOT, f))]
chk("A6b 四件套皆載 ledger 總數 %d" % per_script_total, not lackL, ",".join(lackL))

# ── A7 ───────────────────────────────────────────────────────────────
P("\n[A7] 每份 docs 被 README 提及")
rdme = rd(os.path.join(ROOT, "README.md"))
miss7 = [os.path.basename(p) for p in sorted(glob.glob(os.path.join(DOCS, "*.md")))
         if os.path.basename(p) not in rdme]
chk("A7a README 收錄全部 docs（%d 份）" % len(glob.glob(os.path.join(DOCS, "*.md"))),
    not miss7, ",".join(miss7))

# ── A8 ───────────────────────────────────────────────────────────────
P("\n[A8] 關鍵常數：文檔 ↔ data 逐字出現")
KEY = [
    ("docs/01_sigma_table.md", "206.7682827", "01_p1_p2_sigma.json"),
    ("docs/01_sigma_table.md", "50 373", None),      # 由 final_result 亦引
    ("docs/02_phi_lock_gate.md", "0.045579686", "02_phi_lock.json"),
    ("docs/03_language_consistency.md", "784.9646644", "03_language.json"),
    ("docs/04_spectral_uniqueness.md", "1 892", "04_spectral.json"),
    ("docs/05_preregistered_predictions.md", "784.9646644", "03_language.json"),
    ("docs/06_numerator_derivation.md", "41.989543", "06_numerator_derivation.json"),
    ("docs/06_numerator_derivation.md", "428.37", "06_numerator_derivation.json"),
    ("docs/06_numerator_derivation.md", "2.63358", "06_numerator_derivation.json"),
    ("docs/06_numerator_derivation.md", "2.7145", "06_numerator_derivation.json"),
    ("docs/06_numerator_derivation.md", "13591.8", "06_numerator_derivation.json"),
    ("docs/06_numerator_derivation.md", "100.0", "06_numerator_derivation.json"),
    ("docs/07_m15_handoff_verdict.md", "16.819897", "06_numerator_derivation.json"),
    ("docs/07_m15_handoff_verdict.md", "φ^{−4}", None),
    ("docs/07_m15_handoff_verdict.md", "16", "07_m15_handoff.json"),
]
bad8 = []
for doc, tok, dfile in KEY:
    dt = rd(os.path.join(ROOT, doc))
    if tok not in dt:
        bad8.append("%s 缺 %s" % (os.path.basename(doc), tok))
        continue
    if dfile:
        src = rd(os.path.join(DATA, dfile))
        if tok.replace(" ", "") not in src.replace(" ", ""):
            bad8.append("%s 之 %s 不在 %s" % (os.path.basename(doc), tok, dfile))
chk("A8a 關鍵常數 %d 條：文檔有 ∧ data 有" % len(KEY), not bad8, "; ".join(bad8))

# ── A9 ───────────────────────────────────────────────────────────────
P("\n[A9] 判詞 ↔ 數據")
d6 = json.load(open(os.path.join(DATA, "06_numerator_derivation.json"), encoding="utf-8"))
d7 = json.load(open(os.path.join(DATA, "07_m15_handoff.json"), encoding="utf-8"))
sig = {r["ratio"]: float(r["sigma_from_integer"]) for r in d6["b_table"]}
c9 = [
    ("d6 μ/e 整數級 >400σ", sig["mu/e"] > 400),
    ("d6 μ/τ 與 e/τ 在 [2,3]σ", 2.0 < sig["tau/mu"] < 3.0 and 2.0 < sig["tau/e"] < 3.0),
    ("d6 表達式覆蓋 100 %", abs(d6["expression_space"]["coverage"] - 1.0) < 1e-12),
    ("d6 選擇律 no-go（Δa ≠ 0）", d6["selection_rule"]["delta_a"] != 0),
    ("d7 撞擊集 ⊆ {±2, ±4}（/90 與 /45）",
     bool(d7["hits_90"]) and bool(d7["hits_45"])
     and all(abs(h[2]) in (2, 4) for h in d7["hits_90"] + d7["hits_45"])),
    ("d7 /88 與 /176 扇區為空", d7["sectors"]["88"] == [] and d7["sectors"]["176"] == []),
    ("d7 /90 半譜扇區 = {9,18,27,36}", sorted(n for n in map(int, d7["sectors"]["90"]) if 2 * n <= 90) == [9, 18, 27, 36]),
    ("final_result 判詞含 closed negative", "closed（negative" in rd(os.path.join(ROOT, "final_result.md"))),
]
bad9 = [n for n, ok in c9 if not ok]
chk("A9a 判詞與數據一致（%d 項）" % len(c9), not bad9, ",".join(bad9))

# ── A10 ──────────────────────────────────────────────────────────────
P("\n[A10] 跨記錄字面依賴（只報，不改對方）")
SIB = os.path.dirname(ROOT)
hits10 = []
NEEDLES = ["m9_lepton_sector_audit", "phi_power_vs_gamma", "域分離定理"]
for p in glob.glob(os.path.join(SIB, "*", "scripts", "*.py")):
    if p.startswith(ROOT + os.sep):
        continue
    t = rd(p)
    for nd in NEEDLES:
        if nd in t:
            hits10.append("%s:%s" % (os.path.relpath(p, SIB), nd))
P("      命中 %d 處" % len(hits10))
for h in hits10[:12]:
    P("        " + h)
_broken = [h for h in hits10 if h.split(":", 1)[1] not in ALL_MD]
chk("A10a 兄弟 scripts 對本記錄之字面依賴全部仍被滿足（needle 仍在本記錄文檔）",
    not _broken, "命中 %d、斷 %d：%s" % (len(hits10), len(_broken), _broken[:3]))
# A10b（N3 閘）：M24 引用者係「x ∉ ℤ」之弱版；本記錄須同時載強化版（整數指數亦不可能，因 5 ∤ 88）
_t10 = rd(os.path.join(ROOT, "docs", "10_global_nogo_refined.md"))
chk("A10b N3 閘：docs/10 載『5 ∤ 88 ⟹ 整數指數亦不可能』（M24 引用之強化版存在）",
    "5 ∤ 88" in _t10 and "整數" in _t10,
    "docs/10 命中 5 ∤ 88：%s" % ("5 ∤ 88" in _t10))

# ── A11（新增）：docs 10–13 之 headline 數字 ↔ data 逐項一致 ─────────
P("\n[A11] docs 10–13 headline ↔ data")
def _dj(nn):
    p = os.path.join(DATA, nn)
    return json.load(open(p, encoding="utf-8"))
_c11 = []
_d10 = _dj("10_global_nogo.json")
_t10 = rd(os.path.join(DOCS, "10_global_nogo_refined.md"))
_c11.append(("docs/10 比值集 72／相異 48／命中 8",
             str(_d10["ratio_set_size"]) in _t10 and str(_d10["distinct_uv"]) in _t10
             and str(len(_d10["hits"])) in _t10))
_d11 = _dj("11_carrier_census.json")
_t11 = rd(os.path.join(DOCS, "11_carrier_census.md"))
_c11.append(("docs/11 載體 175／有命中 35",
             str(_d11["n_carriers"]) in _t11 and str(len(_d11["with_hits"])) in _t11))
_d12 = _dj("12_arith_closure.json")
_t12 = rd(os.path.join(DOCS, "12_arith_closure.md"))
_c11.append(("docs/12 四運算載體 35／18／24／0",
             all(str(_d12["ops"][k]["n_carriers"]) in _t12
                 for k in ("ratio", "product", "difference", "sum"))))
_d13 = _dj("13_composite_closure.json")
_t13 = rd(os.path.join(DOCS, "13_composite_closure.md"))
_c11.append(("docs/13 六形式 882／588／588／348／0／0",
             all(str(_d13["totals"][k]) in _t13 for k in
                 ("a+b-c", "ab/c", "a/(bc)", "(a-b)c", "a+b+c", "a/b+c"))))
bad11 = [n for n, ok in _c11 if not ok]
chk("A11a docs 10–13 headline 數字與 data 逐項一致（%d 項）" % len(_c11), not bad11, "; ".join(bad11))

# ── H1–H4 ────────────────────────────────────────────────────────────
P("\n[H] 衛生")
tmp_hits = []
true_hits = []
git_hits = []
for p in SC:                                   # 自身排除（判據文本自撞，skill §⑦③）
    t = rd(p)
    b = os.path.basename(p)
    if "/tmp" in t:
        tmp_hits.append(b)
    for m in re.finditer(r"chk\([^)]*,\s*True\s*[,)]", t):
        true_hits.append("%s:%d" % (b, t[:m.start()].count("\n") + 1))
    for m in re.finditer(r"\bgit\s+(status|add|commit|push|ls-files|log|diff|check-ignore|restore|mv)\b", t):
        git_hits.append("%s:%d" % (b, t[:m.start()].count("\n") + 1))
chk("H1 scripts 無 /tmp 字串（排除本支）", not tmp_hits, ",".join(tmp_hits))
chk("H2 scripts 無字面 chk(...,True) 永久 PASS 洞", not true_hits, ",".join(true_hits))
fffd = [os.path.basename(p) for p in DOCS_ALL if "\ufffd" in rd(p)]
chk("H3 文檔無 U+FFFD", not fffd, ",".join(fffd))
odd = []
for p in DOCS_ALL:
    n = len(re.findall(r"^```", rd(p), re.M))
    if n % 2:
        odd.append("%s(%d)" % (os.path.basename(p), n))
chk("H4 每份 md 圍欄數為偶數（%d 份）" % len(DOCS_ALL), not odd, ",".join(odd))
chk("G4 全鏈零 git 依賴（scripts 無 git 子命令）", not git_hits, ",".join(git_hits))

# ── G1–G3 ────────────────────────────────────────────────────────────
P("\n[G] no-git 版四閘")
decl = SC + DOCS_ALL + sorted(glob.glob(os.path.join(DATA, "*")))
absent = [p for p in decl if not os.path.exists(p)]
chk("G1 宣告集全部檔在磁碟（%d 檔）" % len(decl), not absent, ",".join(absent))
nul = []
for p in logs:
    if b"\x00" in open(p, "rb").read():
        nul.append(os.path.basename(p))
chk("G2 data/*.log 無 NUL 位元組（%d 支）" % len(logs), not nul, ",".join(nul))
reach3 = [os.path.basename(p) for p in sorted(glob.glob(os.path.join(DOCS, "*.md")))
          if os.path.basename(p) not in ALL_MD.replace(rd(os.path.join(DOCS, os.path.basename(p))), "")]
chk("G3 每份 docs 至少被其他文檔提及一次", not reach3, ",".join(reach3))

# ── T1 數值追溯 ──────────────────────────────────────────────────────
P("\n[T1] 全 docs 數值追溯（≥4 位小數／科學記號）")
pool = "\n".join(rd(p) for p in sorted(glob.glob(os.path.join(DATA, "*.json")))
                  + sorted(glob.glob(os.path.join(DATA, "*.log")))
                  if not any(s in os.path.basename(p) for s in ("08_audit_verify", "run_08", "probe_")))
pool = pool.replace(",", "").replace("\u2212", "-")
orphans = []
NUM = re.compile(r"\d+(?:\.\d+)?[eE][+-]?\d+|\d+\.\d{4,}")   # ★ 科學記號要放前（否則 "1.011" 被截、指數段漏）
for p in DOCS_ALL:
    txt = rd(p).replace(",", "").replace("\u2212", "-")
    for m in NUM.finditer(txt):
        tok = m.group(0)
        if tok in pool:
            continue
        orphans.append("%s:%s" % (os.path.basename(p), tok))
uniq = sorted(set(orphans))
P("      孤兒（去重）%d 個" % len(uniq))
for o in uniq[:40]:
    P("        " + o)
P("      ★ INFO：嚴格子串孤兒 %d 個（docs 以 3–5 位有效數字引用；下列判據以半 ulp 為閘）" % len(uniq))

# T1b：半 ulp 容差 —— 文檔值若係某 data 值之忠實捨入（≤ 0.5 ulp @ 該值精度）亦算可追溯
pool_num = []
for m in re.finditer(r"-?\d+(?:\.\d+)?[eE][+-]?\d+|-?\d+\.\d+", pool):
    try:
        pool_num.append(float(m.group(0)))
    except ValueError:
        pass
hard = []
for tok in uniq:
    nump = tok.rsplit(":", 1)[1]                 # 只取數值部分（唔包檔名）
    try:
        v = float(nump)
    except ValueError:
        hard.append(tok)
        continue
    if "e" in nump.lower():                       # 科學記號：mantissa 位數 + 指數
        mant, ex = nump.lower().split("e")
        dec = len(mant.split(".")[1]) if "." in mant else 0
        ulp = 10.0 ** (int(ex) - dec)
    else:
        dec = len(nump.split(".")[1]) if "." in nump else 0
        ulp = 10.0 ** (-dec)
    if not any(abs(pv - v) <= 0.5 * ulp + 1e-300 for pv in pool_num):
        hard.append(tok)
P("      半 ulp 容忍後仍未追溯：%d" % len(hard))
for h in hard[:40]:
    P("        " + h)
chk("T1 數值追溯：硬孤兒 0（嚴格子串 ∨ ≤0.5 ulp 忠實捨入）", not hard, "%d 條" % len(hard))

# ── 結果 ─────────────────────────────────────────────────────────────
npass = sum(1 for c in CHECKS if c["pass"])
ntot = len(CHECKS)
nfail = ntot - npass
res = "結果：%d/%d PASS ｜ %d FAIL" % (npass, ntot, nfail)
P("\n" + "=" * 78)
P(res)
P("=" * 78)
json.dump({"checks": CHECKS, "pass": npass, "total": ntot, "fail": nfail,
           "result_line": res, "ledger": per_script_total,
           "orphans": uniq, "a10_hits": hits10},
          open(os.path.join(DATA, "08_audit_verify.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
OUT.close()
sys.exit(0 if nfail == 0 else 1)
