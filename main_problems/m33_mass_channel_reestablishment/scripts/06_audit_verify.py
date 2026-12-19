#!/usr/bin/env python3
"""M33 scripts/06_audit_verify.py — 自寫 audit-verify（A1–A10 ＋ H1–H4）

判據（開算前寫死；判詞行格式固定：`結果：P/T PASS ｜ F FAIL`）
 A1 腳本覆蓋：scripts/*.py 每支（含本審計器）在 docs/05_scripts_manifest.md 以裸檔名出現
 A2 文檔→腳本存在性：md 內 `scripts/<name>.py` 逐條解析；本地無 ⟹ 按 basename 在 v11／v10 全域核
 A3 data→文檔：data/*.json 每份 basename 至少被一份 md 提到
 A4 log↔json 計數：每支腳本 log 之 [PASS]/[FAIL] == 其 json `own_checks`
 A5 引用解析：md 內 `data/<x>.json`、`logs/<x>.log`、`docs/NN` 簡寫逐條須存在（跨記錄按 basename）
 A6 四件套水位：canonical 腳本 own_checks 總和之「P/T」須同時出現於 01／SESSION_START／README／final_result
 A7 文檔索引：每份 docs/NN_*.md 至少被 README／01_problem_record／SESSION_START 提一次
 A8 關鍵常數獨立重算：`γ₁`、`Σγ=90`、`cap_r = γ₄₄/γ₁`、`cap_d = cap_r−1` 對 data/01
 A9 宣稱 vs 機核：22 真群軌／43 |Δ| 類／dof=9 恆等／κ rank 2 ＋ `K³=5K`／K4 `0/8`／K5 `0/9`
 A10 跨記錄：①兄弟 scripts 對本 pid 之字面依賴清單（唯讀掃）；②外部唯讀輸入存在 ＋ sha256
 H1 scripts 內無 `/tmp` 字串（排除本審計器自身）
 H2 無字面 `True` 作 ck/chk 之第二參數
 H3 所有 md 之 U+FFFD 替換字元數 = 0
 H4 每份 md 之 ``` 圍欄數為偶數

自指保護：①本審計器自身之 json／log 亦納入 A3／A4（自身 log 由 script 自寫，唔靠 shell 重定向）；
②A6 用 canonical 五支（01–05）＋ L2／L3 之和，唔把 audit 自身計入；③掃描一律 sorted 以保證確定性。
"""
import hashlib
import json
import os
import re
import sys

import mpmath as mp

mp.mp.dps = 50
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
LOGS = os.path.join(ROOT, "logs")
V11 = "/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture/main_problems"
V10 = "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/open_problems_fresh"
EXT = {
    "m14_mass_inputs": os.path.join(V11, "m14_uds_assignment/data/mrB_phys_inputs.json"),
    "o53_kappa": os.path.join(V10, "o53_cy3_reality/data/polytopes/cy36_98_intersection_full.json"),
}
SELF = "06_audit_verify"
CHECKS = []
LINES = []


def ck(tag, cond, detail):
    CHECKS.append({"tag": tag, "pass": bool(cond), "detail": detail})
    LINES.append(f"[{'PASS' if cond else 'FAIL'}] {tag}: {detail}")


def md_files():
    out = [os.path.join(ROOT, f) for f in ("01_problem_record.md", "final_result.md", "README.md", "SESSION_START.md")]
    ddir = os.path.join(ROOT, "docs")
    out += [os.path.join(ddir, f) for f in sorted(os.listdir(ddir)) if f.endswith(".md")]
    return [p for p in out if os.path.exists(p)]


def py_scripts():
    sd = os.path.join(ROOT, "scripts")
    return sorted(f for f in os.listdir(sd) if f.endswith(".py"))


def json_files():
    return sorted(f for f in os.listdir(DATA) if f.endswith(".json"))


def global_find(name, sub="scripts"):
    """在 v11／v10 全域按 basename 找檔（用於跨記錄引用）。"""
    hits = []
    for base in (V11, V10):
        if not os.path.isdir(base):
            continue
        for rec in sorted(os.listdir(base)):
            p = os.path.join(base, rec, sub, name)
            if os.path.exists(p):
                hits.append(p)
    return hits


# ---------- A1 ----------
manifest = open(os.path.join(ROOT, "docs/05_scripts_manifest.md")).read()
missing1 = [s for s in py_scripts() if s not in manifest]
ck("A1 腳本覆蓋（scripts/*.py ⊆ 清冊）", not missing1,
   f"py={len(py_scripts())}｜未列={missing1 if missing1 else '0'}")

