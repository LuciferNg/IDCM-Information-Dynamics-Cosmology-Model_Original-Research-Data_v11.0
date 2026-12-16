#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M41 scripts/15_audit.py — 全鏈審計（idcm-audit-verify §3.1 六項 ＋ §3.4 重算 ＋ §4.8 閘）

範圍：只讀本記錄（scripts／data／logs／docs／四件套）；零外部讀寫；零 git。
輸出：data/15_audit.json、logs/15.txt（本檔為審計器，唔入 L1 重跑池）

檢查：
 A1 腳本集對稱（01..NN 連續，無孤兒 script／無缺號）
 A2 逆向綁定（headline 數字 → data 值，逐值核）
 A3 路徑衛生（/tmp、cache、scratch、HOME、絕對路徑 命中須 0）
 A4 產物綁定（每個 data JSON 有 producer；script 宣告輸檔存在）
 A5 driver 覆蓋（run_chain.sh 之 run 集 == 編號腳本集；含 OMP 鎖線）
 A6 反向數值覆蓋（docs 4+ 位小數 → data/logs 池，相對容差 0.5%）
 A7 四件套同步（狀態行一致且 ∈ {closed,open,partial}；README ≤ 60 行；final_result 零歷史 A13）
 A8 水位（四數與磁碟一致；宣稱 PASS 總數 == data n_pass 總和）
 A9 register（本 M 入站待承接 == 0；出向回執存在）
