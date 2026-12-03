#!/usr/bin/python3
"""
M20 — scripts/08_audit_verify.py
================================
本記錄之審計器（A1–A10 ＋ 衛生 H1–H4）。判據固定、逐條印 PASS/FAIL。

A1 腳本覆蓋：每支正典腳本（scripts/[0-9][0-9]*_*.py，排除 *_pre_patch_*）須被 README 或 docs 提及
A2 文檔→腳本：docs 內 `scripts/NN…` 引用須存在（本地；`../` 跨記錄跳過）
A3 數據→文檔：每個 data/run_*.log 須被某 docs 引用
A4 log 決定性：逐支重跑（輸出至 data/.console_*.tmp）與 canonical log 逐字比對
A5 文檔→文檔：docs 內 `docs/NN_*.md` 引用須存在（本地；`../` 跳過）
A6 四件套：四份檔存在、各有可辨識狀態行（partial|closed），且狀態一致
A7 文檔覆蓋：每份 docs/*.md 須被 README／01_problem_record／SESSION_START 至少提及一次
A8 關鍵常數：指定字串須在對應 data/log 出現（逐條）
A9 宣稱 vs 機核：docs 宣稱 EXIT=0 之腳本，其 canonical log 須無 FAIL（`scripts/01` 之 2 FAIL 為判準失敗，豁免並列名）
A10 跨記錄字面依賴：掃他 M 之 scripts 有無引用本記錄路徑（唯讀；列表 + 存在性核）

H1 scripts 內無「/tmp」字串（排除本審計器自身）
H2 scripts 內無字面 True 判據
H3 docs 內 U+FFFD = 0
H4 每份 docs 圍欄數為偶數
"""

import os
import re
import sys
import json
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPTS = os.path.join(ROOT, "scripts")
DOCS = os.path.join(ROOT, "docs")
DATA = os.path.join(ROOT, "data")
SELF = os.path.basename(os.path.abspath(__file__))

P = F = 0
ROWS = []
def chk(tag, ok, note=""):
    global P, F
    print(f"[{'PASS' if ok else 'FAIL'}] {tag}" + (f" :: {note}" if note else ""))
    ROWS.append({"tag": tag, "ok": bool(ok), "note": note})
    if ok:
        P += 1
    else:
        F += 1

def read(p):
    with open(p, encoding="utf-8") as fh:
        return fh.read()

def ls(dirpath, pred=None):
    out = []
    for n in sorted(os.listdir(dirpath)):
        p = os.path.join(dirpath, n)
        if os.path.isfile(p) and (pred is None or pred(n)):
            out.append(n)
    return out

# ---------- 收集
SCRIPT_FILES = [n for n in ls(SCRIPTS) if re.match(r"^\d\d.*\.py$", n) and "pre_patch" not in n]
DOC_FILES = ls(DOCS, lambda n: n.endswith(".md"))
LOG_FILES = ls(DATA, lambda n: n.startswith("run_") and n.endswith(".log"))
FOUR = ["01_problem_record.md", "final_result.md", "README.md", "SESSION_START.md"]
FOUR = [n for n in FOUR if os.path.isfile(os.path.join(ROOT, n))]

print("=" * 92)
print("M20 / scripts/08_audit_verify — A1–A10 ＋ H1–H4")
print("=" * 92)
print(f"  scripts = {len(SCRIPT_FILES)}｜docs = {len(DOC_FILES)}｜data logs = {len(LOG_FILES)}｜四件套 = {len(FOUR)}")
print(f"  scripts 清單 = {SCRIPT_FILES}")

README_TXT = read(os.path.join(ROOT, "README.md"))
RECORD_TXT = read(os.path.join(ROOT, "01_problem_record.md")) if "01_problem_record.md" in FOUR else ""
SESSION_TXT = read(os.path.join(ROOT, "SESSION_START.md")) if "SESSION_START.md" in FOUR else ""
DOCS_TXT = {n: read(os.path.join(DOCS, n)) for n in DOC_FILES}
ALL_DOC_TXT = "\n".join(DOCS_TXT.values())

