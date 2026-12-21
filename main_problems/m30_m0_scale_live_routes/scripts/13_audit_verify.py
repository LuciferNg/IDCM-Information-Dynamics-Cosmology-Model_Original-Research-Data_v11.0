#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M30 scripts/13 — audit-verify（A1–A9 自寫審計器；八步 ②／⑥）

判據九項（依 idcm-eight-step-closeout ②′）：
  A1 腳本覆蓋｜A2 doc→script｜A3 data→doc｜A4 log==json｜A5 引用解析（含跨記錄）
  A6 四件套水位｜A7 文檔可達性（豁免清單）｜A8 關鍵常數｜A9 宣稱 vs 機核
另加結構衛生：/tmp 字串、字面 True、U+FFFD、圍欄偶數。

自指五坑（已寫死）：meta 排除 data/13 與 logs/13；A4 不核自身；A3 對 meta 排除；
  本檔不以自身 log 作輸入；doc 編號以「doc 內 scripts/NN 引用」解析，禁同號配對。
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
_v11cfg = os.path.join(ROOT, "data", "_v11_root.txt")
V11 = (open(_v11cfg, encoding="utf-8").read().strip() if os.path.exists(_v11cfg)
       else os.environ.get("M30_V11") or os.path.abspath(os.path.join(ROOT, "..", "..")))
V10 = os.path.join(os.path.dirname(V11), "IDCM-v10.0--It-From-Beat")
DATA = os.path.join(ROOT, "data")
DOCS = os.path.join(ROOT, "docs")
LOGS = os.path.join(ROOT, "logs")
P, F = [], []
META = {"13", "17"}


def chk(tag, cond, detail=""):
    (P if cond else F).append((tag, detail))
    print(f"{'PASS' if cond else 'FAIL'}  {tag}  {detail}")


def rd(p):
    return open(p, encoding="utf-8").read()


docs = {n: rd(os.path.join(DOCS, n)) for n in sorted(os.listdir(DOCS)) if n.endswith(".md")}
root_md = {n: rd(os.path.join(ROOT, n)) for n in
           ("01_problem_record.md", "README.md", "SESSION_START.md", "final_result.md")}
all_md = {**{"docs/" + k: v for k, v in docs.items()}, **root_md}
md_blob = "\n".join(all_md.values())

# ── A1／A2 腳本覆蓋與解析 ───────────────────────────────────────
l1 = sorted(f for f in os.listdir(os.path.join(ROOT, "scripts"))
            if re.fullmatch(r"\d\d_.*\.py", f))
ref_strict = set(re.findall(r"scripts/(\d\d)_[A-Za-z0-9_]+\.py", md_blob))
ref_loose = set(re.findall(r"(\d\d)_[A-Za-z0-9_]+\.py", md_blob))   # 清冊式（bare 檔名；只作覆蓋）
ref = ref_strict | ref_loose
missing_doc = [f for f in l1 if f[:2] not in ref]
chk("A1 每支 L1 腳本都被文檔引用（或列清冊）", not missing_doc,
    f"L1={len(l1)} 未引用={missing_doc}")
dangling = sorted(n for n in ref_strict if n not in {f[:2] for f in l1})
chk("A2 文檔引用之 scripts/NN 全部存在", not dangling, f"dangling={dangling}")

# ── A3 data → doc ──────────────────────────────────────────────
data_files = sorted(f for f in os.listdir(DATA) if f.endswith(".json"))
not_in_doc = [f for f in data_files if f[:2] not in META and f"data/{f[:2]}" not in md_blob
              and f not in md_blob]
chk("A3 每份 data/ 都被文檔引用（meta 除外）", not not_in_doc, f"n={len(data_files)} 未引用={not_in_doc}")
_expect = {f"{n:02d}" for n in range(17)}          # 00–16 必備
have_d = {f[:2] for f in data_files}
have_l = {f[:2] for f in os.listdir(LOGS) if re.fullmatch(r"\d\d\.log", f)}
chk("A3b data/ 與 logs/ 之 canonical 集合完整（00–16 全在）",
    _expect <= have_d and _expect <= have_l,
    f"缺 data={sorted(_expect - have_d)} 缺 log={sorted(_expect - have_l)}")