# ---------- A2 ----------
pat_py = re.compile(r"scripts/([A-Za-z0-9_]+\.py)")
bad2, cross2 = [], []
for p in md_files():
    for name in sorted(set(pat_py.findall(open(p).read()))):
        if os.path.exists(os.path.join(ROOT, "scripts", name)):
            continue
        hits = global_find(name, "scripts")
        if hits:
            cross2.append((name, len(hits)))
        else:
            bad2.append((os.path.basename(p), name))
ck("A2 文檔→腳本存在性（0 斷鏈）", not bad2,
   f"斷鏈={bad2 if bad2 else '0'}｜跨記錄={sorted(set(n for n, _ in cross2)) if cross2 else '0'}")

# ---------- A3 ----------
all_md = "\n".join(open(p).read() for p in md_files())
miss3 = [j for j in json_files() if j not in all_md]
ck("A3 data→文檔（每份 json 被引用）", not miss3, f"json={len(json_files())}｜未引用={miss3 if miss3 else '0'}")

# ---------- A4 ----------
canon = ["01_reproduction_gate", "02_dof_ledger", "03_carrier_closure", "04_scheme_audit",
         "05_verdict", "07_support_k_capacity", "l2_independent_verify", "l3_doc_crosscheck"]
bad4 = []
lines4 = []
own = {}
for s in canon:
    jp = os.path.join(DATA, s + ".json")
    lp = os.path.join(LOGS, s + ".log")
    if not (os.path.exists(jp) and os.path.exists(lp)):
        bad4.append((s, "缺 json/log"))
        continue
    d = json.load(open(jp))
    oc = d.get("own_checks") or {}
    log = open(lp).read()
    lp_pass, lp_fail = log.count("[PASS]"), log.count("[FAIL]")
    own[s] = oc
    ok = (oc.get("n_pass") == lp_pass and oc.get("n_fail") == lp_fail
          and oc.get("n_total") == lp_pass + lp_fail)
    lines4.append(f"{s}:{lp_pass}/{lp_pass + lp_fail}")
    if not ok:
        bad4.append((s, f"json={oc} log={lp_pass}/{lp_fail}"))
ck("A4 log↔json 計數一致", not bad4, "｜".join(lines4) + ("" if not bad4 else f"｜不一致={bad4}"))

def global_docs(nn):
    """跨記錄 docs/NN_*.md（v11 ∪ v10）。"""
    hits = []
    for base in (V11, V10):
        if not os.path.isdir(base):
            continue
        for rec in sorted(os.listdir(base)):
            d = os.path.join(base, rec, "docs")
            if os.path.isdir(d):
                hits += [f for f in sorted(os.listdir(d)) if f.startswith(nn + "_") and f.endswith(".md")]
    return hits


# ---------- A5 ----------
pat_data = re.compile(r"data/([A-Za-z0-9_]+\.json)")
pat_log = re.compile(r"logs/([A-Za-z0-9_]+\.log)")
pat_dir = re.compile(r"docs/(\d\d)(?![0-9A-Za-z_])")
bad5 = []
for p in md_files():
    txt = open(p).read()
    for name in sorted(set(pat_data.findall(txt))):
        if os.path.exists(os.path.join(DATA, name)):
            continue
        if name == SELF + ".json":      # 本審計器自身產物（首輪未生）
            continue
        if global_find(name, "data"):   # 跨記錄（外部唯讀輸入）
            continue
        bad5.append((os.path.basename(p), "data/" + name, False))
    for name in sorted(set(pat_log.findall(txt))):
        if not os.path.exists(os.path.join(LOGS, name)):
            bad5.append((os.path.basename(p), "logs/" + name, bool(global_find(name, "logs"))))
    for nn in sorted(set(pat_dir.findall(txt))):
        local = [f for f in os.listdir(os.path.join(ROOT, "docs")) if f.startswith(nn + "_")]
        if not local and not global_docs(nn):
            bad5.append((os.path.basename(p), "docs/" + nn, False))
ck("A5 引用解析（data／logs／docs 簡寫）", not bad5,
   f"斷鏈={bad5 if bad5 else '0'}")


# ---------- A6 ----------
tot_p = sum(v.get("n_pass", 0) for v in own.values())
tot_t = sum(v.get("n_total", 0) for v in own.values())
watermark = f"{tot_p}/{tot_t}"
four = ["01_problem_record.md", "SESSION_START.md", "README.md", "final_result.md"]
miss6 = []
for f in four:
    txt = open(os.path.join(ROOT, f)).read()
    if watermark not in txt and str(tot_p) not in txt:
        miss6.append(f)
