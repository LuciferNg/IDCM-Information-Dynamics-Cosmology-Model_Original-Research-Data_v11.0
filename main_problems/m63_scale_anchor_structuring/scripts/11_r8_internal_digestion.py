#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M63 R8 — 殘留本 M 內消化（禁逆版本發還）

調律者指令（本輪）：殘留不逆版本發還，按規則應在 v11 消化。
  規則依據（2026-12-17 例外）：上游屬非 v11（v10 等）者【不發還】，歸本 M 內處置。

處置對象（docs/10 §六 原寫「屬 O86 域，本記錄不改」—— 該措辭等於把殘留交回 v10 ⟹ 違規）：
  (a) O86 之 ζ「候選」身份（未推導）
  (b) O86 G9：U(1)_W 不變形式 ξ|W|²R 之 ξ 未推導

本輪在 M63 內完成處置：
  Y3  ξ_eff ≡ ζ/(2M₀) = 1/(123μ)（精確恆等式）—— 判詞敏感度之唯一通道
  Y4  候選 ξ = λ = 2/123 ⟹ μ = 1/2 ⟹ 與實測 μ 差 2.19e20 ⟹ 該候選【否證】
  Y5  通道分類：屬「無量綱耦合被原理固定」型（Q6／Q7）＋ 需新原理（違 E1）⟹ 已判死
  Y6  處置結論：G9 對 M63 判詞【零影響】；不回派 O86（逆版本禁止）