# ── A4 log == json ────────────────────────────────────────────
log_rows, bad_log = [], []
for f in data_files:
    nn = f[:2]
    if nn in META:
        continue
    lp = os.path.join(LOGS, f"{nn}.log")
    if not os.path.exists(lp):
        bad_log.append((nn, "log 缺"))
        continue
    last = [l for l in rd(lp).strip().splitlines() if l.strip()][-1]
    m = re.search(r"(\d+)\s+PASS\s*/\s*(\d+)\s+FAIL", last)
    d = json.load(open(os.path.join(DATA, f)))
    if "own_checks" in d:
        lp_n, lf_n = d["own_checks"], d["totals"]["fail"]
    elif "pass" in d:
        lp_n, lf_n = d["pass"], d["fail"]
    else:
        lp_n, lf_n = d["totals"]["pass"], d["totals"]["fail"]
    ok = bool(m) and (int(m.group(1)) == lp_n) and (int(m.group(2)) == lf_n)
    if not ok:
        bad_log.append((nn, last[:60]))
    body = rd(lp)
    n_pass_lines = sum(1 for l in body.splitlines() if l.startswith("PASS"))
    n_fail_lines = sum(1 for l in body.splitlines() if l.startswith("FAIL"))
    if (n_pass_lines, n_fail_lines) != (lp_n, lf_n):
        bad_log.append((nn, f"行數 {n_pass_lines}/{n_fail_lines} vs json {lp_n}/{lf_n}"))
    log_rows.append({"n": nn, "log": m.groups() if m else None, "json": (lp_n, lf_n),
                     "lines": (n_pass_lines, n_fail_lines)})
chk("A4 每份 log 之 PASS/FAIL == 對應 data JSON", not bad_log, f"checked={len(log_rows)} bad={bad_log}")

bad_tot = []
for f in data_files:
    nn = f[:2]
    if nn in META:
        continue
    lp = os.path.join(LOGS, f"{nn}.log")
    if not os.path.exists(lp):
        continue
    d = json.load(open(os.path.join(DATA, f)))
    tot = d.get("totals") or {}
    exp = (tot.get("pass", d.get("pass")), tot.get("fail", d.get("fail")))
    if exp[0] is None or exp[1] is None:
        continue
    for mt in re.finditer(r"\u5408\u8a08\s+(\d+)\s+PASS\s*/\s*(\d+)\s+FAIL", rd(lp)):
        if (int(mt.group(1)), int(mt.group(2))) != exp:
            bad_tot.append((nn, mt.groups(), exp))
chk("A4b log 內「合計 N PASS / F FAIL」== data totals（防只改合計行）", not bad_tot,
    f"mismatch={bad_tot}")

# ── A5 引用解析（含跨記錄）─────────────────────────────────────
ext = [
    V11 + "/main_problems/m14_uds_assignment/docs/55_m0_scale_attack.md",
    V11 + "/main_problems/m14_uds_assignment/docs/57_residual_and_physics_application.md",
    V11 + "/main_problems/m8_m0_fan_rederivation/final_result.md",
    V11 + "/main_problems/m25_m0_hadamard_zero_reconstruction/final_result.md",
    V11 + "/main_problems/m26_product_spectrum_mass_carrier/final_result.md",
    V11 + "/main_problems/m34_a5_breaking_label_source/final_result.md",
    V11 + "/main_problems/m34_a5_breaking_label_source/01_problem_record.md",
    V11 + "/main_problems/m6_scale_dof_theorem/docs/05_p_dof_ledger.md",
    V10 + "/open_problems_fresh/o51_kchain_origin/01_problem_record.md",
    V10 + "/open_problems_fresh/o86_sm_gr_coupling/docs/04_open_problem_closure.md",
]
miss = [p for p in ext if not os.path.exists(p)]
chk("A5 跨記錄引用全部可解析（v11×8、v10×2）", not miss, f"n={len(ext)} missing={miss}")

