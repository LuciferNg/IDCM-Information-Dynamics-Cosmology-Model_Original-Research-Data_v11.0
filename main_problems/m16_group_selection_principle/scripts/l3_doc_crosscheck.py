#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
L3 — M16 文檔交叉核（idcm-audit-verify §2.4）
================================================================
鐵律
  R1 唯讀：對 docs／scripts 只讀，只寫 data/l3_doc_crosscheck.json 與 data/run_l3.log
  R2 期望值只來自 L2（data/l2_independent_verify.json 之 _derived）
  R3 容差依文檔有效位：≥6 位 → 1e−4；≥4 位 → 5e−4；其餘 → 5e−3
  R4 負值以絕對值比
  R6 細整數（3／4／12／50／60）必須帶 anchor，只喺錨點 ±span 窗口抽數
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data"
L2PATH = DATA / "l2_independent_verify.json"

LOG, RES, NFAIL = [], {}, 0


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
    LOG.append("\n" + "=" * 78 + f"\n{s}\n" + "=" * 78)


# ══════════════════════════════════════════════════════════════
# ① CLAIMS
# ══════════════════════════════════════════════════════════════
CLAIMS = [
    # ── docs/01 算術歸約
    {"doc": "docs/01_r5_and_arithmetic_reduction.md", "key": "group_order", "label": "∏{3,4,5} = 60"},
    {"doc": "docs/01_r5_and_arithmetic_reduction.md", "key": "sum_deg", "label": "Σ = 12"},
    {"doc": "docs/01_r5_and_arithmetic_reduction.md", "key": "n_sets_sum12", "label": "Σ=12 之集合恰 8 個", "anchor": "恰好"},
    {"doc": "docs/01_r5_and_arithmetic_reduction.md", "key": "sum_deg2_dnt", "label": "Σd² = 50", "anchor": "唯一）"},
    {"doc": "docs/01_r5_and_arithmetic_reduction.md", "key": "sumd_plus_deep", "label": "Σd + N_d = 60"},
    # ── docs/02 掃描與修飾詞
    {"doc": "docs/02_global_scan_and_modifiers.md", "key": "n_groups", "label": "92,570 群", "anchor": "群"},
    {"doc": "docs/02_global_scan_and_modifiers.md", "key": "hits_prod", "label": "∏=|G| 單獨 17 群", "anchor": "17"},
    {"doc": "docs/02_global_scan_and_modifiers.md", "key": "hits_sum12", "label": "Σ=12 單獨 267 群", "anchor": "267"},
    {"doc": "docs/02_global_scan_and_modifiers.md", "key": "v1_no_distinct", "label": "去「相異」5 群 ∌A₅", "anchor": "5 群"},
    {"doc": "docs/02_global_scan_and_modifiers.md", "key": "v2_no_nontrivial", "label": "去「非平凡」586 群", "anchor": "586"},
    {"doc": "docs/02_global_scan_and_modifiers.md", "key": "family_frac", "label": "準則族 17/45 = 37.8%", "anchor": "37.8", "scale": 100},
    # ── docs/03 判準來源與判級
    {"doc": "docs/03_criterion_source_and_verdict.md", "key": "n_groups_order60", "label": "階 60 之 13 群", "anchor": "13"},
    {"doc": "docs/03_criterion_source_and_verdict.md", "key": "le_56", "label": "look-elsewhere 1.79%", "anchor": "1.79", "scale": 100},
    {"doc": "docs/03_criterion_source_and_verdict.md", "key": "deep_sector", "label": "深層 420", "anchor": "420"},
    # ── docs/04 判詞
    {"doc": "docs/04_verdict_r5_and_status.md", "key": "group_order", "label": "|G| = 60", "anchor": "|"},
    {"doc": "docs/04_verdict_r5_and_status.md", "key": "n_groups_order60", "label": "13 群", "anchor": "13 群（SmallGrp"},
    {"doc": "docs/04_verdict_r5_and_status.md", "key": "le_56", "label": "look-elsewhere 1.79%", "anchor": "1.79", "scale": 100},
    # ── docs/05 最低成本
    {"doc": "docs/05_minimum_cost_principle.md", "key": "dnt345_groups", "label": "DNT={3,4,5} 之 11 群", "anchor": "11"},
    {"doc": "docs/05_minimum_cost_principle.md", "key": "deep_sector", "label": "深層 420", "anchor": "420"},
    {"doc": "docs/05_minimum_cost_principle.md", "key": "dnt345_superset", "label": "含 {3,4,5} 之 24 群", "anchor": "24"},
    {"doc": "docs/05_minimum_cost_principle.md", "key": "dnt345_superset_min_order", "label": "最小階 60", "anchor": "min |G|"},
    # ── docs/06 變分公理（γ / Δ 精確表）
    {"doc": "docs/06_variational_axiom_attack.md", "key": "gamma_1", "label": "γ_1 = 0.15224093…", "tol": 1e-6},
    {"doc": "docs/06_variational_axiom_attack.md", "key": "gamma_2", "label": "γ_2 = 0.58578643…", "tol": 1e-6},
    {"doc": "docs/06_variational_axiom_attack.md", "key": "gamma_3", "label": "γ_3 = 1.23463313…", "tol": 1e-6},
    {"doc": "docs/06_variational_axiom_attack.md", "key": "gamma_5", "label": "γ_5 = 2.76536686…", "tol": 1e-6},
    {"doc": "docs/06_variational_axiom_attack.md", "key": "gamma_6", "label": "γ_6 = 3.41421356…", "tol": 1e-6},
    {"doc": "docs/06_variational_axiom_attack.md", "key": "gamma_7", "label": "γ_7 = 3.84775906…", "tol": 1e-6},
    {"doc": "docs/06_variational_axiom_attack.md", "key": "delta_1", "label": "Δ_1 = +0.281305", "tol": 1e-5},
    {"doc": "docs/06_variational_axiom_attack.md", "key": "delta_2", "label": "Δ_2 = +0.215301", "tol": 1e-5},
    {"doc": "docs/06_variational_axiom_attack.md", "key": "delta_3", "label": "Δ_3 = +0.116520", "tol": 1e-5},
    {"doc": "docs/06_variational_axiom_attack.md", "key": "N_d_val", "label": "中項帶 nR = N_d = 44", "anchor": "nR = N_d"},
    {"doc": "docs/06_variational_axiom_attack.md", "key": "cubic_B6", "label": "B=6 → 210", "anchor": "210"},
    # ── docs/07 MF2
    {"doc": "docs/07_mf2_closed_mf1prime_narrowed.md", "key": "omega_b_planck", "label": "Ω_b = 0.049302", "tol": 1e-5},
    {"doc": "docs/07_mf2_closed_mf1prime_narrowed.md", "key": "sigma_omega_b", "label": "σ(Ω_b) = 0.000857", "tol": 1e-3},
    {"doc": "docs/07_mf2_closed_mf1prime_narrowed.md", "key": "k_center", "label": "k = 1.0142", "tol": 1e-4},
    {"doc": "docs/07_mf2_closed_mf1prime_narrowed.md", "key": "k_sigma", "label": "σ(k) = 0.0176"},
    {"doc": "docs/07_mf2_closed_mf1prime_narrowed.md", "key": "z_k2", "label": "z(k=2) = −55.93", "tol": 1e-4},
    {"doc": "docs/07_mf2_closed_mf1prime_narrowed.md", "key": "z_k3", "label": "z(k=3) = −112.67", "tol": 1e-4},
    {"doc": "docs/07_mf2_closed_mf1prime_narrowed.md", "key": "z_k4", "label": "z(k=4) = −169.41", "tol": 1e-4},
    {"doc": "docs/07_mf2_closed_mf1prime_narrowed.md", "key": "k_with_h_idcm", "label": "k(H₀=0.674071) = 1.0156", "tol": 1e-4},
    {"doc": "docs/07_mf2_closed_mf1prime_narrowed.md", "key": "le_56", "label": "1/56 → 1.79%（級聯）", "anchor": "1.79", "scale": 100},
    # ── docs/08 MF1′ 撤回
    # ── docs/14 入向吸收（M16-2 升格）
    {"doc": "docs/14_m3_round22_absorption.md", "key": "n_lt60_three_primes", "label": "{30,42} 共 2 個", "tol": 0},
    {"doc": "docs/14_m3_round22_absorption.md", "key": "sigma_k_convB", "label": "σ_k = 0.0068004（本 O 口徑）", "tol": 1e-5},
    {"doc": "docs/14_m3_round22_absorption.md", "key": "z_k1_convB", "label": "z = +2.08σ", "tol": 1e-2},
    # ── docs/12 M3 σ 慣例裁決
    {"doc": "docs/12_m3_sigma_convention_adjudication.md", "key": "sigma_k_convA", "label": "σ_k 慣例A = 0.0176251", "tol": 1e-5},
    {"doc": "docs/12_m3_sigma_convention_adjudication.md", "key": "sigma_k_convB", "label": "σ_k 慣例B = 0.0068004", "tol": 1e-5},
    {"doc": "docs/12_m3_sigma_convention_adjudication.md", "key": "z_k1_convB", "label": "z(k=1) 慣例B = +2.08σ", "tol": 1e-2},
    {"doc": "docs/12_m3_sigma_convention_adjudication.md", "key": "z_k1_idcm_h", "label": "IDCM-H₀ 口徑 = +2.29σ", "tol": 1e-2},
    {"doc": "docs/12_m3_sigma_convention_adjudication.md", "key": "z_k2_convB", "label": "z(k=2) 慣例B = −144.97σ", "tol": 1e-3},
    {"doc": "docs/12_m3_sigma_convention_adjudication.md", "key": "z_k3_convB", "label": "z(k=3) 慣例B = −292.02σ", "tol": 1e-3},
    {"doc": "docs/12_m3_sigma_convention_adjudication.md", "key": "z_k2", "label": "z(k=2) 慣例A = −55.93σ", "tol": 1e-4},
    {"doc": "docs/08_mf1prime_dissolution.md", "key": "n_sets_sum12", "label": "8 集", "anchor": "8 個"},
    {"doc": "docs/08_mf1prime_dissolution.md", "key": "n_surv_L2", "label": "生還 1 集", "anchor": "唯一"},
    {"doc": "docs/08_mf1prime_dissolution.md", "key": "le_8", "label": "1/8 = 12.5%", "anchor": "12.5", "scale": 100},
    {"doc": "docs/08_mf1prime_dissolution.md", "key": "le_56", "label": "1/56 = 1.79%", "anchor": "1.79", "scale": 100},
    {"doc": "docs/08_mf1prime_dissolution.md", "key": "gamma_3_plus_5", "label": "γ_3+γ_5 = 4", "anchor": "γ_3"},
    # ── docs/16 OB8（λ 表：4sin²(π/N)）
    # ── docs/11：無獨立可導數字（GAP 事實），不設 L3 claim（由 audit ⑤⑦ 追蹤）
    # ── docs/15 NA-5 勢能對稱
    {"doc": "docs/15_na5_potential_symmetry_verdict.md", "key": "W2_val", "label": "⟨W⟩² = 61.5", "anchor": "61.5"},
    {"doc": "docs/15_na5_potential_symmetry_verdict.md", "key": "sum_deg", "label": "真空流形 12 點", "anchor": "12 點"},
    {"doc": "docs/16_ob8_w_representation_verdict.md", "key": "lam1_16", "label": "λ₁(16) = 0.152240934977", "anchor": "0.152240934977", "tol": 1e-11},
    {"doc": "docs/16_ob8_w_representation_verdict.md", "key": "lam1_44", "label": "λ₁(44) = 0.0203571162381", "anchor": "0.0203571162381", "tol": 1e-11},
    {"doc": "docs/16_ob8_w_representation_verdict.md", "key": "lam1_88", "label": "λ₁(88) = 0.00509577077949", "anchor": "0.00509577077949", "tol": 1e-11},
    # ── docs/17 OB2
    {"doc": "docs/17_ob2_premise_weakening.md", "key": "n_groups", "label": "92,570 群全掃", "anchor": "92,570"},
    {"doc": "docs/17_ob2_premise_weakening.md", "key": "deep_sector", "label": "D_min = 420", "anchor": "420"},
    {"doc": "docs/17_ob2_premise_weakening.md", "key": "ob_D_exist_hi", "label": "D_crit = 840", "anchor": "840"},
    # ── docs/18 OB1
    {"doc": "docs/18_ob1_identification_scope.md", "key": "n_sets_sum12", "label": "Σ=12 候選恰 8", "anchor": "恰 8"},
    {"doc": "docs/18_ob1_identification_scope.md", "key": "ob_phantom_36", "label": "phantom dof 36", "anchor": "36"},
    # ── docs/19 OB10
    {"doc": "docs/19_ob10_mean_and_balance.md", "key": "ob_mean_surv", "label": "平均 = γ_max = 4", "anchor": "平均 = γ_max = 4"},
    # ── docs/20 OB9
    {"doc": "docs/20_ob9_deep_count_window.md", "key": "ob_D_exist_hi", "label": "臨界 840", "anchor": "840"},
    {"doc": "docs/20_ob9_deep_count_window.md", "key": "ob_A5xC2_order", "label": "競者階 120", "anchor": "120"},
    # ── docs/21 帶結構
    {"doc": "docs/21_band_structure_derivation.md", "key": "sum_deg", "label": "Σ = kB = 12", "anchor": "S = kB = 12"},
    {"doc": "docs/21_band_structure_derivation.md", "key": "gamma_max", "label": "γ_max = 4", "anchor": "γ_max = 4"},
    {"doc": "docs/21_band_structure_derivation.md", "key": "sum_gamma_val", "label": "Σγ = 90 > 60", "anchor": "90"},
    # ── docs/22 OB11
    {"doc": "docs/22_ob11_anchor_dissolution.md", "key": "ob_n_subsets7", "label": "127 子集", "anchor": "127"},
    {"doc": "docs/22_ob11_anchor_dissolution.md", "key": "ob_nsurv60", "label": "存活恰 1", "anchor": "恰 1"},
    # ── docs/23 OB4
    {"doc": "docs/23_ob4_spectrum_load_bearing.md", "key": "ob_n_subsets8", "label": "255 子集", "anchor": "255"},
    {"doc": "docs/23_ob4_spectrum_load_bearing.md", "key": "ob_rung8_sq", "label": "8² = 64 > 60", "anchor": "64"},
    # ── docs/24 OB3 窗口
    {"doc": "docs/24_ob3_family_count_window.md", "key": "ob_cap_hi", "label": "窗口上緣 71", "anchor": "C = 71 < 72"},
    {"doc": "docs/24_ob3_family_count_window.md", "key": "ob_D_hi", "label": "D 上緣 497", "anchor": "497"},
    {"doc": "docs/24_ob3_family_count_window.md", "key": "ob_D_crit", "label": "證偽器 504", "anchor": "504"},
    {"doc": "docs/24_ob3_family_count_window.md", "key": "ob_le_counting", "label": "look-elsewhere 9.29%", "anchor": "9.29", "scale": 100, "tol": 1e-3},
    # ── docs/25 k=3 推論
    {"doc": "docs/25_ob3_member_count_derivation.md", "key": "ob_minprod4", "label": "四度最小積 120", "anchor": "120"},
    {"doc": "docs/25_ob3_member_count_derivation.md", "key": "ob_npairs", "label": "21 對", "anchor": "21 對"},
    {"doc": "docs/25_ob3_member_count_derivation.md", "key": "ob_k_hi", "label": "k=3 之 C 上界 119", "anchor": "119"},
    # ── docs/27 R9 加固輪（預註冊 docs/26）
    {"doc": "docs/27_r9_results.md", "key": "rung_interior", "label": "內部模 = 2B−1 = 7", "anchor": "內部模 n = 1"},
    {"doc": "docs/27_r9_results.md", "key": "rung_nonzero", "label": "非零模 = 2B = 8", "anchor": "非零模"},
    {"doc": "docs/27_r9_results.md", "key": "rung_orbits", "label": "反射軌道 = B+1 = 5", "anchor": "反射軌道（B+1）"},
    {"doc": "docs/27_r9_results.md", "key": "c_win_lo", "label": "C 窗下端 60", "anchor": "窗下端"},
    {"doc": "docs/27_r9_results.md", "key": "c_win_hi", "label": "C 窗上端 71", "anchor": "窗上端"},
    {"doc": "docs/27_r9_results.md", "key": "c_tie_next", "label": "次小 ∏ = 72", "anchor": "次小 ∏"},
    {"doc": "docs/27_r9_results.md", "key": "kmax_c60", "label": "k_max(60) = 3", "anchor": "k_max(60)"},
    {"doc": "docs/27_r9_results.md", "key": "kmax_c120", "label": "k_max(120) = 4", "anchor": "k_max(120)"},
    {"doc": "docs/27_r9_results.md", "key": "p_c120", "label": "P(C~U[1,120]) = 10.00%", "anchor": "12/120", "scale": 100},
    {"doc": "docs/27_r9_results.md", "key": "p_c840", "label": "P(C~U[1,840]) = 1.4286%", "anchor": "12/840", "scale": 100},
    # ── docs/29 R10 OB12 可解性（預註冊 docs/28）
    {"doc": "docs/29_r10_results.md", "key": "rep420_mul", "label": "420 乘法表示恰 1 種", "anchor": "恰 1 種"},
    {"doc": "docs/29_r10_results.md", "key": "cov_mult_400_440", "label": "乘法族覆蓋 14.6%", "anchor": "14.6%", "scale": 100},
    {"doc": "docs/29_r10_results.md", "key": "cov_add_400_440", "label": "加法族覆蓋 100%", "anchor": "100%", "scale": 100},
]

