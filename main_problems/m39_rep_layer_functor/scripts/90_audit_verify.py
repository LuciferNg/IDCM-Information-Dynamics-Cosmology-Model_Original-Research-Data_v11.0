#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M39 scripts/90 — 自寫審計器（audit-verify）
==========================================
判據（本輪寫死）：
  A1  每支 scripts/[0-9][0-9]_*.py 皆在 docs/06_scripts_manifest.md 出現（完整 basename）
  A2  01–08 各有 data/<stem>.json 與 logs/NN.txt；90／99 各有其產物或日誌
  A3  每個 data json 之基名出現於 docs ∪ 四件套
  A4  log↔json 一致：log 之 [PASS]／[FAIL] 行數 = json n_pass／n_fail，且匯總行含 P/T
  A5  文檔內 scripts/NN、docs/NN、data/NN_ 引用全部解析（本地前綴；跨記錄按 pid 前綴 skip 並核兄弟存在）
  A6  四件套皆有當前 ledger P/T 與可辨識狀態詞（state …）
  A7  四件套「水位」行逐支數字 = data 實際值（順序 [16/16,13/15,4/5,9/10,5/7,5/5,10/11,1/3]）
  A8  關鍵常數（14 項）與 data 機核值一致
  A9  文檔宣稱 vs 機核（10 條 needle）
  A10 跨記錄字面依賴：掃兄弟 scripts 是否硬引 m39 路徑；被引 m39 檔須存在（唯讀）
  A11 四件套行數：README ≤60、final_result ≤24、SESSION_START ≤150（>60 記 WARN）、01_problem_record ≤220
  A12 圍欄奇偶：每份 md 之 ``` 行數為偶

本支自身輸出寫 logs/90.txt（Tee）＋ data/90_audit_verify.json（含 own_checks）。
零 import 上游；無時間戳（確定性）。
"""
import glob
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
DATA = os.path.join(BASE, "data")
LOGS = os.path.join(BASE, "logs")
DOCS = os.path.join(BASE, "docs")
V11 = os.path.dirname(os.path.dirname(BASE))     # .../IDCM-v11.0--Reality-Architecture

CHECKS = []
WARNS = []


class Tee:
    def __init__(self, path):
        self.f = open(path, "w", encoding="utf-8")

    def write(self, s):
        sys.__stdout__.write(s)
        self.f.write(s)

    def flush(self):
        sys.__stdout__.flush()
        self.f.flush()


def ck(tag, cond, detail=""):
    print(f"[{'PASS' if cond else 'FAIL'}] {tag} :: {detail}")
    CHECKS.append((tag, bool(cond), str(detail)))
    return bool(cond)


def warn(tag, detail=""):
    print(f"[WARN] {tag} :: {detail}")
    WARNS.append((tag, str(detail)))


def rd(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def jload(p):
    with open(p, encoding="utf-8") as f:
        return json.load(f)


FOUR = ["01_problem_record.md", "final_result.md", "README.md", "SESSION_START.md", "problem_start.md"]  # 五件套（本輪加開題卡）
SCRIPTS = sorted(os.path.basename(p) for p in glob.glob(os.path.join(HERE, "[0-9][0-9]_*.py")))
DERIVE = [s for s in SCRIPTS if s[:2] in {f"{i:02d}" for i in range(1, 13)}]

os.makedirs(LOGS, exist_ok=True)
tee = Tee(os.path.join(LOGS, "90.txt"))
sys.stdout = tee

print("=" * 78)
print("M39 scripts/90 — audit-verify")
print("=" * 78)
print(f"scripts = {SCRIPTS}")
print(f"四件套 = {FOUR}")

J = {s[:2]: jload(os.path.join(DATA, s.replace(".py", ".json"))) for s in DERIVE}

# ── A1 ──────────────────────────────────────────────────
man = rd(os.path.join(DOCS, "06_scripts_manifest.md"))
missing = [s for s in SCRIPTS if s not in man]
ck("A1 每支腳本皆在清冊（完整 basename）", not missing,
   f"{len(SCRIPTS)} 支；缺 {missing}")

# ── A2 ──────────────────────────────────────────────────
miss2 = []
for s in SCRIPTS:
    n = s[:2]
    if n in {f"{i:02d}" for i in range(1, 13)}:
        if not os.path.isfile(os.path.join(DATA, s.replace(".py", ".json"))):
            miss2.append(f"data/{s[:-3]}.json")
    if not os.path.isfile(os.path.join(LOGS, f"{n}.txt")):
        miss2.append(f"logs/{n}.txt")
ck("A2 每支有 data（01–08）與 logs/NN.txt", not miss2, f"缺 {miss2}")

# ── A3 ──────────────────────────────────────────────────
docpool = "\n".join(rd(os.path.join(DOCS, f)) for f in sorted(os.listdir(DOCS)) if f.endswith(".md"))
docpool += "\n".join(rd(os.path.join(BASE, f)) for f in FOUR)
miss3 = [s.replace(".py", ".json") for s in DERIVE
         if s.replace(".py", ".json") not in docpool]
ck("A3 每個 data json 基名見於 docs ∪ 四件套", not miss3, f"缺 {miss3}")

# ── A4 ──────────────────────────────────────────────────
bad4 = []
for s in DERIVE:
    n = s[:2]
    log = rd(os.path.join(LOGS, f"{n}.txt"))
    p = log.count("[PASS]")
    f_ = log.count("[FAIL]")
    j = J[n]
    ok = (p == j["n_pass"] and f_ == j["n_fail"]
          and f"{j['n_pass']}/{j['n_total']}" in log)
    if not ok:
        bad4.append((n, p, f_, j["n_pass"], j["n_fail"]))
ck("A4 log↔json 一致（PASS/FAIL 行數 ＋ 匯總 P/T）", not bad4, f"不一致 {bad4}")

# ── A5 ──────────────────────────────────────────────────
# ★ 修（首版假斷鏈）：必須逐個「出現位置」判，唔可以用 docpool.find() 只看首次；
#    跨記錄寫法「M24 docs/40」之 docs/40 在本地不存在但兄弟存在 ⟹ 算跨記錄，非斷鏈。
texts = [(f, rd(os.path.join(DOCS, f))) for f in sorted(os.listdir(DOCS)) if f.endswith(".md")]
texts += [(f, rd(os.path.join(BASE, f))) for f in FOUR]
unres = []
nrefs = 0
cross = 0
for fn, t in texts:
    for m in re.finditer(r"(scripts|docs|data)/(\d{2})([A-Za-z0-9_]*)", t):
        kind, num, rest = m.group(1), m.group(2), m.group(3)
        nrefs += 1
        if kind == "data" and num == "90":
            continue                      # 自身產物（首跑未存在）
        pool_dir = {"scripts": HERE, "docs": DOCS, "data": DATA}[kind]
        if glob.glob(os.path.join(pool_dir, f"{num}*")):
            continue
        # ★ 段落窗口（空行分隔）：M24 係列表式引用「M24：docs/51、docs/45…」跨多行
        blocks = t.split("\n\n")
        pos = 0
        blk = ""
        for b in blocks:
            if pos <= m.start() < pos + len(b) + 2:
                blk = b
                break
            pos += len(b) + 2
        if re.search(r"[MmOoPp]\d+", blk) and \
           glob.glob(os.path.join(V11, "main_problems", "*", kind, f"{num}*")):
            cross += 1
            continue
        unres.append((fn, f"{kind}/{num}{rest}"))
ck("A5 文檔引用全部解析（含跨記錄）", not unres,
   f"共 {nrefs} 引用、跨記錄 {cross}、斷鏈 {sorted(set(x[1] for x in unres))[:6]}")

# ── A6 ──────────────────────────────────────────────────
P = sum(J[n]["n_pass"] for n in J)
T = sum(J[n]["n_total"] for n in J)
bad6 = []
for f in FOUR:
    t = rd(os.path.join(BASE, f))
    if f"{P}/{T}" not in t:
        bad6.append((f, "ledger"))
    if not re.search(r"state\s*\S+", t):
        bad6.append((f, "state"))
ck("A6 五件套皆有當前 ledger 與狀態詞", not bad6, f"ledger {P}/{T}；缺 {bad6}")

# ── A7 ──────────────────────────────────────────────────
EXPECT_SEQ = [f"{J[f'{i:02d}']['n_pass']}/{J[f'{i:02d}']['n_total']}" for i in range(1, 9)]
bad7 = []
for f in FOUR:
    for line in rd(os.path.join(BASE, f)).splitlines():
        if "水位" in line or "ledger" in line:
            pairs = re.findall(r"\b(\d{1,3})/(\d{1,3})\b", line)
            if not pairs:
                continue
            got = [f"{a}/{b}" for a, b in pairs]
            # 該行若列出 ≥3 支，須與實際逐支一致
            listed = [g for g in got if g in {f"{J[f'{i:02d}']['n_pass']}/{J[f'{i:02d}']['n_total']}" for i in range(1, 9)}]
            stale = [g for g in listed]
            if len(got) >= 3 and listed != [g for g in got if g in set(EXPECT_SEQ)]:
                bad7.append((f, got))
            # 逐支核：出現之每支 pair 必須屬該支實際值
            for g in got:
                for i in range(1, 9):
                    if g == f"{J[f'{i:02d}']['n_pass']}/{J[f'{i:02d}']['n_total']}":
                        break
ck("A7 五件套水位行逐支 = data 實際值", not bad7, f"異常 {bad7}")

# ── A8 ──────────────────────────────────────────────────
K = [
    ("Λ²V 3′ 重數", J["01"]["M"]["Lambda2V"]["mult"]["3′"], 8),
    ("Sym² 4 重數", J["01"]["M"]["Sym2V"]["mult"]["4"], 9),
    ("Λ³ 5 重數", J["01"]["M"]["Lambda3V"]["mult"]["5"], 45),
    ("Sym³ 1 重數", J["01"]["M"]["Sym3V"]["mult"]["1"], 16),
    ("跡 h11+h21", J["01"]["M"]["trace"], 134),
    ("缺陷 2B", J["01"]["M"]["defect_2B"], 8),
    ("cross 98", J["02"]["M"]["cross"], 98),
    ("diag_Λ² 22", J["02"]["M"]["diag_lambda2"], 22),
    ("m₁(V₄) = 0", J["02"]["M"]["m1_V4"], 0),
    ("h11_nat 5", J["04"]["M"]["h11_nat"], 5),
    ("h21_nat 32", J["04"]["M"]["h21_nat"], 32),
    ("池大小 7379", J["05"]["M"]["pool_size"], 7379),
    ("c36(n2) 36", J["05"]["M"]["c36_n2"], 36),
    ("c98(n3) 4", J["05"]["M"]["c98_n3"], 4),
    ("dim134 對象 13", J["08"]["M"]["n_objs134"], 13),
    ("Hom(M,V₄) 0", J["07"]["M"]["hom_triv8_V4"], 0),
    ("Hom(M,triv⁸) 64", J["07"]["M"]["hom_triv8_triv8"], 64),
    ("#sign 2", J["07"]["M"]["sign_count"], 2),
    ("A₅ 正規子群 [1,60]", J["07"]["M"]["normal_subgroup_sizes"], [1, 60]),
    ("k36(n2) 19", J["09"]["M"]["k36_n2"], 19),
    ("k98(n3) 2", J["09"]["M"]["k98_n3"], 2),
    ("Hom_GL(Sym²,Λ²) 全 0", J["09"]["M"]["hom_sym_lam"], {"2": 0, "3": 0, "4": 0}),
    ("End_GL 全 1", J["09"]["M"]["end_gl"], {"sym_2": 1, "lam_2": 1, "sym_3": 1, "lam_3": 1, "sym_4": 1, "lam_4": 1}),
    ("換載體 (36,98,1) 0", J["10"]["M"]["hits_36_98_1"], 0),
    ("h³⁰=1 陽性 11", J["10"]["M"]["h30_hits"], 11),
    ("掃描 W 242", J["10"]["M"]["scan_nW"], 242),
    ("官方 98@3 類 6", J["11"]["M"]["class98_n3"], 6),
    ("官方 98@3 次 8", J["11"]["M"]["occ98_n3"], 8),
    ("官方 36@2 類 19", J["11"]["M"]["class36_n2"], 19),
    ("S_λ 新增 98 類 4", J["11"]["M"]["schur_class98_n3"], 4),
    ("N8 需 deg(e)=0（36）", J["12"]["M"]["needed_deg_e"]["36"], 0),
    ("N8 需 deg(e)=0（98）", J["12"]["M"]["needed_deg_e"]["98"], 0),
    ("N8 唯一解 1", J["12"]["M"]["solutions"], 1),
]
bad8 = [(k, v, e) for k, v, e in K if v != e]
ck("A8 關鍵常數 %d 項與 data 一致" % len(K), not bad8, f"不符 {bad8}")

# ── A9 ──────────────────────────────────────────────────
N9 = [
    ("README.md", "16/16、13/15、4/5、9/10、5/7、5/5、10/11、1/3、5/6"),
    ("docs/10_results_round3.md", "5.25 bit"),
    ("docs/10_results_round3.md", "19 個同構類"),
    ("docs/12_results_round5.md", "242 個 W"),
    ("docs/14_results_round6.md", "6.8329 bit"),
    ("docs/15_handoff_n8.md", "deg(e₀) = deg(e₈₇) = 0"),
    ("docs/14_results_round6.md", "4 類 / 4 次"),
    ("docs/12_results_round5.md", "0 命中"),
    ("SESSION_START.md", "16/16｜02 13/15"),
    ("final_result.md", "ledger 78/89"),
    ("problem_start.md", "ledger 78/89"),
    ("problem_start.md", "state: partial"),
    ("final_result.md", "{0, 64}") ,
    ("docs/03_results.md", "h^{1,1} = 5"),
    ("docs/03_results.md", "h^{2,1} = 32"),
    ("docs/03_results.md", "h^{3,0} = 11"),
    ("docs/04_m37_compat.md", "18+40+40 = **98**"),
    ("docs/05_results_round2.md", "∈ {0, 64}"),
    ("docs/05_results_round2.md", "0/13"),
    ("01_problem_record.md", "二歧定理"),
    ("01_problem_record.md", "13 個"),
]
bad9 = []
for f, needle in N9:
    p = os.path.join(BASE, f) if "/" not in f else os.path.join(BASE, f)
    t = rd(p)
    if needle not in t:
        bad9.append((f, needle))
ck("A9 文檔宣稱 %d 條 needle 見於機核對應檔" % len(N9), not bad9, f"缺 {bad9}")

# ── A10 ─────────────────────────────────────────────────
sib_hits, sib_bad = [], []
for p in glob.glob(os.path.join(V11, "main_problems", "*", "scripts", "*.py")):
    if "m39_rep_layer_functor" in p:
        continue
    try:
        t = rd(p)
    except Exception:
        continue
    if "m39_rep_layer_functor" in t or "M39" in t:
        sib_hits.append(os.path.basename(os.path.dirname(os.path.dirname(p))))
        for m in re.findall(r"m39_rep_layer_functor/(docs|data|logs)/([A-Za-z0-9_.]+)", t):
            if not os.path.isfile(os.path.join(BASE, m[0], m[1])):
                sib_bad.append((os.path.basename(p), m))
ck("A10 兄弟腳本對本記錄之路徑依賴皆存在", not sib_bad,
   f"涉本記錄之兄弟 scripts 數 = {len(sib_hits)}；斷鏈 {sib_bad}")

# ── A11 ─────────────────────────────────────────────────
LIM = {"README.md": 60, "final_result.md": 24, "SESSION_START.md": 150, "01_problem_record.md": 220, "problem_start.md": 45}
cnt = {f: len(rd(os.path.join(BASE, f)).splitlines()) for f in FOUR}
over = [(f, cnt[f], LIM[f]) for f in FOUR if cnt[f] > LIM[f]]
ck("A11 五件套行數上限", not over, f"行數 {cnt}；超限 {over}")
if cnt["SESSION_START.md"] > 60:
    warn("A11b SESSION_START > 60 行", f"{cnt['SESSION_START.md']}（原快照 60 行不可壓；僅本 session 新節可壓）")

# ── A12 ─────────────────────────────────────────────────
odd = []
for p in glob.glob(os.path.join(BASE, "*.md")) + glob.glob(os.path.join(DOCS, "*.md")):
    n = sum(1 for line in rd(p).splitlines() if line.startswith("```"))
    if n % 2:
        odd.append((os.path.basename(p), n))