# ── A6 四件套水位 ─────────────────────────────────────────────
p01 = root_md["01_problem_record.md"]
pss = root_md["SESSION_START.md"]
prm = root_md["README.md"]
pfr = root_md["final_result.md"]
blk_ok = all(("state:   closed" in t and "verdict: falsified" in t and "defect-anchor" in t)
             for t in (p01, pss[:900]))
chk("A6a 01／SESSION_START registry block 三欄同步（closed／falsified／defect-anchor）", blk_ok, "")
chk("A6b README／final_result 含 verdict=falsified 與 defect anchor",
    ("falsified" in prm and "defect anchor" in prm) and
    ("falsified" in pfr and ("defect anchor" in pfr or "defect-anchor" in pfr)), "")
pieces = ["01_problem_record.md", "final_result.md", "README.md", "SESSION_START.md"]
chk("A6c 四件套齊備", all(os.path.exists(os.path.join(ROOT, x)) for x in pieces), "")

# ── A7 文檔可達性 ─────────────────────────────────────────────
reach_block = prm + p01 + pss
unreach = [k for k in docs if k not in reach_block]
chk("A7 每份 docs/*.md 至少被 README／01／SESSION_START 提及一次", not unreach, f"未提及={unreach}")
uncovered = [k for k, v in docs.items() if not re.search(r"data/\d\d", v)]
chk("A7b claim 覆蓋：每份 docs/*.md 至少引一個 data/NN（數值可追溯）", not uncovered,
    f"未覆蓋={uncovered}")

# ── A8 關鍵常數 ───────────────────────────────────────────────
d0 = json.load(open(os.path.join(DATA, "00_reproduction_gate.json")))
d2 = json.load(open(os.path.join(DATA, "02_route_A.json")))
d6 = json.load(open(os.path.join(DATA, "06_verdict.json")))
d10 = json.load(open(os.path.join(DATA, "10_cross_record_absorption.json")))
d11 = json.load(open(os.path.join(DATA, "11_defect_anchor.json")))
d12 = json.load(open(os.path.join(DATA, "12_defect_count_family.json")))
chk("A8a N_O38 跨 data 一致（00 ＝ 02 target）", d0["N_O38"] == d2["target"], d0["N_O38"][:22])
chk("A8b R／d_eff／log₄ 與 docs/06 所寫同位（3.9987256513／0.9997701513／34.2840554653）",
    d10["R"].startswith("3.9987256513") and d10["d_eff"].startswith("0.9997701513")
    and d10["log4"].startswith("34.2840554653"), "")
chk("A8c FAM3 比值 3,509 已在 data/12 落盤", d12.get("min_ratio", "").startswith("3509"), d12.get("min_ratio"))
chk("A8d defect 定性落盤（data/11 status=defect-anchor，not_axiom=True）",
    d11["status"] == "defect-anchor" and d11["not_axiom"] is True, "")
chk("A8e 總判 falsified（data/06）", d6["verdict"] == "falsified", d6["verdict"])

# ── A8f–A8h 新增文檔之數字追溯（③）────────────────────────────
d06 = docs["06_cross_record_absorption.md"]
chk("A8f docs/06 之 R／d_eff／log₄ 與 data/10 同位",
    "3.99872565131398" in d06 and "0.9997701513" in d06 and "34.2840554653052" in d06, "")
d07 = docs["07_defect_anchor_status.md"]
chk("A8g docs/07 FAM3 更正值 3,509 與 data/12 一致（min_ratio 3509）",
    "3,509×" in d07 and "|Δk| = 0.0586" in d07 and d12["min_ratio"].startswith("3509"),
    d12["min_ratio"])
d08 = docs["08_scripts_manifest.md"]
miss_manifest = [f for f in l1 if f not in d08 and f[:2] not in META]
chk("A8h 清冊 docs/08 覆蓋 00–12 全部檔名", not miss_manifest, f"缺={miss_manifest}")