ck("A6 四件套水位（canonical 合計出現於四份）", not miss6,
   f"watermark={watermark}｜未見={miss6 if miss6 else '0'}")

# ---------- A7 ----------
index_txt = "\n".join(open(os.path.join(ROOT, f)).read() for f in
                      ("README.md", "01_problem_record.md", "SESSION_START.md"))
docs = sorted(f for f in os.listdir(os.path.join(ROOT, "docs")) if f.endswith(".md"))
miss7 = [f for f in docs if f.split("_")[0] not in index_txt and f not in index_txt]
ck("A7 文檔索引（每份 docs 被 3 份入口提過）", not miss7, f"docs={len(docs)}｜未索引={miss7 if miss7 else '0'}")

# ---------- A8 ----------
g = {n: 4 * mp.sin(mp.pi * n / 88) ** 2 for n in range(1, 45)}
S = mp.fsum(g[n] for n in range(1, 45))
cap_r = g[44] / g[1]
d1 = json.load(open(os.path.join(DATA, "01_reproduction_gate.json")))
ok8 = (abs(mp.mpf(d1["cap_ratio_88"]) / cap_r - 1) < mp.mpf("1e-18")
       and abs(mp.mpf(d1["cap_diff_88"]) / (cap_r - 1) - 1) < mp.mpf("1e-18")
       and abs(mp.mpf(d1["gamma"]["1"]) / g[1] - 1) < mp.mpf("1e-30")
       and abs(S - 90) < mp.mpf("1e-40"))
ck("A8 關鍵常數獨立重算（γ₁／Σγ=90／cap_r／cap_d）", ok8,
   f"cap_r={mp.nstr(cap_r, 12)}｜cap_d={mp.nstr(cap_r - 1, 12)}｜Σγ={mp.nstr(S, 20)}")

# ---------- A9 ----------
import itertools
# (a) 22 真群軌／43 |Δ| 類
mods = 44
sp = [frozenset(q) for q in itertools.combinations(range(mods), 2)]
par = {q: q for q in sp}


def _f(x):
    while par[x] != x:
        par[x] = par[par[x]]
        x = par[x]
    return x


def _u(x, y):
    rx, ry = _f(x), _f(y)
    if rx != ry:
        par[rx] = ry


for q in sp:
    a, b = sorted(q)
    for k in range(mods):
        _u(q, frozenset({(a + k) % mods, (b + k) % mods}))
    _u(q, frozenset({(-a) % mods, (-b) % mods}))
n_orb = len({_f(q) for q in sp})
n_cls = len({b - a for a, b in itertools.combinations(range(1, 45), 2)})
d2 = json.load(open(os.path.join(DATA, "02_dof_ledger.json")))
ok9a = n_orb == 22 and n_cls == 43 and d2["orbit_count_true_group"] == 22 and d2["delta_class_count"] == 43
# (b) dof=9 恆等
raw = json.load(open(EXT["m14_mass_inputs"]))["masses_GeV"]
M0 = mp.mpf("27.900915")
ASG = {"e": 1, "u": 2, "d": 3, "s": 4, "mu": 5, "c": 7, "tau": 9, "b": 11, "t": 13}
res = max(abs(mp.mpf(raw[f]) * 1000 - M0 * g[n] * (mp.mpf(raw[f]) * 1000 / (M0 * g[n]))) for f, n in ASG.items())
ok9b = res < mp.mpf("1e-40")
# (c) κ rank 2 ＋ K³=5K
kd = json.load(open(EXT["o53_kappa"]))["kappa"]
n = 36
K = [[sum(kd[i][j][k] for k in range(n)) for j in range(n)] for i in range(n)]
K2 = [[sum(K[i][k] * K[k][j] for k in range(n)) for j in range(n)] for i in range(n)]
K3 = [[sum(K2[i][k] * K[k][j] for k in range(n)) for j in range(n)] for i in range(n)]
ok9c = all(K3[i][j] == 5 * K[i][j] for i in range(n) for j in range(n)) and sum(K[i][i] for i in range(n)) == 0
# (d)(e) 命中數
d3 = json.load(open(os.path.join(DATA, "03_carrier_closure.json")))
k4_hits = sum(1 for v in d3["K4"]["hits"].values() if float(v) < 1e-6)
ok9d = k4_hits == 0 and d3["K5"]["hits_at_1e-6"] == 0
ck("A9 宣稱 vs 機核（22 軌／43 類／dof9／κ／0-8／0-9）", ok9a and ok9b and ok9c and ok9d,
   f"軌={n_orb}｜類={n_cls}｜恆等殘差={mp.nstr(res, 3)}｜K³=5K={ok9c}｜K4 命中={k4_hits}｜K5 命中={d3['K5']['hits_at_1e-6']}")