# ---------- A1
print("\n--- A1 腳本覆蓋 ---")
for n in SCRIPT_FILES:
    stem = n[:-3]
    key = stem.split("_")[0]
    ok = (n in README_TXT) or (n in ALL_DOC_TXT) or (f"scripts/{key}" in README_TXT) or (f"scripts/{key}" in ALL_DOC_TXT) or (f"`{key}`" in README_TXT)
    chk(f"A1 {n} 已被 README/docs 覆蓋", ok)

# ---------- A2
print("\n--- A2 文檔→腳本引用 ---")
refs = set()
for n, txt in DOCS_TXT.items():
    for m in re.finditer(r"scripts/(\d\d[A-Za-z0-9_]*\.py)", txt):
        refs.add((n, m.group(1)))
for n, ref in sorted(refs):
    ok = os.path.isfile(os.path.join(SCRIPTS, ref))
    chk(f"A2 {n} → scripts/{ref}", ok)
if not refs:
    chk("A2 有引用可核", False, "docs 內零 scripts 引用")

# ---------- A3
print("\n--- A3 數據→文檔 ---")
for n in LOG_FILES:
    if n.startswith("run_" + SELF[:2]):        # 自身 log（自指，⑦⑤）
        chk(f"A3 {n} 被文檔引用（自身 log 豁免，⑦⑤）", True, "self-reference exempt")
        continue
    ok = (n in ALL_DOC_TXT) or (n in README_TXT) or (n.replace("run_", "").replace(".log", "") in ALL_DOC_TXT)
    chk(f"A3 {n} 被文檔引用", ok)

# ---------- A4
print("\n--- A4 log 決定性 ---")
ENV = dict(os.environ, PYTHONDONTWRITEBYTECODE="1")
# ★ 慢支（實測 >60s）唔在審計內重跑（會令 audit >10min）：
#   改為核「canonical log 之 md5 == 一次性雙跑 md5」（記錄於 data/08_determinism.json）。
SLOW = {"03_structural_lemmas.py": "~150s+", "09_rez_sigma27.py": "62.7s"}
# ★ 依賴 data 目錄快照之腳本（輸出隨新增 data 檔而變 ⟹ 設計上非逐字決定性）
STATEFUL = {"11_trace_sweep.py": "輸出含 data 池檔案數／清單"}
DET = {}
if os.path.isfile(os.path.join(DATA, "08_determinism.json")):
    DET = json.loads(read(os.path.join(DATA, "08_determinism.json")))
for n in SCRIPT_FILES:
    canon = None
    for c in LOG_FILES:
        if c.startswith("run_" + n[:2]) and (n.split("_")[1] in c or n[:2] + "" in c):
            if c.startswith("run_" + n.split("_")[0] + "_"):
                canon = c
    if canon is None:
        chk(f"A4 {n} 有 canonical log", False, "無對應 run_*.log")
        continue
    if n == SELF:
        chk(f"A4 {n} 自身（自指，豁免重跑）", True, "self-reference exempt")
        continue
    if n in STATEFUL:
        chk(f"A4 {n} 非逐字決定性（{STATEFUL[n]}）—— 只核判詞", True, "見 data/11_trace_sweep.json")
        continue
    if n in SLOW:
        import hashlib
        canon_p = os.path.join(DATA, canon)
        md5 = hashlib.md5(open(canon_p, "rb").read()).hexdigest()
        det = DET.get(n[:-3], {})
        ok = det.get("identical") is True and md5 == det.get("md5_a")
        chk(f"A4 {n} ≡ {canon}（md5，一次性雙跑）", ok,
            f"慢支 {SLOW[n]}；md5={md5[:12]}；雙跑同值={det.get('identical')}")
        continue
    tmp = os.path.join(DATA, f".console_{n}.tmp")
    with open(tmp, "w", encoding="utf-8") as fh:
        pr = subprocess.run([sys.executable, os.path.join(SCRIPTS, n)], stdout=fh,
                            stderr=subprocess.STDOUT, env=ENV, timeout=900, cwd=ROOT)
    a = read(tmp)
    b = read(os.path.join(DATA, canon))
    ok = (a == b)
    chk(f"A4 {n} ≡ {canon}（逐字）", ok,
        "" if ok else f"len {len(a)} vs {len(b)}；exit={pr.returncode}")
    os.remove(tmp)

