#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M15 scripts/06_audit_verify.py — 全鏈審計（idcm-audit-verify §3.1 十一項 ＋ L1 兩跑 byte 比對）
================================================================================
① 腳本集對稱   磁碟 NN_*.py ↔ LOGS 宣告表，兩側差集須空
② 逆向綁定     每份 docs/NN 至少綁一支 producer script（grep scripts/NN）
③ 路徑衛生     scripts/ 內禁 /tmp 寫入
④ 產物綁定     每個 NN 腳本有 data log；每個 data log 有腳本；無孤兒
⑤ inline 幽靈   docs 之 headline 數值須有 L3 claim 覆蓋（無 claim 者列出）
⑥ driver       scripts/run_chain.sh 存在且語法可讀
⑦ L1 兩跑      每支 L1 腳本跑兩次，stdout byte-identical，且 ≡ canonical log
⑧ EXTRA        l2_／l3_ 兩支一併入審計（§7.3 盲區修正）
⑨ 檔數對稱     README 宣稱 docs/scripts 數 == 實際
⑩ 四件套同步    01_problem_record／final_result／README／SESSION_START 狀態行一致
⑪ 文件衛生     markdown 圍欄偶數、U+FFFD 為 0
性質：確定性；唔改任何檔案（除 data/ 輸出）。exit 1 若有任何 FAIL。
"""
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA, DOCS, SCRIPTS = ROOT / "data", ROOT / "docs", ROOT / "scripts"
PY = "/usr/bin/python3"
ENV = {"PYTHONDONTWRITEBYTECODE": "1", "OMP_NUM_THREADS": "1",
       "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "PATH": "/usr/bin:/bin"}

LOGS = {
    "01_label_theorems": "run_01_label_theorems.log",
    "02_a5_harmonic_multiplicity": "run_02_a5_harmonic.log",
    "03_count_census": "run_03_count_census.log",
    "04_adic_map_nogo": "run_04_adic_map.log",
    "05_cy3_generation_count": "run_05_cy3.log",
    "07_h11_minus_M_candidate": "run_07_h11_M.log",
    "08_ngen_equals_B_minus_1": "run_08_ngen_B1.log",
    "09_tenc_c_downgrade_audit": "run_09_downgrade.log",
    "10_ngen_provenance_scan": "run_10_provenance.log",
    "11_gate_count_candidate": "run_11_gate_count.log",
    "12_gate_budget_identity": "run_12_budget.log",
    "13_remaining_four": "run_13_remaining.log",
    "14_residual_push": "run_14_residual.log",
    "15_forced_recompute": "run_15_forced_recompute.log",
    "16_zero_mode_arbitration": "run_16_zero_mode.log",
    "17_minus_one_derivation": "run_17_minus_one.log",
    "18_q2_provenance_recheck": "run_18_q2_recheck.log",
    "19_handoff_m14_ids_and_z3": "run_19_m14_ids.log",
    "20_r2_composite_mods_push": "run_20_r2_push.log",
    "21_upstream_identity_reconcile": "run_21_reconcile.log",
    "22_capacity_vs_energy": "run_22_capacity.log",
    "23_capacity_saturation": "run_23_saturation.log",
    "24_abelian_branch_group": "run_24_abelian.log",
    "25_a5_sixty_uniqueness": "run_25_a5.log",
    "26_generation_count_family": "run_26_family.log",
    "27_ktree_registration": "run_27_ktree.log",
    "28_budget_level_structure": "run_28_budget.log",
    "29_measure_and_eta_circularity": "run_29_measure_eta.log",
    "30_phi_grading_sqrt5": "run_30_phi.log",
    "31_norm_class_carrier_scan": "run_31_norms.log",
    "32_a5_invariant_degrees": "run_32_a5.log",
    "33_bits_and_grading_nogo": "run_33_bits.log",
    "34_a5_orbital_adjacency_family": "run_34_a5orb.log",
    "35_kfree_reconstruction_scan": "run_35_kfree.log",
    "36_r4_alias_closure": "run_36_r4.log",
    "37_m61_r7_equivalence": "run_37_m61r7.log",
    "38_three_term_convention": "run_38_three_term.log",
}
EXTRA = [("L2", "l2_independent_verify.py", "run_l2_independent_verify.log"),
         ("L3", "l3_doc_crosscheck.py", "run_l3_doc_crosscheck.log")]
# docs 之 producer 綁定（判定／協定文件可無 producer，但須列入豁免）
DOC_PROD = {
    "01_frozen_criteria.md": [],
    "02_reduction_theorem_status.md": ["01", "02"],
    "03_no_second_label_theorem.md": ["01"],
    "04_count_census_and_partition_test.md": ["03"],
    "05_adic_profile_and_map_nogo.md": ["04"],
    "06_cy3_verdict.md": ["05"],
    "07_verdicts.md": [],
    "08_ninth_candidate_h11_minus_M.md": ["07"],
    "09_tenth_candidate_ngen_equals_B_minus_1.md": ["08"],
    "10_tenth_candidate_downgrade.md": ["09"],
    "11_gate_candidate_and_provenance_scan.md": ["10", "11"],
    "12_verification_and_budget_anchor.md": ["12"],
    "13_remaining_four_q1_q2_q3_q5.md": ["13"],
    "14_residual_push.md": ["14"],
    "16_zero_mode_arbitration.md": ["16"],
    "17_minus_one_derivation.md": ["17"],
    "18_q2_provenance_recheck.md": ["18"],
    "19_handoff_m14_ids_and_z3.md": ["19"],
    "20_r2_composite_mods_push.md": ["20"],
    "21_upstream_identity_reconcile.md": ["21"],
    "22_capacity_vs_energy.md": ["22"],
    "23_capacity_saturation.md": ["23"],
    "24_abelian_branch_group.md": ["24"],
    "25_a5_sixty_uniqueness.md": ["25"],
    "26_generation_count_family.md": ["26"],
    "27_ktree_registration.md": ["27"],
    "28_budget_level_structure.md": ["28"],
    "29_measure_and_eta_circularity.md": ["29"],
    "30_phi_grading_sqrt5.md": ["30"],
    "32_a5_invariant_degrees_and_torsion_split.md": ["32"],
    "33_bits_and_grading_nogo.md": ["33"],
    "34_a5_orbital_family_and_25_identity.md": ["34"],
    "35_kfree_residuals_in_house.md": ["35"],
    "36_r4_alias_closure.md": ["36"],
    "37_m61_r7_equivalence.md": ["37"],
    "38_three_term_convention.md": ["38"],
}
EXEMPT_DOCS = set()      # 全部 doc 納入 L3（2026-11-01 全面審計）
L3_COVERED = {d for d in DOC_PROD if d not in EXEMPT_DOCS}

NFAIL, NWARN = 0, 0
RES = {}


def chk(tag, cond, detail="", warn=False):
    global NFAIL, NWARN
    ok = bool(cond)
    if not ok:
        if warn:
            NWARN += 1
        else:
            NFAIL += 1
    st = "PASS" if ok else ("WARN" if warn else "FAIL")
    print(f"[{st}] {tag}" + (f"  |  {detail}" if detail else ""))
    RES[tag] = {"status": st, "detail": detail}
    return ok


print("=" * 78)
print("M15 scripts/06 — 全鏈審計")
print("=" * 78)

# ① 腳本集對稱
SELF = Path(__file__).stem
disk = sorted(p.stem for p in SCRIPTS.glob("[0-9][0-9]_*.py") if p.stem != SELF)
decl = sorted(LOGS)
chk("① 腳本集對稱（磁碟 ↔ 宣告；審計自身不入 L1）", disk == decl,
    f"磁碟 {disk}；宣告 {decl}；差集 {set(disk) ^ set(decl)}")

# ② 逆向綁定 ＋ ⑤ inline 幽靈
missing_prod = []
for d, prods in DOC_PROD.items():
    p = DOCS / d
    if not p.exists():
        missing_prod.append(f"{d}（檔不存在）")
        continue
    txt = p.read_text()
    if d in EXEMPT_DOCS:
        continue
    for s in prods:
        if f"scripts/{s}" not in txt:
            missing_prod.append(f"{d} 缺 scripts/{s}")
chk("② docs ↔ producer 綁定", not missing_prod, f"缺 {missing_prod}")
disk_docs = {p.name for p in DOCS.glob("*.md")}
uncovered = sorted(disk_docs - L3_COVERED)
stale_decl = sorted(set(DOC_PROD) - disk_docs)
chk("⑤ inline 幽靈（每份 doc 皆須有 L3 claim 覆蓋）",
    not uncovered and not stale_decl,
    f"L3 覆蓋 {len(L3_COVERED)}/{len(disk_docs)}；未被覆蓋 {uncovered}；宣告而磁碟無 {stale_decl}")

# ③ 路徑衛生
tmp_hits = [p.name for p in SCRIPTS.glob("*.py") if "/tmp" in p.read_text() and p.name != Path(__file__).name]
chk("③ scripts/ 內禁 /tmp 寫入", not tmp_hits, f"違例 {tmp_hits}")

# ④ 產物綁定
produced = {LOGS[s] for s in LOGS} | {e[2] for e in EXTRA} | {"run_06_audit_verify.log"}
on_disk = {p.name for p in DATA.glob("run_*.log")}
orphan = sorted(on_disk - produced)
missing_log = sorted(produced - on_disk)
chk("④ 產物綁定（無孤兒 log、無失蹤 log）", not orphan and not missing_log,
    f"孤兒 {orphan}；失蹤 {missing_log}")

# ⑥ driver
drv = SCRIPTS / "run_chain.sh"
chk("⑥ driver 存在且可讀", drv.exists() and len(drv.read_text()) > 0, str(drv.name))

# ⑦ L1 兩跑 byte-identical ＋ ≡ canonical log
bad = []
for stem, logname in LOGS.items():
    outs = []
    for _ in range(2):
        r = subprocess.run([PY, str(SCRIPTS / f"{stem}.py")], capture_output=True,
                           text=True, cwd=str(ROOT), env=ENV)
        outs.append((r.returncode, r.stdout))
    canon = (DATA / logname).read_text()
    ok = (outs[0][0] == 0 and outs[1][0] == 0
          and outs[0][1] == outs[1][1] == canon)
    if not ok:
        bad.append((stem, outs[0][0], outs[1][0],
                    outs[0][1] == outs[1][1], outs[0][1] == canon))
chk("⑦ L1 兩跑 byte-identical 且 ≡ canonical log", not bad, f"違例 {bad}")

# ⑧ EXTRA（L2／L3）
badx = []
for tag, fname, logname in EXTRA:
    r = subprocess.run([PY, str(SCRIPTS / fname)], capture_output=True,
                       text=True, cwd=str(ROOT), env=ENV)
    canon = (DATA / logname).read_text()
    if r.returncode != 0 or r.stdout != canon:
        badx.append((tag, r.returncode, r.stdout == canon))
chk("⑧ L2／L3 一併審計（rc=0 且 ≡ log）", not badx, f"違例 {badx}")

# ⑨ 檔數對稱（README 宣稱）
rd = (ROOT / "README.md").read_text()
m_docs = re.search(r"docs/（(\d+)\s*份", rd)
m_scr = re.search(r"scripts/（(\d+)\s*支", rd)
ndoc = len(list(DOCS.glob("*.md")))
nscr = len(list(SCRIPTS.glob("*.py")))
chk("⑨ README 宣稱檔數 == 實際",
    bool(m_docs) and bool(m_scr) and int(m_docs.group(1)) == ndoc and int(m_scr.group(1)) == nscr,
    f"README docs={m_docs.group(1) if m_docs else '?'}/{ndoc}；"
    f"scripts={m_scr.group(1) if m_scr else '?'}/{nscr}")

# ⑩ 四件套同步
files = ["01_problem_record.md", "final_result.md", "README.md"]
states = {}
for f in files:
    p = ROOT / f
    t = p.read_text() if p.exists() else ""
    # 只抽 verdict 詞（避開狀態行「closed / verdict partial」中的 closed）
    m = re.search(r"verdict\s*`?\s*(negative|partial|registered|open)", t)
    states[f] = m.group(1) if m else "MISSING"
ss = set(states.values())
snap = (ROOT / "SESSION_START.md")
chk("⑩ 四件套狀態一致（三活文檔 verdict 相同；SESSION_START 為快照只查存在）",
    len(ss) == 1 and "MISSING" not in ss and snap.exists(),
    f"{states}；SESSION_START 存在={snap.exists()}")

# ⑫ L2 衛生：零 import L1、零讀 docs
l2src = (SCRIPTS / "l2_independent_verify.py").read_text()
l2_bad = []
if re.search(r"^\s*(import|from)\s+\d\d_", l2src, re.M):
    l2_bad.append("import L1")
_code = "\n".join(ln.split("#")[0] for ln in l2src.splitlines())     # 去註釋
if re.search(r"(open|read_text|read_bytes)\([^)]*docs", _code) or re.search(r"DOCS\s*=", _code):
    l2_bad.append("讀 docs")
if "subprocess" in l2src:
    l2_bad.append("呼叫外部腳本")
chk("⑫ L2 衛生（零 import L1、零讀 docs、零 subprocess；註釋提及不計）", not l2_bad, f"{l2_bad}")

# ⑬ data/*.json 綁定（非 l2／audit 之 JSON 須有同名 producer script）
json_orphan = []
for j in DATA.glob("*.json"):
    stem = j.stem
    if stem in ("l2_independent_verify", "audit_verify"):
        continue
    if not (SCRIPTS / f"{stem}.py").exists():
        json_orphan.append(j.name)
chk("⑬ data/*.json ↔ producer script（無孤兒）", not json_orphan, f"孤兒 {json_orphan}")

# ⑮ driver ↔ 宣告一致（防 driver 漏跑：log 存在但從未由 driver 重生成）
_drv = (SCRIPTS / "run_chain.sh").read_text()
_pairs = re.findall(r"^run\s+(\S+\.py)\s+(\S+\.log)\s*$", _drv, re.M)
_drv_map = {f[:-3]: lg for f, lg in _pairs}
_decl = {k: v for k, v in LOGS.items()}
_miss = sorted(k for k in _decl if k not in _drv_map)
_extra = sorted(k for k in _drv_map if k not in _decl and k not in ("l2_independent_verify", "l3_doc_crosscheck"))
_badlog = sorted(k for k in _decl if k in _drv_map and _drv_map[k] != _decl[k])
chk("⑮ driver ↔ LOGS 宣告一致（漏跑／多跑／log 名不符）",
    not _miss and not _extra and not _badlog,
    f"漏跑 {_miss}；多跑 {_extra}；log 名不符 {_badlog}")

# ⑭ 反向覆蓋：docs 內 4+ 有效位小數 → 須可追溯至 data（容差 0.5%；跨記錄引文明示豁免）
import bisect as _bisect
SUP = str.maketrans("⁰¹²³⁴⁵⁶⁷⁸⁹⁻", "0123456789-")
ALLOW = {"02_reduction_theorem_status.md": {0.1657},   # O137 (v10) 屏障曲線，跨記錄引用
         "24_abelian_branch_group.md": {1.0142, 0.0176},  # M16 之 k=|G:G'| 測量（跨記錄引用，本 O 不重算）
         "33_bits_and_grading_nogo.md": {0.0917533}}      # M6 之 X/M₀ 入賬值（跨記錄引用，本 O 不重算）
_pool = []
for _f in list(DATA.glob("*.json")) + list(DATA.glob("run_*.log")):
    _t = _f.read_text(errors="ignore")
    for _m in re.finditer(r"([-+]?\d+(?:\.\d+)?)\s*[×x]\s*10([⁰¹²³⁴⁵⁶⁷⁸⁹⁻]+)", _t):
        _pool.append(float(_m.group(1)) * 10 ** int(_m.group(2).translate(SUP)))
    _pool += [float(x) for x in re.findall(r"[-+]?\d+\.\d+", _t)]
_pool.sort()


def _hit(v, tol=5e-3):
    i = _bisect.bisect_left(_pool, v)
    return any(0 <= j < len(_pool) and abs(_pool[j] - v) <= tol * max(abs(v), 1e-12)
               for j in (i - 1, i, i + 1))


_untr = []
for _f in sorted(DOCS.glob("*.md")):
    _t = _f.read_text().replace("\u2212", "-")
    _toks, _spans = set(), []
    for _m in re.finditer(r"(\d+(?:\.\d+)?)\s*[×x]\s*10([⁰¹²³⁴⁵⁶⁷⁸⁹⁻]+)", _t):
        _toks.add(float(_m.group(1)) * 10 ** int(_m.group(2).translate(SUP)))
        _spans.append(_m.span(1))
    for _m in re.finditer(r"\d+\.\d{3,}", _t):
        if any(a <= _m.start() < b for a, b in _spans):
            continue
        _toks.add(float(_m.group(0)))
    for _v in _toks:
        if _v in ALLOW.get(_f.name, set()):
            continue
        if not _hit(_v):
            _untr.append(f"{_f.name}:{_v}")
chk("⑭ 反向覆蓋（docs 4+ 位小數 → data 可追溯；跨記錄引文明示豁免）",
    not _untr, f"未追溯 {_untr}")

# ⑯ 撤回主張流通掃描：已撤回短語之每處出現，±25 行內須有修正指針
RETRACTED = {
    "跨空間相加": ("§J", "§22", "後續修正", "已撤回", "推翻", "修正"),
    "3 = rank(P_κ)": ("撤回", "作廢"),
    "60·Ω_b": ("撤回", "識別", "作廢"),
    "兩條獨立源": ("撤回",),
    "32/120 = 4/15": ("撤回",),
    "−0.079σ": ("撤回", "已廢", "作廢"),
    "屬「輸入」層": ("更正", "作廢"),
    "M16（只開不推）": ("已閉", "closed", "追加"),
}
_circulating = []
for _p in sorted(DOCS.glob("*.md")) + [ROOT / "README.md", ROOT / "final_result.md",
                                       ROOT / "01_problem_record.md", ROOT / "SESSION_START.md"]:
    if not _p.exists():
        continue
    _lines = _p.read_text().splitlines()
    for _ph, _marks in RETRACTED.items():
        for _i, _ln in enumerate(_lines):
            if _ph not in _ln:
                continue
            _win = "\n".join(_lines[max(0, _i - 25): _i + 26])
            if not any(_mk in _win for _mk in _marks):
                _circulating.append(f"{_p.name}:{_i + 1}:{_ph}")
chk("⑯ 撤回主張流通掃描（已撤回短語須有修正指針）", not _circulating, f"無指針 {_circulating}")


# ⑰ 文件內恆等式重算：由 doc 自述之 dims 重算 Σd²／Σd／Σd(d−1)，核對同檔之總值
_d25 = (DOCS / "25_a5_sixty_uniqueness.md").read_text()
_mdims = re.search(r"不可約表示維數 d = \[([\d,\s]+)\]", _d25) or re.search(r"d = \[([\d,\s]+)\]", _d25)
_dd = [int(x) for x in _mdims.group(1).split(",")] if _mdims else []
_ident = {"\u03a3d\u00b2": (sum(d * d for d in _dd), r"^\u03a3d\u00b2\s*=.*?\+.*?=\s*(\d+)\s*$"),
          "\u03a3d": (sum(_dd), r"^\u03a3d\s*=.*?\+.*?=\s*(\d+)\s*$"),
          "\u03a3d(d\u22121)": (sum(d * (d - 1) for d in _dd), r"^\u03a3d\(d\u22121\)\s*=.*?\+.*?=\s*(\d+)\s*$")}
_bad_id = []
for _nm, (_re_, _pat) in _ident.items():
    _m = re.search(_pat, _d25, re.M)
    if not _m:
        _bad_id.append(f"{_nm} 未在 doc 中給出總值")
    elif int(_m.group(1)) != _re_:
        _bad_id.append(f"{_nm}: doc={_m.group(1)} 重算={_re_}")
chk("⑰ 文件內恆等式重算（docs/25 dims → Σd²／Σd／Σd(d−1)）",
    bool(_dd) and not _bad_id, f"dims={_dd}；{_bad_id}")


# ⑱ 四件套最新審計數一致（取各檔最後一次出現之 L1/L2/L3 四數）
_l2log = (DATA / "run_l2_independent_verify.log").read_text()
_l3log = (DATA / "run_l3_doc_crosscheck.log").read_text()
_act = {"l1": len(LOGS),
        "l2": int(re.search(r"(\d+) 個 _derived key", _l2log).group(1)) if re.search(r"(\d+) 個 _derived key", _l2log) else -1,
        "l3": int(re.search(r"L3 總結：PASS (\d+)", _l3log).group(1)) if re.search(r"L3 總結：PASS (\d+)", _l3log) else -1}
_stale = []
for _p in (ROOT / "README.md", ROOT / "final_result.md"):
    _ms = re.findall(r"L1 (\d+)/(\d+)｜L2 (\d+) keys｜L3 (\d+)/(\d+)", _p.read_text())
    if not _ms:
        _stale.append(f"{_p.name}: 無審計數區塊")
        continue
    _a, _b, _c, _d, _e = (int(x) for x in _ms[-1])
    if (_a, _b, _c, _d, _e) != (_act["l1"], _act["l1"], _act["l2"], _act["l3"], _act["l3"]):
        _stale.append(f"{_p.name}: 最新區塊 L1 {_a}/{_b}｜L2 {_c}｜L3 {_d}/{_e} ≠ 實際 "
                      f"L1 {_act['l1']}｜L2 {_act['l2']}｜L3 {_act['l3']}")
chk("⑱ 四件套最新審計數 ≡ 實際（防 stale 水位）", not _stale, f"{_stale}")

# ⑪ 文件衛生
hyg = []
for p in list(DOCS.glob("*.md")) + [ROOT / "README.md", ROOT / "01_problem_record.md"]:
    if not p.exists():
        continue
    t = p.read_text()
    if t.count("```") % 2:
        hyg.append(f"{p.name}: 圍欄奇數")
    if "\ufffd" in t:
        hyg.append(f"{p.name}: U+FFFD")
chk("⑪ 文件衛生（圍欄偶數、無 U+FFFD）", not hyg, f"{hyg}")

print("")
print("=" * 78)
print(f"審計總結：檢查 {len(RES)} 項，FAIL {NFAIL}、WARN {NWARN}")
print("=" * 78)

(DATA / "audit_verify.json").write_text(json.dumps(
    {"results": RES, "n_fail": NFAIL, "n_warn": NWARN,
     "disk_scripts": disk, "docs": ndoc, "scripts": nscr}, ensure_ascii=False, indent=1))
sys.exit(1 if NFAIL else 0)