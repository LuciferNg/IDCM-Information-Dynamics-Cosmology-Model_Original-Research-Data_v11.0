#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""L3 — 唯讀 doc 對賬（M38；idcm-audit-verify §2.4）

硬規則：期望值**只可來自 L2**（`data/l2_independent_verify.json` 之 `_derived`）；**禁抄 docs 內數字**。
唔改任何 doc。細整數 claim 一律帶 anchor（否則全 doc 掃數零鑑別力）。
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
DATA = ROOT / "data"
L2PATH = DATA / "l2_independent_verify.json"

LOG, RES = [], {}
NFAIL = 0

# (doc, L2 key, label, opts)
CLAIMS = [
    # ── docs/00 預註冊（場定義）
    ("docs/00_preregistration.md", "F_dim", "𝔽 維數 160", {"anchor": "= 160"}),
    # ── docs/01 重現閘
    ("docs/01_reproduction_gate.md", "gamma1", "γ₁"),
    ("docs/01_reproduction_gate.md", "sum_gamma", "Σγ = 90", {"anchor": "A2"}),
    ("docs/01_reproduction_gate.md", "cap_ratio", "cap_r"),
    ("docs/01_reproduction_gate.md", "cap_diff", "cap_d"),
    ("docs/01_reproduction_gate.md", "n_pairs", "946 對", {"anchor": "946"}),
    ("docs/01_reproduction_gate.md", "t_over_u", "t/u"),
    ("docs/01_reproduction_gate.md", "tau_over_e", "τ/e"),
    ("docs/01_reproduction_gate.md", "log2P_60_9", "log₂P(60,9)"),
    ("docs/01_reproduction_gate.md", "log2P_1496_9", "log₂P(1496,9)"),
    ("docs/01_reproduction_gate.md", "C13_cost_bits", "C13 成本"),
    ("docs/01_reproduction_gate.md", "C13_mue_E", "C13 μ/e 之 E = 18", {"anchor": "A11"}),
    ("docs/01_reproduction_gate.md", "S.C0_mue_min_dev", "C0 μ/e min dev"),
    ("docs/01_reproduction_gate.md", "S.C0_mue_dev_sigma", "C0 dev/σ = 1315.0876"),
    # ── docs/02 場閉合
    ("docs/02_field_closure_rational_rigidity.md", "F_dim", "[𝔽:ℚ] = 160", {"anchor": "160"}),
    ("docs/02_field_closure_rational_rigidity.md", "S.union_n_pos", "4,411 元素"),
    ("docs/02_field_closure_rational_rigidity.md", "gamma22", "γ₂₂ = 2", {"anchor": "γ₂₂ = 2"}),
    ("docs/02_field_closure_rational_rigidity.md", "gamma44", "γ₄₄ = 4", {"anchor": "γ₄₄ = 4"}),
    # ── docs/03 逐層閘
    ("docs/03_layer_gates.md", "S.min_dev_L1", "Λ1 min dev"),
    ("docs/03_layer_gates.md", "S.min_dev_L2", "Λ2 min dev"),
    ("docs/03_layer_gates.md", "S.min_dev_L3", "Λ3 min dev"),
    ("docs/03_layer_gates.md", "S.min_dev_L4", "Λ4 min dev"),
    ("docs/03_layer_gates.md", "S.min_dev_union", "並集 min dev"),
    ("docs/03_layer_gates.md", "S.corr", "corr = −0.981"),
    ("docs/03_layer_gates.md", "S.slope", "slope = −1.97"),
    # ── docs/04 命名成本
    ("docs/04_naming_cost_theorem.md", "S.union_L", "L = 27.8250"),
    ("docs/04_naming_cost_theorem.md", "cost_1e3", "C(1e−3)"),
    ("docs/04_naming_cost_theorem.md", "cost_1e6", "C(1e−6)"),
    ("docs/04_naming_cost_theorem.md", "cost_1e10", "C(1e−10)"),
    ("docs/04_naming_cost_theorem.md", "cost_1e40_per_ratio", "C(1e−40)"),
    ("docs/04_naming_cost_theorem.md", "nstar_1e3", "N*(1e−3)"),
    ("docs/04_naming_cost_theorem.md", "nstar_1e6", "N*(1e−6)"),
    ("docs/04_naming_cost_theorem.md", "nstar_1e10", "N*(1e−10)"),
    ("docs/04_naming_cost_theorem.md", "nstar_1e40", "N*(1e−40)"),
    ("docs/04_naming_cost_theorem.md", "C13_L", "C13 L = 22.546"),
    ("docs/04_naming_cost_theorem.md", "eps_eff_36", "ε_eff = 2.12e−3"),
    ("docs/04_naming_cost_theorem.md", "bits_mu_e", "μ/e 54.26 bit"),
    ("docs/04_naming_cost_theorem.md", "bits_tau_e", "τ/e 58.33 bit"),
    ("docs/04_naming_cost_theorem.md", "vocab_bits", "詞彙 11.58 bit"),
    ("docs/04_naming_cost_theorem.md", "sel_bits", "選擇 3.46 bit"),
    ("docs/04_naming_cost_theorem.md", "dof_gap_bits", "需注入 39.2 bit"),
    # ── docs/05 判詞
    ("docs/05_verdict.md", "S.min_dev_union", "min dev 3.62e−07"),
    ("docs/05_verdict.md", "cost_1e40_per_ratio", "136.675 bit／比"),
    ("docs/05_verdict.md", "nstar_1e40", "N* = 3.7299e20"),
    ("docs/02_field_closure_rational_rigidity.md", "bits_s_d", "s/d 4.32 bit", {"anchor": "目標最小 4.32"}),
    ("docs/02_field_closure_rational_rigidity.md", "frac_tu_num", "t/u = 2158625/27", {"anchor": "t/u = 2158625"}),
    # ── docs/06 判詞後探針
    ("docs/06_followup_probes.md", "frac_mue_num", "μ/e 分子", {"anchor": "2113167510"}),
    ("docs/06_followup_probes.md", "frac_mue_den", "μ/e 分母", {"anchor": "10219979"}),
    ("docs/06_followup_probes.md", "bits_mu_e", "μ/e bits（P1 表）"),
    ("docs/06_followup_probes.md", "q_1e10_mue", "q(1e−10) = 328297"),
    ("docs/06_followup_probes.md", "q_1e10_taue", "q(1e−10) τ/e = 212857"),
    ("docs/06_followup_probes.md", "p1", "p₁ = 176", {"anchor": "p₁..p₈"}),
    ("docs/06_followup_probes.md", "p4", "p₄ = 6160", {"anchor": "p₁..p₈"}),
    ("docs/06_followup_probes.md", "frac_tu_den", "t/u 分母 27", {"anchor": "2158625/27"}),
    # ── docs/02 §九（第二輪：②單源閉合；期望值來源 = scripts/07 之獨立重算）
    ("docs/02_field_closure_rational_rigidity.md", "07:T3.n_classes", "3,709 比例類", {"anchor": "3,709"}),
    ("docs/02_field_closure_rational_rigidity.md", "07:T3.n_tagged", "4,411 帶標籤", {"anchor": "4,411"}),
    ("docs/02_field_closure_rational_rigidity.md", "07:T3.n_distinct_values", "3,927 按值去重", {"anchor": "3,927"}),
    ("docs/02_field_closure_rational_rigidity.md", "07:T2.n_q_classes_90", "90 環 43 類", {"anchor": "43 個 ℚ-方向類"}),
    ("docs/07_audit_report.md", "07:T3.n_classes", "3,709（§十）", {"anchor": "3,709"}),
    ("docs/07_audit_report.md", "07:T3.n_distinct_values", "3,927（§十）", {"anchor": "3,927"}),
    # ── docs/05 §十一＋docs/07 §十一（第三輪：③④閉合；期望值來源 = scripts/08）
    ("docs/05_verdict.md", "08:min_dev", "min dev = 3.62289e−7", {"anchor": "3.62289"}),
    ("docs/05_verdict.md", "08:tol_star", "密度地板 7.15041e−7", {"anchor": "7.15041"}),
    ("docs/05_verdict.md", "08:mu_dev_over_sigma", "μ/e 81.79σ", {"anchor": "81.79"}),
    ("docs/05_verdict.md", "08:E_mue", "μ/e E = 0.091", {"anchor": "0.091"}),
    ("docs/05_verdict.md", "08:poisson_p", "Poisson P = 0.021", {"anchor": "0.021"}),
    ("docs/05_verdict.md", "08:ratio_E", "E 比 2,327×", {"anchor": "2,327"}),
    ("docs/07_audit_report.md", "08:E_mue", "0.091（§十一）", {"anchor": "E = 0.091"}),
    ("docs/07_audit_report.md", "08:poisson_p", "P = 0.021（§十一）", {"anchor": "P = 0.021"}),
    # ── docs/05 §十二＋docs/07 §十二（第四輪：檢定力上限；期望值來源 = scripts/09）
    ("docs/05_verdict.md", "09:z_A_max", "𝒜 上限 1.71σ", {"anchor": "只可宣稱 1.71σ"}),
    ("docs/05_verdict.md", "09:over_A", "超上限 5.812×", {"anchor": "5.812"}),
    ("docs/05_verdict.md", "09:N_max_mue", "N_max = 758.895", {"anchor": "758.895"}),
    ("docs/05_verdict.md", "09:N_exist_mue", "N* = 14596.4", {"anchor": "14596.4"}),
    ("docs/05_verdict.md", "09:premium3", "3σ 溢價 8.533", {"anchor": "8.533"}),
    ("docs/05_verdict.md", "09:C13_eff3", "C13 可證 119.925389", {"anchor": "119.925389"}),
    ("docs/05_verdict.md", "09:E_mue_M41", "88 維 E = 1.2263e−4", {"anchor": "1.2263"}),
    ("docs/05_verdict.md", "09:z_M41_mue", "88 維 3.84σ", {"anchor": "3.84σ"}),
    ("docs/05_verdict.md", "09:p3", "p₃ = 2.6998e−3", {"anchor": "2.6998"}),
    ("docs/07_audit_report.md", "09:z_A_max", "1.71σ（§十二）", {"anchor": "1.71σ"}),
    ("docs/07_audit_report.md", "09:C13_eff3", "C13 119.925389（§十二）", {"anchor": "119.925389"}),
    ("docs/05_verdict.md", "09:lambda2_quark_min", "夸克 Λ′ 最小 2.315", {"anchor": "2.315"}),
    ("docs/05_verdict.md", "09:premium5", "5σ 溢價 20.734", {"anchor": "20.734"}),
    # ── docs/05 §十五（適用域）
    ("docs/05_verdict.md", "14:sum_over_g44", "90/4 = 22.5", {"anchor": "22.5"}),
    ("docs/05_verdict.md", "14:H_need_3sigma", "H ≳ 1.53128e7", {"anchor": "1.53128e7"}),
    ("docs/05_verdict.md", "14:cost_3sigma", "3σ = 23.8682", {"anchor": "23.8682"}),
    # ── docs/05 §十四（RB1 關閉）
    ("docs/05_verdict.md", "13:L", "L = 3.2188758", {"anchor": "3.2188758"}),
    ("docs/05_verdict.md", "13:min_dev", "min dev = 0.702682", {"anchor": "0.702682"}),
    ("docs/05_verdict.md", "13:min_dev_sigma", "折合 1.076e7 σ", {"anchor": "1.076e7"}),
    ("docs/05_verdict.md", "13:ratio_bound", "比值 ≤ 6.6667", {"anchor": "6.6667"}),
    # ── docs/04 §六／docs/05 §十三.6（39.2 bit 之來源）
    ("docs/04_naming_cost_theorem.md", "12:inject_old", "39.2229 來源鏈", {"anchor": "39.2229"}),
    ("docs/04_naming_cost_theorem.md", "12:inj_3sigma", "3σ 需 ≥ 8.8295", {"anchor": "8.8295"}),
    ("docs/04_naming_cost_theorem.md", "12:b_3sigma", "3σ 最小 20.407", {"anchor": "20.407"}),
    ("docs/04_naming_cost_theorem.md", "12:rel_err", "分數相對誤差 5.96531e−11", {"anchor": "5.96531"}),
    ("docs/05_verdict.md", "12:inj_1e40", "1e−40 需 ≥ 117.838", {"anchor": "117.838"}),
    # ── docs/05 §十三（79.331 bit 之身分）
    ("docs/05_verdict.md", "11:k0", "k = 79.33073", {"anchor": "79.33073"}),
    ("docs/05_verdict.md", "11:drift_per_decade", "漂移 29.897353", {"anchor": "29.897353"}),
    ("docs/05_verdict.md", "11:k_sigma_div_1e6", "÷10⁶ ⟹ 258.7149", {"anchor": "258.7149"}),
    ("docs/05_verdict.md", "11:nearest_int_gap", "差 0.3307", {"anchor": "0.3307"}),
    # ── docs/08 殘留登錄
    ("docs/08_residual_register.md", "07:T3.n_classes", "3,709 類（§四）", {"anchor": "3,709"}),
    ("docs/08_residual_register.md", "09:C13_eff3", "119.925389（RC4）", {"anchor": "119.925389"}),
    ("docs/08_residual_register.md", "09:premium3", "8.533（RC4）", {"anchor": "8.533"}),
    # ── docs/07 審計報告
    ("docs/07_audit_report.md", "S.union_L", "L = 27.8250"),
    ("docs/07_audit_report.md", "C13_cost_bits", "111.3924（L2 修後）"),
    ("docs/07_audit_report.md", "S.union_n_pos", "4,411 元素"),
    ("docs/07_audit_report.md", "S.min_dev_union", "3.623e−07"),
]

