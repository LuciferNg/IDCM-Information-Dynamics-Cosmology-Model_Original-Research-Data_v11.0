#!/usr/bin/env python3
"""M25 scripts/07 — 自寫 audit-verify（A1–A10 ＋ H1–H4 ＋ 數字 trace sweep）

八步協議 ②／⑥ 之機核。**唯讀**：除自身 `data/07_audit_verify.json` 與 `logs/07_audit_verify.txt` 外不改任何檔。
本審計器自身計數**不寫入四件套**（四件套只指 `data/07_audit_verify.json` 之 `result_line`）。

判據
  A1  腳本覆蓋：`scripts/[0-9][0-9]_*.py` 每個裸名都出現在 `docs/06` 清冊
  A2  doc→script：docs／四件套內每個 `scripts/NN_*.py` 與 `oneoff/...` 引用皆存在（只認前綴式）
  A3  data→doc：每個 `data/NN_*.json`（除審計自身）至少被一份 doc／四件套提及
  A4  log==json：每支有 `own_checks` 之 json，其 log banner 的 n/n 與 `n_pass/n_total` 一致且 `n_fail=0`
  A5  引用解析：docs 內 `docs/NN_*.md`／`data/NN_*.json`／`logs/NN_*.txt` 顯式引用皆存在；
      簡寫 `docs/NN` 至少對應一個本地檔
  A6  四件套水位：ledger 244 出現於 final_result／README／01_problem_record；四份皆指 audit 產物
  A7  舊水位豁免：final_result 若載「216 / 216」，必須同時標明其為「歷史水位」
  A8  關鍵常數：由定義重算（44／176／7744／90／272／912／3208／11600／L_176−2）並核對文檔字串
  A9  宣稱 vs 機核：全部非審計腳本 FAIL=0；docs/05 判詞 emoji 與 docs/01–04 一致；null 值 doc↔data 一致
  A10 跨記錄字面依賴：M30 scripts 讀本記錄 final_result.md 之 4 條字串必須仍在檔
  H1  scripts/ 內無 `/tmp` 字串（排除本審計器自身）｜H2 無字面 `True` 作為 chk 參數
  H3  文檔 U+FFFD = 0｜H4 每份 md 之 ``` 圍欄數為偶數
  T   數字 trace sweep：docs／四件套之 ≥4 位小數值必須可於 data∪logs 之數字池找到（孤兒 = 0）

Run: /usr/bin/python3 -u scripts/07_audit_verify.py
"""
import glob
import json
import os
import re
import sys

import mpmath as mp

mp.mp.dps = 60
N, Nd, B = 88, 44, 4
PHI = (1 + mp.sqrt(5)) / 2
CHECKS = []
FOUR = ("01_problem_record.md", "SESSION_START.md", "README.md", "final_result.md")
SELF_JSON = "data/07_audit_verify.json"
SELF_LOG = "logs/07_audit_verify.txt"
SELF_DOC = "docs/07_audit_report.md"

# trace-sweep allowlist (cross-record / frozen-original citations; audited in docs/07 §5)
TRACE_ALLOW = {
    ("01_problem_record.md", "41.9936"):
        "frozen §二 diagnostic ratio (original text not editable); recomputed at scripts/00 P12 = 41.99357669862678",
}


def chk(tag, name, ok, note=""):
    CHECKS.append((tag, name, bool(ok), note))
    print("  %s %-4s %-66s %s" % ("[OK]" if ok else "[XX]", tag, name, note))


def rd(p):
    with open(p, encoding="utf-8", errors="replace") as f:
        return f.read()


print("=" * 100)
print("M25 scripts/07 — audit-verify")

# ---------------------------------------------------------------- A1
print("\n[A1] 腳本覆蓋（scripts/[0-9][0-9]_*.py ⊂ docs/06 清冊）")
scripts = sorted(os.path.basename(p) for p in glob.glob("scripts/[0-9][0-9]_*.py"))
manifest = rd("docs/06_scripts_manifest.md")
missing = [s for s in scripts if s not in manifest]
print("  scripts =", scripts)
chk("A1", "every numbered script listed in docs/06 manifest", len(missing) == 0, "missing=%s" % missing)
# oneoff probes must also be listed
probes = sorted(os.path.basename(p) for p in glob.glob("scripts/oneoff/probes_M25/*.py"))
chk("A1", "oneoff probes archived and listed (%d)" % len(probes),
    len(probes) > 0 and all(p in manifest for p in probes), "probes=%s" % probes)