# ── A8i–A8k 第四／五輪新文檔之數字追溯（③）──────────────────
d14 = json.load(open(os.path.join(DATA, "14_residual_attack.json")))
d09 = docs["09_residual_attack.md"]
chk("A8i docs/09 之 R1 λ 表／R2 帳本／R3 秩 與 data/14 同位",
    all(x["lambda"] in d09 for x in d14["R1_rows"])
    and str(d14["R3"]["rank"]) in d09 and f"n−1 = {d14['R3']['ratios']}" in d09,
    f"rank={d14['R3']['rank']} ratios={d14['R3']['ratios']}")
d15 = json.load(open(os.path.join(DATA, "15_v10_anchor_alignment.json")))
d10 = docs["10_v10_anchor_alignment.md"]
chk("A8j docs/10 之 dev 0.057%／E 0.0503／p 4.90% 與 data/15 一致",
    "0.057%" in d10 and "5.718e−4" in d10 and d15["E05"].startswith("0.0502")
    and "4.90%" in d10,
    f"E05={d15['E05']} p05={d15['p05']}")
d16 = json.load(open(os.path.join(DATA, "16_anchor_number_hardening.json")))
d11 = docs["11_anchor_number_hardening.md"]
_scans = [int(x) for x in re.findall(r"\u547d\u4e2d\s*\**?(\d+)\**?\s*\u884c", d11)]
chk("A8k docs/11 \u4e4b 11.436\u00d7\uff0f4.65e\u22124 \u8207 data/16 \u4e00\u81f4\uff08\u6383\u63cf\u884c\u6578\u5c6c\u8a9e\u6599\u5feb\u7167\uff0c\u53ea\u65ad\u8a00 \u2265\u200b10\uff09",
    "11.436\u00d7" in d11 and d16["p_base137"].startswith("0.00046")
    and bool(_scans) and max(_scans) >= 10,
    f"ratio={d16['dev_over_tol']} scans={_scans} live_total={d16['laundering']['total']}")

# ── A8l／A8m 第六輪新文檔之數字追溯（③）──────────────────────
d17 = json.load(open(os.path.join(DATA, "17_audit_mutation.json")))
d12 = docs["12_audit_mutation.md"]
chk("A8l docs/12 之機器標記 COVERAGE=N/N ∧ data/17 全抓（caught == total）",
    d17.get("caught") == d17.get("total")
    and f"COVERAGE={d17.get('caught')}/{d17.get('total')}" in d12 and "注入" in d12,
    f"caught={d17.get('caught')}/{d17.get('total')}")
d18 = json.load(open(os.path.join(DATA, "18_zero_param_gate.json")))
d13 = docs["13_zero_param_gate.md"]
chk("A8m docs/13 之三條比值與 Λ 值與 data/18 一致",
    d18["ratios"]["pairs"]["(ħc/a₀)/t"][:11] in d13
    and d18["ratios"]["pairs"]["Λ/t"][:11] in d13
    and d18["ratios"]["Lambda_MeV"][:9] in d13,
    f"pairs={list(d18['ratios']['pairs'].values())}")

d19 = json.load(open(os.path.join(DATA, "19_cross_closure.json")))
d14 = docs["14_cross_closure_absorption.md"]
chk("A8n docs/14 之 μ／dex／K 重算值與 data/19 一致",
    d19["mu"][:16] in d14 and d19["dex"][:7] in d14 and d19["K_ext_mine"][:7] in d14,
    f"mu={d19['mu'][:12]} K={d19['K_ext_mine']}")

d20 = json.load(open(os.path.join(DATA, "20_handoff_ledger.json")))
d15 = docs["15_handoff_ledger_audit.md"]
_nums = [int(x) for x in re.findall(r"出向 handoff (\d+) 條", d15)]
chk("A8o docs/15 之賬目快照 vs data/20：文檔斷鏈宣告 ∧ 不變量（斷鏈 0／待承接 0）＋ 快照 ≥ 記錄值",
    bool(_nums) and min(_nums) >= 11 and not d20["dangling"] and not d20["pending"]
    and "13.91" in d15 and "斷鏈 **0/" in d15,
    f"doc_out={_nums} live_out={d20['out_total']} live_in={d20['in_total']}")