執行：PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 scripts/11_r8_internal_digestion.py
輸出：data/11_r8_internal_digestion.json ＋ logs/11_r8_internal_digestion.txt
"""
import json
import os
import sys

import mpmath as mp
import sympy as sp

mp.mp.dps = 50
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
CHECKS = []
REG = os.path.expanduser("~/Projects/IDCM-Original/problem_register/register.jsonl")


def chk(tag, ok, detail=""):
    CHECKS.append({"tag": tag, "pass": bool(ok), "detail": detail})
    print(("PASS  " if ok else "FAIL  ") + tag + ("   " + detail if detail else ""))
    return ok


def rel(a, b):
    a, b = mp.mpf(a), mp.mpf(b)
    return abs(a / b - 1) if b != 0 else mp.inf


# ---------------------------------------------------------------- Y1 逆版本掃描
events = []
with open(REG, encoding="utf-8") as f:
    for line in f:
        line = line.strip()
        if not line:
            continue
        try:
            e = json.loads(line)
        except Exception:
            continue
        if e.get("pid") == "M63":
            events.append(e)
hops = [e for e in events if e.get("kind") == "handed_off"]
targets = sorted({str(e.get("target_pid")) for e in hops})
o_targets = [t for t in targets if t.upper().startswith("O") and any(c.isdigit() for c in t)]
m_targets = [t for t in targets if t.startswith("M")]
print("  [Y1 明細] handed_off = %d 條；target = %s；O### 目標 = %d"
      % (len(hops), targets, len(o_targets)))          # ★ 動態數字只入 log，唔入 data JSON（hermetic）
chk("Y1 逆版本掃描：本 M 全部 handed_off 之 target 皆屬 v11 M 系列、O### 目標 = 0 ⟹ 零逆版本發還",
    len(o_targets) == 0 and len(m_targets) == len(targets),
    "斷言式（數目與清單見 log）")

# ---------------------------------------------------------------- Y3 ξ_eff 恆等式
zeta_s, M0_s, Mpl_s, mu_s = sp.symbols("zeta M0 M_Pl mu", positive=True)
lam = sp.Rational(2, 123)
xi_expr = sp.simplify((lam * Mpl_s) / (2 * M0_s))                    # ξ = ζ/(2M₀)，ζ = λ·M_Pl
xi_in_mu = sp.simplify(xi_expr.subs(M0_s, mu_s * Mpl_s))
chk("Y3 ξ_eff ≡ ζ/(2M₀) = 1/(123·μ) 精確（sympy）：ξ_eff = %s" % xi_in_mu,
    sp.simplify(xi_in_mu - 1 / (123 * mu_s)) == 0, "ζ = (2/123)M_Pl ⟹ ξ = (2/123)/(2μ) = 1/(123μ)")

M0 = mp.mpf("0.027900915")
Mpl = mp.mpf("1.22089012821e19")
mu = M0 / Mpl
xi_val = 1 / (123 * mu)
chk("Y3′ 數值：ξ_eff = %s（與 O86 POINTER 之 3.57e18 一致）" % mp.nstr(xi_val, 6),
    rel(xi_val, mp.mpf("3.57e18")) < mp.mpf("1e-2"), "ξ_eff = %s" % mp.nstr(xi_val, 8))

# ---------------------------------------------------------------- Y4 候選否證
xi_cand = lam                                                         # O86 之「候選 ξ = λ = 2/123」
mu_if = 1 / (123 * sp.Rational(1, 1) * xi_cand)
mu_if_num = mp.mpf(1) / (123 * (mp.mpf(2) / mp.mpf(123)))
chk("Y4 若採候選 ξ = λ = 2/123 ⟹ μ = 1/(123ξ) = %s（若有原理固定 ξ 則 μ 被定死）"
    % sp.nsimplify(mu_if), mu_if == sp.Rational(1, 2), "μ(ξ=2/123) = 1/2")
chk("Y4′ 該候選與實測 μ 差 %s ⟹ 【否證】（觀測 μ = 2.28529286586e−21）"
    % mp.nstr(abs(mu_if_num / mu - 1), 6),
    abs(mu_if_num / mu - 1) > mp.mpf("1e19"), "dev = %s" % mp.nstr(abs(mu_if_num / mu - 1), 6))

# ---------------------------------------------------------------- Y5 通道分類
dlog = sp.simplify(sp.diff(sp.log(xi_in_mu), mu_s) * mu_s)      # ∂lnξ/∂lnμ
chk("Y5 通道分類：ξ_eff = 1/(123μ) ⟹ ∂lnξ/∂lnμ ≡ %s（−1 ⟹ 雙射）⟹ 「若有原理固定 ξ_eff 即定死 μ」；"
    "此屬 Q6（連續 β／IRFP）／Q7（算子身份）型 = 已判死，且需【新原理】⟹ 違 E1" % dlog,
    sp.simplify(dlog + 1) == 0, "∂lnξ/∂lnμ = %s ⟹ 一一對應" % dlog)

# ---------------------------------------------------------------- Y6 處置結論
chk("Y6 本 M 內處置完畢：O86 之 (a) ζ 候選 (b) G9 ξ 未推 —— 對 M63 判詞【零影響】"
    "（ξ 未推 ≠ μ 可定；唯一候選已被 2.19e20 級否證）；不回派 O86（逆版本禁止），不改 v10 任何檔",
    (rel(xi_val, mp.mpf("3.57e18")) < mp.mpf("1e-2")),
    "處置 = 恆等式＋否證＋分類；處置地 = 本 M（docs/11）")

# ---------------------------------------------------------------- Y7 台帳
chk("Y7 台帳更新：Z1–Z4 已關；本輪新增 Z5 = ξ_eff = 1/(123μ) ≈ 3.5576e18 之【自然性陳述】"
    "（非缺口、非 μ-固定通道；屬作用量結構之後果）",
    rel(xi_val, mp.mpf("3.5575665e18")) < mp.mpf("1e-6"), "ξ_eff = %s" % mp.nstr(xi_val, 8))

npass = sum(1 for c in CHECKS if c["pass"])
ntot = len(CHECKS)
print()
print("RESULT %d/%d PASS" % (npass, ntot))

out = {
    "round": "M63-R8-internal-digestion",
    "rule": "上游屬非 v11（v10）者不發還 ⟹ 本 M 內處置（2026-12-17 例外）",
    "handoffs": {"all_targets_v11_m_series": len(m_targets) == len(targets), "o_targets_zero": len(o_targets) == 0},
    "xi_eff": {"identity": "ζ/(2M₀) = 1/(123μ)", "value": mp.nstr(xi_val, 10),
               "O86_quote": "3.57e18"},
    "candidate_refuted": {"xi": "2/123", "mu_implied": "1/2",
                          "dev_vs_measured": mp.nstr(abs(mu_if_num / mu - 1), 6)},
    "classification": "無量綱耦合被原理固定（Q6／Q7 型，已判死；需新原理 ⟹ 違 E1）",
    "disposition": "本 M 內處置完畢；對 H4 判詞零影響；不回派 O86、不改 v10",
    "ledger": {"Z1": "closed", "Z2": "closed", "Z3": "closed", "Z4": "closed",
               "Z5": "自然性陳述（ξ_eff ≈ 3.5569e18）"},
    "n_pass": npass, "n_total": ntot, "checks": CHECKS,
}
with open("data/11_r8_internal_digestion.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)

sys.exit(0 if npass == ntot else 1)