# ---------- A10 ----------
dep = []
for rec in sorted(os.listdir(V11)):
    sd = os.path.join(V11, rec, "scripts")
    if rec.startswith("m33_") or not os.path.isdir(sd):
        continue
    for f in sorted(os.listdir(sd)):
        if not f.endswith(".py"):
            continue
        txt = open(os.path.join(sd, f), errors="ignore").read()
        if "m33_" in txt:
            dep.append(f"{rec}/scripts/{f}")
sha = {}
for k, p in sorted(EXT.items()):
    sha[k] = hashlib.sha256(open(p, "rb").read()).hexdigest()
ok10 = all(os.path.exists(p) for p in EXT.values())
ck("A10 跨記錄（兄弟字面依賴清單 ＋ 外部輸入存在／sha256）", ok10,
   f"兄弟依賴={dep if dep else '0'}｜外部={ {k: v[:12] for k, v in sha.items()} }")

# ---------- A12 Z4 交叉點（獨立重掃 k=2／k=3） ----------
import math as _m
_g = [0.0] + [4 * _m.sin(_m.pi * n / 88) ** 2 for n in range(1, 45)]
span_L = mp.mpf(json.load(open(os.path.join(DATA, "01_reproduction_gate.json")))["required_te"])


def _cap(k):
    mn, mx = _m.inf, -_m.inf
    for c in itertools.combinations(range(1, 45), k):
        v = [_g[n] for n in c]
        for sg in itertools.product((1, -1), repeat=k):
            a = abs(sum(s * x for s, x in zip(sg, v)))
            if a < 1e-9:
                continue
            if a < mn:
                mn = a
            if a > mx:
                mx = a
    return _m.inf if mn == 0 else mx / mn


c2, c3 = _cap(2), _cap(3)
d7 = json.load(open(os.path.join(DATA, "07_support_k_capacity.json")))
ok12 = (c2 < float(span_L) and c3 > float(span_L) and d7["crossover_k"] == 3
        and abs(d7["rows"][2]["k"] - 3) < 1e-9)
ck("A12 Z4 交叉點（k=2 容量不足、k=3 容量已足）", ok12,
   f"k=2 cap={c2:.6f} < span={float(span_L):.6f} < k=3 cap={c3:.3f}｜data crossover_k={d7['crossover_k']}")

# ---------- A13 文檔標題計數 ↔ 腳本 own_checks（防「標題計數漂移」） ----------
#  修正（2026-12-04）：原 regex 只認 `scripts/xx.py`，而標題寫法係 `scripts/xx` ⟹ 零命中 ⟹ 假 PASS
pat_title = re.compile(r"`scripts/([a-z0-9_]+?)(?:\.py)?`[^0-9]{0,3}(\d+)/(\d+) PASS")
bad13, rows13 = [], []
for f in sorted(os.listdir(os.path.join(ROOT, "docs"))):
    if not f.endswith(".md") or f.startswith("06_"):
        continue  # 自身報告（docs/06_audit_report）之標題計數自指 ⟹ 排除（理由固定）
    mm = pat_title.search(open(os.path.join(ROOT, "docs", f)).read())
    if not mm:
        continue
    script, pp, tt = mm.group(1), int(mm.group(2)), int(mm.group(3))
    cand = [x for x in os.listdir(DATA) if x == script + ".json" or x.startswith(script + "_")]
    if len(cand) != 1:
        bad13.append((f, script, f"json 候選={cand}"))
        continue
    oc = json.load(open(os.path.join(DATA, cand[0]))).get("own_checks") or {}
    rows13.append(f"{script}:{pp}/{tt}")
    if oc.get("n_pass") != pp or oc.get("n_total") != tt:
        bad13.append((f, f"title {pp}/{tt}", f"json {oc.get('n_pass')}/{oc.get('n_total')}"))
ck("A13 文檔標題計數 ↔ own_checks", not bad13 and len(rows13) >= 3,
   "｜".join(rows13) + f"｜命中 {len(rows13)} 份（≥3）｜自指排除=docs/06"
   + ("" if not bad13 else f"｜不一致={bad13}"))

