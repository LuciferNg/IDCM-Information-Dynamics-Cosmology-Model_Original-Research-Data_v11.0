#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M1 scripts/09 — 正典數值表生成器

由 `data/l2_independent_verify.json`（L2 獨立重推導）生成
`docs/10_canonical_values.md`（機器生成，禁止手改）。

用途：
  ① 消滅「headline 數字只散落在 docs 敘述」之漂移風險（每輪 L2 重跑即更新）；
  ② 供 L3 文檔交叉核之錨點（canon 表 vs L2，零人手）。
"""
import json
from mpmath import mp, mpf
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent if HERE.name == "scripts" else HERE
DATA = ROOT / "data"
DOCS = ROOT / "docs"

L2 = json.loads((DATA / "l2_independent_verify.json").read_text(encoding="utf-8"))
D = L2["_derived"]


def v(key, sig=12):
    return D[key]["str"] if key in D else "—"


FERM = ["e", "mu", "tau", "u", "d", "s", "c", "b", "t"]

lines = []
lines.append("# M1 docs/10 — 正典數值表（機器生成）")
lines.append("")
lines.append("> **本檔由 `scripts/09_canon_table.py` 由 `data/l2_independent_verify.json` 生成，禁止手改。**")
lines.append("> 每輪 audit-verify 重跑 L2 後同步更新；任何手動數字若與本表不符，以本表為準。")
lines.append("")
lines.append("## §1 譜常數（由 N_d = 44、B = 4 導出）")
lines.append("")
lines.append("| 量 | 值 | L2 key |")
lines.append("|:--|--:|:--|")
for label, key, sig in [
    ("Σγ（全譜和）", "sum_gamma", 6),
    ("Σγ − B(N_d+1)/2（恆等殘差）", "sum_gamma_identity_gap", 4),
    ("γ₁", "gamma_1", 14),
    ("γ₄₄", "gamma_44", 4),
    ("CAP = γ₄₄/γ₁", "cap", 12),
    ("鏡射恆等 max|γ_n+γ_{44−n}−4|", "mirror_max_dev", 6),
    ("λ_max(1)", "lam_max_1", 8),
    ("λ_max(2)", "lam_max_2", 10),
    ("λ_max(3)", "lam_max_3", 10),
    ("λ_max(4)", "lam_max_4", 10),
    ("λ_max(8)", "lam_max_8", 10),
    ("λ_max(12)", "lam_max_12", 10),
]:
    lines.append(f"| {label} | `{v(key, sig)}` | `{key}` |")

lines.append("")
lines.append("## §2 帳本池覆蓋率（ε = 1e−3；三種目標測度）")
lines.append("")
lines.append("| 支撐 | uniform in t | log-uniform（池內 [γ₁,90]） | log-uniform（M4 [1e−2,1e4]） | 子集和數 |")
lines.append("|:--|--:|--:|--:|--:|")
for k in (1, 2, 3, 4, 5, 6, 7, 8):
    u = float(D[f"coverage_k{k}"]["str"]) * 100
    line = f"| k ≤ {k} | {u:.4f} % |"
    if k == 4:
        lp = float(D["coverage_log_pool_k4"]["str"]) * 100
        lm = float(D["coverage_log_m4_k4"]["str"]) * 100
        line += f" {lp:.4f} % | {lm:.4f} % | {int(float(D['n_sums_k4']['str'])):,} |"
    else:
        line += " — | — | — |"
    lines.append(line)

lines.append("")
lines.append("## §3 九費米子帳本座標")
lines.append("")
lines.append("| 粒子 | m/M₀ | 容量門檻 k_cap | 最小有解支撐 k* | ρ(k*,1e−3) | 單模最近 dev | ρ(k=1,1e−3) |")
lines.append("|:--|--:|--:|--:|--:|--:|--:|")
for nm in FERM:
    dev_s = D[f"singlemode_dev_{nm}_pct"]["str"][:9]
    lines.append(f"| {nm} | {v('t_' + nm, 14)} | {v('kcap_' + nm, 4)} | {v('kstar_' + nm, 4)} | "
                 f"{v('rho_kmin_' + nm, 8)} | {dev_s} % | {v('rho_k1_' + nm, 4)} |")

lines.append("")
lines.append("## §4 跨量子簿記量（R6）")
lines.append("")
lines.append("| 量 | 值 | L2 key |")
lines.append("|:--|--:|:--|")
for label, key in [("n_q(b) = ⌈t/90⌉", "nq_b"), ("n_q(t)", "nq_t"),
                   ("n_q(M_Pl/M₀)", "nq_mpl"),
                   ("h_b（b 之洞）", "content_h_b"), ("r_b（b 餘額）", "content_r_b"),
                   ("h_t（t 之洞）", "content_h_t"), ("r_t（t 餘額）", "content_r_t"),
                   ("c_b（等分含量）", "content_c_b"), ("c_t（等分含量）", "content_c_t")]:
    lines.append(f"| {label} | `{v(key, 14)}` | `{key}` |")

lines.append("")
lines.append("## §5 判別閘相關")
lines.append("")
lines.append("| 量 | 值 | L2 key |")
lines.append("|:--|--:|:--|")
for label, key in [("M₀(27.9009145112)/M₀(O239 fit 0.033331)", "m0_ratio_v10"),
                   ("γ₁ 格點命中數（h_b, ε=1e−3）", "g1_lattice_hits_hb"),
                   ("ρ(m;k=1,1e−2) 有解之粒子數", "k_q_existence_count"),
                   ("F1 比值族 ±0.1 %（log-uniform）", "f1_cov_1e-3"),
                   ("F1 ±1e−6", "f1_cov_1e-6"),
                   ("F1 ±1e−8", "f1_cov_1e-8"),
                   ("σ₄₄(e) = t_e/4", "sigma44_e"),
                   ("σ₄₄(u)", "sigma44_u"),
                   ("σ₄₄(d)", "sigma44_d")]:
    lines.append(f"| {label} | `{v(key, 10)}` | `{key}` |")

lines.append("")
lines.append("## §6 L2 自檢")
lines.append("")
chk = L2.get("checks", {})
npass = sum(1 for r in chk.values() if r["pass"])
lines.append(f"- L2 檢查：**{npass}/{len(chk)} PASS**（`data/l2_independent_verify.json`）")
lines.append("- 組合計數用 float64（ε=1e−3 ≫ 1e−13 求和誤差）；閉式量用 mpmath dps=40")

(DOCS / "10_canonical_values.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("wrote docs/10_canonical_values.md  |  L2 keys =", len(D), "| L2 checks =", npass, "/", len(chk))