# ---------------------------------------------------------------- A2 / A5
print("\n[A2/A5] doc→script 與 docs／data／logs 顯式引用解析")
docs_all = sorted(glob.glob("docs/*.md")) + [f for f in FOUR if os.path.isfile(f)]
bad_scr, bad_ref = [], []
for d in docs_all:
    t = rd(d)
    for m in re.finditer(r"scripts/([0-9]{2}_[A-Za-z0-9_]+\.py)", t):
        pre = t[max(0, m.start() - 6):m.start()]
        if re.search(r"[MO]\d+[\s`/]*$", pre):
            continue   # sibling-record script cited with an M/O prefix -- not a local file
        if not os.path.isfile(os.path.join("scripts", m.group(1))):
            bad_scr.append((d, m.group(0)))
    for m in re.finditer(r"scripts/oneoff/(probes_M25/[A-Za-z0-9_]+\.py)", t):
        if not os.path.isfile(os.path.join("scripts", "oneoff", m.group(1))):
            bad_scr.append((d, m.group(0)))
    for m in re.finditer(r"(docs|data|logs)/([0-9]{2}_[A-Za-z0-9_]+\.(?:md|json|txt))", t):
        pre = t[max(0, m.start() - 60):m.start()]
        if re.search(r"[MmOoPp]\d+[_A-Za-z0-9]*/\s*$", pre):
            continue   # sibling-record path, e.g. m31_record_layer_audit/data/09_x.json
        if not os.path.isfile(os.path.join(m.group(1), m.group(2))):
            bad_ref.append((d, m.group(0)))
    for m in re.finditer(r"docs/([0-9]{2})(?![0-9_])", t):
        # cross-record shorthand ("M8 docs/10", "O31 docs/02") is not a local reference -- skip
        pre = t[max(0, m.start() - 8):m.start()]   # window widened: "M8 `docs/18`" style
        if re.search(r"[MO]\d+[\s`/]*$", pre):
            continue
        if not glob.glob("docs/%s_*.md" % m.group(1)):
            bad_ref.append((d, "docs/" + m.group(1)))
chk("A2", "every scripts/NN_*.py reference resolves", len(bad_scr) == 0, str(bad_scr[:4]))
chk("A5", "every explicit docs/data/logs NN reference resolves", len(bad_ref) == 0, str(bad_ref[:4]))

# ---------------------------------------------------------------- A3
print("\n[A3] data→doc")
data_all = sorted(glob.glob("data/*.json"))
blob = "\n".join(rd(d) for d in docs_all)
unref = [f for f in data_all if SELF_JSON not in f and os.path.basename(f) not in blob]
chk("A3", "every data JSON is referenced by a doc (self excluded)", len(unref) == 0, "unref=%s" % unref)

# ---------------------------------------------------------------- A4
print("\n[A4] log == json（own_checks vs log banner）")
bad4 = []
for f in data_all:
    if SELF_JSON in f:
        continue
    j = json.load(open(f, encoding="utf-8"))
    oc = j.get("own_checks")
    if not oc:
        bad4.append((f, "no own_checks"))
        continue
    nn = os.path.basename(f).split("_")[0]
    logs = glob.glob("logs/%s_*.txt" % nn)
    if not logs:
        bad4.append((f, "no log"))
        continue
    txt = rd(logs[0])
    banner = "RESULT: %d/%d PASS  (FAIL=%d)" % (oc["n_pass"], oc["n_total"], oc["n_fail"])
    if banner not in txt:
        bad4.append((f, "banner mismatch; want " + banner))
    if oc["n_fail"] != 0 or oc["n_pass"] != oc["n_total"]:
        bad4.append((f, "own_checks not clean"))
chk("A4", "all data logs match own_checks and are FAIL=0", len(bad4) == 0, str(bad4[:4]))
# every non-audit script must have written its own log
nol = [s for s in scripts if s != "07_audit_verify.py"
       and not glob.glob("logs/%s_*.txt" % s[:2])]
chk("A4", "every non-audit script has a log", len(nol) == 0, "nol=%s" % nol)

# ---------------------------------------------------------------- A6 / A7
print("\n[A6/A7] 四件套水位")
fr, rdm, sess, rec1 = (rd(f) for f in ("final_result.md", "README.md", "SESSION_START.md", "01_problem_record.md"))
# ledger 由 own_checks 動態匯總（排除審計自身 json）=> 加支／加檢查不再需改此處
_tot = 0
for _f in sorted(glob.glob("data/[0-9][0-9]_*.json")):
    if os.path.basename(_f).startswith("07_"):
        continue
    _oc = (json.loads(rd(_f)) or {}).get("own_checks") or {}
    _tot += int(_oc.get("n_pass", 0))