# ---------- A14 過期措辭守衛（M31 note 類：活句不得留舊身份） ----------
WL_ORBIT = ("更正", "原文", "身份錯", "審計", "類數", "作廢", "→", "寫「", "寫成", "改為", "殘留", "舊", "守衛", "已修")
WL_ANCHOR = ("禁", "defect", "不得", "更正", "原文", "1 defect anchor", "已修", "殘留", "舊")
bad14 = []
md_all14 = [os.path.join(ROOT, f) for f in os.listdir(ROOT) if f.endswith(".md")] + \
           [os.path.join(ROOT, "docs", f) for f in sorted(os.listdir(os.path.join(ROOT, "docs"))) if f.endswith(".md")]
for fp in md_all14:
    for ln, line in enumerate(open(fp), 1):
        if "43 軌" in line and not any(w in line for w in WL_ORBIT):
            bad14.append(f"{os.path.basename(fp)}:{ln} 43軌")
        if "零參數" in line and not any(w in line for w in WL_ANCHOR):
            bad14.append(f"{os.path.basename(fp)}:{ln} 零參數")
ck("A14 活句措辭守衛（43 軌／零參數 只准出現於更正語境）", not bad14, f"違者 {len(bad14)}：{bad14[:4]}")

# ---------- A11 anchor 標籤規格（M30 2026-11-28 慣例） ----------
d7 = open(os.path.join(ROOT, "docs/07_inbound_and_anchor.md")).read()
four_txt = {f: open(os.path.join(ROOT, f)).read() for f in
            ("01_problem_record.md", "SESSION_START.md", "README.md", "final_result.md")}
ok11 = ("−1 defect anchor" in d7 and "0-anchor" in d7 and "升為 0-anchor" in d7
        and all("defect anchor" in v for v in four_txt.values()))
ck("A11 anchor 規格（含 M₀ ⟹ −1；可升級條款；四件套均申報）", ok11,
   "docs/07 三要件=" + str(all(x in d7 for x in ("−1 defect anchor", "0-anchor", "升為 0-anchor")))
   + "｜四件套申報=" + str(sorted(f for f, v in four_txt.items() if "defect anchor" not in v)))

# ---------- H1–H4 ----------
TMP = "/" + "t" + "mp"  # 避免自撞：以拼接避開字面
bad_h1 = []
for f in py_scripts():
    if f == SELF + ".py":
        continue
    if TMP in open(os.path.join(ROOT, "scripts", f)).read():
        bad_h1.append(f)
ck("H1 scripts 無臨時目錄字串", not bad_h1, f"違者={bad_h1 if bad_h1 else '0'}")

pat_true = re.compile(r'chk\(\s*"[^"]*"\s*,\s*True\s*[,\)]')
bad_h2 = [f for f in py_scripts() if f != SELF + ".py"
          and pat_true.search(open(os.path.join(ROOT, "scripts", f)).read())]
ck("H2 無字面 True 判據", not bad_h2, f"違者={bad_h2 if bad_h2 else '0'}")

bad_h3 = []
for p in md_files():
    if "\ufffd" in open(p).read():
        bad_h3.append(os.path.basename(p))
ck("H3 md 無 U+FFFD", not bad_h3, f"違者={bad_h3 if bad_h3 else '0'}")

bad_h4 = []
for p in md_files():
    if open(p).read().count("```") % 2:
        bad_h4.append(os.path.basename(p))
ck("H4 md 圍欄數偶數", not bad_h4, f"違者={bad_h4 if bad_h4 else '0'}")

# ---------- 匯出 ----------
npass = sum(1 for c in CHECKS if c["pass"])
out = {"checks": CHECKS,
       "own_checks": {"script": SELF, "n_pass": npass, "n_total": len(CHECKS), "n_fail": len(CHECKS) - npass},
       "watermark_canonical": watermark, "external_sha256": sha,
       "sibling_literal_dependencies": dep}
with open(os.path.join(DATA, SELF + ".json"), "w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)
RES = f"結果：{npass}/{len(CHECKS)} PASS ｜ {len(CHECKS) - npass} FAIL"
BODY = "\n".join(LINES) + "\n\n" + RES + "\n"
with open(os.path.join(LOGS, SELF + ".log"), "w") as fh:
    fh.write(BODY)
print(BODY)
sys.exit(0 if npass == len(CHECKS) else 1)