TOK = re.compile(r"(\d+(?:\.\d+)?)(?:[eE]([+\u2212-]?\d+))?")


def chk(tag, cond, detail=""):
    global NFAIL
    ok = bool(cond)
    if not ok:
        NFAIL += 1
    line = f"[{'PASS' if ok else 'FAIL'}] {tag}" + (f"  |  {detail}" if detail else "")
    print(line)
    LOG.append(line)
    RES[tag] = {"pass": ok, "detail": detail}


def _decomma(s):
    """只清『數字,數字』型千分位（4,411）；『176, 528』（逗號後有空格）保留作分隔"""
    return re.sub(r"(?<=\d),(?=\d)", "", s)


def tokens(text):
    """text 應已由 caller 過 _decomma（見 main）；唔再自行清逗號，避免把『176, 528』黏成一數。"""
    out = []
    for m in TOK.finditer(text.replace("\u2212", "-")):
        mant, exp = m.group(1), m.group(2)
        try:
            v = float(mant) * (10.0 ** int(exp)) if exp else float(mant)
        except (ValueError, OverflowError):
            continue
        sig = len(mant.replace(".", "").lstrip("0")) or 1
        out.append((v, sig))
    return out


def match(toks, target, tol_override=None):
    t = abs(target)
    best, best_d = None, float("inf")
    for v, sig in toks:
        if v == 0:
            continue
        rel = abs(abs(v) - t) / t
        tol = tol_override or (1e-4 if sig >= 6 else (5e-4 if sig >= 4 else 5e-3))
        if rel <= tol and rel < best_d:
            best, best_d = v, rel
    return (best is not None), best, best_d


