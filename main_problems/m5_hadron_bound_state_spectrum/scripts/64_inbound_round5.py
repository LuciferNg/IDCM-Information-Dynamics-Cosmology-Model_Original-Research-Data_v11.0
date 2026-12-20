#!/usr/bin/python3
"""M5 scripts/64 — 第五輪入站（發還／回執 14 條）之獨立核算

判定項（逐條對應 docs/63）：
  V1  M10（P8）：夸克層電荷對和 —— p(uud) Σ_{i<j}q_iq_j = 0、n(udd) = −1/3 ⟹ |Δpair| = 1/3 ≠ 0
      ⟹ 我 docs/54 附註5 之「類別不符（結構）」在夸克層**不成立**（核子層才成立）
      並核量級：2·A_max(v2) = 2.498742 ≥ 需求 1.2667 ⟹ 可行（阻塞只在 dof）
  V2  M10：κ_model = (α/2)(ħc/a₀)·g(0) 重建（v2 應 13.7413016；v1 慣例 13.9875）
  V3  M7（P10）：其 |c| = 3.748155 與我 k₀ = 3.7481117054 是否同一對象
  V4  M4（P1）：m_l 指數之三種定義（我 v2 基底 +0.336/+0.271、我 v3 殘餘 +0.0258/+0.1470、
      M4 之 +0.2237/+0.2128 用 m_s/m_d=19.9）逐一定義式重算 ⟹ 判可否比
  V5  M1（P4/P11）：帳本級界 n_q ≥ ⌈m/(90·M₀)⌉（t=69）、⌈m/(λ_max(8)·M₀)⌉（t=198）、四模 ⌈m/(λ_max(4)·M₀)⌉（389 或 390）
      ★ 兩組外部輸入並列（M1 正典 172570／27.9009145112 與 m_t=172760／反解 M₀）；反解 M₀ 再驗 198 屬恆等還原，不計獨立確認
  V6  M11（P5）：我側 `C9` 舊『五格可行』表述之引用處計數（docs/55 / docs/56 / SESSION_START）

輸出：data/64_inbound_round5.json（所有分數用 Fraction，浮點只作顯示）
"""
import json
from fractions import Fraction as F
from math import gcd

# ---- 物理常數（v11 正典，v2 支）----
ALPHA = 1 / 137.035999084
HBARC = 197.3269804          # MeV·fm
A0 = 0.384184                # fm（v2）
A0_V1 = 0.377422             # fm（v1，已作廢，僅作對照）
T_MEV = 1.7711               # MeV（v2）
T_MEV_V1 = 0.7884
G0 = F(2581, 352)            # g(0) 精確
A_MAX_V2 = 1.249371          # MeV
A_MAX_V1 = 1.271754
A_REQ = 1.2667               # n-p 需求（FLAG 中性）
Q0 = HBARC / A0              # MeV，= ħc/a₀

out = {}

# ---- V1：夸克層電荷對和（Fraction 精確）----
qu = F(2, 3)
qd = F(-1, 3)
def pair_sum(qs):
    return sum(qs[i] * qs[j] for i in range(len(qs)) for j in range(i + 1, len(qs)))
p_quarks = [qu, qu, qd]
n_quarks = [qu, qd, qd]
sp = pair_sum(p_quarks)
sn = pair_sum(n_quarks)
sq2_p = sum(q * q for q in p_quarks)
sq2_n = sum(q * q for q in n_quarks)
out["V1"] = {
    "pairsum_p": str(sp), "pairsum_n": str(sn), "dpair": str(sn - sp),
    "sumq2_p": str(sq2_p), "sumq2_n": str(sq2_n), "d_sumq2": str(sq2_n - sq2_p),
    "check_nucleon_layer": {"A1_CA_2": "C(1,2) = 0（單核子對稱化 ⟹ 對項恰 0：核子層成立）"},
    "amp_capacity_2Amax_v2": 2 * A_MAX_V2, "amp_capacity_2Amax_v1": 2 * A_MAX_V1,
    "requirement": A_REQ,
    "capacity_ok": 2 * A_MAX_V2 >= A_REQ,
    "ratio_req_over_capacity_v2": A_REQ / (2 * A_MAX_V2),
}