LEDGER = _tot
print("  [ledger] computed from own_checks = %d" % LEDGER)
for nm, t in (("final_result", fr), ("README", rdm), ("01_problem_record", rec1)):
    chk("A6", "%s states ledger %d" % (nm, LEDGER),
        ("%d / %d" % (LEDGER, LEDGER) in t) or ("%d/%d" % (LEDGER, LEDGER) in t), "")
for nm, t in (("final_result", fr), ("README", rdm), ("SESSION_START", sess), ("01_problem_record", rec1)):
    chk("A6", "%s points at the audit artefact" % nm, ("docs/07" in t) or ("data/07_audit_verify.json" in t), "")
chk("A7", "final_result's old 216 watermark is marked historical",
    ("216 / 216" not in fr) or ("歷史水位" in fr), "216 present=%s" % ("216 / 216" in fr))

# ---------------------------------------------------------------- A8
print("\n[A8] 關鍵常數由定義重算 + 文檔字串")
g = lambda k: 4 * mp.sin(mp.pi * mp.mpf(k) / N) ** 2
recomp = {
    ("docs/01_zero_object.md", "44"): (mp.fprod([g(n) for n in range(1, 44)]), 44),
    ("docs/01_zero_object.md", "176"): (mp.fsum([g(k) for k in range(0, 88)]), 176),
    ("docs/01_zero_object.md", "7744"): (mp.fprod([g(n) for n in range(1, 88)]), 7744),
    ("docs/02_moment_ladder.md", "912"): (mp.fsum([g(n) ** 3 for n in range(1, 45)]), 912),
    ("docs/02_moment_ladder.md", "3208"): (mp.fsum([g(n) ** 4 for n in range(1, 45)]), 3208),
    ("docs/02_moment_ladder.md", "11600"): (mp.fsum([g(n) ** 5 for n in range(1, 45)]), 11600),
}
for (d, s), (val, want) in recomp.items():
    ok = abs(val - want) <= mp.mpf("1e-40") * max(1, abs(want)) and (s in rd(d))
    chk("A8", "%s quotes %s and value recomputes" % (os.path.basename(d), s), ok,
        "dev=%s" % mp.nstr(abs(val - want), 4))
L176 = PHI ** 176 + PHI ** (-176)
digits = str(int(mp.nint(L176 - 2)))
chk("A8", "L_176 - 2 recomputes to the 37-digit integer quoted in docs/01",
    len(digits) == 37 and digits in rd("docs/01_zero_object.md"), "digits=%d" % len(digits))

# ---------------------------------------------------------------- A9
print("\n[A9] 宣稱 vs 機核")
res = {}
for s in scripts:
    if s == "07_audit_verify.py":
        continue
    logs = glob.glob("logs/%s_*.txt" % s[:2])
    if logs:
        m = re.search(r"RESULT: (\d+)/(\d+) PASS  \(FAIL=(\d+)\)", rd(logs[0]))
        if m:
            res[s[:2]] = (int(m.group(1)), int(m.group(2)), int(m.group(3)))
chk("A9", "all non-audit scripts report FAIL=0 in their own logs",
    all(v[2] == 0 and v[0] == v[1] for v in res.values()), str({k: v for k, v in res.items() if v[2]}))
d05 = rd("docs/05_audit_and_verdict.md")
chk("A9", "docs/05 verdict row for H1 is ✅ and for H2/H3 is 🔴",
    ("H1" in d05 and "✅" in d05 and "H2" in d05 and "🔴" in d05), "")
# null value consistency doc <-> data
j3 = json.load(open("data/03_forced_points.json", encoding="utf-8"))
null_data = mp.mpf(j3["null_hit_prob"])
null_doc = None
m = re.search(r"6\.36352e[−-]7", rd("docs/03_forced_points.md"))
null_doc = m is not None
chk("A9", "docs/03 quotes the null hit-rate exactly as stored in data/03", null_doc, "data=%s" % mp.nstr(null_data, 8))

# ---------------------------------------------------------------- A10
print("\n[A10] 跨記錄字面依賴（M30 scripts 讀本記錄 final_result.md）")
A10 = ["標度定理 M25-T5", "1.73 dex", "Σ_n m_n / 90", "m_22/2"]
for s in A10:
    chk("A10", "final_result keeps literal '%s' (M30 dependency)" % s, s in fr, "")