def window_around(text, anchor, span=90):
    flat = re.sub(r"[\s\u00a0]+", "", text)
    a = _decomma(re.sub(r"[\s\u00a0]+", "", str(anchor)))
    i = flat.find(a)
    if i < 0:
        return ""
    return flat[max(0, i - 12): i + len(a) + span]


def main():
    if not L2PATH.exists():
        print(f"✗ 缺 {L2PATH}")
        return 2
    L2 = json.loads(L2PATH.read_text(encoding="utf-8"))
    der = L2.get("_derived") or {}
    EXTRA = {}
    p07 = DATA / "07_singlesource_closure.json"
    if p07.exists():
        d07 = json.loads(p07.read_text(encoding="utf-8"))
        for grp in ("T2", "T3", "T4"):
            for k, v in (d07.get(grp) or {}).items():
                if isinstance(v, (int, float)):
                    EXTRA[f"{grp}.{k}"] = {"float": float(v), "str": str(v)}
    p08 = DATA / "08_criterion_robustness.json"
    if p08.exists():
        d08 = json.loads(p08.read_text(encoding="utf-8"))
        for k, v in (d08.get("scalars") or {}).items():
            if isinstance(v, (int, float)):
                EXTRA[f"08:{k}"] = {"float": float(v), "str": str(v)}
    p14 = DATA / "14_scope_and_height.json"
    if p14.exists():
        d14 = json.loads(p14.read_text(encoding="utf-8"))
        for k, v in (d14.get("scalars") or {}).items():
            if isinstance(v, (int, float)):
                EXTRA[f"14:{k}"] = {"float": float(v), "str": str(v)}
    p13 = DATA / "13_rb1_verify.json"
    if p13.exists():
        d13 = json.loads(p13.read_text(encoding="utf-8"))
        for k, v in (d13.get("scalars") or {}).items():
            if isinstance(v, (int, float)):
                EXTRA[f"13:{k}"] = {"float": float(v), "str": str(v)}
    p12 = DATA / "12_bits_provenance.json"
    if p12.exists():
        d12 = json.loads(p12.read_text(encoding="utf-8"))
        for k, v in (d12.get("scalars") or {}).items():
            if isinstance(v, (int, float)):
                EXTRA[f"12:{k}"] = {"float": float(v), "str": str(v)}
    p11 = DATA / "11_k_not_invariant.json"
    if p11.exists():
        d11 = json.loads(p11.read_text(encoding="utf-8"))
        for k, v in (d11.get("scalars") or {}).items():
            if isinstance(v, (int, float)):
                EXTRA[f"11:{k}"] = {"float": float(v), "str": str(v)}
    p09 = DATA / "09_power_limit.json"
    if p09.exists():
        d09 = json.loads(p09.read_text(encoding="utf-8"))
        for k, v in (d09.get("scalars") or {}).items():
            if isinstance(v, (int, float)):
                EXTRA[f"09:{k}"] = {"float": float(v), "str": str(v)}
    der.update(EXTRA)
    if not der:
        print("✗ L2 無 _derived")
        return 2
    print(f"L2 提供 {len(der)} 個 key；claims = {len(CLAIMS)}")

    cache = {}
    missing_doc = set()
    for doc, key, label, *opt in CLAIMS:
        o = opt[0] if opt else {}
        p = ROOT / doc
        if not p.exists():
            chk(f"{doc} :: {label}", False, "doc 不存在")
            missing_doc.add(doc)
            continue
        if doc not in cache:
            cache[doc] = _decomma(p.read_text(encoding="utf-8"))   # 千分位在讀入時清（有空格者不動）
        text = cache[doc]
        if "anchor" in o:
            w = window_around(text, o["anchor"], o.get("span", 90))
            if not w:
                chk(f"{doc} :: {label}", False, f"anchor 唔存在：{o['anchor']}")
                continue
            toks = tokens(w)
        else:
            toks = tokens(text)
        if key.startswith("07:"):
            exp = der.get(key[3:])
        elif key.startswith(("08:", "09:", "11:", "12:", "13:", "14:")):
            exp = der.get(key)
        else:
            exp = der.get(key)
        if exp is None:
            chk(f"{doc} :: {label}", False, f"L2 缺 key {key}")
            continue
        ok, got, d = match(toks, exp["float"], o.get("tol"))
        chk(f"{doc} :: {label}", ok,
            f"L2={exp['str']}（{exp['float']:.10g}）｜doc 最近={got}｜rel={d:.2e}")

    # 覆蓋率：每個 doc 至少一條 claim
    docs = sorted({c[0] for c in CLAIMS})
    on_disk = sorted(str(p.relative_to(ROOT)) for p in (ROOT / "docs").glob("*.md"))
    extra = [d for d in on_disk if d not in docs]
    nchk = len([k for k in RES if not k.startswith("_")])
    print(f"\n覆蓋：docs 落碟 {len(on_disk)}｜已 claim {len(docs)}｜未 claim {extra}")
    print(f"{nchk - NFAIL}/{nchk} PASS（L3）")
    LOG.append(f"{nchk - NFAIL}/{nchk} PASS（L3）")
    RES["pass"] = nchk - NFAIL
    RES["fail"] = NFAIL
    RES["_coverage"] = {"docs_on_disk": on_disk, "claimed": docs, "unclaimed": extra}
    (DATA / "l3_doc_crosscheck.json").write_text(json.dumps(RES, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA / "run_l3.log").write_text("\n".join(LOG) + "\n", encoding="utf-8")
    print(f"寫出: {DATA / 'l3_doc_crosscheck.json'}")
    return 0 if NFAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())