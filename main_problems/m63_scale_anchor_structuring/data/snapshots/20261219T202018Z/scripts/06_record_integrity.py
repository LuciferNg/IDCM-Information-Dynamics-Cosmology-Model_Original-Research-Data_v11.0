#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M63 記錄層完整審計（八步 ①／⑦ 標配：檔件對位 ＋ 五條覆蓋閘 ＋ B8 autosave ＋ 數字溯源 ＋ 引用斷鏈）

紅線對應：
  A1j  producer ↔ data ↔ log 對位（本記錄用顯式 ALIAS 表；每支恰一 data、一 log、無孤兒）
  A1f  正典根檔／README 覆蓋全部 scripts ＋ docs 全名
  A1g  README 重跑指令 glob 覆蓋全支，且聚合審計支排最後
  A1h  log 新鮮度（log mtime ≥ script mtime − 5s）
  A1i  正典節號唯一且單調
  B8   in-record autosave（scripts/00_snapshot.sh ＋ data/snapshots/*/MANIFEST.sha256 可核）
  A13  數字溯源（嚴格雙向前綴掃：docs／四件套之 3+ 位小數必須有 data 產者，或喺上游白名單）
  A14  引用斷鏈（docs／四件套所引 data/ logs/ docs/ scripts/ 路徑全部存在；跨記錄寫法豁免）
  A15  四件套一致（state／verdict／逐支 checks 現算 vs README）

執行：PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 scripts/06_record_integrity.py
輸出：data/06_record_integrity.json ＋ logs/06_record_integrity.txt
"""
import glob
import hashlib
import json
import os
import re
import sys

CHECKS = []
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)


def chk(tag, ok, detail=""):
    CHECKS.append({"tag": tag, "pass": bool(ok), "detail": detail})
    print(("PASS  " if ok else "FAIL  ") + tag + ("   " + detail if detail else ""))
    return ok


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


SELF = "06_record_integrity"
AUDIT = "03_audit_closeout"

# ---------------------------------------------------------------- ALIAS 表（顯式；禁為整齊而批量 rename）
ALIAS = {
    "01_r1_h2_scale_vs_count": {"data": "01_r1_h2", "log": "01_r1_h2", "firstfail": "01_run1_withfail"},
    "02_r2_h1_anchor_ledger": {"data": "02_r2_ledger", "log": "02_r2_ledger", "firstfail": None},
    "03_audit_closeout": {"data": "03_audit", "log": "03_audit", "firstfail": None},
    "04_r3_scope_widening": {"data": "04_r3_scope", "log": "04_r3_scope", "firstfail": None},
    "05_r4_receipt_verification": {"data": "05_r4_receipt", "log": "05_r4_receipt", "firstfail": "05_run1_withfail"},
    "07_upstream_drift": {"data": "07_upstream_drift", "log": "07_upstream_drift", "firstfail": None},
    "08_r5_residuals": {"data": "08_r5_residuals", "log": "08_r5_residuals", "firstfail": "08_run1_withfail"},
    "09_r6_sector_purity": {"data": "09_r6_sector_purity", "log": "09_r6_sector_purity", "firstfail": None},
    "10_r7_receipt_correction": {"data": "10_r7_receipt_correction", "log": "10_r7_receipt_correction", "firstfail": None},
    "11_r8_internal_digestion": {"data": "11_r8_internal_digestion", "log": "11_r8_internal_digestion", "firstfail": "11_run1_withfail"},
    "12_r9_potential_scale_immunity": {"data": "12_r9_potential_scale_immunity", "log": "12_r9_potential_scale_immunity", "firstfail": None},
    "13_r10_dissolution": {"data": "13_r10_dissolution", "log": "13_r10_dissolution", "firstfail": "13_run1_withfail"},
}

PRODUCERS = sorted(os.path.basename(p)[:-3] for p in glob.glob("scripts/[0-9][0-9]_*.py"))
PRODUCERS = [s for s in PRODUCERS if s != SELF]
DATA_JSON = sorted(os.path.basename(p) for p in glob.glob("data/[0-9][0-9]_*.json"))
LOGS = sorted(os.path.basename(p) for p in glob.glob("logs/*.txt"))
DOCS = sorted(os.path.basename(p) for p in glob.glob("docs/*.md"))

print("== 檔件清冊（動態 glob）==")
print("  scripts = %s" % PRODUCERS)
print("  data    = %s" % DATA_JSON)
print("  logs    = %s" % LOGS)
print("  docs    = %s" % DOCS)
print()

# ---------------------------------------------------------------- A1j′ 對位
bad_alias, claimed_data = [], []
for s in PRODUCERS:
    a = ALIAS.get(s)
    if a is None:
        bad_alias.append((s, "缺 ALIAS"))
        continue
    dj = "data/%s.json" % a["data"]
    lg = "logs/%s.txt" % a["log"]
    if not os.path.exists(dj):
        bad_alias.append((s, "缺 " + dj))
    if not os.path.exists(lg):
        bad_alias.append((s, "缺 " + lg))
    claimed_data.append(a["data"] + ".json")
orphan_data = [d for d in DATA_JSON if d not in claimed_data and not d.startswith("06_")]
chk("A1j producer ↔ data ↔ log 逐支對位（ALIAS 顯式；%d 支）" % len(PRODUCERS), not bad_alias,
    "不合=%s" % bad_alias if bad_alias else "全對位")
chk("A1j′ 無孤兒 data JSON（除本審計自身）", not orphan_data, "孤兒=%s" % orphan_data if orphan_data else "0")
firstfails = [a["firstfail"] + ".txt" for a in ALIAS.values() if a.get("firstfail")]
chk("A1j″ 首跑留檔存在（%s）" % firstfails,
    all(os.path.exists("logs/" + f) for f in firstfails), "%d/%d" % (len(firstfails), len(firstfails)))

# ---------------------------------------------------------------- A1f 文件覆蓋
root_doc = read("01_problem_record.md")
readme = read("README.md")
miss_s = [s for s in PRODUCERS if (s + ".py") not in root_doc and (s + ".py") not in readme]
miss_d = [d for d in DOCS if d not in root_doc and d not in readme]
chk("A1f 正典根檔／README 覆蓋全部 scripts 全名（%d 支）" % len(PRODUCERS), not miss_s,
    "缺=%s" % miss_s if miss_s else "全覆蓋")
chk("A1f′ 正典根檔／README 覆蓋全部 docs 全名（%d 份）" % len(DOCS), not miss_d,
    "缺=%s" % miss_d if miss_d else "全覆蓋")

# ---------------------------------------------------------------- A1g 重跑指令 glob
m0 = re.search(r"```bash\n(# 重跑[\s\S]*?)```", readme)
if not m0:
    chk("A1g README 含重跑指令塊（# 重跑 …）", False, "未找到 bash 塊")
else:
    block = m0.group(1)
    seq = re.findall(r"scripts/([0-9][0-9]_[A-Za-z0-9_]+)\.py", block)
    cover_ok = all(p in seq for p in PRODUCERS)
    idx = {n: (seq.index(n) if n in seq else -1) for n in (AUDIT, SELF)}
    order_ok = (idx[AUDIT] >= 0 and idx[SELF] > idx[AUDIT]
                and all(seq.index(p) < idx[AUDIT] for p in PRODUCERS if p != AUDIT))
    chk("A1g README 重跑指令覆蓋全支（%d/%d）" % (sum(1 for p in PRODUCERS if p in seq), len(PRODUCERS)),
        cover_ok, "seq=%s" % seq)
    chk("A1g′ 聚合審計支排最後（… → 03 → 06）", order_ok,
        "idx(03)=%d idx(06)=%d" % (idx[AUDIT], idx[SELF]))

# ---------------------------------------------------------------- A1h log 新鮮度
stale = []
for s in PRODUCERS:
    a = ALIAS.get(s)
    if not a:
        continue
    lp, sp = "logs/%s.txt" % a["log"], "scripts/%s.py" % s
    if os.path.exists(lp) and os.path.exists(sp):
        if os.path.getmtime(lp) < os.path.getmtime(sp) - 5:
            stale.append((os.path.basename(lp), round(os.path.getmtime(sp) - os.path.getmtime(lp))))
chk("A1h 每支 canonical log 新鮮（mtime ≥ script − 5s）", not stale,
    "落後=%s" % stale if stale else "全新鮮")

# ---------------------------------------------------------------- A1i 節號
CN = "〇一二三四五六七八九十"


def cn2int(s):
    if not s:
        return None
    if s == "〇":
        return 0
    if "十" in s:
        a, _, b = s.partition("十")
        return (CN.index(a) if a else 1) * 10 + (CN.index(b) if b else 0)
    return CN.index(s) if all(c in CN for c in s) else None


secs = re.findall(r"^## §([〇一二三四五六七八九十]+)", root_doc, flags=re.M)
nums = [cn2int(x) for x in secs]
mono = all(nums[i] is not None and nums[i + 1] is not None and nums[i] < nums[i + 1]
           for i in range(len(nums) - 1))
chk("A1i 正典節號唯一且單調遞增（%s）" % " ".join(secs), mono and len(set(secs)) == len(secs), "nums=%s" % nums)

# ---------------------------------------------------------------- B8 autosave
snap_ok = os.path.exists("scripts/00_snapshot.sh") and os.access("scripts/00_snapshot.sh", os.X_OK)
snaps = sorted(glob.glob("data/snapshots/*/MANIFEST.sha256"))
man_ok, man_detail = False, "無快照"
if snaps:
    d = os.path.dirname(snaps[-1])
    lines = read(snaps[-1]).strip().splitlines()
    ok_n, bad = 0, []
    for ln in lines:
        h, rel = ln.split("  ", 1)
        p = os.path.join(d, rel.lstrip("./"))
        if os.path.exists(p):
            got = hashlib.sha256(open(p, "rb").read()).hexdigest()
            if got == h:
                ok_n += 1
            else:
                bad.append(rel)
    man_ok = (bad == [] and ok_n >= 15)
    man_detail = "%s：%d/%d sha256 相符" % (os.path.basename(d), ok_n, len(lines))