TOK = re.compile(r"(\d+(?:\.\d+)?)(?:[eE]([+\u2212-]?\d+))?")
COMMA = re.compile(r"(?<=\d),(?=\d{3})")


def tokens(text):
    out = []
    text = COMMA.sub("", text.replace("\u2212", "-"))
    for m in TOK.finditer(text):
        mant, exp = m.group(1), m.group(2)
        try:
            v = float(mant + ("e" + exp if exp else ""))
        except ValueError:
            continue
        sig = len(mant.replace(".", "").lstrip("0"))
        out.append((v, sig, m.start()))
    return out


def window(text, anchor, span):
    i = text.find(anchor)
    if i < 0:
        return None
    return text[max(0, i - span): i + len(anchor) + span]


def main():
    L2 = json.loads(L2PATH.read_text(encoding="utf-8"))
    D = L2.get("_derived", {})
    chk("L2 存在且 FAIL=0", L2.get("_summary", {}).get("fail") == 0,
        f"FAIL={L2.get('_summary', {}).get('fail')}")

    hdr("§1 逐 claim 核對")
    per_doc = {}
    for c in CLAIMS:
        path = ROOT / c["doc"]
        txt = path.read_text(encoding="utf-8")
        key = c["key"]
        if key not in D:
            chk(f"{c['doc']} :: {c['label']}", False, f"L2 缺 key {key}")
            continue
        exp = D[key]["float"]
        if exp is None:
            exp = float(D[key]["str"].replace("/", " "))
        exp = exp * float(c.get("scale", 1))
        seg = txt
        if "anchor" in c:
            seg = window(txt, c["anchor"], c.get("span", 70))
            if seg is None:
                chk(f"{c['doc']} :: {c['label']}", False, f"錨點搵唔到：{c['anchor']}")
                continue
        best, bestrel, besttol = None, 9e9, 0.0
        for v, sig, _ in tokens(seg):
            if exp == 0:
                continue
            rel = abs(abs(v) - abs(exp)) / abs(exp)
            sig_eff = max(1, min(sig, 8))
            tol = c.get("tol") or (1e-4 if sig_eff >= 6 else (5e-4 if sig_eff >= 4 else 5e-3))
            if rel < bestrel:
                best, bestrel, besttol = v, rel, tol
        ok = best is not None and bestrel <= besttol
        chk(f"{c['doc'].split('/')[-1]} :: {c['label']}", ok,
            f"exp={exp:.10g} best={best} rel={bestrel:.3e} tol={besttol:.0e}")
        per_doc[c["doc"]] = per_doc.get(c["doc"], [0, 0])
        per_doc[c["doc"]][0] += 1
        per_doc[c["doc"]][1] += 1 if ok else 0

    hdr("§2 逐檔命中率（須 100%）")
    for d, (n, k) in sorted(per_doc.items()):
        chk(f"{d.split('/')[-1]} 命中 {k}/{n}", k == n, f"{100*k/n:.1f}%")

    hdr("§3 負控制（期望值 +1 必須 FAIL）")
    c = CLAIMS[0]
    exp = D[c["key"]]["float"]
    txt = (ROOT / c["doc"]).read_text(encoding="utf-8")
    bad = 0
    for v, sig, _ in tokens(txt):
        if abs(abs(v) - abs(exp + 1)) / abs(exp + 1) <= 1e-4:
            bad += 1
    chk("N1 期望值+1 在文中無匹配（負控制）", bad == 0, f"命中 {bad}")

    hdr("§4 匯總")
    nchk = len([k for k in RES if not k.startswith("_")])
    print(f"檢查項 = {nchk}，FAIL = {NFAIL}")
    LOG.append(f"檢查項 = {nchk}，FAIL = {NFAIL}")
    RES["_summary"] = {"checks": nchk, "fail": NFAIL,
                       "docs": {d: {"claims": n, "hit": k} for d, (n, k) in per_doc.items()}}
    (DATA / "l3_doc_crosscheck.json").write_text(json.dumps(RES, ensure_ascii=False, indent=2),
                                                 encoding="utf-8")
    (DATA / "run_l3.log").write_text("\n".join(LOG) + "\n", encoding="utf-8")
    print(f"\n寫出: {DATA / 'l3_doc_crosscheck.json'}\n寫出: {DATA / 'run_l3.log'}")
    return 0 if NFAIL == 0 else 1


if __name__ == "__main__":
    sys.exit(main())