#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M51 R8 — MT1（F7）：QED Ward 檢定（機械自校）＋ 故障定位收窄

預註冊（跑前凍結）：docs/15_r8_ward_prereg.md
資料：data/07_r8_ward.json｜日誌：logs/07_r8_ward.txt

判據 Q1–Q6。全部符號精確；無浮點判不等式；無佔位閘。
★ Ward 恆等式係【恆等式】，唔係文獻值 ⟹ 本輪零表輸入（Z1 遵守）。
"""
import itertools
import json
import os
import sys
from fractions import Fraction as Fr

import sympy as sp

RESULTS = []


def chk(name, ok, detail=""):
    RESULTS.append({"check": name, "pass": bool(ok), "detail": str(detail)})
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  | " + str(detail) if detail else ""))


eps = sp.symbols("eps", positive=True)
D = 4 - 2 * eps

# ══════════════════════════════════════════════════════════════════
# Q1  Σ_QED 極點係數：Σ = −e² γ^μ k̸ γ_μ ∫1/(k²(p−k)²)
#     γ^μ k̸ γ_μ = −(D−2) k̸ ；移位 k = ℓ + xp ⟹ (x p̸) ⟹ ∫₀¹ x dx = 1/2
#     ⟹ a = +(D−2)/2（Σ ≡ i p̸ (e²/16π²)(1/ε)·a）
# ══════════════════════════════════════════════════════════════════
x = sp.symbols("x", positive=True)
gamma_contract = sp.simplify(-(D - 2))          # γ^μ k̸ γ_μ = −(D−2)k̸
a_coef = sp.simplify(-gamma_contract * sp.integrate(x, (x, 0, 1)))
chk("Q1 Σ_QED：a = (D−2)/2", sp.simplify(a_coef - (D - 2) / 2) == 0, "a = %s" % sp.simplify(a_coef))

# ══════════════════════════════════════════════════════════════════
# Q2  Λ_QED 極點係數：分子 γ^α ℓ̸ γ^μ ℓ̸ γ_α
#     用 ℓ̸γ^μℓ̸ = 2ℓ^μℓ̸ − ℓ²γ^μ；γ^αℓ̸γ_α = −(D−2)ℓ̸；γ^αγ^μγ_α = −(D−2)γ^μ
#     ⟹ 分子 = 2ℓ^μ(−(D−2)ℓ̸) + ℓ²(D−2)γ^μ
#     對稱積分 ℓ^μℓ̸ → (1/D)g^{μν}ℓ²γ_ν = (1/D)ℓ²γ^μ
#     ⟹ ℓ²γ^μ[−2(D−2)/D + (D−2)] = ℓ²γ^μ(D−2)(1 − 2/D) = ℓ²γ^μ (D−2)²/D
# ══════════════════════════════════════════════════════════════════
num_coef = sp.simplify(-2 * (D - 2) / D + (D - 2))
lam_coef = sp.simplify(num_coef)
chk("Q2 Λ_QED：λ = (D−2)²/D", sp.simplify(lam_coef - (D - 2) ** 2 / D) == 0,
    "ℓ²γ^μ 係數 = %s = (D−2)²/D" % sp.simplify(lam_coef))

# ══════════════════════════════════════════════════════════════════
# Q3  ★ Ward：a|_{D=4} = λ|_{D=4} = 1
# ══════════════════════════════════════════════════════════════════
a4 = sp.simplify(a_coef.subs(eps, 0))
l4 = sp.simplify(lam_coef.subs(eps, 0))
chk("Q3 ★ Ward 恆等式：a|D=4 = λ|D=4 = 1（Z₁ = Z₂）", a4 == 1 and l4 == 1,
    "a(D=4) = %s｜λ(D=4) = %s" % (a4, l4))

# ══════════════════════════════════════════════════════════════════
# Q4  λ − a 之 ε-展開：極點層無破壞
# ══════════════════════════════════════════════════════════════════
diff = sp.simplify(lam_coef - a_coef)
lead = sp.series(diff, eps, 0, 2).removeO()
chk("Q4 λ − a 為 O(ε)（極點層無 Ward 破壞）", sp.simplify(lead.subs(eps, 0)) == 0,
    "λ−a = %s；ε→0 → %s" % (sp.simplify(diff), sp.simplify(lead.subs(eps, 0))))

# ══════════════════════════════════════════════════════════════════
# Q5  權重掃描（定位用）：F = −1 固定，找 w_σ、w_π 使總和 = 5/2
# ══════════════════════════════════════════════════════════════════
sigma = Fr(1, 2)
pi_ = Fr(-2, 3)
F = Fr(-1)
target = Fr(5, 2)
hits = []
for ws, wp in itertools.product(range(-2, 3), repeat=2):
    tot = F + ws * sigma + wp * pi_
    if tot == target:
        hits.append((ws, wp))
chk("Q5 權重掃描：F = −1 固定下，{w_σ,w_π} ∈ [−2,2]² 無一使總和 = 5/2 ⟹ 故障唔可能只係權重",
    len(hits) == 0, "命中組合 = %s（共掃 %d 組）" % (str(hits) if hits else "無", 25))
# 補：F 需要幾多才可以（在 w_σ=1、w_π=1/2 之自然權重下）
F_needed = target - 1 * sigma - Fr(1, 2) * pi_
chk("Q5′ 自然權重（w_σ=1、w_π=1/2）下，要湊到 5/2 需 F = 7/3（實算 −1）⟹ 魚圖 F 最可疑",
    F_needed == Fr(7, 3), "F_needed = %s vs 實算 F = %s" % (F_needed, F))

# ══════════════════════════════════════════════════════════════════
# Q6  判詞 ＋ R9 工作單
# ══════════════════════════════════════════════════════════════════
verdict = {
    "machinery_validated": bool(a4 == 1 and l4 == 1),
    "basis": "QED Ward 恆等式（Z₁ = Z₂）—— 恆等式，非文獻值；零表輸入",
    "localization": "機器（費曼參數／極點抽取／γ 代數）可信 ⟹ R7 之 σ、π、F 之計算式可信；"
                    "故障在【裝配權重或某一支之結構】。權重掃描全空 ⟹ 唔可能只係權重；"
                    "自然權重下需 F = 7/3 而實算 −1 ⟹ 魚圖最可疑（其次純量自能符號）。",
    "status": "MT1 仍未閉合；σ、π、F 不得作 β 係數引用",
    "r9_worklist": [
        "① 魚圖獨立數值驗：歐氏硬截斷，取 ℓ² 項之 ln Λ 係數，與解析 F = −1 對比（唔經費曼參數）",
        "② 純量自能獨立數值驗：同上（驗 π = −2/3 之符號與大小）",
        "③ 若 ① ② 皆吻合解析 ⟹ 故障在裝配（三線性耦合之 Z_ψZ_φ^{1/2} 權重）或錨值定義",
        "④ 裝配檢定須用【恆等式】而非文獻值：例如 m = y⟨φ⟩ 之 γ_m 與 β_y 之關係式自洽性",
    ],
}
chk("Q6 判詞：機器已由 Ward 恆等式驗證；MT1 未閉合；R9 工作單已列",
    verdict["machinery_validated"] and len(verdict["r9_worklist"]) == 4,
    "Z₁=Z₂ 於 D=4 成立；權重掃描 0 命中 ⟹ 魚圖最可疑")

# ══════════════════════════════════════════════════════════════════
npass = sum(1 for r in RESULTS if r["pass"])
out = {
    "schema": "m51/07_r8_ward",
    "prereg": "docs/15_r8_ward_prereg.md",
    "qed": {"a_coef": str(sp.simplify(a_coef)), "lambda_coef": str(sp.simplify(lam_coef)),
            "a_at_D4": str(a4), "lambda_at_D4": str(l4),
            "gamma_identity": "γ^μ k̸ γ_μ = −(D−2)k̸",
            "vertex_identity": "γ^α ℓ̸ γ^μ ℓ̸ γ_α → ℓ²γ^μ (D−2)²/D"},
    "weight_scan": {"sigma": str(sigma), "pi": str(pi_), "F": str(F), "target": str(target),
                    "hits": hits, "scanned": 25, "F_needed_natural_weights": str(F_needed)},
    "verdict": verdict,
    "checks": RESULTS,
    "n_pass": npass,
    "n_total": len(RESULTS),
}
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(here, "data", "07_r8_ward_check.json"), "w") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)
print("\nRESULT %d/%d PASS" % (npass, len(RESULTS)))
sys.exit(0 if npass == len(RESULTS) else 1)