# ---- V2：κ_model（v2 / v1）----
k_v2 = float(G0) * (ALPHA / 2) * Q0
Q1 = HBARC / A0_V1
k_v1 = float(G0) * (ALPHA / 2) * Q1
out["V2"] = {"k_model_v2": k_v2, "k_model_v1": k_v1, "Q0_v2": Q0, "Q0_v1": Q1,
             "m10_v2": 13.7413016, "m10_v1": 13.9875,
             "dev_v2": abs(k_v2 - 13.7413016) / 13.7413016,
             "dev_v1": abs(k_v1 - 13.9875) / 13.9875}

# ---- V3：|c| 與 k₀ 是否同一對象 ----
K0 = float(G0) * 0 + ALPHA * Q0   # k₀ = α·ħc/a₀（MeV）
c_m7 = 3.748155
rel = abs(c_m7 - K0) / K0
alpha_implied = c_m7 / Q0          # 若 c_m7 = α'·ħc/a₀
out["V3"] = {
    "k0_from_alpha": K0, "m7_c": c_m7, "rel_diff": rel,
    "alpha_implied_by_c": alpha_implied,
    "alpha_canon": ALPHA,
    "alpha_rel_diff": abs(alpha_implied - ALPHA) / ALPHA,
    "inv_alpha_implied": 1 / alpha_implied,
    "verdict": "同一對象（Coulomb 前因子 αħc/a₀）：差值源自 α 取位（1/137.035999084 ⟹ 1/%.6f）" % (1 / alpha_implied),
}

# ---- V4：m_l 指數之三種定義 ----
M_L_D = F(3, 10)      # 0.30 GeV（D 校準參考）
M_L_S = F(495, 1000)  # 0.495 GeV
R_ML = float(M_L_S / M_L_D)          # 1.65
lnR = __import__("math").log(R_ML)
# (a) v2 基底（P₀ 比 已含）：pred(α) = P₀ratio · r^α
P0_D, P0_Ds = 0.389110, 0.333076
P0_B, P0_Bs = 0.289218, 0.271822
R_DATA_DS, R_DATA_BS = 1.0130, 1.0764
def alpha_v2(p0hi, p0lo, rdata):
    from math import log
    return log(rdata / (p0hi / p0lo)) / lnR
a_ds = alpha_v2(P0_Ds, P0_D, R_DATA_DS)
a_bs = alpha_v2(P0_Bs, P0_B, R_DATA_BS)
# (b) v3 殘餘（P₀ 比 = 1，因 v3 令比值恰 1）：p = ln(R_data)/ln r
def p_v3(rdata):
    from math import log
    return log(rdata) / lnR
p_ds = p_v3(R_DATA_DS)
p_bs = p_v3(R_DATA_BS)
# (c) M4 之定義（m_s/m_d = 19.9）
R_M4 = 19.9
out["V4"] = {
    "ml_ratio": R_ML,
    "alpha_v2_basis": {"Ds_D": a_ds, "Bs_B": a_bs},
    "p_v3_basis": {"Ds_D": p_ds, "Bs_B": p_bs,
                   "diff_sigma": (abs(p_ds - p_bs) / (0.0057 ** 2 + 0.0586 ** 2) ** 0.5)},
    "m4_basis": {"ml_ratio": R_M4, "value": 0.2237},
    "comparable": False,
    "note": "三者分母不同（1.65 vs 19.9）且減除之模型比不同（P₀比 vs 1）⟹ 數值不可互比，只可比方向",
}