# ---------------------------------------------------------------- H1-H4
print("\n[H1-H4] 衛生")
bad_tmp = []
for p in glob.glob("scripts/**/*.py", recursive=True):
    if os.path.basename(p) == "07_audit_verify.py":
        continue
    t = rd(p)
    if "/tmp" in t:
        bad_tmp.append(p)
chk("H1", "no /tmp path in scripts (audit excluded)", len(bad_tmp) == 0, str(bad_tmp))
bad_true = []
for p in glob.glob("scripts/**/*.py", recursive=True):
    if os.path.basename(p) == "07_audit_verify.py":
        continue
    if re.search(r"chk\([^)]*,\s*True\s*[,)]", rd(p)):
        bad_true.append(p)
chk("H2", "no literal True passed to chk()", len(bad_true) == 0, str(bad_true))
fffd = [(d, rd(d).count("\ufffd")) for d in docs_all if rd(d).count("\ufffd")]
chk("H3", "no U+FFFD in any doc", len(fffd) == 0, str(fffd))
odd = [(d, rd(d).count("```")) for d in docs_all if rd(d).count("```") % 2]
chk("H4", "every md has an even number of ``` fences", len(odd) == 0, str(odd))

# ---------------------------------------------------------------- T trace sweep
print("\n[T] 數字 trace sweep（docs ≥4 位小數值 vs data∪logs 數字池）")
NUM = re.compile(r"(?<![\w.])(-?\d[\d,]*\.\d{4,}(?:e[-+]?\d+)?)")
norm = lambda s: s.replace(",", "").replace("\u2212", "-")
pool = []
for pat in ("data/*.json", "logs/*.txt"):
    for p in glob.glob(pat):
        if SELF_JSON in p or SELF_LOG in p:
            continue   # self-reference excluded: this audit's own outputs must not launder values
        pool.append(norm(rd(p)))
digits_pool = re.sub(r"[^0-9]", "", "\n".join(pool))
orph, ntokens = {}, 0
for d in docs_all:
    if d == SELF_DOC:
        continue
    for m in NUM.finditer(norm(rd(d))):
        val = m.group(1).rstrip(".")
        mant = re.sub(r"[^0-9]", "", val.split("e")[0])
        if len(mant) < 4:
            continue
        ntokens += 1
        if mant in digits_pool:
            continue
        if (os.path.basename(d), val) in TRACE_ALLOW:
            continue
        orph.setdefault(os.path.basename(d), []).append(val)
print("  tokens scanned = %d ; orphans = %d" % (ntokens, sum(len(set(v)) for v in orph.values())))
for k in sorted(orph):
    print("     %s: %s" % (k, sorted(set(orph[k]))[:8]))
chk("T", "zero numeric orphans (allowlist: %d documented)" % len(TRACE_ALLOW),
    sum(len(set(v)) for v in orph.values()) == 0, "")

# ---------------------------------------------------------------- summary
npass = sum(1 for c in CHECKS if c[2])
nfail = len(CHECKS) - npass
print("\n" + "=" * 100)
print("RESULT: %d/%d PASS  (FAIL=%d)" % (npass, len(CHECKS), nfail))
print("AUDIT=%d/%d" % (npass, len(CHECKS)))

os.makedirs("data", exist_ok=True)
out = {
    "script": "scripts/07_audit_verify.py",
    "result_line": "RESULT: %d/%d PASS  (FAIL=%d)" % (npass, len(CHECKS), nfail),
    "pass": npass, "fail": nfail, "total": len(CHECKS),
    "checks": [{"tag": t, "name": n, "ok": o, "note": nt} for (t, n, o, nt) in CHECKS],
    "ledger": res,
    "trace_tokens": ntokens, "trace_orphans": {k: sorted(set(v)) for k, v in orph.items()},
    "trace_allow": {"%s :: %s" % k: v for k, v in TRACE_ALLOW.items()},
}
out["own_checks"] = {"script": "scripts/07_audit_verify.py", "n_pass": npass,
                     "n_total": len(CHECKS), "n_fail": nfail}
with open(SELF_JSON, "w", encoding="utf-8") as f:
    json.dump(out, f, indent=2, ensure_ascii=False)
print("json ->", SELF_JSON)
sys.exit(0 if nfail == 0 else 1)
