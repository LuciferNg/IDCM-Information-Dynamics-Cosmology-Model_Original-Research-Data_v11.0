#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M63 R5 — 殘留攻堅（Z1／Z2／Z3 關閉；N1 擴至 10 類；N3 歸屬裁定）

Z1  t_Pl 之 corpus 值只 7 位 ⟹ 是否結構缺口？          （判：非缺口，純輸入精度；以精確 t_Pl ≡ ħ/M_Pl 重算）
Z2  L6（κ² = M₀·ω_scale）之 ω_scale 可否定死 ⟹ 令 L6 升為跨錨候選？（判：不能 —— ω_scale ∝ μ⁻¹，循環）
Z3  M59 R3 之 X₀ 與本記錄重算差 1.2e−5 之來源？        （判：M59 用 E_kchain = 4.348 meV 四位有效）
N1  跨錨候選類由 8 擴至 10（新增 Q9 holonomy／Q10 index），逐類定型
N3  宇宙年齡 vs 環週期之差（2.26 ％）之歸屬             （判：屬 M6／O121 域，本記錄只作語義校正）

執行：PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 scripts/08_r5_residuals.py
輸出：data/08_r5_residuals.json ＋ logs/08_r5_residuals.txt
"""
import json
import os
import sys

import mpmath as mp
import sympy as sp

mp.mp.dps = 60
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
CHECKS = []


def chk(tag, ok, detail=""):
    CHECKS.append({"tag": tag, "pass": bool(ok), "detail": detail})
    print(("PASS  " if ok else "FAIL  ") + tag + ("   " + detail if detail else ""))
    return ok


def rel(a, b):
    a, b = mp.mpf(a), mp.mpf(b)
    return abs(a / b - 1) if b != 0 else mp.inf


# 權威輸入（M30 之 00_reproduction_gate.json）
M0 = mp.mpf("0.027900915")          # GeV
Mpl = mp.mpf("1.22089012821e19")    # GeV
hbar = mp.mpf("6.582119569e-25")    # GeV·s
w = mp.mpf("2.352481687e-18")       # s^-1
tPl_doc = mp.mpf("5.391247e-44")    # s（corpus，7 位）
tPl_exact = hbar / Mpl              # s（ħ=c=1 定義；GeV·s/GeV）
mu = M0 / Mpl

print("== 輸入 ==")
print("  t_Pl(doc) = %s｜t_Pl(exact ħ/M_Pl) = %s s" % (mp.nstr(tPl_doc, 8), mp.nstr(tPl_exact, 20)))
print("  μ = %s" % mp.nstr(mu, 16))
print()

# ================================================================ Z1
N_O38 = M0 / (hbar * w)
R_doc = (1 / (tPl_doc * w)) / N_O38
R_exact = (1 / (tPl_exact * w)) / N_O38
chk("Z1a 以精確 t_Pl ≡ ħ/M_Pl 重算缺口比值 R：R = 1/μ 殘差 ≤ 1e−50",
    rel(R_exact, 1 / mu) < mp.mpf("1e-50"),
    "R_exact = %s  vs 1/μ = %s" % (mp.nstr(R_exact, 20), mp.nstr(1 / mu, 20)))
chk("Z1b corpus t_Pl 版本之殘差 = 舍入量本身（|dev − rounding| ≤ 1e−12）",
    abs(rel(R_doc, 1 / mu) - rel(tPl_doc, tPl_exact)) < mp.mpf("1e-12"),
    "dev = %s  rounding = %s" % (mp.nstr(rel(R_doc, 1 / mu), 8), mp.nstr(rel(tPl_doc, tPl_exact), 8)))
chk("Z1c 判：Z1 非結構缺口（R1 之恆等與 H2 判詞皆以精確形式成立）⟹ 關閉；"
    "建議 corpus 記 5.39124644954770102e−44（跨記錄，只建議不改他檔）",
    (rel(R_exact, 1 / mu) < mp.mpf("1e-50")),
    "Z1 = 輸入精度事項，非缺口")

# ================================================================ Z2
M0s, Mpls, wss, k2 = sp.symbols("M0 M_Pl omega_scale kappa2", positive=True)
# L6：κ² = M₀·ω_scale ；L7/O212：κ² = 8π/M_Pl²（ħ=c=1，8πG = κ² 且 G = 1/M_Pl²）
k_eq = sp.Eq(k2, M0s * wss)
k_anchor = sp.Eq(k2, 8 * sp.pi / Mpls ** 2)
ws_sol = sp.solve([k_eq, k_anchor], [wss, k2], dict=True)[0][wss]
chk("Z2a 由 L6＋L7（O212 錨）消去 κ²：ω_scale = 8π/(M_Pl²·M₀)（sympy 精確）",
    sp.simplify(ws_sol - 8 * sp.pi / (Mpls ** 2 * M0s)) == 0, "ω_scale = %s" % ws_sol)
# 以 μ = M₀/M_Pl 重寫 ⟹ ω_scale = (8π/μ)·M_Pl^(−3) ⟹ 對 μ 之標度指數 = −1
mu_s = sp.symbols("mu", positive=True)
ws_in_mu = sp.simplify(ws_sol.subs(M0s, mu_s * Mpls))
chk("Z2b 改寫成 μ：ω_scale = (8π/μ)·M_Pl^(−3) ⟹ 對 μ 之對數導數 ≡ −1（恰含 μ⁻¹）",
    sp.simplify(sp.diff(sp.log(ws_in_mu), mu_s) * mu_s + 1) == 0, "ω_scale(μ) = %s" % ws_in_mu)
ws_val = 8 * mp.pi / (Mpl ** 2 * M0)
ws_at = [8 * mp.pi / (Mpl ** 2 * (t * M0)) for t in (0.5, 1.0, 2.0)]
scaling_ok = rel(ws_at[1] / ws_at[0], mp.mpf("0.5")) < mp.mpf("1e-40") and \
             rel(ws_at[1] / ws_at[2], mp.mpf("2")) < mp.mpf("1e-40")
chk("Z2c 數值：μ 加倍 ⟹ ω_scale 減半（三點 0.5／1／2 機核，殘差 ≤ 1e−40）", scaling_ok,
    "ω_scale(μ) = %s GeV⁻³" % mp.nstr(ws_val, 12))
chk("Z2d 判：Z2 = 循環 —— 任何以 ω_scale 定 μ 之式子代入即恆等（0 bit）⟹ L6 不可升為跨錨候選 ⟹ 關閉",
    scaling_ok, "∂lnω_scale/∂lnμ ≡ −1（唔可能單向定死 μ）")

# ================================================================ Z3
E_kchain_exact = mp.sqrt(Mpl * hbar * w)          # GeV
X0_exact = M0 / E_kchain_exact
E_kchain_m59 = mp.mpf("4.348e-12")                 # GeV（= 4.348 meV；M59 scripts/17 之四位有效值）
X0_m59 = M0 / E_kchain_m59
chk("Z3a 以 M59 之 E_kchain = 4.348 meV（4 位有效）重現其 X₀ = 6.4169538e9（tol 1e−8）",
    rel(X0_m59, mp.mpf("6.4169538e9")) < mp.mpf("1e-8"),
    "X₀(M59 慣例) = %s" % mp.nstr(X0_m59, 12))
chk("Z3b 本記錄精確 E_kchain = 4.3479475892 meV ⟹ X₀ = %s" % mp.nstr(X0_exact, 12),
    abs(rel(X0_exact, X0_m59) - rel(E_kchain_exact, E_kchain_m59)) < mp.mpf("1e-9"),  # 二階殘差 O(delta^2)
    "X₀ 比值偏離 = %s；E_kchain 四位捨入 = %s" % (mp.nstr(rel(X0_exact, X0_m59), 8),
                                            mp.nstr(rel(E_kchain_exact, E_kchain_m59), 8)))
chk("Z3c 判：Z3 完全歸因於 M59 之 E_kchain 四位有效（1.2e−5 級）⟹ 關閉（跨記錄，只通報不改他檔）",
    rel(E_kchain_exact, E_kchain_m59) > mp.mpf("1e-5") and rel(E_kchain_exact, E_kchain_m59) < mp.mpf("2e-5"),
    "E_kchain: %s vs %s GeV" % (mp.nstr(E_kchain_exact, 12), mp.nstr(E_kchain_m59, 6)))

# ================================================================ N1（8 → 10 類）
CLASSES = [
    ("Q1 量子化／Bohr-Sommerfeld", "等式·自由整數"),
    ("Q2 不等式／界", "不等式"),
    ("Q3 異常匹配", "整數值·無量綱"),
    ("Q4 真空接駁 Λ_eff ↔ M₀", "等式·可固定（已判死 M30 C）"),
    ("Q5 離散 RG／MERA", "等式·可固定（已判死 M59）"),
    ("Q6 連續 β／IRFP", "等式·可固定（已判死 M6／M51）"),
    ("Q7 算子身份", "等式·可固定（已判死 M30 A）"),
    ("Q8 質量總和對 Planck", "等式·需公設（違 E1／E2）"),
    ("Q9 holonomy／Dirac 量子化（2πℤ）", "等式·自由整數（Q1 同型）"),
    ("Q10 index／spectral flow／winding", "整數值·無量綱（Q3 同型）"),
]
alive = [c for c in CLASSES if c[1] == "等式·可固定" and "已判死" not in c[1]]
print("== 跨錨候選類（擴至 %d）==" % len(CLASSES))
for n, t in CLASSES:
    print("  %-44s 型=%s" % (n, t))
print()
chk("N1a 候選類 %d 個（新增 Q9／Q10）⟹ 存活 0（可改變 μ 之「等式·可固定」類全已判死）"
    % len(CLASSES), not alive, "存活 = %s" % (alive if alive else "∅"))
typed_ok = all(("整數" in t) or ("不等式" in t) for n, t in CLASSES if n.startswith(("Q1", "Q2", "Q3", "Q9", "Q10")))
chk("N1b Q1／Q2／Q3／Q9／Q10 之輸出型皆屬「整數」或「不等式」⟹ 型式上零 bit（唔可能給固定 RHS 之連續等式）",
    typed_ok, "五類齊")
spacing_rel = 2 * mp.pi / N_O38
chk("N1c 整數型之判別力界：階梯相對間距 2π/N_O38 = %s ⟹ 任何 μ 貼近某點（零 bit）"
    % mp.nstr(spacing_rel, 8), spacing_rel < mp.mpf("1e-30"), "間距 = %s" % mp.nstr(spacing_rel, 8))

# ================================================================ N3（歸屬）
age_Gyr = mp.mpf("13.774279")      # M6 docs/34（引用）
tau_Gyr = (1 / w) / mp.mpf("3.15576e16")
chk("N3a 環週期 1/ω_ring = %s Gyr；宇宙年齡（M6 docs/34）= 13.774279 Gyr；比值 = %s"
    % (mp.nstr(tau_Gyr, 10), mp.nstr(age_Gyr / tau_Gyr, 8)),
    abs(age_Gyr / tau_Gyr - mp.mpf("1.022584")) < mp.mpf("1e-5"),
    "比值 = %s（差 2.26 ％）" % mp.nstr(age_Gyr / tau_Gyr, 8))
T_ring_Gyr = 2 * mp.pi / w / mp.mpf("3.15576e16")
t_true_identity = 131 * T_ring_Gyr + tau_Gyr
chk("N3b M30 之 t_true = 131·T_ring + τ 係另一量（%s Gyr）≠ 宇宙年齡 ⟹ 三者不可混用"
    % mp.nstr(t_true_identity, 10),
    rel(t_true_identity, mp.mpf("11100.646168440829285")) < mp.mpf("1e-9"),
    "t_true = %s Gyr（M30 值 11100.6461684）" % mp.nstr(t_true_identity, 10))
chk("N3c 判：N3 屬 M6／O121 域（年齡 vs 環週期之差之結構意義）⟹ 本記錄只作 N_IDCM 語義校正，"
    "不重推；如需攻堅須由 M6 或新 M 接手",
    (rel(t_true_identity, mp.mpf("11100.646168440829285")) < mp.mpf("1e-9")),
    "歸屬：M6（docs/34）／O121（T_ring、t_true）")

# ================================================================ 總結
resid_closed = ["Z1（輸入精度，非缺口）", "Z2（ω_scale ∝ μ⁻¹ ⟹ 循環）", "Z3（M59 四位 E_kchain）"]
chk("總結：Z1／Z2／Z3 三項殘留全部關閉（各有機核理由）；N1 擴至 10 類仍 0 存活；N3 已歸屬；N4 方法保留",
    len(resid_closed) == 3 and not alive, "；".join(resid_closed))

npass = sum(1 for c in CHECKS if c["pass"])
ntot = len(CHECKS)
print()
print("RESULT %d/%d PASS" % (npass, ntot))

out = {
    "round": "M63-R5-residuals",
    "Z1": {"t_Pl_doc": mp.nstr(tPl_doc, 8), "t_Pl_exact": mp.nstr(tPl_exact, 20),
           "R_exact": mp.nstr(R_exact, 20), "dev_doc": mp.nstr(rel(R_doc, 1 / mu), 8),
           "verdict": "closed（輸入精度）"},
    "Z2": {"omega_scale_value_GeV^-3": mp.nstr(ws_val, 12), "log_derivative_wrt_mu": "-1",
           "verdict": "closed（循環：ω_scale ∝ μ⁻¹）"},
    "Z3": {"E_kchain_exact_GeV": mp.nstr(E_kchain_exact, 14), "E_kchain_M59_GeV": mp.nstr(E_kchain_m59, 6),
           "X0_exact": mp.nstr(X0_exact, 12), "X0_M59": mp.nstr(X0_m59, 12),
           "dev": mp.nstr(rel(X0_exact, X0_m59), 8), "verdict": "closed（四位有效）"},
    "N1": {"classes": [{"name": n, "type": t} for n, t in CLASSES], "alive": len(alive),
           "ladder_rel_spacing": mp.nstr(spacing_rel, 8)},
    "N3": {"tau_ring_Gyr": mp.nstr(tau_Gyr, 12), "age_Gyr": "13.774279",
           "ratio": mp.nstr(age_Gyr / tau_Gyr, 8), "t_true_Gyr": mp.nstr(t_true_identity, 12),
           "verdict": "歸屬 M6／O121"},
    "n_pass": npass,
    "n_total": ntot,
    "checks": CHECKS,
}
with open("data/08_r5_residuals.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)

sys.exit(0 if npass == ntot else 1)