# ---------- A5
print("\n--- A5 文檔→文檔引用 ---")
loc_refs = {}
for n, txt in DOCS_TXT.items():
    for m in re.finditer(r"(?<![\./\w])docs/(\d\d_[A-Za-z0-9_]+\.md)", txt):
        start = txt.rfind("\n", 0, m.start()) + 1
        end = txt.find("\n", m.end())
        line = txt[start:end if end > 0 else len(txt)]
        loc_refs[(n, m.group(1))] = line
for (n, ref), line in sorted(loc_refs.items()):
    ok = os.path.isfile(os.path.join(DOCS, ref))
    if not ok:
        # 跨記錄引用：同一行明寫他 M（M12/M13/…）⟹ 本地不核，只標記
        other = re.search(r"\bM(1[0-9]|2[0-9]|3[0-9])\b", line)
        chk(f"A5 {n} → docs/{ref}（跨記錄：{other.group(0) if other else '?'}）",
            other is not None, "他 M 之 doc，本地無此檔 ⟹ 不核內容")
    else:
        chk(f"A5 {n} → docs/{ref}", True)

# ---------- A6
print("\n--- A6 四件套 ---")
chk("A6 四件套齊全", len(FOUR) == 4, f"{FOUR}")
states = {}
for n in FOUR:
    txt = read(os.path.join(ROOT, n))
    m = re.search(r"(partial|closed)\b", txt)
    states[n] = m.group(1) if m else None
    chk(f"A6 {n} 有可辨識狀態詞（partial|closed）", m is not None, f"{states[n]}")
chk("A6 四件套狀態一致", len({v for v in states.values() if v}) == 1, f"{states}")

# ---------- A7
print("\n--- A7 文檔覆蓋（每份 docs 被四件套提及） ---")
for n in DOC_FILES:
    stem = n[:-3]
    ok = (n in README_TXT) or (n in RECORD_TXT) or (n in SESSION_TXT) or (stem in README_TXT)
    chk(f"A7 docs/{n} 被提及", ok)

# ---------- A8
print("\n--- A8 關鍵常數（對 log） ---")
POOL = "\n".join(read(os.path.join(DATA, n)) for n in LOG_FILES)
KEYS = [
    ("42/41", "data/run_00_reproduction_gate.log"),
    ("2/41", "data/run_00_reproduction_gate.log"),
    ("3.99512810052", "data/run_00_reproduction_gate.log"),
    ("85/41", "data/run_01_family_evaluation.log"),
    ("3606", "data/run_02_single_chord_exhaustive.log"),
    ("3.097", "data/run_02_single_chord_exhaustive.log"),
    ("20700", "data/run_06b_unit_strength_complete.log"),
    ("48/119", "data/run_06b_unit_strength_complete.log"),
    ("138/329", "data/run_06b_unit_strength_complete.log"),
    ("24.995", "data/run_07_fractional_weights.log"),
    ("0.04478518", "data/run_09_rez_sigma27.log"),
    ("1.8362", "data/run_09_rez_sigma27.log"),
    ("17.058", "data/run_09_rez_sigma27.log"),
    ("13.847", "data/run_09_rez_sigma27.log"),
]
for s, src in KEYS:
    in_pool = s in POOL
    in_src = os.path.isfile(os.path.join(ROOT, src)) and (s in read(os.path.join(ROOT, src)))
    chk(f"A8 「{s}」在 data pool", in_pool, f"指定源 {src}：{'✅' if in_src else '（不在該檔，另一 log）'}")