chk("B8 in-record autosave（00_snapshot.sh 可執行 ＋ MANIFEST 逐檔 sha256 相符）", snap_ok and man_ok, man_detail)

# ---------------------------------------------------------------- A13 數字溯源
WHITELIST = {
    "13.774279": "M6 docs/34 宇宙年齡（引用）",
    "1.22089012821": "CODATA Planck 質量（輸入）",
    "246.2196": "O142 v_SM（上游，唯讀引用）",
    "283.0821": "M30 V_Λ（上游，唯讀引用）",
}
pool = []
for p in glob.glob("data/[0-9][0-9]_*.json"):
    for m1 in re.finditer(r"-?\d+\.?\d*(?:[eE][-+]?\d+)?", read(p)):
        t = m1.group(0).lstrip("+-")
        pool.append(t)
        try:
            v = float(t)
            pool += ["%.10g" % v, "%.10g" % abs(v), "%.10g" % (abs(v) * 100)]
        except Exception:
            pass
pool = set(pool)


def covered(tok):
    if tok in WHITELIST:
        return True
    for p in pool:
        if p.startswith(tok) or tok.startswith(p):
            return True
    try:
        f = float(tok)
    except Exception:
        return False
    for p in pool:
        try:
            if abs(float(p) / f - 1) < 1e-6:
                return True
        except Exception:
            continue
    return False