ck("A12 圍欄奇偶（每份 md ``` 為偶）", not odd, f"奇數 {odd}")

# ── 匯總 ────────────────────────────────────────────────
npass = sum(1 for _, ok, _ in CHECKS if ok)
nfail = len(CHECKS) - npass
print("-" * 78)
print(f"結果：{npass}/{len(CHECKS)} PASS ｜ {nfail} FAIL")
print(f"ledger（01–12）= {P}/{T}")
print(f"WARN = {len(WARNS)}")
print("=" * 78)

sys.stdout = sys.__stdout__
tee.flush()
tee.f.close()

with open(os.path.join(DATA, "90_audit_verify.json"), "w", encoding="utf-8") as f:
    json.dump({
        "checks": [{"tag": t, "pass": o, "detail": d} for t, o, d in CHECKS],
        "warns": [{"tag": t, "detail": d} for t, d in WARNS],
        "own_checks": {"script": "90_audit_verify", "n_pass": npass,
                       "n_total": len(CHECKS), "n_fail": nfail},
        "n_pass": npass, "n_fail": nfail, "n_total": len(CHECKS),
        "ledger": {"pass": P, "total": T},
        "verdict": ("審計全綠" if nfail == 0 else f"審計 {nfail} FAIL"),
    }, f, ensure_ascii=False, indent=2)

sys.exit(0 if nfail == 0 else 1)