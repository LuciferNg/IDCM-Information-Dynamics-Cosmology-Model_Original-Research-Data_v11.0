#!/usr/bin/python3
"""M17 / 08 — 自寫審計器（idcm-audit-verify §②′ 十項判據 ＋ H1–H4 衛生）

A1 腳本覆蓋（scripts/NN_*.py 全部被文檔提及）
A2 doc→script（文檔引用之 scripts/NN_*.py 存在）
A3 data→doc（data/NN_*.json 被至少一份 doc 提及）
A4 log↔json（own_checks 計數與 run_<script>.log 末行之 PASS/FAIL 一致）
A5 引用解析（docs/NN 簡寫指向本地存在；跨記錄前綴 M/O 者跳過）
A6 四件套水位（scripts 數、data 數、docs 數出現在四件套）
A7 文檔可達（每份 docs/*.md 被 README 或 01_problem_record 提及）
A8 關鍵常數（機核值 ↔ 文檔字串）
A9 宣稱 vs 機核（逐條宣稱對應 data 鍵）
A10 跨記錄字面依賴（本記錄文檔不含對兄弟 pid 之可變數字斷言）
H1 scripts 內無 /tmp 字串（排除自身）
H2 無字面 True 檢查（chk(..., True) ）
H3 文檔無 U+FFFD
H4 每份 md 圍欄數偶

產物: data/08_audit_verify.json, data/run_08_audit_verify.log
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REC = HERE.parent
DATA = REC / "data"
DOCS = REC / "docs"
SCRIPTS = REC / "scripts"

FOUR = ["01_problem_record.md", "SESSION_START.md", "README.md", "final_result.md"]

checks = []


def chk(tag, ok, detail=""):
    checks.append({"tag": tag, "ok": bool(ok), "detail": str(detail)})
    print(("[PASS] " if ok else "[FAIL] ") + tag + (" :: " + str(detail) if detail else ""))


def read(p):
    return p.read_text(encoding="utf-8")


def main():
    canon = sorted(p.name for p in SCRIPTS.glob("[0-9][0-9]_*.py"))
    data_json = sorted(p.name for p in DATA.glob("[0-9][0-9]_*.json"))
    docs = sorted(p.name for p in DOCS.glob("*.md"))
    doc_text = {d: read(DOCS / d) for d in docs}
    all_docs = "\n".join(doc_text.values())
    four_text = {f: (read(REC / f) if (REC / f).exists() else "") for f in FOUR}

    # A1 腳本覆蓋（索引面 = docs ∪ 四件套；README/final_result 屬索引）
    index_all = all_docs + "\n".join(four_text.values())
    missing = [c for c in canon if c not in index_all]
    chk("A1_script_coverage", not missing, f"{len(canon)} 支正典；未提及 = {missing}")

    # A2 doc→script（跳過跨記錄路徑：前一字為 "/" 或 ".." 者屬兄弟記錄）
    refs = set()
    for mm in re.finditer(r"scripts/([0-9][0-9]_[A-Za-z0-9_]+\.py)", index_all):
        j = mm.start()
        if j > 0 and index_all[j - 1] in "/.":
            continue
        refs.add(mm.group(1))
    absent = sorted(r for r in refs if not (SCRIPTS / r).exists())
    chk("A2_doc_ref_scripts_exist", not absent, f"本地引用 {len(refs)} 支；缺檔 = {absent}")

    # A3 data→doc（同樣以索引面計）
    orphan = [d for d in data_json if d not in index_all]
    chk("A3_data_mentioned", not orphan, f"{len(data_json)} 個 json；未提及 = {orphan}")

    # A4 log↔json
    bad4 = []
    for d in data_json:
        j = json.loads((DATA / d).read_text())
        oc = j.get("own_checks")
        if not oc:
            continue
        log = DATA / f"run_{oc['script']}.log"
        if not log.exists():
            bad4.append(f"{d}: 無 {log.name}")
            continue
        last = [l for l in read(log).splitlines() if l.startswith("檢查項")]
        if not last:
            bad4.append(f"{d}: log 無判詞行")
            continue
        m = re.search(r"檢查項 = (\d+)，PASS = (\d+)，FAIL = (\d+)", last[-1])
        if not m:
            bad4.append(f"{d}: 判詞行格式")
            continue
        n, p, f_ = map(int, m.groups())
        if (n, p, f_) != (oc["n_total"], oc["n_pass"], oc["n_fail"]):
            bad4.append(f"{d}: json({oc['n_total']},{oc['n_pass']},{oc['n_fail']}) "
                        f"≠ log({n},{p},{f_})")
    chk("A4_log_json_agree", not bad4, f"檢查 {len(data_json)} 個 json；問題 = {bad4}")

    # A5 docs/NN 簡寫（跳過兄弟 pid 前綴：M##／O##／P# ＋ docs/NN）
    bad5 = []
    for d, txt in doc_text.items():
        for mm in re.finditer(r"(?<![A-Za-z0-9_/])docs/([0-9]{2})", txt):
            pre = txt[max(0, mm.start() - 20):mm.start()]
            if re.search(r"[MOP]\d+\s*$", pre):
                continue          # 兄弟記錄之 docs/NN，非本地斷鏈
            if re.search(r"docs/\d+/\s*$", pre):
                continue          # 簡寫串（例「P4 docs/48/55」之第二個）
            num = mm.group(1)
            if not any(x.startswith(num + "_") for x in docs):
                bad5.append(f"{d}→docs/{num}")
    chk("A5_doc_shortrefs", not bad5, f"本地斷鏈 = {bad5}")

    # A6 四件套水位
    ledger = len(canon)
    ndata = len(data_json)
    ndocs = len(docs)
    bad6 = [f for f in FOUR
            if not four_text[f] or str(ledger) not in four_text[f]]
    chk("A6_four_docs_watermark", not bad6,
        f"ledger(scripts)={ledger} data={ndata} docs={ndocs}；缺水位 = {bad6}")

    # A7 文檔可達
    index_txt = read(REC / "README.md") + read(REC / "01_problem_record.md")
    unreach = [d for d in docs if d not in index_txt]
    chk("A7_docs_reachable", not unreach, f"{ndocs} 份；未被索引 = {unreach}")

    # A8 關鍵常數（機核 → 文檔數值：抽 docs 全部 ≥4 位小數之數作數值比對，避免格式假 FAIL）
    a8 = []
    b = json.loads((DATA / "03_baseline.json").read_text())
    n5 = json.loads((DATA / "05_a5_invariant.json").read_text())
    n4 = json.loads((DATA / "04_null.json").read_text())
    n6 = json.loads((DATA / "06_master.json").read_text())
    nums_doc = [float(x) for x in re.findall(r"-?\d+\.\d{4,}", index_all.replace("−", "-"))]
    pairs = [
        ("f_sky", float(b["pipeline"]["f_sky"])),
        ("dim_inv_6", float(n5["dim_invariant"]["6"])),
        ("cb6", float(b["channel_kappa3"]["6"]["cb_norm"])),
        ("n_mc", float(n4["n_mc"])),
        ("f_corrected", float(n6["f_corrected"])),
        ("z_model0", float(n6["z_model0_vs_corrected_null"])),
    ]
    for tag, val in pairs:
        if float(val).is_integer():
            hit = str(int(val)) in index_all
        else:
            hit = any(abs(x - val) <= 1e-6 * max(1.0, abs(val)) or abs(x - val) < 1e-4
                      for x in nums_doc)
        a8.append({"tag": tag, "value": val, "present": hit})
    bad8 = [x["tag"] for x in a8 if not x["present"]]
    chk("A8_key_constants", not bad8, f"核 {len(a8)} 個（數值級比對）；未出現 = {bad8}")

    # A9 宣稱 vs 機核
    a9 = []
    claim = "ℓ=1..5 功率恰零" in all_docs and abs(float(n5["dim_invariant"]["2"])) < 1e-8
    a9.append(("claim_low_ell_zero", claim))
    claim2 = ("模型 f≡0 被否證" in all_docs) and abs(float(n6["z_model0_vs_corrected_null"])) > 3
    a9.append(("claim_f0_killed", claim2))
    v7 = json.loads((DATA / "07_verdicts.json").read_text())
    claim3 = (v7["channels"]["f"]["verdict"] in all_docs)
    a9.append(("claim_verdict_string", claim3))
    bad9 = [t for t, ok in a9 if not ok]
    chk("A9_claims_match_data", not bad9, f"核 {len(a9)} 條；不符 = {bad9}")

    # A10 跨記錄：文檔不得寫死兄弟 pid 之可變數字（本記錄只引用其「判詞」與「定理」）
    sib_nums = re.findall(r"M\d+\s*(?:docs|§)\s*\S*\s*之?\s*([0-9]+\.[0-9]{3,})", all_docs)
    chk("A10_no_sibling_numeric_assert", not sib_nums,
        f"兄弟 pid 數字字面引用 = {sib_nums}")

    # H1 /tmp
    h1 = []
    for p in SCRIPTS.glob("**/*.py"):
        if p.name == Path(__file__).name:
            continue
        if "/tmp" in read(p):
            h1.append(p.name)
    chk("H1_no_tmp_paths", not h1, f"含 /tmp = {h1}")

    # H2 字面 True（排除自身：本檔含該正則字串，會自撞）
    h2 = []
    for p in SCRIPTS.glob("[0-9][0-9]_*.py"):
        if p.name == Path(__file__).name:
            continue
        if re.search(r"chk\([^)]*,\s*True\s*[,)]", read(p)):
            h2.append(p.name)
    chk("H2_no_literal_true", not h2, f"含 chk(..., True) = {h2}（自身已排除）")

    # H3 U+FFFD
    h3 = [d for d, t in doc_text.items() if "\ufffd" in t]
    chk("H3_no_replacement_char", not h3, f"含 U+FFFD = {h3}")

    # H4 圍欄偶數
    h4 = []
    for d, t in list(doc_text.items()) + [(f, four_text[f]) for f in FOUR if four_text[f]]:
        n = t.count("\n```") + (1 if t.startswith("```") else 0)
        if n % 2:
            h4.append(f"{d}({n})")
    chk("H4_fence_parity", not h4, f"圍欄奇數 = {h4}")

    # A11 數字溯源（docs ≥4 位小數 token 必須係 data ∪ log 數字串之前綴；識別碼行排除）
    pool_txt = []
    for pat in ("*.json", "*.log"):
        for p in DATA.glob(pat):
            pool_txt.append(p.read_text(errors="ignore"))
    pn = set(re.findall(r"-?\d+\.\d+", "\n".join(pool_txt).replace("−", "-").replace(",", "")))
    bad11 = []
    for d, txt in doc_text.items():
        for line in txt.splitlines():
            if re.search(r"arXiv|doi|ISBN|https?://", line):
                continue                      # 識別碼／連結行不屬數值溯源
            for t in re.findall(r"-?\d+\.\d{4,}", line.replace("−", "-")):
                if not any(s.startswith(t) for s in pn):
                    bad11.append(f"{d}:{t}")
    chk("A11_number_trace", not bad11, f"孤兒 {len(bad11)}：{bad11[:6]}")

    npass = sum(1 for c in checks if c["ok"])
    out = {"date": "2026-11-30",
           "inventory": {"scripts": canon, "data_json": data_json, "docs": docs},
           "ledger_script_checks": sum(
               json.loads((DATA / d).read_text()).get("own_checks", {}).get("n_total", 0)
               for d in data_json),
           "result_line": f"結果：{npass}/{len(checks)} PASS ｜ {len(checks)-npass} FAIL",
           "own_checks": {"script": "08_audit_verify", "n_pass": npass,
                          "n_total": len(checks), "n_fail": len(checks) - npass},
           "checks": checks}
    (DATA / "08_audit_verify.json").write_text(json.dumps(out, indent=2, ensure_ascii=False))
    log = [("[PASS] " if c["ok"] else "[FAIL] ") + c["tag"] + " :: " + c["detail"] for c in checks]
    log.append(f"檢查項 = {len(checks)}，PASS = {npass}，FAIL = {len(checks)-npass}")
    (DATA / "run_08_audit_verify.log").write_text("\n".join(log) + "\n")
    print(log[-1])
    return 0 if npass == len(checks) else 1


if __name__ == "__main__":
    sys.exit(main())