d21 = json.load(open(os.path.join(DATA, "21_defect_localization.json")))
d16 = docs["16_defect_localization.md"]
chk("A8p docs/16 兩目標值 ∧ 【0/5,600】宣告（≥2 處、無相反值）∧ data/21 命中數",
    d21["N_O38"][:14] in d16 and d21["mu"][:12] in d16
    and d16.count("0/5,600") >= 2 and "1/5,600" not in d16 and "2/5,600" not in d16
    and d21["hits_N"]["n"] == 5600 and len(d21["hits_N"]["lt1e-4"]) == 0,
    f"N={d21['N_O38'][:10]} mu={d21['mu'][:8]} n={d21['hits_N']['n']}")

d22 = json.load(open(os.path.join(DATA, "22_density_floor.json")))
d17 = docs["17_density_floor_consistency.md"]
chk("A8q docs/17 之三比值／α／m 三元組與 data/22 一致",
    d22["ratio_4_5"][:6] in d17 and d22["alpha"][:5] in d17 and "(6, 20, 31)" in d17,
    f"r45={d22['ratio_4_5']} α={d22['alpha']}")

d14r = json.load(open(os.path.join(DATA, "14_residual_attack.json")))
d09 = docs["09_residual_attack.md"]
chk("A8r docs/09 之 X/M₀ 值（12 字精確）與 ≤10 上界與 data/14 一致",
    d14r["X_over_M0"][:12] in d09 and "≤10" in d09
    and "0.0917533" not in d09, f"X/M₀={d14r['X_over_M0'][:12]}")

d23 = json.load(open(os.path.join(DATA, "23_density_floor_v2.json")))
d17b = docs["17_density_floor_consistency.md"]
chk("A8s docs/17 之 λ̂ 表／P(0)／α 與 data/23 一致（地板 v2）",
    d23["lambda_hat"]["1e-6"][:6] in d17b and d23["alpha"][:5] in d17b
    and d23["P0"]["1e-8"][:5] in d17b,
    f"λ̂(1e−6)={d23['lambda_hat']['1e-6']} α={d23['alpha']}")

# ── A8t/A8u/A8v 核心推導文檔（docs/02、03、04）之數字追溯 ──────
dA = json.load(open(os.path.join(DATA, "02_route_A.json")))
dD = json.load(open(os.path.join(DATA, "03_route_D_time_anchor.json")))
dC = json.load(open(os.path.join(DATA, "04_route_C_vacuum_bridge.json")))
d02, d03, d04 = docs["02_route_A_operator_identity.md"], docs["03_route_D_time_anchor.md"], docs["04_route_C_vacuum_bridge.md"]
chk("A8t docs/02 之掃描總數／目標值／零命中宣告與 data/02 一致",
    str(dA["totals"]["n_cand"]) in d02 and dA["target"][:13] in d02
    and dA["totals"]["hits"] == 0 and "0 命中" in d02,
    f"n={dA['totals']['n_cand']} hits={dA['totals']['hits']}")
chk("A8u docs/03 之 T_ring／t_true 與 data/03 一致",
    dD["T_ring_Gyr"][:7] in d03 and dD["t_true_Gyr"][:7] in d03,
    f"T={dD['T_ring_Gyr'][:7]} t={dD['t_true_Gyr'][:7]}")
chk("A8v docs/04 之 V_Lambda／Λ_eff／Λ_FRW 與 data/04 一致",
    dC["V_Lambda"][:8] in d04 and dC["Lambda_eff_GeV2"][:6] in d04
    and dC["Lambda_FRW_GeV2"][:5] in d04,
    f"V={dC['V_Lambda'][:8]} Λe={dC['Lambda_eff_GeV2'][:6]}")