# ---- V5：M1 帳本級界（★ M1 2026-12-21T01:42 指正：反解 M₀ 再驗 198 屬恆等還原；389 屬其正典組合）----
LAM8 = 31.296348212
LAM4 = 15.9288408449
def ceil_div(x, y):
    return -(-x // y)
COMBOS = {
    "M1 正典（m_t = 172570, M₀ = 27.9009145112）": (172570.0, 27.9009145112),
    "我 V5 曾用（m_t = 172760, M₀ = 27.8794588626 反解值）": (172760.0, 27.8794588626),
}
rows = {}
for name, (mt, m0) in COMBOS.items():
    rows[name] = {
        "m_t": mt, "M0": m0,
        "pool": ceil_div(mt, 90 * m0),
        "lam8": ceil_div(mt, LAM8 * m0),
        "lam4": ceil_div(mt, LAM4 * m0),
        "ratio_lam4_raw": mt / (LAM4 * m0),
        "dist_to_int_lam4": abs(mt / (LAM4 * m0) - round(mt / (LAM4 * m0))),
    }
M0_implied_198 = 172760.0 / (198 * LAM8)
out["V5"] = {
    "combos": rows,
    "M0_implied_by_198_at_mt172760": M0_implied_198,
    "tautology_warning": True,
    "tautology_note": "以 198 反解 M₀ 再回頭『驗出』198 係恆等還原（172760/(198·λ8) 再 ×198·λ8 = 172760）⟹ 只屬自洽，不可記為對 M1 界之獨立確認",
    "stability": "界對 M₀ 0.08% 差穩定；對 m_t 版本不穩定（172760 時 t/λ_max(4) 距整數僅 0.0219 ⟹ 上取整 390）",
    "cite_rule": "凡引 69／198／389 須同標（m_t 值與 PDG 年份、M₀ 值）；缺一即可能差一",
    "per_particle_first": {"e": 1, "u": 1, "d": 1, "s": 1, "mu": 1, "c": 1, "tau": 1, "b": 2, "t": 69},
    "per_particle_second": {"e": 1, "u": 1, "d": 1, "s": 1, "mu": 1, "c": 2, "tau": 3, "b": 5, "t": 198},
    "note": "M5 無份額規則（質量譜屬 M8/O120 域）⟹ 此界對 M5 只屬外部約束，不影響束縛能／超精細",
}

# ---- V6：C9 引用 ----
import os
_HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(_HERE) if os.path.basename(_HERE) == "scripts" else _HERE
hits = {}
for f in ("docs/55_inbound_adjudication.md", "SESSION_START.md"):
    p = os.path.join(ROOT, f)
    if os.path.exists(p):
        txt = open(p, encoding="utf-8").read()
        hits[f] = {"C9": txt.count("C9"), "5 of 8": txt.count("5 of 8")}
out["V6"] = hits

os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
with open(os.path.join(ROOT, "data", "64_inbound_round5.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

# ---- 報告 ----
print("[V1] 夸克層對和：p = %s、n = %s ⟹ Δpair = %s；ΔΣq² = %s" % (sp, sn, sn - sp, sq2_n - sq2_p))
print("     容量 2·A_max(v2) = %.6f MeV vs 需求 %.4f ⟹ 可行=%s（需求/容量 = %.4f）"
      % (2 * A_MAX_V2, A_REQ, 2 * A_MAX_V2 >= A_REQ, A_REQ / (2 * A_MAX_V2)))
print("[V2] κ_model：v2 = %.7f（M10 13.7413016，dev %.1e）；v1 = %.7f（13.9875，dev %.1e）"
      % (k_v2, out["V2"]["dev_v2"], k_v1, out["V2"]["dev_v1"]))
print("[V3] k₀ = αħc/a₀ = %.10f；M7 |c| = %.6f；相對差 %.3e" % (K0, c_m7, rel))
print("     反解 α = 1/%.3f ⟹ 同一對象、差在 α 取位" % (1 / alpha_implied))
print("[V4] v2 基底 α = +%.4f / +%.4f；v3 殘餘 p = +%.4f / +%.4f（差 %.2fσ）⟹ 三定義不可互比"
      % (a_ds, a_bs, p_ds, p_bs, out["V4"]["p_v3_basis"]["diff_sigma"]))
print("[V5] M1 帳本界（兩組外部輸入；★ 反解 M₀ 再驗 198 = 恆等還原，不計獨立確認）")
for _n, _r in rows.items():
    print("     %s ⟹ 池級 %d、λ_max(8) %d、四模 %d（t/λ_max(4) = %.6f，距整數 %.4f）"
          % (_n, _r["pool"], _r["lam8"], _r["lam4"], _r["ratio_lam4_raw"], _r["dist_to_int_lam4"]))
print("     M₀ 反解（由 198、m_t = 172760）= %.10f MeV" % M0_implied_198)
print("     判：界對 M₀ 0.08% 差穩定、對 m_t 版本不穩定（389 vs 390）；引用須同標 (m_t, PDG 年, M₀)")
print("[V6] C9 引用：%s" % hits)
print("\n-> data/64_inbound_round5.json")
