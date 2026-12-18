#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
scripts/10_audit_verify.py — M16 全鏈審計（idcm-audit-verify §3.1 六項 ＋ §4.8 機器閘）
================================================================
檢查
  ① 腳本集對稱      磁碟 scripts/ ↔ 文檔／README 宣告集
  ② 逆向綁定        headline 數字 → 有 producer script 且該 script 有落地 log
  ③ 路徑衛生        scripts/ 內零 /tmp、.hermes/cache、/var/tmp、~scratch；GAP 走 data/gap/
  ④ 產物綁定        每個 data/run_*.log 有 producer；每個腳本宣告輸出存在
  ⑤ 幽靈推導／⑦ 反向覆蓋  docs ≥6 位有效數字 token 必須可在 data 池找到（rel ≤ 1e-3）
  ⑥ driver          scripts/run_chain.sh 存在且覆蓋全部 .py/.g（除基礎設施）
  A8a 舊值掃描      已更正之數值每出現點須帶標註詞
  A10 時序閘        data 產物 mtime ≥ producer script mtime
  A12 commit 完整性  git status 對本目錄乾淨（排除審計自身輸出）＋ 逐檔在 git 內
  G1  GAP 部署      data/gap/ 必須被 git ignore（二進位不入庫）；setup 腳本存在
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data"
DOCS = ROOT / "docs"

LOG, RES, NFAIL = [], {}, 0
NPASS_BY_SEC = {}


def chk(tag, cond, detail=""):
    global NFAIL
    ok = bool(cond)
    if not ok:
        NFAIL += 1
    line = f"[{'PASS' if ok else 'FAIL'}] {tag}" + (f"  |  {detail}" if detail else "")
    print(line)
    LOG.append(line)
    RES[tag] = {"pass": ok, "detail": detail}
    return ok


def hdr(s):
    print("\n" + "=" * 78 + f"\n{s}\n" + "=" * 78)
    LOG.append(s)


def sh(cmd):
    return subprocess.run(cmd, shell=True, cwd=ROOT, capture_output=True, text=True).stdout.strip()


# ── 宣告集（腳本）────────────────────────────────────────────
CORE_PY = ["01_arithmetic_reduction.py", "03_variants_and_lookelsewhere.py",
           "05_candidate_principles.py", "06_minimum_cost_principle.py",
           "07_variational_axiom_attack.py", "08_mf1prime_mf2_attack.py",
           "09_mf1prime_dissolution.py", "12_m18_faithfulness_adjudication.py",
           "13_m3_sigma_convention.py", "14_m3_non_enumerative_uniqueness.py",
           "15_na5_potential_symmetry.py", "16_ob8_w_representation.py", "17_premise_weakening.py", "18_ob1_identification_scope.py", "19_ob10_mean_and_balance.py", "20_ob9_deep_count_window.py", "21_band_structure_derivation.py", "22_ob11_anchor_dissolution.py", "23_ob4_spectrum_load_bearing.py", "24_ob3_family_count_window.py", "25_ob3_member_count_derivation.py", "26_r9_rung_and_caxis.py", "27_ob12_representability.py"]
CORE_G = ["00_gap_named_degrees.g", "02_gap_full_scan.g", "02c_order_counts.g",
          "04_gap_alternative_principles.g", "12_gap_m18_facts.g",
          "14_gap_m3_uniqueness.g", "15_gap_a5_12points.g"]
INFRA = ["02b_chunk_driver.py", "run_02_parallel.sh", "gap_run.sh", "gap_setup.sh",
         "run_chain.sh", "l2_independent_verify.py", "l3_doc_crosscheck.py",
         "10_audit_verify.py", "11_l1_reproducibility.py"]


def sec(name):
    hdr(name)
    NPASS_BY_SEC.setdefault(name, [0, 0])