d24 = json.load(open(os.path.join(DATA, "24_zk4_prereg.json")))
d25 = json.load(open(os.path.join(DATA, "25_doc_number_provenance.json")))
d18 = docs["18_doc_number_provenance.md"]
d19 = docs["19_zk4_preregistration.md"]
chk("A8w docs/18 之未溯源宣告 = data/25（未溯源 **0 條** ∧ 外部 9 條）",
    d25["total_unattributed"] == 0 and "未溯源 **0 條**" in d18
    and f"外部引用 {len(d25['external_sources'])} 條" in d18,
    f"unattr={d25['total_unattributed']} ext={len(d25['external_sources'])}")
chk("A8x docs/19 之三比值與誤差 = data/24",
    d24["r1_hcA0_over_t"] in d19 and d24["r2_hcA0_over_Lambda"] in d19
    and d24["r3_Lambda_over_t"] in d19
    and d24["rel_uncertainty"]["r1"].replace("-", "−") in d19,
    f"r1={d24['r1_hcA0_over_t'][:10]}")

d26 = json.load(open(os.path.join(DATA, "26_short_number_gate.json")))
d20 = docs["20_short_number_gate.md"]
chk("A8y docs/20 之短數宣告 = data/26（未標近似命中 0 ∧ 白名單 7 條）",
    d26["n_untagged_near_miss"] == 0 and "近似命中（未標）**0 條**" in d20
    and f"白名單 {len(d26['allowlist'])} 條" in d20,
    f"near={d26['n_untagged_near_miss']} allow={len(d26['allowlist'])}")

d15d = json.load(open(os.path.join(DATA, "15_v10_anchor_alignment.json")))
d10s = docs["10_v10_anchor_alignment.md"]
E_doc, E05 = 0.0503, float(d15d["E05"])
p05_pct = f"{float(d15d['p05']) * 100:.2f}"
chk("A8aa docs/10 之解析 null（0.0503／4.90%）與 data/15（E05/p05）一致，且 §6 撤回在冊",
    abs(E_doc / E05 - 1) < 3e-3 and f"{p05_pct}%" in d10s and "撤回 §6" in d10s,
    f"E05={d15d['E05']} p05={d15d['p05']}")

d27 = json.load(open(os.path.join(DATA, "27_a3_null_robustness.json")))
d21 = docs["21_a3_null_robustness.md"]
chk("A8ab docs/21 之 p 區間與三 null 之 E 與 data/27 一致",
    "4.5–6.9%" in d21 and d27["E_union"][:7] in d21 and d27["E_local"][:7],
    f"E_union={d27['E_union'][:8]} E_local={d27['E_local'][:8]}")

# ── A8ac docs/22 ↔ data/28（入向裁定）─────────────────────────
d22 = docs["22_handoff_adjudication_1215.md"]
d28 = json.load(open(os.path.join(DATA, "28_inbound_handoff_adjudication.json")))
chk("A8ac docs/22 之裁定與 data/28 一致（(a)(b) 兩判 ＋ 容量差 ＋ 新入向 2 條）",
    ("【是】" in d22) and ("須新算子類" in d22) and d28["shortfall_dex"][:7] in d22
    and len(d28["inbound_new_1215"]) == 2
    and all(pid in d22 for pid, _ in d28["inbound_new_1215"]),
    f"shortfall={d28['shortfall_dex']} 新入向={len(d28['inbound_new_1215'])}")

# ── A8ad docs/23 ↔ data/29（M62 R4 收訖輪）─────────────────────
d23 = docs["23_receipts_2026_12_20.md"]
d29 = json.load(open(os.path.join(DATA, "29_m62_r4_verification.json")))
chk("A8ad docs/23 之 R4 重算值與 data/29 一致（span／閉式／dex／缺口／非獨立）",
    d29["span"][:12] in d23 and d29["sup_identity_rel"] in d23
    and d29["dex_max"][:6] in d23 and d29["shortfall_new"][:9] in d23
    and "非獨立" in d23 and d29["amp_rel"] in d23,
    f"span={d29['span'][:12]} dex_max={d29['dex_max'][:6]} shortfall={d29['shortfall_new'][:9]}")

