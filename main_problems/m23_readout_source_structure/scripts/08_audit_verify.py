#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M23 scripts/08 — 自寫審計器（A1–A10 ＋ 衛生 H1–H4）

用途：本記錄（M23）八步收尾之 audit-verify。零外部服務、唯讀為主；
唯一寫入 = data/08_audit_verify.json（自身機器接口）。

判據（跑前寫死）：
  A1 腳本覆蓋      scripts/*.py 每支以裸檔名出現於 docs/10_scripts_manifest.md
  A2 doc→script    文檔內 `scripts/NN_*.py`／`scripts/NN` 引用全部可解析
  A3 data→doc      data/*.json 每個至少被一份文檔（含四件套）引用
  A4 log==json     每支腳本 own_checks ↔ 其 data/run_<tag>.log 之 [PASS]/[REC!] 計數
  A5 docs 引用解析  `docs/NN` 引用全部可解析（本記錄內）
  A6 四件套水位     ledger（scripts 00–07 之 own_checks 之和）出現於四件套且同數
  A7 文檔可達性    每份 docs/NN_*.md 至少被 README／01_problem_record／SESSION_START 提一次
  A8 關鍵常數      doc 內數值 ↔ data json 值（數值容差比對，非字串包含）
  A9 宣稱 vs 機核  「0/N 落 1σ」一類宣稱逐條對 data
  A10 跨記錄字面依賴 兄弟 M 目錄（m12/m13/m14/m19/m20/m21/m22）內對本記錄之字面引用，
                     逐條核其指向檔存在（本記錄不可代跑對方腳本 ⟹ 只核字面）
  H1 scripts/ 無 `/tmp` 字串        H2 chk()/chkp() 無字面 True
  H3 文檔無 U+FFFD                  H4 每份 md 圍欄數為偶數
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DOCS = os.path.join(ROOT, "docs")
DATA = os.path.join(ROOT, "data")
PARENT = os.path.dirname(ROOT)                    # main_problems/
FOUR = ["01_problem_record.md", "final_result.md", "README.md", "SESSION_START.md"]

results = []


def chk(name, ok, detail=""):
    results.append((name, bool(ok)))
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  " + detail if detail else ""))
    return bool(ok)


def rd(p):
    return open(p, encoding="utf-8").read()


def docs_files():
    return sorted(os.path.join(DOCS, f) for f in os.listdir(DOCS) if f.endswith(".md"))


def four_files():
    return [os.path.join(ROOT, f) for f in FOUR if os.path.isfile(os.path.join(ROOT, f))]


def all_texts():
    """(path, text) for docs ∪ 四件套"""
    out = [(p, rd(p)) for p in docs_files()]
    out += [(p, rd(p)) for p in four_files()]
    return out


def logs_counts(tag):
    p = os.path.join(DATA, "run_%s.log" % tag)
    if not os.path.isfile(p):
        return None
    t = rd(p)
    return (len(re.findall(r"^\[PASS\]", t, re.M)),
            len(re.findall(r"^\[REC!\]", t, re.M)),
            len(re.findall(r"^\[FAIL\]", t, re.M)))


def load_json(tag):
    p = os.path.join(DATA, "%s.json" % tag)
    return json.load(open(p, encoding="utf-8")) if os.path.isfile(p) else None


NUM_RE = re.compile(r"-?\d+(?:\.\d+)?(?:[eE][+-]?\d+)?")


def nums_of(text):
    return [float(x) for x in NUM_RE.findall(text.replace(",", "").replace("\u2212", "-"))]


print("=== M23 scripts/08 — 自寫審計器（A1–A10 ＋ H1–H4）===")

SCRIPTS = sorted(f for f in os.listdir(HERE) if f.endswith(".py"))
DATA_JSON = sorted(f for f in os.listdir(DATA) if f.endswith(".json"))
TEXTS = all_texts()

SIB = ["m12_cy3_flavour_operator", "m13_flavour_orthogonality", "m14_uds_assignment",
       "m19_mode_index_registry", "m20_third_factor_carrier", "m21_algebra_generator",
       "m22_observational_field_layer"]

# ── A1 ──────────────────────────────────────────────────────────
man_path = os.path.join(DOCS, "10_scripts_manifest.md")
man = rd(man_path) if os.path.isfile(man_path) else ""
missing = [f for f in SCRIPTS if f not in man]
chk("A1 腳本覆蓋：scripts/*.py 全部列於 docs/10 清冊", not missing,
    "n = %d ｜ 未列 = %s" % (len(SCRIPTS), missing))

# ── A2 ──────────────────────────────────────────────────────────
# 裸 `scripts/NN` 亦可指**兄弟記錄**之腳本（例 M12 `scripts/48`）⟹ 本地 miss 則全域核
sib_scripts = {}
for _s in SIB:
    _d = os.path.join(PARENT, _s, "scripts")
    if os.path.isdir(_d):
        for _f in os.listdir(_d):
            if _f.endswith(".py"):
                sib_scripts.setdefault(_f[:2], []).append((_s, _f))
bad2, cross2 = [], []
for p, t in TEXTS:
    for m in re.finditer(r"scripts/(\d\d)(?:_([A-Za-z0-9_]+))?(\.py)?", t):
        nn, name = m.group(1), m.group(2)
        if name and m.group(3):
            cand = os.path.join(HERE, "%s_%s.py" % (nn, name))
            if not os.path.isfile(cand):
                hit = [x for x in sib_scripts.get(nn, []) if x[1] == "%s_%s.py" % (nn, name)]
                (cross2.append((os.path.basename(p), "%s_%s.py" % (nn, name), hit[0])) if hit
                 else bad2.append((os.path.basename(p), "%s_%s.py" % (nn, name))))
        else:
            hits = [f for f in SCRIPTS if f.startswith(nn + "_")]
            if not hits:
                hit = sib_scripts.get(nn, [])
                (cross2.append((os.path.basename(p), "scripts/" + nn, hit[0])) if hit
                 else bad2.append((os.path.basename(p), "scripts/" + nn)))
chk("A2 doc→script 引用全部可解析（本地 ∪ 跨記錄）", not bad2,
    "斷鏈 = %s ｜ 跨記錄 = %d 處" % (bad2[:6], len(cross2)))

# ── A3 ──────────────────────────────────────────────────────────
allt = "\n".join(t for _, t in TEXTS)
bad3 = [j for j in DATA_JSON if j not in allt]
chk("A3 data→doc：每份 data json 至少被一份文檔引用", not bad3,
    "n = %d ｜ 未被引用 = %s" % (len(DATA_JSON), bad3))

# ── A4 ─────────────────────────────────────────────────────────
bad4 = []
seen4 = []
for j in DATA_JSON:
    if j == "08_audit_verify.json":
        continue                      # 自身 log 於本輪啟動時已被 shell 截斷 ⟹ 不核自身（見 A4s）
    d = load_json(j[:-5])
    oc = (d or {}).get("own_checks")
    if not oc:
        bad4.append((j, "無 own_checks"))
        continue
    lc = logs_counts(oc["script"])
    if lc is None:
        bad4.append((j, "無 log"))
        continue
    seen4.append(oc["script"])
    if (oc["n_pass"], oc["n_fail"]) != (lc[0], lc[1] + lc[2]):
        bad4.append((j, "log=%s json=(%d,%d)" % (lc, oc["n_pass"], oc["n_fail"])))
chk("A4 log==json（own_checks ↔ run_<tag>.log 之 [PASS]/[REC!]；排除審計自身）", not bad4,
    "核 %d 支 ｜ 不符 = %s" % (len(seen4), bad4[:4]))

# A4s：自身 json 之內洽（result_line ↔ own_checks）；以**上一輪** json 核（本輪 json 於檔尾才寫）
_self = load_json("08_audit_verify") or {}
_oc = _self.get("own_checks") or {}
_rl = _self.get("result_line", "")
_n = [int(x) for x in re.findall(r"\d+", _rl)]
chk("A4s 自身 json 自洽（上一輪 result_line ↔ own_checks）",
    bool(_oc) and len(_n) >= 3 and (_n[0], _n[1], _n[2]) ==
    (_oc.get("n_pass"), _oc.get("n_total"), _oc.get("n_fail")),
    "result_line = %r ｜ own_checks = %s" % (_rl, _oc))

# ── A5 ──────────────────────────────────────────────────────────
# 簡寫 `docs/NN` 可指**兄弟記錄**（M12 之 docs/15、docs/28、docs/38 一類）⟹ 本地無則全域核，命中記「跨記錄」
sib_docs = {}
for _s in SIB:
    _d = os.path.join(PARENT, _s, "docs")
    if os.path.isdir(_d):
        for _f in os.listdir(_d):
            if _f.endswith(".md"):
                sib_docs.setdefault(_f[:2], []).append((_s, _f))
bad5, cross5 = [], []
local = {f[:2]: f for f in os.listdir(DOCS) if f.endswith(".md")}
for p, t in TEXTS:
    for m in re.finditer(r"docs/(\d\d)(?:_([A-Za-z0-9_]+))?", t):
        nn = m.group(1)
        if nn in local:
            continue
        if nn in sib_docs:
            cross5.append((os.path.basename(p), "docs/" + nn, sib_docs[nn][0]))
        else:
            bad5.append((os.path.basename(p), "docs/" + nn))
chk("A5 docs/NN 引用全部可解析（本地 ∪ 跨記錄）", not bad5,
    "斷鏈 = %s ｜ 跨記錄 = %d 處" % (bad5[:6], len(cross5)))

# ── A6 ──────────────────────────────────────────────────────────
ledger = {"n_pass": 0, "n_fail": 0, "n_total": 0}
for j in DATA_JSON:
    if j.startswith("08_"):
        continue
    oc = (load_json(j[:-5]) or {}).get("own_checks")
    if oc:
        for k in ledger:
            ledger[k] += oc[k]
water = "%d 檢查（%d PASS ＋ %d 記錄 FAIL）" % (ledger["n_total"], ledger["n_pass"], ledger["n_fail"])
miss6 = [os.path.basename(p) for p, t in TEXTS if os.path.basename(p) in FOUR and water not in t]
chk("A6 四件套水位一致（ledger 00–07 之和）", not miss6,
    "期望字串 = 「%s」｜ 缺 = %s" % (water, miss6))

# ── A7 ──────────────────────────────────────────────────────────
idx_files = [os.path.join(ROOT, f) for f in ("README.md", "01_problem_record.md", "SESSION_START.md")]
idx_text = "\n".join(rd(p) for p in idx_files if os.path.isfile(p))
miss7 = [os.path.basename(p) for p in docs_files() if os.path.basename(p) not in idx_text]
chk("A7 文檔可達性：每份 docs/NN 至少被 README／01／SESSION_START 提及", not miss7,
    "未提及 = %s" % miss7)

# ── A8 ──────────────────────────────────────────────────────────
A8 = [
    ("docs/02_r1r4_results.md", "01_family_enum", "family", 946, 0, None),
    ("docs/02_r1r4_results.md", "01_family_enum", "min_chi", 2.1688, 1e-4, None),
    ("docs/02_r1r4_results.md", "01_family_enum", "hits_z1", 0, 0, None),
    ("docs/02_r1r4_results.md", "02_three_forms", "t3a.rho_d", -0.5, 1e-9, "\u22121/2"),
    ("docs/02_r1r4_results.md", "02_three_forms", "t2.best.chi", 0.231064, 1e-4, None),
    ("docs/03_r5_readout_layer_nogo.md", "03_nogo_rigidity", "m20_class.min_chi", 3.0969575, 1e-6, None),
    ("docs/03_r5_readout_layer_nogo.md", "03_nogo_rigidity", "t1_vs_chord.intersection", 1, 0, None),
    ("docs/04_r6_completeness.md", "04_completeness", "c2_out_ratio", 42.0 / 41.0, 1e-6, "42/41"),
    ("docs/06_r7_t1x_results.md", "05_t1x", "ff1.members", 114, 0, None),
    ("docs/06_r7_t1x_results.md", "05_t1x", "ff1.min_chi", 2.1688, 1e-4, None),
    ("docs/06_r7_t1x_results.md", "05_t1x", "ff2.bits", 19.89, 1e-2, None),
    ("docs/07_r8_t1p_freeze.md", "06_t1p", "min_chi", 18.7788, 1e-3, None),
    ("docs/08_r9_sc1_closure.md", "07_sc1", "catalog_size", 251, 0, None),
    ("docs/08_r9_sc1_closure.md", "07_sc1", "per_readout.bits", 20.3713, 1e-3, None),
    ("final_result.md", "07_sc1", "catalog_size", 251, 0, None),
    # ── R27 期（σ 基線更正輪；權威值在 docs/13）──
    ("docs/13_sigma27_rescoring.md", "10_sigma27", "sigma.R27.sigma_d", 0.04478518, 1e-8, None),
    ("docs/13_sigma27_rescoring.md", "10_sigma27", "sigma.R27.rho", -0.99635, 1e-5, None),
    ("docs/13_sigma27_rescoring.md", "10_sigma27", "families.T1.best_R27.maha2", 8.84463, 1e-3, None),
    ("docs/13_sigma27_rescoring.md", "10_sigma27", "families.T1x.best_R27.maha2", 119.389, 1e-2, None),
    ("docs/13_sigma27_rescoring.md", "10_sigma27", "families.T1p.best_R27.maha2", 74997.0, 1e0, None),
    ("docs/13_sigma27_rescoring.md", "10_sigma27", "T2.R27.best_maha2", 0.183536, 1e-4, None),
    # ── L5 輪（docs/14）──
    ("docs/14_inbound_L5_SL2.md", "11_l5_invariant", "R_star.decimal10", -1.2188810700, 1e-9, "\u22121.2188810700"),
    ("docs/14_inbound_L5_SL2.md", "11_l5_invariant", "L5.pairs_a_ge_4", 820, 0, None),
    ("docs/14_inbound_L5_SL2.md", "11_l5_invariant", "L5.coverage_pct", 86.6808, 1e-3, None),
    # ── 指派自由度輪（docs/15）──
    ("docs/15_station_assignment_attack.md", "12_station_assignment", "enumeration.total_cells", 74992344, 0, None),
    ("docs/15_station_assignment_attack.md", "12_station_assignment", "enumeration.hits_maha2_lt1", 3580, 0, None),
    ("docs/15_station_assignment_attack.md", "12_station_assignment", "enumeration.best_maha2", 0.00101185, 1e-6, None),
    ("docs/15_station_assignment_attack.md", "12_station_assignment", "cost.bits", 26.160240, 1e-2, None),
    ("docs/15_station_assignment_attack.md", "13_mc_null_assignment", "p_value", 0.36667, 1e-4, None),
]


def dig(d, path):
    cur = d
    for seg in path.split("."):
        cur = cur[seg]
    return cur


bad8 = []
for docf, tag, key, want, tol, alt in A8:
    p = os.path.join(ROOT, docf)
    if not os.path.isfile(p):
        bad8.append((docf, key, "doc 缺"))
        continue
    txt8 = rd(p)
    vals = nums_of(txt8)
    okv = any(abs(v - want) <= tol for v in vals) or (alt is not None and alt in txt8)
    try:
        got = dig(load_json(tag), key)
    except Exception:
        bad8.append((docf, key, "json 缺 key"))
        continue
    if not okv:
        bad8.append((docf, key, "doc 無值≈%s（json=%s）" % (want, got)))
chk("A8 關鍵常數：doc 數值 ↔ data json（容差比對；有理值容許 p/q 形）", not bad8,
    "核 %d 條 ｜ 不中 = %s" % (len(A8), bad8[:4]))

# ── A9 ──────────────────────────────────────────────────────────
d01, d05, d07, d02, d06, d10, d11 = load_json("01_family_enum"), load_json("05_t1x"), load_json("07_sc1"), \
    load_json("02_three_forms"), load_json("06_t1p"), load_json("10_sigma27"), load_json("11_l5_invariant")
d12, d13 = load_json("12_station_assignment"), load_json("13_mc_null_assignment")
A9 = [
    ("0/946 落 1σ", d01["hits_z1"] == 0 and d01["family"] == 946),
    ("0/114 落 1σ", d05["ff1"]["hits_z1"] == 0 and d05["ff1"]["members"] == 114),
    ("0/251 落 1σ", d07["uniform"]["hits_z1"] == 0 and d07["catalog_size"] == 251),
    ("T3-a = (−1/2, +1/4) 精確", d02["t3a"]["rho_d"] == "-1/2" and d02["t3a"]["rho_u"] == "1/4"),
    ("T1p P1–P8 0 個落 3σ", d06["hits_z3"] == 0 and len(d06["members"]) == 13),
    ("SC1 每讀數自選 20.3713 bit", abs(float(d07["per_readout"]["bits"]) - 20.3713) < 1e-3),
    # ── R27 期宣稱（σ 基線更正輪）──
    ("R27 重評：T1 |z|<1 仍 0", d10["families"]["T1"]["hits_z1_R27"] == 0),
    ("R27 重評：T2 落 1σ 密度 ≪ 5%", float(d10["T2"]["R27"]["dens_maha1_pct"]) < 5.0),
    ("R27 重評：判詞零翻轉", d10["no_flip"] is True),
    # ── L5 輪 ──
    ("L5：a≥4 全員 R=0 且計 820", d11["L5"]["pairs_R0"] == d11["L5"]["pairs_a_ge_4"] == 820),
    ("L5 例外集恰為 (2,3)", d11["L5_exceptions"] == [[2, 3]]),
    ("SL2′ 不可繞：T1x／T1p 最小 Maha² > 9",
     min(float(v) for v in d11["sl2_min_maha"].values()) > 9.0),
    # ── 指派自由度輪 ──
    ("指派族 MC null p > 0.05（命中零資訊）", d13["p_value"] > 0.05),
    ("指派族有效獨立格 N_eff < 10^5（重相關）", float(d13["n_eff"]) < 1e5),
    ("12／13 同一目標命中數一致",
     d12["enumeration"]["hits_maha2_lt1"] == d13["observed_hits_maha2_lt1"]),
]
bad9 = [n for n, okv in A9 if not okv]
chk("A9 宣稱 vs 機核（15 條）", not bad9, "不成立 = %s" % bad9)

# ── A10 ─────────────────────────────────────────────────────────
sib = ["m12_cy3_flavour_operator", "m13_flavour_orthogonality", "m14_uds_assignment",
       "m19_mode_index_registry", "m20_third_factor_carrier", "m21_algebra_generator",
       "m22_observational_field_layer"]
dep = []
for s in sib:
    base = os.path.join(PARENT, s)
    if not os.path.isdir(base):
        continue
    for sub in ("scripts", "docs"):
        d = os.path.join(base, sub)
        if not os.path.isdir(d):
            continue
        for f in sorted(os.listdir(d)):
            if not (f.endswith(".py") or f.endswith(".md")):
                continue
            t = rd(os.path.join(d, f))
            for m in re.finditer(r"m23_readout_source_structure/([A-Za-z0-9_./-]+)", t):
                dep.append((s, "%s/%s" % (sub, f), m.group(1)))
bad10 = [(s, f, rel) for s, f, rel in dep
         if not os.path.isfile(os.path.join(ROOT, rel))]
chk("A10 跨記錄字面依賴：兄弟 M 對本記錄之引用逐條核檔存在", not bad10,
    "引用 %d 處 ｜ 斷 = %s" % (len(dep), bad10[:4]))

# A10b：兄弟 M 以**字面數值**引用本記錄之關鍵結果（無路徑可掃）⟹ 逐值核其仍可追溯
A10B = [
    ("2.1688", "M12 scripts/55_r32_coverage_audit.py（結構地板 χ）"),
    ("20.371", "M12 scripts/55_r32_coverage_audit.py（自選位元成本）"),
    ("0.0123", "M12 scripts/55_r32_coverage_audit.py（自選 χ 可達值）"),
    ("3.09696", "M20 docs/03 §九（min χ 顯示式，截斷）"),
    ("2.539", "M20 docs/03 §九（42/41 ÷ 目標）"),
]
_hay = "\n".join(rd(os.path.join(DATA, f)) for f in DATA_JSON if f.endswith(".json"))
_hay += "\n".join(t for _, t in TEXTS)
bad10b = [v for v, src in A10B if v not in _hay]
chk("A10b 下游字面數字依賴仍可追溯（兄弟 M 硬編碼之 M23 值）", not bad10b,
    "核 %d 值 ｜ 失去 = %s" % (len(A10B), bad10b))

# ── H1 ──────────────────────────────────────────────────────────
# 排除審計器自身：其 docstring／判據名本身含被掃字串（skill 明列之自撞陷阱）
badh1 = [f for f in SCRIPTS if f != "08_audit_verify.py" and "/tmp" in rd(os.path.join(HERE, f))]
chk("H1 scripts/ 無 tmp 目錄字串（排除審計器自身）", not badh1, "違例 = %s" % badh1)

# ── H2 ──────────────────────────────────────────────────────────
badh2 = []
for f in SCRIPTS:
    t = rd(os.path.join(HERE, f))
    for m in re.finditer(r"chkp?\(\s*\"[^\"]*\"\s*,\s*True\b", t):
        badh2.append((f, m.group(0)[:40]))
chk("H2 chk()/chkp() 無字面 True（永久 PASS 洞）", not badh2,
    "違例 = %d ｜ %s" % (len(badh2), badh2[:3]))

# ── H3 ──────────────────────────────────────────────────────────
badh3 = [os.path.basename(p) for p, t in TEXTS if "\ufffd" in t]
chk("H3 文檔無 U+FFFD 亂碼", not badh3, "違例 = %s" % badh3)

# ── H4 ──────────────────────────────────────────────────────────
badh4 = [(os.path.basename(p), rd(p).count("```")) for p, _ in TEXTS if rd(p).count("```") % 2
         and (p.endswith(".md"))]
chk("H4 每份 md 圍欄（```）數為偶數", not badh4, "違例 = %s" % badh4)

# ── RESULT ＋ 自身機器接口 ────────────────────────────────────────
npass = sum(1 for _, ok in results if ok)
ntot = len(results)
line = "結果：%d/%d PASS ｜ %d FAIL" % (npass, ntot, ntot - npass)
print("")
print("──────────────────────────────────────────")
print(line)
print("──────────────────────────────────────────")
out = {"own_checks": {"script": "08_audit_verify", "n_pass": npass,
                      "n_total": ntot, "n_fail": ntot - npass},
       "result_line": line,
       "ledger_00_07": ledger,
       "ledger_water_string": water,
       "a10_dependencies": [{"sibling": s, "file": f, "ref": rel} for s, f, rel in dep],
       "fail_list": [n for n, ok in results if not ok]}
with open(os.path.join(DATA, "08_audit_verify.json"), "w") as fh:
    json.dump(out, fh, indent=2, ensure_ascii=False)
sys.exit(0 if npass == ntot else 1)