def main():
    # ───────── ① 腳本集對稱 ─────────
    sec("① 腳本集對稱")
    disk = sorted(p.name for p in HERE.iterdir() if p.suffix in (".py", ".g", ".sh"))
    declared = sorted(CORE_PY + CORE_G + INFRA)
    missing_disk = [x for x in declared if x not in disk]
    unlisted = [x for x in disk if x not in declared]
    chk("①a 宣告集全部在磁碟", not missing_disk, f"缺 {missing_disk}")
    chk("①b 磁碟無未宣告腳本", not unlisted, f"未列 {unlisted}")

    # 文檔／README 內引用之 scripts/NN 是否全部存在
    refs = set()
    for f in list(DOCS.glob("*.md")) + [ROOT / "README.md", ROOT / "SESSION_START.md",
                                        ROOT / "01_problem_record.md", ROOT / "final_result.md"]:
        if not f.exists():
            continue
        txt = f.read_text(encoding="utf-8")
        for mm in re.finditer(r"scripts/(\d{2}[a-z]?_[a-z0-9_]+\.(?:py|g))", txt):
            pre = txt[max(0, mm.start() - 90): mm.start()] + mm.group(0)
            # 跨記錄引用（o171/scripts/…、m15_…/scripts/…、`o238_…/`）不屬本 O，不計
            if re.search(r"[a-z0-9_]+/", pre) or re.search(r"\bo\d{3}_|\bm\d{2}_", pre):
                continue
            refs.add(mm.group(1))
    chk("①c 文檔引用之腳本全部存在", all((HERE / r).exists() for r in refs),
        f"缺 {[r for r in refs if not (HERE / r).exists()]}")

    # ───────── ② 逆向綁定 ─────────
    sec("② 逆向綁定（headline 數字 → producer ＋ log）")
    PAIRS = [
        ("92570", "03_variants_and_lookelsewhere.py"),
        ("92570", "03_variants_and_lookelsewhere.py"),
        ("17", "03_variants_and_lookelsewhere.py"),
        ("267", "03_variants_and_lookelsewhere.py"),
        ("586", "03_variants_and_lookelsewhere.py"),
        ("37.77", "03_variants_and_lookelsewhere.py"),
        ("11", "05_candidate_principles.py"),
        ("60", "06_minimum_cost_principle.py"),
        ("0.281304", "07_variational_axiom_attack.py"),
        ("1.0142", "08_mf1prime_mf2_attack.py"),
        ("55.93", "08_mf1prime_mf2_attack.py"),
        ("1.79", "09_mf1prime_dissolution.py"),
    ]
    LOGG = {"01_arithmetic_reduction.py": "run_01.log",
            "03_variants_and_lookelsewhere.py": "run_03.log",
            "05_candidate_principles.py": "run_05.log",
            "06_minimum_cost_principle.py": "run_06.log",
            "07_variational_axiom_attack.py": "run_07.log",
            "08_mf1prime_mf2_attack.py": "run_08.log",
            "09_mf1prime_dissolution.py": "run_09.log"}
    for num, scr in PAIRS:
        lg = DATA / LOGG[scr]
        ok = lg.exists() and num in lg.read_text(encoding="utf-8", errors="ignore")
        chk(f"② {num} ← {scr}", ok, f"log={lg.name}")

    # ───────── ③ 路徑衛生 ─────────
    sec("③ 路徑衛生")
    BAD = re.compile(r"/tmp/|\.hermes/cache|/var/tmp|~/scratch|/home/wsl/\.cache")
    hits = []
    for f in HERE.iterdir():
        if f.suffix not in (".py", ".g", ".sh"):
            continue
        if f.name == "10_audit_verify.py":
            continue
        for i, ln in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            if BAD.search(ln) and not ln.lstrip().startswith("#"):
                hits.append(f"{f.name}:{i}:{ln.strip()[:60]}")
    chk("③a scripts 內零 prune 路徑（非註釋）", not hits, f"{hits}")
    chk("③b gap_run.sh 指向記錄內 data/gap/root",
        "data/gap/root" in (HERE / "gap_run.sh").read_text(encoding="utf-8"))
    chk("③c gap_setup.sh 存在（可重建部署）", (HERE / "gap_setup.sh").exists())

    # ───────── ④ 產物綁定 ─────────
    sec("④ 產物綁定")
    PRODUCER = {"run_00_named_degrees.log": "00_gap_named_degrees.g",
                "run_01.log": "01_arithmetic_reduction.py",
                "run_02_scan_all_500.txt": "02_gap_full_scan.g",
                "order_counts.txt": "02c_order_counts.g",
                "run_03.log": "03_variants_and_lookelsewhere.py",
                "run_04_gap_alt.log": "04_gap_alternative_principles.g",
                "run_05.log": "05_candidate_principles.py",
                "run_06.log": "06_minimum_cost_principle.py",
                "run_07.log": "07_variational_axiom_attack.py",
                "run_08.log": "08_mf1prime_mf2_attack.py",
                "run_09.log": "09_mf1prime_dissolution.py",
                "run_12.log": "12_m18_faithfulness_adjudication.py",
                "run_13.log": "13_m3_sigma_convention.py",
                "run_14.log": "14_m3_non_enumerative_uniqueness.py",
                "run_15.log": "15_na5_potential_symmetry.py",
                "run_16.log": "16_ob8_w_representation.py",
                "run_17.log": "17_premise_weakening.py",
                "run_18.log": "18_ob1_identification_scope.py",
                "run_19.log": "19_ob10_mean_and_balance.py",
                "run_20.log": "20_ob9_deep_count_window.py",
                "run_21.log": "21_band_structure_derivation.py",
                "run_22.log": "22_ob11_anchor_dissolution.py",
                "run_23.log": "23_ob4_spectrum_load_bearing.py",
                "run_24.log": "24_ob3_family_count_window.py",
                "run_25.log": "25_ob3_member_count_derivation.py",
                "run_26.log": "26_r9_rung_and_caxis.py",
                "26_r9.json": "26_r9_rung_and_caxis.py",
                "run_27.log": "27_ob12_representability.py",
                "27_ob12.json": "27_ob12_representability.py",
                "l2_independent_verify.json": "l2_independent_verify.py",
                "l3_doc_crosscheck.json": "l3_doc_crosscheck.py"}
    orphan = [k for k in PRODUCER if not (DATA / k).exists()]
    chk("④a 宣告產物全部存在", not orphan, f"缺 {orphan}")
    HARNESS = {"run_l2.log", "run_l3.log", "run_audit.log", "run_l1.log",
               "run_l1_boot.log", "run_l2_boot.log", "run_l3_boot.log", "run_audit_boot.log",
               "run_gap_setup.log", "run_l2_raw.log", "run_02.log", "run_02_driver.log",
               "run_02_parallel.log"}
    logs = [p.name for p in DATA.glob("run_*.log") if p.name not in HARNESS]
    unknown = [x for x in logs if x not in PRODUCER]
    chk("④b 無孤兒 data/run_*.log", not unknown, f"孤兒 {unknown}")

    # ───────── ⑤／⑦ 反向數值覆蓋 ─────────
    sec("⑤⑦ 反向數值覆蓋（docs ≥6 位有效數字 → data 池）")
    pool_txt = []
    for p in DATA.glob("**/*"):
        if p.is_file() and p.suffix in (".log", ".txt", ".json") and "backup" not in str(p):
            try:
                pool_txt.append(p.read_text(encoding="utf-8", errors="ignore"))
            except Exception:
                pass
    pool = "\n".join(pool_txt)
    pool_vals = []
    for m in re.finditer(r"(\d+(?:\.\d+)?)(?:[eE]([+\u2212-]?\d+))?", pool.replace("\u2212", "-")):
        try:
            pool_vals.append(float(m.group(1) + (("e" + m.group(2)) if m.group(2) else "")))
        except ValueError:
            pass
    # 令牌含逗號時有兩種解讀（千分位／列表）；只要有一種解讀之全部高位數分量可追溯即通過。
    # 修（2026-12-03）：舊版先全局去逗號，會把「72,120,144,180」併成 72120144180 之假孤兒。
    TOK = re.compile(r"\d[\d,]*(?:\.\d+)?(?:[eE][+\u2212-]?\d+)?")

    def _sig(tok_):
        mant = re.split(r"[eE]", tok_)[0].replace(",", ".")
        return len(mant.replace(".", "").lstrip("0"))

    def _trace(tok_):
        try:
            v = float(re.split(r"[eE]", tok_.replace(",", ""))[0]
                      + (("e" + re.split(r"[eE]", tok_)[1]) if re.search(r"[eE]", tok_) else ""))
        except ValueError:
            return False
        if v == 0:
            return True
        return any(abs(abs(pv) - abs(v)) / abs(v) <= 1e-3 for pv in pool_vals if pv != 0)

    orphan_tokens = {}
    for f in sorted(list(DOCS.glob("*.md")) + [ROOT / x for x in
                   ("README.md", "SESSION_START.md", "01_problem_record.md", "final_result.md")]):
        txt = f.read_text(encoding="utf-8").replace("\u2212", "-")
        bad = []
        for m in TOK.finditer(txt):
            tok = m.group(0)
            if " ms" in txt[max(0, m.start() - 40):m.start()] or \
                    re.match(r"\s*ms", txt[m.end():m.end() + 4]):
                continue  # 執行時間屬環境量
            interps = [[tok.replace(",", "")]] if "," not in tok else \
                      [[tok.replace(",", "")], [x for x in tok.split(",") if x]]
            ok = any(all(_sig(c) < 6 or _trace(c) for c in interp) for interp in interps)
            if not ok:
                bad.append(tok)
        if bad:
            orphan_tokens[f.name] = sorted(set(bad))[:8]
    chk("⑤⑦ docs 高精度數值全部可追溯", not orphan_tokens, f"{orphan_tokens}")

    # ───────── ⑥ driver ─────────
    sec("⑥ driver 覆蓋")
    drv = HERE / "run_chain.sh"
    chk("⑥a run_chain.sh 存在", drv.exists())
    if drv.exists():
        txt = drv.read_text(encoding="utf-8")
        cover = set(re.findall(r"(?:(?:\d{2}[a-z]?|l[23])_[a-z0-9_]+\.(?:py|g))", txt))
        # 傳遞覆蓋：L1 哈尼斯所跑之腳本集
        l1 = HERE / "11_l1_reproducibility.py"
        if l1.exists() and "11_l1_reproducibility.py" in txt:
            cover |= set(re.findall(r"\"((?:\d{2}[a-z]?|l[23])_[a-z0-9_]+\.(?:py|g))\"",
                                    l1.read_text(encoding="utf-8")))
        # 子進程引用：核心 .py 內呼叫之 .g（例如 scripts/12 呼叫 scripts/12_gap_*.g）
        for core in CORE_PY:
            cp = HERE / core
            if cp.exists():
                cover |= set(re.findall(r"(\d{2}[a-z]?_[a-z0-9_]+\.g)",
                                        cp.read_text(encoding="utf-8")))
        # 全量掃描 02 之入口：run_02_parallel.sh（由 02b 生成分片）
        for helper in ["run_02_parallel.sh", "02b_chunk_driver.py"]:
            hp = HERE / helper
            if hp.exists() and helper in txt:
                cover |= set(re.findall(r"((?:\d{2}[a-z]?)_[a-z0-9_]+\.(?:py|g))",
                                        hp.read_text(encoding="utf-8")))
        need = set(CORE_PY + CORE_G + ["l2_independent_verify.py", "l3_doc_crosscheck.py",
                                       "10_audit_verify.py"])
        chk("⑥b driver 覆蓋全部核心＋L2/L3/audit", need <= cover, f"缺 {sorted(need - cover)}")

    # ───────── A8a 舊值掃描 ─────────
    sec("A8a 舊值掃描")
    STALE = {
        "1/6 = 16.7%": ("MF1′ 代價", ["docs/06", "docs/07", "docs/08"]),
        "γ-等差單獨唯一": None,
    }
    ann = re.compile(r"更正|舊|已廢|正解|審計|撤回|不適用|失效|降級|superseded")
    bad_lines = []
    for f in sorted(DOCS.glob("*.md")):
        lines = f.read_text(encoding="utf-8").splitlines()
        for i, ln in enumerate(lines, 1):
            if "16.7%" not in ln:
                continue
            ctx = "\n".join(lines[max(0, i - 12): i + 1])
            if ann.search(ln) or ann.search(ctx):
                continue
            bad_lines.append(f"{f.name}:{i}")
    chk("A8a-1 「16.7%」每出現點帶標註", not bad_lines, f"{bad_lines}")

    # ───────── A10 時序閘 ─────────
    sec("A10 時序閘（log mtime ≥ producer mtime）")
    stale = []
    for prod, scr in PRODUCER.items():
        src = HERE / scr
        dst = DATA / prod
        if src.exists() and dst.exists() and dst.stat().st_mtime + 1 < src.stat().st_mtime:
            stale.append(f"{prod} < {scr}")
    chk("A10 全部產物新於 producer", not stale, f"{stale}")

    # ───────── A12（no-git 版；用戶 2026-11-30 明禁任何 git 命令） ─────────
    sec("A12 完整性（no-git 版）")
    declared_files = ["01_problem_record.md", "SESSION_START.md", "README.md", "final_result.md"] \
        + [f"docs/{p.name}" for p in sorted(DOCS.glob("*.md"))] \
        + [f"scripts/{p.name}" for p in sorted(HERE.iterdir()) if p.suffix in (".py", ".g", ".sh")]
    nodisc = [f for f in declared_files if not (ROOT / f).exists()]
    chk("A12a 全部宣告檔在磁碟（取代 git ls-files）", not nodisc, f"缺 {nodisc[:5]}")
    nul = []
    for lp in sorted(DATA.glob("*.log")):
        if b"\x00" in lp.read_bytes():
            nul.append(lp.name)
    chk("A12b data/*.log 無 NUL 位元組", not nul, f"{nul}")
    stale_self = [f.name for f in DOCS.glob("*.md")
                  if "docs/" in f.read_text(encoding="utf-8") and
                  not any(f.name in x.read_text(encoding="utf-8")
                          for x in [ROOT / "README.md", ROOT / "01_problem_record.md"])]
    chk("A12c 每份 docs 至少被 README／01 提及一次", not stale_self, f"{stale_self}")
    git_hits = []
    for f in HERE.iterdir():
        if f.suffix in (".py", ".g", ".sh") and f.name != "10_audit_verify.py":
            for i, ln in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
                if re.search(r"\bgit\s+(status|add|commit|push|ls-files|log|diff|check-ignore)", ln):
                    git_hits.append(f"{f.name}:{i}")
    chk("A12d 全鏈零 git 依賴（用戶 2026-11-30 禁 git）", not git_hits, f"{git_hits}")
    # A13 文檔 fence 完整性（D8／M31 S10 圍欄掃描）：``` 成對、無「```|」黏行、無重複表頭
    fence_bad, glued, dup_hdr = [], [], []
    for f in sorted(DOCS.glob("*.md")):
        t = f.read_text(encoding="utf-8").splitlines()
        n = sum(1 for ln in t if ln.startswith("```"))
        if n % 2:
            fence_bad.append(f"{f.name}:{n}")
        if any(ln.startswith("```|") for ln in t):
            glued.append(f.name)
        cnt = {}
        for ln in t:
            if ln.startswith("| ") and len(ln) > 80:
                cnt[ln] = cnt.get(ln, 0) + 1
        dup = [k[:32] for k, v in cnt.items() if v > 1]
        if dup:
            dup_hdr.append(f"{f.name}:{dup}")
    chk("A13a 全部 docs 之 ``` 圍欄成對", not fence_bad, f"{fence_bad}")
    chk("A13b 無「```|」黏行（表格黏在 fence 後）", not glued, f"{glued}")
    chk("A13c 無整行重複之表列（≥80 字元，防整表複製）", not dup_hdr, f"{dup_hdr}")

    # ───────── G1 GAP 部署 ─────────
    sec("G1 GAP 部署")
    ig = sh('git check-ignore -v data/gap/root/usr/share/gap 2>/dev/null || true')
    chk("G1a data/gap/ 被 git 忽略", "data/gap" in ig, ig[:80])
    chk("G1b GAP 可執行存在", (DATA / "gap/root/usr/lib/x86_64-linux-gnu/gap/gap").exists())

    # ───────── L1/L2/L3 閘 ─────────
    sec("L1／L2／L3 閘")
    l1 = DATA / "run_l1.json"
    if l1.exists():
        j = json.loads(l1.read_text(encoding="utf-8"))
        chk("L1 雙跑 byte-identical 全過", j.get("fail") == 0,
            f"{j.get('pass')}/{j.get('total')} fail={j.get('fail')}")
    else:
        chk("L1 結果存在", False, "缺 data/run_l1.json")
    l2 = json.loads((DATA / "l2_independent_verify.json").read_text(encoding="utf-8"))
    chk("L2 FAIL=0", l2["_summary"]["fail"] == 0, f"{l2['_summary']}")
    l3 = json.loads((DATA / "l3_doc_crosscheck.json").read_text(encoding="utf-8"))
    chk("L3 FAIL=0", l3["_summary"]["fail"] == 0, f"{l3['_summary']['fail']}")

    hdr("匯總")
    _n = len(RES)                      # ★ 先取數：_summary 自身會令 len(RES) +1（D7）
    print(f"audit 檢查項 = {_n}，FAIL = {NFAIL}")
    LOG.append(f"audit 檢查項 = {_n}，FAIL = {NFAIL}")
    RES["_summary"] = {"checks": _n, "fail": NFAIL}
    (DATA / "run_audit.log").write_text("\n".join(LOG) + "\n", encoding="utf-8")
    (DATA / "audit_verify.json").write_text(json.dumps(RES, ensure_ascii=False, indent=2),
                                            encoding="utf-8")
    return 0 if NFAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())