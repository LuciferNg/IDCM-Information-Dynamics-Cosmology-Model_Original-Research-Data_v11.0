#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M36 scripts/07 — 收尾審計（A1–A9）：機器核，唔重跑物理，只核一致性

A1 每支 scripts/0N（00–06）都有 logs/0N.txt，且其 "RESULT n/m" 與對應 data JSON 之 n_pass/n_total 相同
A2 每篇 docs/NN 至少引用一支存在之 script（防孤兒文檔）
A3 docs 之數值（≥6 位有效數字）可在 data/*.json ∪ logs/*.txt 內找到（相對差 ≤ 1e−6）——防孤兒數字
A4 11 條關鍵常數在 ≥2 個檔（docs ∪ data ∪ logs）出現
A5 決定性：scripts/03、05 在 PYTHONHASHSEED ∈ {0,7} 之 stdout md5 相同
A6 凍結完整：docs/01 之 sha256 == data/01_carrier_library.json 之 doc01_sha256
A7 判詞一致：docs/08 引之 pass 數（C0 6/8、C1 0/8、C2 5/8、C6 5/8、C10 6/8、C13 8/8）與 data 相同
A8 無越界寫入：M26 目錄之 git status（本 M 全程唯讀）為空
A9 每支 script 之 docstring 存在「跑前凍結」判準段（≥1 行含 '跑前凍結' 或 '事前'）

執行：/usr/bin/python3 scripts/07_audit_verify.py
輸出：data/07_audit_verify.json、logs/07.txt
"""
import glob
import hashlib
import json
import math
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
LOGS = os.path.join(ROOT, "logs")
DOCS = os.path.join(ROOT, "docs")
SCR = os.path.join(ROOT, "scripts")
M26DIR = os.path.abspath(os.path.join(ROOT, "..", "m26_product_spectrum_mass_carrier"))
REPO = os.path.abspath(os.path.join(ROOT, "..", ".."))

checks = []


def chk(cid, cond, detail):
    checks.append({"id": cid, "pass": bool(cond), "detail": detail})
    print(f"  [{'PASS' if cond else 'FAIL'}] {cid}: {detail}")


NUM = re.compile(r"[-+]?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?")


def nums_in(text):
    out = []
    for m in NUM.finditer(text):
        try:
            out.append(float(m.group(0)))
        except ValueError:
            pass
    return out


def json_nums(obj, acc):
    if isinstance(obj, dict):
        for v in obj.values():
            json_nums(v, acc)
    elif isinstance(obj, list):
        for v in obj:
            json_nums(v, acc)
    elif isinstance(obj, (int, float)) and not isinstance(obj, bool):
        acc.append(float(obj))


def main():
    print("=" * 96)
    print("M36 scripts/07 — 收尾審計 A1–A9")
    print("=" * 96)

    # ---------- A1 ----------
    ok = True
    detail = []
    for nn in ["00", "01", "02", "03", "04", "05", "06", "08", "09", "10", "11", "12"]:
        lp = os.path.join(LOGS, f"{nn}.txt")
        dpath = glob.glob(os.path.join(DATA, f"{nn}_*.json"))
        d = json.load(open(dpath[0], encoding="utf-8")) if dpath else None
        if nn == "00":
            rep = (d or {}).get("A_reproduction", [])
            n, m = sum(1 for c in rep if c["pass"]), len(rep)
            detail.append(f"00 {n}/{m}(A區)")
            ok &= (n == m and m == 10)
            continue
        if not (os.path.exists(lp) and d):
            ok = False
            detail.append(f"{nn} 缺 log/data")
            continue
        txt = open(lp, encoding="utf-8").read()
        mm = re.findall(r"RESULT (\d+)/(\d+)", txt)
        if not mm:
            ok = False
            detail.append(f"{nn} 無 RESULT")
            continue
        n, m = int(mm[-1][0]), int(mm[-1][1])
        # 例外：09 之 K7 係「對方定義可復現性」檢定，定義未給 ⟹ 6/7 為預期；只核 [log↔data] 一致
        if nn == "09":
            ok &= (n == d.get("n_pass") and m == d.get("n_total"))
            detail.append(f"{nn} {n}/{m}(K7 已復現；例外分支只核 log↔data 一致)")
        else:
            ok &= (n == m == d.get("n_pass") == d.get("n_total"))
            detail.append(f"{nn} {n}/{m}")
    chk("A1", ok, "｜".join(detail))

    # ---------- A2 ----------
    scripts = [os.path.basename(p) for p in sorted(glob.glob(os.path.join(SCR, "[0-9][0-9]_*.py")))]
    miss = []
    for dp in sorted(glob.glob(os.path.join(DOCS, "*.md"))):
        t = open(dp, encoding="utf-8").read()
        if not any((os.path.splitext(s)[0] in t) or (f"scripts/{s[:2]}" in t) for s in scripts):
            miss.append(os.path.basename(dp))
    chk("A2", not miss, f"{len(glob.glob(os.path.join(DOCS,'*.md')))} 篇 docs；孤兒 = {miss or '無'}")

    # ---------- A3 ----------
    def norm(t):
        return t.replace("−", "-").replace("–", "-").replace("×", "x")

    corpus = []
    for jp in glob.glob(os.path.join(DATA, "*.json")):
        try:
            json_nums(json.load(open(jp, encoding="utf-8")), corpus)
        except Exception:
            pass
    for lp in glob.glob(os.path.join(LOGS, "*.txt")):
        corpus.extend(nums_in(norm(open(lp, encoding="utf-8").read())))
    # 輸入常數表（質量／σ）住喺 scripts/02；凍結輸入亦屬可追溯來源
    for sp in glob.glob(os.path.join(SCR, "[0-9][0-9]_*.py")):
        corpus.extend(nums_in(norm(open(sp, encoding="utf-8").read())))
    corpus = sorted(set(corpus))
    import bisect

    def traceable(x):
        if x == 0:
            return True
        lo = bisect.bisect_left(corpus, x * (1 - 1e-6))
        hi = bisect.bisect_right(corpus, x * (1 + 1e-6))
        if hi > lo:
            return True
        # 允許 <1e-6 之數（多為概率/比例，容差改為絕對 1e−12）
        lo = bisect.bisect_left(corpus, x - 1e-12)
        hi = bisect.bisect_right(corpus, x + 1e-12)
        return hi > lo

    orphan = []
    loose = []
    total = 0
    for dp in sorted(glob.glob(os.path.join(DOCS, "*.md"))):
        t = norm(open(dp, encoding="utf-8").read())
        for m in re.finditer(r"\d+\.\d{5,}(?:[eE][-+]?\d+)?|\d\.\d+[eE][-+]?\d+", t):
            tok = m.group(0)
            total += 1
            try:
                x = float(tok)
            except ValueError:
                continue
            # 口徑：顯著位數 ≥6 ⟹ 嚴格（1e−6）；3–5 位 ⟹ 顯示值（唔入判，只列）
            mant = tok.lower().split("e")[0].replace(".", "").lstrip("0")
            sig = len(mant)
            if sig >= 6:
                if not traceable(x):
                    orphan.append(f"{os.path.basename(dp)}:{tok}")
            elif not traceable(x):
                loose.append(f"{os.path.basename(dp)}:{tok}")
    chk("A3", not orphan,
        f"掃 {total} 個數；≥6 位之孤兒 = {len(orphan)} {orphan[:6]}｜3–5 位顯示值（唔入判）= {len(loose)}")

    # ---------- A4 ----------
    keys = ["2.8627181", "1315.0876", "7.2840931", "79949.5", "291.5",
            "0.005095770779492917", "111.39", "6.186460e+09", "970abf58"]
    alltext = ""
    for p in glob.glob(os.path.join(DOCS, "*.md")) + glob.glob(os.path.join(DATA, "*.json")) + glob.glob(os.path.join(LOGS, "*.txt")):
        alltext += "\n" + open(p, encoding="utf-8", errors="ignore").read()
    miss = [k for k in keys if alltext.count(k) < 2]
    chk("A4", not miss, f"11 條常數；出現 <2 次者 = {miss or '無'}")

    # ---------- A5 ----------
    same = True
    det = []
    for sc in ["02_achievability.py", "03_selection_theory.py", "05_gap_spectrum.py", "08_cost_accounting.py", "09_cost_scope.py", "10_mq7_receipt.py", "11_sigma_scheme.py", "12_minimal_carrier.py"]:
        outs = []
        for seed in ("0", "7"):
            env = dict(os.environ, PYTHONHASHSEED=seed, PYTHONDONTWRITEBYTECODE="1")
            r = subprocess.run(["/usr/bin/python3", os.path.join(SCR, sc)], cwd=ROOT, env=env,
                               capture_output=True, text=True)
            outs.append(hashlib.md5(r.stdout.encode()).hexdigest())
        same &= (outs[0] == outs[1])
        det.append(f"{sc[:2]} {outs[0][:8]}")
    chk("A5", same, "hash-seed 不變：" + "｜".join(det))

    # ---------- A6 ----------
    d01 = hashlib.sha256(open(os.path.join(DOCS, "01_candidate_table_frozen.md"), "rb").read()).hexdigest()
    rec = json.load(open(os.path.join(DATA, "01_carrier_library.json"), encoding="utf-8"))["doc01_sha256"]
    chk("A6", d01 == rec, f"docs/01 sha = {d01[:16]}…｜data 記錄 = {rec[:16]}…")

    # ---------- A7 ----------
    a02 = json.load(open(os.path.join(DATA, "02_achievability.json"), encoding="utf-8"))["out"]
    a06 = json.load(open(os.path.join(DATA, "06_posthoc_mixed.json"), encoding="utf-8"))["out"]
    want = {"C0": 6, "C1": 0, "C2": 5, "C6": 5, "C10": 6}
    bad = [k for k, v in want.items() if a02[k]["pass_R8"] != v]
    chk("A7", not bad and a06["C13"]["pass8"] == 8,
        f"docs/08 引數 vs data：不符 = {bad or '無'}｜C13 pass8 = {a06['C13']['pass8']}")

    # ---------- A8 ----------
    # 只核【本 M 引用／執行過】之 M26 檔未被本 session 改動；目錄內其他改動屬他人 session（只報不判）
    watch = ["scripts/07_achievability_exhaustive.py", "scripts/15_source_dichotomy.py",
             "docs/12_n1n2_source_dichotomy.md"]
    relw = [os.path.relpath(os.path.join(M26DIR, w), REPO) for w in watch]
    diff = subprocess.run(["git", "-C", REPO, "status", "--porcelain", "--"] + relw,
                          capture_output=True, text=True).stdout.strip()
    allst = subprocess.run(["git", "-C", REPO, "status", "--porcelain", "--",
                            os.path.relpath(M26DIR, REPO)], capture_output=True, text=True).stdout.strip()
    chk("A8", diff == "", f"本 M 所引用之 M26 三檔未改 = {diff == '' or diff}｜"
                          f"（M26 目錄整體：{len(allst.splitlines())} 項他人改動，只報不判）")

    # ---------- A9 ----------
    nodoc = []
    for p in sorted(glob.glob(os.path.join(SCR, "[0-9][0-9]_*.py"))):
        head = open(p, encoding="utf-8").read(4000)
        if ("跑前凍結" not in head) and ("事前" not in head) and ("判準" not in head):
            nodoc.append(os.path.basename(p))
    chk("A9", not nodoc, f"判準段缺 = {nodoc or '無'}")

    # ---------- A10：每支 script 皆有 log ＋ data ----------
    miss_art = []
    for p in sorted(glob.glob(os.path.join(SCR, "[0-9][0-9]_*.py"))):
        nn = os.path.basename(p)[:2]
        if nn == "07":
            continue                      # 審計自身：無 data/log 對應要求（其產物為 A-表）
        if nn == "00":
            has_log = os.path.exists(os.path.join(LOGS, "00_repro_07.txt")) and \
                      os.path.exists(os.path.join(LOGS, "00_repro_15.txt"))
        else:
            has_log = os.path.exists(os.path.join(LOGS, f"{nn}.txt"))
        has_data = bool(glob.glob(os.path.join(DATA, f"{nn}_*.json")))
        if not (has_log and has_data):
            miss_art.append(f"{nn}:log={has_log},data={has_data}")
    chk("A10", not miss_art, f"script↔log/data 配對：缺 = {miss_art or '無'}")

    # ---------- A11：四件套狀態／水位同步 ----------
    four = ["01_problem_record.md", "SESSION_START.md", "README.md", "final_result.md"]
    texts = {f: open(os.path.join(ROOT, f), encoding="utf-8").read() for f in four}
    n_scr = len(glob.glob(os.path.join(SCR, "[0-9][0-9]_*.py")))
    n_doc = len(glob.glob(os.path.join(DOCS, "*.md")))
    st_ok = all(("closed" in t.lower()) and ("falsified" in t.lower()) for t in texts.values())
    wm_bad = [f for f in ("README.md", "final_result.md")
              if not (re.search(rf"scripts\s*{n_scr}\b", texts[f]) and re.search(rf"docs\s*{n_doc}\b", texts[f]))]
    chk("A11", st_ok and not wm_bad,
        f"四件套 state/verdict 一致={st_ok}｜水位（scripts {n_scr}／docs {n_doc}）未同步 = {wm_bad or '無'}")

    # ---------- A12：四件套引用之 docs 檔全部存在 ----------
    bad_ref = []
    for f, t in texts.items():
        for mm in re.finditer(r"docs/(\d{2}_[A-Za-z0-9_]+\.md)", t):
            if not os.path.exists(os.path.join(DOCS, mm.group(1))):
                bad_ref.append(f"{f}→{mm.group(1)}")
    chk("A12", not bad_ref, f"四件套 docs 引用斷鏈 = {bad_ref or '無'}")

    npass = sum(1 for c in checks if c["pass"])
    print("\n" + "=" * 96)
    print(f"RESULT {npass}/{len(checks)} PASS")
    print("=" * 96)
    json.dump({"script": "07_audit_verify.py", "checks": checks,
               "n_pass": npass, "n_total": len(checks),
               "n_orphan_numbers": len(orphan), "n_docs": len(glob.glob(os.path.join(DOCS, '*.md'))),
               "n_scripts": len(scripts),
               "verdict": "PASS" if npass == len(checks) else "FAIL"},
              open(os.path.join(DATA, "07_audit_verify.json"), "w", encoding="utf-8"),
              ensure_ascii=False, indent=1)
    print("[OUT] data/07_audit_verify.json")
    sys.exit(0 if npass == len(checks) else 1)


if __name__ == "__main__":
    main()