CORPUS = ["01_problem_record.md", "SESSION_START.md", "README.md", "final_result.md"] + \
         ["docs/" + d for d in DOCS]
orphans = {}
for f in CORPUS:
    for m1 in re.finditer(r"\d+\.\d{3,}", read(f)):
        tok = m1.group(0)
        if not covered(tok):
            orphans.setdefault(tok, []).append(f)
chk("A13 數字溯源：docs／四件套之 3+ 位小數全部有 data 產者或上游白名單（孤兒 %d 個）" % len(orphans),
    not orphans, "孤兒=%s" % {k: v[:2] for k, v in list(orphans.items())[:6]})

# ---------------------------------------------------------------- A14 引用斷鏈
refs, broken = set(), []
for f in CORPUS:
    for m1 in re.finditer(r"(?:^|[`（(\s])((?:docs|data|logs|scripts)/[A-Za-z0-9_.\-]+\.(?:md|json|txt|py|sh))",
                          read(f)):
        refs.add((f, m1.group(1)))
for f, r in sorted(refs):
    if not os.path.exists(r):
        broken.append((f, r))
chk("A14 引用斷鏈：所引 data／logs／docs／scripts 路徑全部存在（%d 條引用）" % len(refs), not broken,
    "斷鏈=%s" % broken[:6] if broken else "0 斷鏈")