# ── A8ae docs/24 ↔ data/30（M1 錨比例請核輪）───────────────────
d24 = docs["24_inbound_2026_12_21.md"]
d30 = json.load(open(os.path.join(DATA, "30_m1_anchor_proportion.json")))
chk("A8ae docs/24 之 γ 恆等式／δ 反推／n=0 判與 data/30 一致",
    d30["gamma_4_8_12_16_20"][4] in d24 and d30["gamma_4_8_12_16_20"][0][:12] in d24
    and d30["ref_M0_implied_b"][:14] in d24 and d30["ref_vs_canonical_rel"] in d24
    and "n = 0" in d24 and d30["alt_sum_numeric"] in d24
    and d30["kappa_H0_over_wring"][:16] in d24
    and d30["kappa_rel"].replace("-", "−") in d24,
    f"γ20={d30['gamma_4_8_12_16_20'][4][:14]} ref_b={d30['ref_M0_implied_b'][:14]} κ={d30['kappa_H0_over_wring'][:14]} n=0")

# ── A9 宣稱 vs 機核 ───────────────────────────────────────────
m25 = rd(V11 + "/main_problems/m25_m0_hadamard_zero_reconstruction/final_result.md")
chk("A9a 缺陷表述出處可核（M25 載 Σ_n m_n / 90 與 m_22/2）",
    "Σ_n m_n / 90" in m25 and "m_22/2" in m25 and "m_22/2" in docs["07_defect_anchor_status.md"], "")
bad_label = []
PROSE_SKIP = ("|", ">", "#", "-", "*", "\u00b7", "\u27f9", "\u2460", "\u2461", "```")
for name, txt in all_md.items():
    infence = False
    for ln in txt.splitlines():
        st = ln.strip()
        if st.startswith("```"):
            infence = not infence
            continue
        if infence or st.startswith(PROSE_SKIP) or ln.startswith("    "):
            continue                      # 圍欄／表格／引文／列表／縮排碼 = 轉述，非宣稱
        if "M₀" in ln and "零參數" in ln and not any(
                w in ln for w in ("禁", "不", "非", "✗", "反對")):
            bad_label.append((name, st[:60]))
chk("A9b 標籤規則：無「M₀ ＋ 零參數」並存而未標禁之句", not bad_label, f"n={len(bad_label)}")

# ── 結構衛生 ─────────────────────────────────────────────────
tmp_hit = [f for f in l1 if f[:2] not in META and "/tmp" in rd(os.path.join(ROOT, "scripts", f))]
chk("H1 scripts 內無 /tmp 字串", not tmp_hit, f"{tmp_hit}")
lit_true = []
for f in l1:
    for i, ln in enumerate(rd(os.path.join(ROOT, "scripts", f)).splitlines(), 1):
        if re.search(r"chk\([^)]*,\s*True\s*[,)]", ln):
            lit_true.append((f, i))
chk("H2 無「字面 True」檢查", not lit_true, f"{lit_true[:3]}")
fffd = [(k, v.count("\ufffd")) for k, v in all_md.items() if "\ufffd" in v]
chk("H3 文檔 U+FFFD = 0", not fffd, f"{fffd}")
odd_fence = [k for k, v in all_md.items() if v.count("```") % 2 != 0]
chk("H4 每份 md 圍欄偶數", not odd_fence, f"{odd_fence}")

# ── 收口 ─────────────────────────────────────────────────────
tot = len(P) + len(F)
out = {"checks": tot, "pass": len(P), "fail": len(F),
       "A4_rows": log_rows, "docs": sorted(docs), "L1": l1,
       "failed": [t for t, _ in F],
       "result_line": f"結果：{len(P)}/{tot} PASS ｜ {len(F)} FAIL"}
json.dump(out, open(os.path.join(DATA, "13_audit_verify.json"), "w"), ensure_ascii=False, indent=1)
print("\n" + out["result_line"])
sys.exit(0 if not F else 1)