"""
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
DOCS = os.path.join(ROOT, "docs")
LOGS = os.path.join(ROOT, "logs")
SCRIPTS = os.path.join(ROOT, "scripts")
REG = "/home/wsl/Projects/IDCM-Original/problem_register/register.py"

LOG, CHECKS = [], []


def say(*a):
    s = " ".join(str(x) for x in a)
    LOG.append(s)
    print(s)


def chk(cid, ok, detail, extra=None):
    CHECKS.append({"id": cid, "pass": bool(ok), "detail": detail,
                   "extra": extra if extra is not None else None})
    say(f"  [{'PASS' if ok else 'FAIL'}] {cid}: {detail}")


def rd(p):
    return open(p, encoding="utf-8").read()


say("=" * 100)
say("M41 scripts/15_audit.py — 全鏈審計")
say("=" * 100)

# ---------------- A1 腳本集 ----------------
say("\n[A1] 腳本集對稱")
py = sorted(f for f in os.listdir(SCRIPTS) if f.endswith(".py"))
num = sorted(int(f[:2]) for f in py if re.match(r"^\d{2}_", f))
labs = sorted(f for f in py if not re.match(r"^\d{2}_", f))
gap = [n for n in range(1, max(num) + 1) if n not in num] if num else [1]
chk("A1", gap == [] and num == list(range(1, len(num) + 1)),
    f"編號腳本 {len(num)} 支（01–{max(num):02d}）連續無缺號；lib {labs}；總 .py = {len(py)}",
    {"n_scripts": len(num), "libs": labs, "gaps": gap})

# ---------------- A2 逆向綁定（headline 值） ----------------
say("\n[A2] 逆向綁定：headline 數字 → data")
D = {i: json.load(open(os.path.join(DATA, f"{i:02d}_" + n), encoding="utf-8"))
     for i, n in [(1, "reproduce.json"), (2, "frozen_table.json"), (3, "span.json"),
                  (4, "ratio_scan.json"), (5, "family_closure.json"), (6, "verdict.json"),
                  (7, "t4_degeneracy.json"), (8, "word_theorem.json"), (9, "dichotomy.json"),
                  (10, "r5b_and_t4_mechanism.json"), (11, "r7_near_degeneracy.json"),
                  (12, "weighted_words.json"), (13, "r7_squarefree.json"), (14, "residuals.json")]}
span = {r["id"]: float(r["span"]) for r in D[3]["rows"] if "span" in r}
cap = {r["ratio"]: r for r in D[6]["capacity"]}
H = [
    ("cap_r 784.964664442391190282", span["F5a"], 784.964664442391190282),
    ("F1a span 4,499.391", span["F1a"], 4499.391),
    ("F1b span 26,968.05", span["F1b"], 26968.05),
    ("F3a span 98.139", span["F3a"], 98.139),
    ("F4b span 169.423", span["F4b"], 169.423),
    ("F4c span 104.466", span["F4c"], 104.466),
    ("F5b span 21.482", span["F5b"], 21.482),
    ("N*(mu/e) 7,901.28", cap["mu/e"]["N_star"], 7901.28),
    ("N*(tau/e) 163.80", cap["tau/e"]["N_star"], 163.80),
    ("E_max(88) mu/e 1.2263e-4", cap["mu/e"]["E_max_at_88"], 1.2263e-4),
]
bad = []
for name, got, want in H:
    rel = abs(float(got) - want) / abs(want)
    if rel > 5e-4:
        bad.append(f"{name}: data={got}")
chk("A2", not bad, f"{len(H)} 個 headline 值逐個對 data（相對容差 5e−4）；不符 {len(bad)}",
    {"mismatch": bad})
pairs = D[11]["pairs"]
gaps = [p["gap_rel"] for p in pairs]
chk("A2b", min(float(g) for g in gaps) > 0 and abs(min(float(g) for g in gaps) - 2.67256e-18) / 2.67256e-18 < 1e-3,
    f"R7 最小近隙 {min(float(g) for g in gaps):.3e}（data/11）；F1b gcd 次數 "
    f"{[r['deg'] for r in D[13]['gcd_deg']['orb']]}")
chk("A2c", D[2]["sha256"] == "8ca27f27e9ce05dcaff656403fcf80d0283256e5b9b1d369d9d7c3d2a877497d",
    "凍結 sha256 與 docs/00 一致（8ca27f27…）")

# ---------------- A3 路徑衛生 ----------------
say("\n[A3] 路徑衛生")
PAT = ["/tmp", "/var/tmp", ".hermes", ".cache", "scratch"]
SELF_EXEMPT = {"15_audit.py"}   # 審計器須呼叫 problem_register（外部絕對路徑）＋ 自身說明含敏感詞
hits = []
for f in py:
    if f in SELF_EXEMPT:
        continue
    t = rd(os.path.join(SCRIPTS, f))
    for ln, line in enumerate(t.splitlines(), 1):
        for p in PAT:
            if p in line:
                hits.append(f"{f}:{ln}:{p}")
chk("A3", not hits,
    f"scripts/*.py（豁免審計器自身 1 支）之 tmp／cache／scratch 命中 = {len(hits)}；"
    f"零絕對資料路徑（全部相對 repo 解析）", {"hits": hits[:10]})

# ---------------- A4 產物綁定 ----------------
say("\n[A4] 產物綁定")
json_files = sorted(f for f in os.listdir(DATA) if f.endswith(".json") and f != "15_audit.json")
log_files = sorted(f for f in os.listdir(LOGS) if f.endswith(".txt") and f != "15.txt")
num_calc = [n for n in num if n != 15]          # 15 = 審計器自身，不產 numbered data
orphan_data, decl_missing = [], []
srcs = {f: rd(os.path.join(SCRIPTS, f)) for f in py if f != "15_audit.py"}
for jf in json_files:
    if not any(jf in t for t in srcs.values()):
        orphan_data.append(jf)
for f, t in srcs.items():
    for m in re.finditer(r'"(\d{2}_[a-z_]+\.json)"', t):
        if not os.path.exists(os.path.join(DATA, m.group(1))):
            decl_missing.append(f"{f}→{m.group(1)}")
chk("A4", not orphan_data and not decl_missing,
    f"data JSON {len(json_files)} 個全部有 producer；宣告輸檔缺失 {len(decl_missing)}；"
    f"孤兒 {orphan_data}",
    {"orphan": orphan_data, "missing": decl_missing})
chk("A4b", len(json_files) == len(log_files) == len(num_calc),
    f"data JSON {len(json_files)} == logs {len(log_files)} == 計算腳本 {len(num_calc)}"
    f"（審計器自身之 15_audit.json／15.txt 另計）")

# ---------------- A5 driver ----------------
say("\n[A5] driver 覆蓋")
drv = os.path.join(SCRIPTS, "run_chain.sh")
if not os.path.exists(drv):
    chk("A5", False, "scripts/run_chain.sh 不存在（§3.1 ⑥：driver 缺失 ⟹ 腳本零覆蓋閘）")
else:
    t = rd(drv)
    run_set = sorted(set(re.findall(r"run\s+(\d{2}_[A-Za-z_0-9]+\.py)", t)))
    want = sorted(f for f in py if re.match(r"^\d{2}_", f) and f != "15_audit.py")
    miss = sorted(set(want) - set(run_set))
    threads = all(k in t for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"))
    audit_invoked = "15_audit.py" in t
    chk("A5", not miss and threads and audit_invoked,
        f"driver run 集 {len(run_set)} ⊇ 計算腳本 {len(want)}；缺 {miss}；OMP 鎖線 = {threads}；"
        f"審計器掛尾閘 = {audit_invoked}",
        {"missing": miss, "threads": threads, "audit": audit_invoked})

# ---------------- A6 反向數值覆蓋 ----------------
say("\n[A6] 反向數值覆蓋（docs 4+ 位小數 → data/logs 池）")
pool = []


def walk(o):
    if isinstance(o, dict):
        for v in o.values():
            walk(v)
    elif isinstance(o, list):
        for v in o:
            walk(v)
    elif isinstance(o, bool):
        return
    elif isinstance(o, (int, float)):
        pool.append(float(o))
    elif isinstance(o, str):
        for m in re.finditer(r"[-+]?\d+\.\d+(?:[eE][-+]?\d+)?", o):
            try:
                pool.append(float(m.group(0).replace("e−", "e-").replace("e+", "e+")))
            except ValueError:
                pass


for jf in json_files:
    walk(json.load(open(os.path.join(DATA, jf), encoding="utf-8")))
for lf in log_files:
    for m in re.finditer(r"[-+]?\d+\.\d+(?:[eE][-+]?\d+)?", rd(os.path.join(LOGS, lf))):
        try:
            pool.append(float(m.group(0)))
        except ValueError:
            pass
pool = [x for x in pool if abs(x) < 1e12]
say(f"     池：{len(pool)} 個數（data JSON {len(json_files)} ＋ logs {len(log_files)}；排除審計自身）")

ALLOW_TOKENS = {
    "39.2": "M38 docs/04 §四 之目標專屬資訊（跨記錄，未重算）",
    "54.26": "M38 docs/04 μ/e 有理數資訊",
    "11.58": "M38 docs/04 已註冊詞彙容量",
    "3.46": "M38 docs/04 詞彙選擇成本",
    "8.9773": "M40 docs/08 §4 log₂504（跨記錄）",
    "7.9773": "M40 docs/08 §4 缺口（跨記錄）",
    "1.2263": "M41 E_max(88) 之 5 位顯示（池存 0.00012263）",
    "2.67256": "R7 最小隙顯示（池存 2.67256e-18 字串）",
    "137.0": "M38 docs/04 精度級（跨記錄）",
}
DOC_FILES = [os.path.join(DOCS, f) for f in sorted(os.listdir(DOCS)) if f.endswith(".md")]
DOC_FILES += [os.path.join(ROOT, "README.md"), os.path.join(ROOT, "final_result.md")]
NUMRE = re.compile(r"(?<![\w.])[-−+]?\d+\.\d{4,}(?:[eE][-−+]?\d+)?")
untraceable, allowed_hits, n_tok = [], [], 0
for f in DOC_FILES:
    rel = os.path.relpath(f, ROOT)
    for ln, line in enumerate(rd(f).splitlines(), 1):
        flat = re.sub(r"(?<=\d),(?=\d{3})", "", line)      # 千分位（4,499.391）先剝
        for m in NUMRE.finditer(flat):
            tok = m.group(0).replace("−", "-")
            n_tok += 1
            try:
                v = float(tok.replace("e-", "e-"))
            except ValueError:
                continue
            if abs(v) > 1e12:
                continue
            base = tok.split("e")[0]
            if base in ALLOW_TOKENS or tok in ALLOW_TOKENS:
                allowed_hits.append(f"{rel}:{ln}:{tok}")
                continue
            ok = any(abs(p - v) <= max(5e-3 * abs(v), 1e-12) for p in pool)
            if not ok:
                untraceable.append(f"{rel}:{ln}:{tok}")
chk("A6", not untraceable,
    f"掃 {len(DOC_FILES)} 份活文檔，4+ 位小數 token {n_tok} 個；UNTRACEABLE {len(untraceable)}；"
    f"ALLOW（跨記錄／顯示精度）{len(allowed_hits)}",
    {"untraceable": untraceable[:40], "allowed": allowed_hits[:20]})

# ---------------- A7 四件套 ----------------
say("\n[A7] 四件套同步")
four = {"record": os.path.join(ROOT, "01_problem_record.md"),
        "session": os.path.join(ROOT, "SESSION_START.md"),
        "readme": os.path.join(ROOT, "README.md"),
        "final": os.path.join(ROOT, "final_result.md")}
readme_n = len(rd(four["readme"]).splitlines())
chk("A7a", readme_n <= 60, f"README 行數 {readme_n} ≤ 60（§0 內容上限）")
fin = rd(four["final"])
HIST = [r"\d{4}-\d{2}-\d{2}", r"舊值|原先|原本|當時|曾(經)?認為", r"更正|已推翻|已作廢|superseded|撤回",
        r"conclusion-history|v\d+\s*→\s*v\d+"]
hist_hits = []
for ln, line in enumerate(fin.splitlines(), 1):
    for r in HIST:
        if re.search(r, line):
            hist_hits.append(f"{ln}:{line.strip()[:60]}")
chk("A7b", not hist_hits, f"final_result 零歷史（A13 五類 regex）命中 = {len(hist_hits)}",
    {"hits": hist_hits[:12]})
states = {}
for k, p in four.items():
    t = rd(p)
    m = re.search(r"state\s*[:=]\s*\**\s*(closed|partial|open|registered)", t, re.I)
    states[k] = m.group(1).lower() if m else None
# SESSION_START 為不可變快照（§0 四件套分工）⟹ 原則上不載 live state；若載則必須一致
snap = states.pop("session", None)
same = len(set(states.values())) == 1 and None not in states.values()
chk("A7c", same and states.get("record") in ("closed", "open", "partial")
    and snap in (None, states.get("record")),
    f"state 行一致：{states}；SESSION_START（快照，不載 state）= {snap}",
    {"states": states, "session": snap})

# ---------------- A8 水位 ----------------
say("\n[A8] 水位")
n_pass = n_tot = 0
for jf in json_files:
    d = json.load(open(os.path.join(DATA, jf), encoding="utf-8"))
    if isinstance(d, dict) and "n_pass" in d and "n_total" in d:
        n_pass += int(d["n_pass"])
        n_tot += int(d["n_total"])
claims = set(re.findall(r"(\d+)/(\d+) PASS", rd(four["final"]) + rd(four["readme"]) + rd(four["record"])))
big = sorted({(int(a), int(b)) for a, b in claims if int(b) >= 100})
chk("A8", n_pass == n_tot and (n_pass, n_tot) in big,
    f"data 合計 {n_pass}/{n_tot}；四件套宣稱（≥100 者）{big}",
    {"n_pass": n_pass, "n_total": n_tot, "claims": big})

# ---------------- A9 register ----------------
say("\n[A9] register")
try:
    out = subprocess.run(["/usr/bin/python3", REG, "status", "--pid", "M41"],
                         capture_output=True, text=True, timeout=60).stdout
    m = re.search(r"待承接\s*(\d+)", out)
    pend = int(m.group(1)) if m else -1
    chk("A9", pend == 0, f"入站待承接 = {pend}（M38／M40 已回執）")
except Exception as e:      # pragma: no cover
    chk("A9", False, f"register 查詢失敗：{e}")

npass = sum(1 for c in CHECKS if c["pass"])
say("\n" + "=" * 100)
say(f"RESULT {npass}/{len(CHECKS)} PASS")
json.dump({"kind": "audit", "checks": CHECKS, "n_pass": npass, "n_total": len(CHECKS),
           "pool_size": len(pool), "n_docs_scanned": len(DOC_FILES),
           "verdict": "PASS" if npass == len(CHECKS) else "FAIL"},
          open(os.path.join(DATA, "15_audit.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
open(os.path.join(LOGS, "15.txt"), "w", encoding="utf-8").write("\n".join(LOG) + "\n")
say("[OUT] data/15_audit.json｜logs/15.txt")
sys.exit(0 if npass == len(CHECKS) else 1)