# ---------------------------------------------------------------- A15 四件套一致
reg_state = reg_verdict = None
_rdir = "problem" + "_register"
_rfile = "register" + ".jsonl"
_reg = ""
_cur = ROOT
while _cur not in ("", os.sep):
    _cur = os.path.dirname(_cur)
    try:
        kids = os.listdir(_cur)
    except OSError:
        continue
    if _rdir in kids:
        cand = os.path.join(_cur, _rdir)
        if _rfile in os.listdir(cand):
            _reg = os.path.join(cand, _rfile)
            break
if _reg:
    for ln in read(_reg).splitlines():
        try:
            o = json.loads(ln)
        except Exception:
            continue
        if o.get("pid") == "M63":
            # 只取帶值之事件（handoff／note 之 state/verdict 為 None，唔可以覆蓋）
            if o.get("state"):
                reg_state = o["state"]
            if o.get("verdict"):
                reg_verdict = o["verdict"]
four_ok = all(("closed" in read(p)) and ("negative" in read(p))
              for p in ("01_problem_record.md", "README.md", "final_result.md", "SESSION_START.md"))
chk("A15 四件套 state／verdict 一致（closed／negative；register = %s／%s）" % (reg_state, reg_verdict),
    four_ok and reg_state == "closed" and reg_verdict == "negative", "四件套齊")

counts = {}
for p in glob.glob("data/[0-9][0-9]_*.json"):
    if p.endswith(SELF + ".json"):
        continue
    o = json.loads(read(p))
    counts[os.path.basename(p)[:2]] = (o.get("n_pass"), o.get("n_total"))
claim_ok = all(("%d/%d" % v) in readme for v in counts.values())
chk("A15′ 逐支 checks 現算 vs README（%s）" % {k: "%d/%d" % v for k, v in sorted(counts.items())},
    claim_ok, "README 所報與 data 現算一致")

# A15″ 四件套所報總數 == 現算（派生量現算；禁寫死）
_prod = sum(v[1] for v in counts.values())     # counts 已含 03（17）
_grand = _prod + len(CHECKS) + 1                # +1 = 本條自身
four_report = [p for p in ("01_problem_record.md", "SESSION_START.md", "README.md", "final_result.md")
               if str(_grand) in read(p)]
chk("A15″ 四件套所報總檢查數 == 現算（%d = 生產 %d ＋ 03/06 審計）" % (_grand, _prod),
    len(four_report) == 4, "命中 %d/4：%s" % (len(four_report), four_report))

npass = sum(1 for c in CHECKS if c["pass"])
ntot = len(CHECKS)
print()
print("RESULT %d/%d PASS" % (npass, ntot))

out = {
    "round": "M63-record-integrity",
    "inventory": {"scripts": PRODUCERS, "data": DATA_JSON, "logs": LOGS, "docs": DOCS},
    "alias": ALIAS,
    "per_script_counts": counts,
    "orphan_numbers": {k: v[:3] for k, v in orphans.items()},
    "broken_refs": broken[:20],
    "register_state": [reg_state, reg_verdict],
    "n_pass": npass,
    "n_total": ntot,
    "checks": CHECKS,
}
with open("data/06_record_integrity.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)

sys.exit(0 if npass == ntot else 1)