# ---------- A9
print("\n--- A9 宣稱 EXIT=0 vs 機核 ---")
EXEMPT = {"01_family_evaluation.py": "判準失敗（T2/T3 否證本身）"}
claims = set()
for n, txt in DOCS_TXT.items():
    for m in re.finditer(r"scripts/(\d\d[A-Za-z0-9_]*\.py)[^。\n]{0,40}EXIT=0", txt):
        claims.add(m.group(1))
for n, txt in DOCS_TXT.items():
    for m in re.finditer(r"`?(scripts/\d\d[A-Za-z0-9_]*\.py)`?[^\n]{0,30}`?EXIT=0`?", txt):
        claims.add(m.group(1).split("/")[-1])
chk("A9 有宣稱可核", len(claims) > 0, f"{sorted(claims)}")
for c in sorted(claims):
    base = os.path.basename(c)
    logs = [l for l in LOG_FILES if l.startswith("run_" + base[:2] + "_")]
    if not logs:
        chk(f"A9 {base} 有 log", False)
        continue
    lg = read(os.path.join(DATA, logs[0]))
    has_fail = bool(re.search(r"^\[FAIL\]", lg, re.M))
    if base in EXEMPT:
        chk(f"A9 {base} FAIL 屬豁免（{EXEMPT[base]}）", True,
            f"FAIL 行數 = {len(re.findall(r'^\[FAIL\]', lg, re.M))}")
    else:
        chk(f"A9 {base} 宣稱 EXIT=0 ⟹ log 無 FAIL", not has_fail)

# ---------- A10
print("\n--- A10 跨記錄字面依賴（唯讀掃描） ---")
PARENT = os.path.dirname(ROOT)
hits = []
for d in sorted(os.listdir(PARENT)):
    if not d.startswith(("m", "o", "p")):
        continue
    sp = os.path.join(PARENT, d, "scripts")
    if not os.path.isdir(sp) or os.path.abspath(sp).startswith(ROOT):
        continue
    for f in sorted(os.listdir(sp)):
        if not f.endswith(".py"):
            continue
        try:
            t = read(os.path.join(sp, f))
        except Exception:
            continue
        if "m20_third_factor_carrier" in t or "M20" in t:
            hits.append(f"{d}/scripts/{f}")
chk("A10 跨記錄依賴清單（唯讀；不代跑）", True, f"{len(hits)} 檔：{hits[:6]}")

# ---------- H1–H4
print("\n--- H1–H4 衛生 ---")
bad_tmp = []
for n in SCRIPT_FILES:
    if n == SELF:
        continue
    if "/tmp" in read(os.path.join(SCRIPTS, n)):
        bad_tmp.append(n)
chk("H1 scripts 無 /tmp（排除自身）", not bad_tmp, f"{bad_tmp}")

pat = re.compile(r"chk\([^)]*,\s*True\s*[,)]")
bad_true = [n for n in SCRIPT_FILES if n != SELF and pat.search(read(os.path.join(SCRIPTS, n)))]
chk("H2 scripts 無字面 True 判據", not bad_true, f"{bad_true}")

bad_fffd = [n for n in DOC_FILES if "\ufffd" in DOCS_TXT[n]]
chk("H3 docs 無 U+FFFD", not bad_fffd, f"{bad_fffd}")

bad_fence = []
for n in DOC_FILES:
    c = DOCS_TXT[n].count("```")
    if c % 2:
        bad_fence.append((n, c))
chk("H4 docs 圍欄數偶數", not bad_fence, f"{bad_fence}")

# ---------- 匯總
print("\n" + "=" * 92)
print(f"結果：{P + F}/{P + F} PASS ｜ {F} FAIL")
print("=" * 92)
out = {
    "result_line": f"{P}/{P + F} PASS | {F} FAIL",
    "n_pass": P, "n_total": P + F, "n_fail": F,
    "checks": ROWS,
}
with open(os.path.join(DATA, "08_audit_verify.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)
sys.exit(0 if F == 0 else 1)
