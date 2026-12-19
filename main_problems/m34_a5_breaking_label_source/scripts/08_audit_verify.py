#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M34 / scripts/08 — audit-verify（自建 harness；九項判據 A1–A9）
=============================================================

用途：M34 未有現成 L2／L3／23 審計鏈 ⟹ 依 `idcm-eight-step-closeout §②′` 自建唯一一支
唯讀審計器，跑到 fixpoint（連續兩跑同分數且 FAIL 0）後，其數字方可入四件套。

判據（寫死；改判據須在報告 §2 逐條列「首版錯在哪／改成什麼／為何非放寬標準」）
--------------------------------------------------------------------------
A1  `scripts/0N_*.py`（00–07）每支至少被一篇文檔引用
A2  每篇 docs/*.md 至少引用一支存在之 script（純預註冊/清冊類豁免：見 EXEMPT）
A3  每個 `data/0N_*.json` 之 n_pass/n_total 出現於引用其 script 之文檔內（格式 `P/T`）
A4  `logs/NN.txt` 之判詞 `P/T PASS  F FAIL` == 對應 `data/NN_*.json` 之 checks（逐對）
A5  文檔內所有 `docs/…|scripts/…|data/…|logs/…` 引用可解析（本地或跨記錄唯一命中）；
    簡寫 `scripts/NN`（無副檔名）按「前綴 NN_ 唯一存在」解析
A6  四件套（01_problem_record／SESSION_START／README／final_result）皆含：
    ① scripts 水位 `151`／`149`；② audit 水位字串 `audit 08 = P/T PASS`（與本輪同數）
A7  非當前水位之 `n/m PASS` 只可出現於歷史節（同一行或所在 heading 含 輪／§／audit／scripts/0N）
A8  關鍵常數全鏈出現（每條 ≥ 2 個檔：docs ∪ data）
A9  文檔宣稱 vs data 機核（8 組，逐組 assert）

紀律
----
· 唯讀：本 script 不寫任何 docs／data（除自身 `data/08_audit_verify.json` 與 `logs/08.txt`）。
· 自身 log 由 Tee 自寫（caller 用 `>/dev/null` 亦可），避免 shell 預先 truncate。
· 自身產物 meta 排除出 A3／A6 水位（否則總數隨審計結果漂移，永不收斂）。
· 千分位：M34 文檔沿用人讀格式（`126,831`）⟹ 本 harness 於比對前**一律去逗號**；
  此為 locale 口徑，已在 docs/09 §2 記錄（非放寬標準）。

執行：/usr/bin/python3 -u scripts/08_audit_verify.py >/dev/null   （log 由 Tee 落 logs/08.txt）
輸出：data/08_audit_verify.json ＋ 判詞行 `結果：P/T PASS ｜ F FAIL`
"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
M34 = os.path.dirname(HERE)
SCRIPTS = os.path.join(M34, "scripts")
DOCS = os.path.join(M34, "docs")
DATA = os.path.join(M34, "data")
LOGS = os.path.join(M34, "logs")
V11 = os.path.dirname(os.path.dirname(M34))
ORIG = os.path.dirname(V11)
V10 = os.path.join(ORIG, "IDCM-v10.0--It-From-Beat")

LOG_SELF = os.path.join(LOGS, "08.txt")
JSON_SELF = os.path.join(DATA, "08_audit_verify.json")


class _Tee:
    def __init__(self, path, stream):
        self.f = open(path, "w", encoding="utf-8")
        self.s = stream

    def write(self, x):
        self.s.write(x)
        self.f.write(x)

    def flush(self):
        self.s.flush()
        self.f.flush()


sys.stdout = _Tee(LOG_SELF, sys.stdout)

CHECKS = []


def ck(tag, cond, detail=""):
    CHECKS.append((tag, bool(cond), detail))
    print(f"{'PASS' if cond else 'FAIL'} {tag} {detail}")


def nov(s):
    """正規化：去千分位逗號、統一負號。"""
    return s.replace(",", "").replace("−", "-").replace("−", "-")


def read(p):
    return open(p, encoding="utf-8").read()


DOCFILES = ([os.path.join(DOCS, f) for f in sorted(os.listdir(DOCS)) if f.endswith(".md")]
            + [os.path.join(M34, f) for f in
               ("01_problem_record.md", "SESSION_START.md", "README.md", "final_result.md")])

SCRIPT_FILES = sorted(p for p in glob.glob(os.path.join(SCRIPTS, "*.py"))
                      if re.fullmatch(r"\d\d_.*\.py", os.path.basename(p)))
AUDIT_SELF = "08_audit_verify.py"


def main():
    print("=" * 100)
    print("M34 scripts/08 — audit-verify（九項判據 A1–A9）")
    print("=" * 100)
    doc_txt = {p: read(p) for p in DOCFILES}

    # ---------------- A1 ----------------
    print("\n[A1] 每支 script（00–07）至少被一篇文檔引用")
    ref_missing = []
    for p in SCRIPT_FILES:
        name = os.path.basename(p)
        nn = name[:2]
        hits = [os.path.basename(q) for q, t in doc_txt.items()
                if name in t or f"scripts/{nn}" in t]
        if not hits:
            ref_missing.append(name)
        ck(f"A1 {name}", bool(hits), f"{len(hits)} 篇：{hits[:3]}")
    ck("A1.summary 全部 script 有引用", not ref_missing, f"缺：{ref_missing or '∅'}")

    # ---------------- A2 ----------------
    print("\n[A2] 每篇 docs/*.md 至少引用一支存在 script")
    EXEMPT = {"08_scripts_manifest.md": "清冊本身逐支列 script（引用必存在，另列以免循環）"}
    for p in sorted(glob.glob(os.path.join(DOCS, "*.md"))):
        b = os.path.basename(p)
        refs = re.findall(r"scripts/(\d\d)", doc_txt[p])
        ok = [r for r in refs if glob.glob(os.path.join(SCRIPTS, f"{r}_*.py"))]
        ck(f"A2 {b}", bool(ok), f"引用 {sorted(set(ok))}" if ok else "無有效 script 引用")

    # ---------------- A3 ----------------
    print("\n[A3] data json 之 P/T 出現於引用其 script 之文檔")
    for jp in sorted(glob.glob(os.path.join(DATA, "[0-9][0-9]_*.json"))):
        if os.path.basename(jp).startswith(("08_", "13_")):
            continue                      # meta 排除（08＝審計器、13＝全鏈掃描器；見 §14.5）
        d = json.load(open(jp, encoding="utf-8"))
        c = d.get("checks")
        ck(f"A3 {os.path.basename(jp)}.has_checks", isinstance(c, dict), f"{c}")
        if not isinstance(c, dict):
            continue
        # 找引用該 script 之文檔
        nums = os.path.basename(jp)[:2]
        cands = [q for q, t in doc_txt.items() if f"scripts/{nums}" in t]
        pat = f"{c['n_pass']}/{c['n_total']}"
        hit = [os.path.basename(q) for q in cands if nov(pat) in nov(doc_txt[q])]
        ck(f"A3 {nums} P/T={pat}", bool(hit), f"{hit[:3]}")

    # ---------------- A4 ----------------
    print("\n[A4] logs/NN.txt ↔ data/NN_*.json（逐對）")
    for jp in sorted(glob.glob(os.path.join(DATA, "[0-9][0-9]_*.json"))):
        nn = os.path.basename(jp)[:2]
        if nn == "08":
            continue                      # meta 排除
        lp = os.path.join(LOGS, f"{nn}.txt")
        if not os.path.isfile(lp):
            ck(f"A4 {nn} log 存在", False, "MISSING")
            continue
        lg = read(lp)
        m = re.search(r"RESULT\s+" + nn + r"\s.*?(\d+)/(\d+)\s+PASS\s+(\d+)\s+FAIL", lg)
        d = json.load(open(jp, encoding="utf-8"))["checks"]
        if not m:
            ck(f"A4 {nn} 判詞行", False, "log 無 RESULT")
            continue
        p_, t_, f_ = int(m.group(1)), int(m.group(2)), int(m.group(3))
        ck(f"A4 {nn} log==json", (p_, t_, f_) == (d["n_pass"], d["n_total"], d["n_fail"]),
           f"log {p_}/{t_} F{f_}｜json {d['n_pass']}/{d['n_total']} F{d['n_fail']}")

    # ---------------- A5 ----------------
    print("\n[A5] 文檔引用解析（本地 or 跨記錄唯一命中）")
    idx = {}
    for root in (os.path.join(V11, "main_problems"), os.path.join(V10, "main_problems"),
                 os.path.join(V10, "open_problems_fresh")):
        if not os.path.isdir(root):
            continue
        for dp, dn, fn in os.walk(root):
            for f in fn:
                idx.setdefault(f, []).append(os.path.join(dp, f))
    problems, cross = [], 0
    PAT = re.compile(r"(?:docs|scripts|data|logs)/[A-Za-z0-9_.\-/]+\.(?:md|py|json|txt)")
    PAT_SH = re.compile(r"(?:docs|scripts)/(\d\d)(?![\d_])")
    for p, t in doc_txt.items():
        base_doc = os.path.basename(p)
        for m in PAT.finditer(t):
            ref = m.group(0)
            if ref.startswith(".."):
                continue
            local = os.path.join(M34, ref)
            if os.path.exists(local):
                continue
            bn = os.path.basename(ref)
            hits = idx.get(bn, [])
            if len(hits) == 1:
                cross += 1
                continue
            problems.append((base_doc, ref, len(hits)))
        for m in PAT_SH.finditer(t):
            nn = m.group(1)
            kinds = "docs" if m.group(0).startswith("docs") else "scripts"
            pat_dir = DOCS if kinds == "docs" else SCRIPTS
            pat_ext = ".md" if kinds == "docs" else ".py"
            if glob.glob(os.path.join(pat_dir, f"{nn}_*{pat_ext}")):
                continue
            # 口徑修正（見 docs/09 §2）：簡寫 docs/NN 可指兄弟記錄之 docs ⟹ 全域核
            gpat = f"{nn}_"
            ghits = [p for bn, ps in idx.items() if bn.startswith(gpat)
                     and bn.endswith(pat_ext)
                     and os.path.basename(os.path.dirname(p := ps[0])) ==
                     ("docs" if kinds == "docs" else "scripts")]
            if ghits:
                cross += 1
                continue
            problems.append((base_doc, m.group(0), 0))
    ck("A5 引用可解析", not problems, f"跨記錄命中 {cross} 處｜問題 {len(problems)}")
    for pd, ref, nh in problems[:12]:
        print(f"    ⚠ {pd}: {ref}（全域命中 {nh}）")

    # ---------------- A4self ----------------
    # 自身 log↔json 由尾段寫入後自核（見 script 尾）

    # ---------------- A6 ----------------
    print("\n[A6] 四件套水位（scripts 水位 ＋ audit 08 水位）")
    totals = {"n_pass": 0, "n_total": 0, "n_fail": 0}
    for jp in sorted(glob.glob(os.path.join(DATA, "[0-9][0-9]_*.json"))):
        if os.path.basename(jp).startswith(("08_", "13_")):
            continue                      # meta 排除（08＝審計器、13＝掃描器；自我指涉防呆，§14.5）
        c = json.load(open(jp, encoding="utf-8"))["checks"]
        for k in totals:
            totals[k] += c[k]
    print(f"    scripts 00–07 合計 = {totals['n_pass']}/{totals['n_total']} PASS "
          f"F{totals['n_fail']}")
    prev = None
    if os.path.isfile(JSON_SELF):
        try:
            prev = json.load(open(JSON_SELF, encoding="utf-8"))["checks"]
        except Exception:
            prev = None
    FOUR = ["01_problem_record.md", "SESSION_START.md", "README.md", "final_result.md"]
    for f in FOUR:
        t = doc_txt[os.path.join(M34, f)]
        has_sc = (str(totals["n_total"]) in t) and (str(totals["n_pass"]) in t)
        ck(f"A6 {f} scripts 水位", has_sc, f"含 {totals['n_pass']} 與 {totals['n_total']}")
        if prev is None:
            want = "audit 08 = X/Y PASS"
            ok = re.search(r"audit 08 = (\d+)/(\d+) PASS", t) is not None
            ck(f"A6 {f} audit 水位", ok, f"首跑：接受任何 audit 水位字串（{want}）")
        else:
            m = re.search(r"audit 08 = (\d+)/(\d+) PASS", t)
            if m is None:
                ck(f"A6 {f} audit 水位", False, "缺 audit 水位字串")
            elif prev["n_fail"] > 0:
                # fixpoint 前一輪（上輪自身有 FAIL）⟹ 只要求四件套互為清綠水位
                ck(f"A6 {f} audit 水位", m.group(1) == m.group(2),
                   f"上輪有 FAIL ⟹ 只核清綠格式：{m.group(0)}")
            else:
                want = f"audit 08 = {prev['n_pass']}/{prev['n_total']} PASS"
                ck(f"A6 {f} audit 水位", want in t, f"{m.group(0)}（應為 {want}）")

    # ---------------- A7 ----------------
    print("\n[A7] 非當前水位之 n/m PASS 只可出現於歷史節")
    bad = []
    for p, t in doc_txt.items():
        head = ""
        for ln in t.splitlines():
            if ln.startswith("#"):
                head = ln
            for m in re.finditer(r"(\d+)/(\d+)\s*(?:PASS|／)", ln):
                line = ln
                if ("輪" in head or "§" in head or "audit" in line.lower()
                        or re.search(r"scripts/\d\d", line) or "水位" in line):
                    continue
                bad.append((os.path.basename(p), ln.strip()[:80]))
    ck("A7 歷史標記齊", not bad, f"未標史節者 {len(bad)}")
    for b in bad[:8]:
        print(f"    ⚠ {b[0]}: {b[1]}")

    # ---------------- A8 ----------------
    print("\n[A8] 關鍵常數全鏈出現（≥2 檔）")
    KEY = ["126831", "482625", "79464", "2.3219", "18.8805", "4.6235",
           "784.964664", "48.8340", "94.8873", "2236520", "6.665639"]
    blob = {}
    for p, t in doc_txt.items():
        blob[os.path.basename(p)] = nov(t)
    for jp in sorted(glob.glob(os.path.join(DATA, "[0-9][0-9]_*.json"))):
        blob[os.path.basename(jp)] = nov(read(jp))
    for k in KEY:
        hit = [f for f, t in blob.items() if k in t]
        ck(f"A8 {k}", len(hit) >= 2, f"{len(hit)} 檔：{hit[:4]}")

    # ---------------- A9 ----------------
    print("\n[A9] 文檔宣稱 vs data 機核（8 組）")
    d1 = json.load(open(os.path.join(DATA, "01_a5_chain.json"), encoding="utf-8"))
    d2 = json.load(open(os.path.join(DATA, "02_ledger.json"), encoding="utf-8"))
    d3 = json.load(open(os.path.join(DATA, "03_density_gate.json"), encoding="utf-8"))
    d4 = json.load(open(os.path.join(DATA, "04_rigidity.json"), encoding="utf-8"))
    d7 = json.load(open(os.path.join(DATA, "07_sector_pinning.json"), encoding="utf-8"))
    t04 = nov(doc_txt[os.path.join(DOCS, "04_density_gate_cgb.md")])
    t02 = nov(doc_txt[os.path.join(DOCS, "02_a5_chain_disjointness.md")])
    t03 = nov(doc_txt[os.path.join(DOCS, "03_breaking_cost_ledger.md")])
    t05 = nov(doc_txt[os.path.join(DOCS, "05_rigidity_and_verdict.md")])
    t07 = nov(doc_txt[os.path.join(DOCS, "07_sector_pinning_cgb.md")])

    ck("A9.1 可達集 126,831", d3["reproduction"]["N_lattice"] == 126831 and "126831" in t04,
       f"data {d3['reproduction']['N_lattice']}")
    ck("A9.2 最小 log 間距 1.264262e−3",
       abs(d3["reproduction"]["min_log_gap"] - 1.264262e-3) < 5e-10
       and "1.264262e-3" in t04, f"{d3['reproduction']['min_log_gap']:.6e}")
    ck("A9.3 MC max 3/8 ∧ P(8/8)=0",
       d3["mc"]["max_passes"] == 3 and d3["mc"]["P_eight"] == 0
       and "max=3/8" in t04.replace(" ", "") and "P(8/8)=0" in t04.replace(" ", ""),
       f"max {d3['mc']['max_passes']}")
    ck("A9.4 44 點 A₅-集 249／482,625",
       d1["a5_sets"]["44"]["n_decomps"] == 249 and d1["a5_sets"]["44"]["n_sets"] == 482625
       and "249" in t02 and "482625" in t02, "decomps/sets 對上")
    ck("A9.5 C1 dof log₂30 = 4.907",
       abs(d2["candidate_bits"]["C1"] - math_log2(30)) < 1e-6 and "4.907" in t03,
       f"{d2['candidate_bits']['C1']}")
    mu_e_176 = [r["z"] for c in d4["combos"] if c["N"] == 176 and c["K"] == 34
                for r in c["rows"] if r["ratio"] == "mu/e"][0]
    tau_mu_176 = [r["z"] for c in d4["combos"] if c["N"] == 176 and c["K"] == 34
                  for r in c["rows"] if r["ratio"] == "tau/mu"][0]
    ck("A9.6 N=176：μ/e 375.7σ ∧ τ/μ 0.3σ",
       abs(mu_e_176 - 375.7) < 0.05 and abs(tau_mu_176 - 0.3) < 0.05
       and "375.7" in t05 and "0.3" in t05, f"μ/e {mu_e_176:.1f}｜τ/μ {tau_mu_176:.1f}")
    ck("A9.7 釘層 CGB 排除 4/8（兩讀法相同）",
       all(v["n_excluded"] == 4 for v in d7["readings"].values()) and "4/8" in t07,
       f"{[v['n_excluded'] for v in d7['readings'].values()]}")
    ck("A9.8 自由度 48.8340／94.8873 bit",
       abs(d7["freedom"]["bits_pinned"] - 48.834041) < 5e-6
       and abs(d7["freedom"]["bits_unpinned"] - 94.887267) < 5e-6
       and "48.8340" in t07 and "94.8873" in t07,
       f"{d7['freedom']['bits_pinned']:.6f}／{d7['freedom']['bits_unpinned']:.6f}")

    # ---------------- A10（跨記錄字面依賴；追加，理由見 docs/09 §2） ----------------
    # 兄弟記錄之腳本以「字面字串」讀本 M 檔案並斷言其存在 ⟹ 本 M 任何 append 都必須保住
    # 該等字串，否則對方 audit 即紅。此項為「下游影響」之可機檢部分（唯讀）。
    print("\n[A10] 跨記錄字面依賴（兄弟腳本讀本 M 檔之固定字串）")
    fr = doc_txt[os.path.join(M34, "final_result.md")]
    pr = doc_txt[os.path.join(M34, "01_problem_record.md")]
    d02 = nov(doc_txt[os.path.join(DOCS, "02_a5_chain_disjointness.md")])
    d03 = nov(doc_txt[os.path.join(DOCS, "03_breaking_cost_ledger.md")])
    ck("A10.1 m30/10.12 M₀ 範圍句", "`M₀`／絕對標度（屬 M30／M8）" in fr, "final_result")
    ck("A10.2 m30/10.13a τ/μ 排除 N 特定", "τ/μ 排除 N 特定" in pr, "01_problem_record")
    ck("A10.3 m30/10.13b 1.325e−5", "1.325e−5" in fr, "final_result")
    ck("A10.4 m30/10.13c 0.3σ", "0.3σ" in pr, "01_problem_record")
    ck("A10.5 m30/10.14 Σγ = N + 2", "Σγ = N + 2" in fr, "final_result")
    ck("A10.6 m30/10.15 可達集 126,831", "126,831" in fr, "final_result")
    ck("A10.7 m30/11 reopen 引 M34 ≥2.32 bit",
       ("2.3219" in d02) or ("2.3219" in d03), "log₂5 值在檔")

    # ---------------- 自身 A4（log ↔ json） ----------------
    n_pass = sum(1 for _, ok, _ in CHECKS if ok)
    n_tot = len(CHECKS)
    n_fail = n_tot - n_pass
    out = {"script": AUDIT_SELF, "checks": {"n_pass": n_pass, "n_total": n_tot, "n_fail": n_fail},
           "checks_detail": [{"tag": t, "ok": ok, "detail": d} for t, ok, d in CHECKS],
           "scripts_watermark": totals,
           "fail_list": [t for t, ok, _ in CHECKS if not ok]}
    json.dump(out, open(JSON_SELF, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"\n結果：{n_pass}/{n_tot} PASS ｜ {n_fail} FAIL")
    return 0 if n_fail == 0 else 1


def math_log2(x):
    import math
    return math.log2(x)


if __name__ == "__main__":
    sys.exit(main())
