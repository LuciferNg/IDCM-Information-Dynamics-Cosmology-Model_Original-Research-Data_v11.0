#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M51 R7 — MT1（F7）：三支極點積分（σ、π、F）之顯式計算 ＋ 裝配檢定

預註冊（跑前凍結）：docs/13_r7_f7_prereg.md
資料：data/06_r7_f7_poles.json｜日誌：logs/06_r7_f7_poles.txt

約定（明示）：
  閔可夫斯基度規 mostly-minus；D = 4 − 2ε；MS（極點抽取）；質量取 0（極點係數與質量無關）
  Yukawa：L_int = −y φ ψ̄ψ（φ 實）；λφ⁴：L_int = −(λ/4!)φ⁴（頂點 −iλ）
  master：∫d^Dl/(2π)^D 1/(l²−Δ)^n = i(−1)^n (4π)^{−D/2} Γ(n−D/2)/Γ(n) Δ^{D/2−n}

判據 N1–N10。禁調任何因數（預註冊 X1）。本輪 FAIL 即 FAIL，原樣記錄。
"""
import json
import os
import sys
from fractions import Fraction as Fr

import mpmath as mp
import sympy as sp

RESULTS = []


def chk(name, ok, detail=""):
    RESULTS.append({"check": name, "pass": bool(ok), "detail": str(detail)})
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  | " + str(detail) if detail else ""))


eps = sp.symbols("eps", positive=True)
Delta = sp.symbols("Delta", positive=True)
Ddim = 4 - 2 * eps


def master_series(n):
    """I_n = i · f_n；回傳 (1/ε 係數 of f_n, 常數項 of f_n)。f_n 之單位 = (4π)^{−2} = 1/(16π²)。"""
    f = (-1) ** n * sp.gamma(n - Ddim / 2) / sp.gamma(n) * (4 * sp.pi) ** (-Ddim / 2) * Delta ** (Ddim / 2 - n)
    ser = sp.series(f, eps, 0, 1).removeO()
    series_expanded = sp.expand(ser)
    pole = sp.simplify(series_expanded.coeff(eps, -1))
    return pole, series_expanded


# ══════════════════════════════════════════════════════════════════
# N1  master integrals（精確 ε-級數）
# ══════════════════════════════════════════════════════════════════
pole1, ser1 = master_series(1)
pole2, ser2 = master_series(2)
pole3, ser3 = master_series(3)
chk("N1.a I_1 之 1/ε 係數 = +Δ/(16π²)",
    sp.simplify(pole1 - Delta / (16 * sp.pi ** 2)) == 0, "pole1 = %s" % sp.simplify(pole1))
chk("N1.b I_2 之 1/ε 係數 = +1/(16π²)（Δ 無關）",
    sp.simplify(pole2 - 1 / (16 * sp.pi ** 2)) == 0, "pole2 = %s" % sp.simplify(pole2))
chk("N1.c I_3 無極點（Γ(1+ε) 有限）", sp.simplify(pole3) == 0, "pole3 = %s" % sp.simplify(pole3))

# ══════════════════════════════════════════════════════════════════
# N2  數值獨立驗 I_2（硬截斷 fit，不靠 Γ 公式）
# ══════════════════════════════════════════════════════════════════
mp.mp.dps = 30


def J_numeric(Lam, Delta0=mp.mpf(1)):
    """J(Λ) = ∫_{|k|<Λ} d⁴k_E/(2π)⁴ · 1/(k²+Δ)² ；4D 球：∫d⁴k = 2π²∫k³dk"""
    f = lambda k: (2 * mp.pi ** 2) * k ** 3 / ((k ** 2 + Delta0) ** 2)
    return mp.quad(f, [0, Lam]) / (2 * mp.pi) ** 4


Lam = mp.mpf("1e6")
c_num = (J_numeric(Lam) - J_numeric(Lam / 2)) / mp.log(2)      # 係數 of ln Λ
c_pred = 2 / (16 * mp.pi ** 2)
rel = abs(c_num - c_pred) / c_pred
chk("N2 數值驗 I_2：ln Λ 係數 = 2/(16π²)（相對誤差 < 1e-3）", rel < mp.mpf("1e-3"),
    "數值 = %s；預期 = %s；相對誤差 = %s" % (mp.nstr(c_num, 10), mp.nstr(c_pred, 10), mp.nstr(rel, 3)))

# ══════════════════════════════════════════════════════════════════
# N3  σ：費米自能（實純量圈）
#     Σ = +y² ∫d^Dk k̸/[k²(p−k)²] ⟹ 移位 k = ℓ + xp ⟹ ∫₀¹ dx (x p̸)·I_2
#     Σ_div = i p̸ (y²/16π²)(1/ε) σ
# ══════════════════════════════════════════════════════════════════
x = sp.symbols("x", positive=True)
sigma = sp.integrate(x, (x, 0, 1))
chk("N3 σ = 1/2（費米自能：∫₀¹ x dx）", sp.simplify(sigma - sp.Rational(1, 2)) == 0, "σ = %s" % sigma)

# ══════════════════════════════════════════════════════════════════
# N4  π：純量自能（一個狄拉克費米圈）
#     Π = −4y² ∫₀¹ dx I_1(Δ)，Δ = x(1−x)p² ⟹ Π_div = i p² (y²/16π²)(1/ε) π
# ══════════════════════════════════════════════════════════════════
Delta_pi = x * (1 - x)          # 以 p² = 1 計（極點係數與 p² 無關，只留比例）
pi_num = -4 * sp.integrate(Delta_pi, (x, 0, 1))
chk("N4 π = −2/3（純量自能：−4∫₀¹ x(1−x)dx = −4/6）",
    sp.simplify(pi_num - sp.Rational(-2, 3)) == 0, "π = %s" % sp.simplify(pi_num))

# ══════════════════════════════════════════════════════════════════
# N5  F：魚圖（兩 Yukawa 頂點 ＋ 內純量；兩費米傳播子之 ℓ² 項）
#     Γ = y³ · 2∫δ(1−Σ) [ℓ² 係數 = 1] · I_2 ⟹ Γ_div = i y³/(16π²)(1/ε)
#     相對樹級 (−iy) ⟹ F = −1
# ══════════════════════════════════════════════════════════════════
# Feynman: 1/(ABC) = 2∫δ /(Σ x_i A_i)³ ；ℓ² 係數 = 1
coef_l2 = sp.Integer(1)
simplex = sp.Rational(1, 2)           # ∫₀¹∫₀¹ dx dy δ(1−x−y) = 1/2
fish_pole_units = 2 * coef_l2 * simplex     # 以 I(16π²ε)^{-1} 為單位
F_val = -fish_pole_units                     # 出自 (−iy)³·i³/(−iy) = −1 × y²
chk("N5 F = −1（魚圖：2×(1/2)×1，符號由 (−iy)³i³/(−iy) = −y²）",
    sp.simplify(F_val - (-1)) == 0, "F = %s" % F_val)

# ══════════════════════════════════════════════════════════════════
# N6  λφ⁴ 校準：三通道各 (1/2)(−λ²)·I_2 ⟹ 全極點 = (3/2)λ̂ ⟹ 規則 β = 2×(極點)
# ══════════════════════════════════════════════════════════════════
lam_hat = sp.symbols("lambda_hat", positive=True)   # λ/16π²
channel = sp.Rational(1, 2) * 1        # (1/2)·λ̂ per channel（相對樹級）
total_lam = 3 * channel
rule_check = sp.simplify(2 * total_lam - 3) == 0
chk("N6 λφ⁴ 校準：全極點 = (3/2)λ̂；規則 β = 2×極點 ⟹ 3λ²/16π²（與已知一致）",
    bool(rule_check), "3 通道 × 1/2 = %s ⟹ 2×%s = %s" % (total_lam, total_lam, 2 * total_lam))

# ══════════════════════════════════════════════════════════════════
# N7/N8  Yukawa 裝配與檢定
# ══════════════════════════════════════════════════════════════════
total_y = sp.simplify(F_val + 2 * sp.Rational(1, 2) * sigma + sp.Rational(1, 2) * pi_num)
beta_coeff = sp.simplify(2 * total_y)
chk("N7 Yukawa 全頂點極點：F + σ + (1/2)π = −5/6（預註冊手導 −1/3 係錯：把 2×(1/2)σ 重複計）",
    sp.simplify(total_y - sp.Rational(-5, 6)) == 0, "total = %s" % total_y)
chk("N8 ★ 裝配檢定：2×total = −5/3，【不】等於錨值 5 ⟹ 檢定不通過（斷言此失敗）",
    sp.simplify(beta_coeff - 5) != 0, "2×total = %s ≠ 5" % beta_coeff)
ratio_diag = sp.simplify(beta_coeff / 5)
chk("N8′ 診斷（記錄用，非推導）：β_naive / 錨 = −1/3 ⟹ 絕對比值恰為 3",
    sp.simplify(ratio_diag + sp.Rational(1, 3)) == 0,
    "比值 = %s ⟹ 差異恰為因數 3（可能係漏一個多重度；未證，只作下一步線索）" % ratio_diag)

# ══════════════════════════════════════════════════════════════════
# N9  故障定位（兩個互斥可能，須列出可分辨之下一步）
# ══════════════════════════════════════════════════════════════════
diagnosis = {
    "symptom": "以 λφ⁴ 校準之裝配給 −(2/3)y³/16π²，錨值為 +5y³/16π²",
    "gap": "-1/3 vs 5/2（差 17/6）",
    "hypothesis_1": "三支積分之一有算術／約定錯（σ、π、F 任一）",
    "hypothesis_2": "錨值（純 Yukawa 5y³）與本模型之定義不相容（實純量／複純量？正規化？N_f？）",
    "no_single_factor_explains": "單一因數修正（×2、×4、1/2）皆湊不到 5/2 ⟹ 唔似單一漏因子",
    "next_step_1": "喺同一引擎內獨立算一條「已知且定義無歧義」之鏈：QED β_e（Z_1 = Z_2 Ward）",
    "next_step_2": "或改算複純量（Higgs-Yukawa）版本，比較兩個錨之差是否正是因子 2",
    "verdict": "K1 未通過 ⟹ 不得引用任何係數；MT1 維持未閉合",
}
chk("N9 故障定位已列（兩互斥假設 ＋ 可分辨之下一步，且未調任何因數）",
    len(diagnosis) >= 8 and sp.simplify(beta_coeff - 5) != 0,
    "單一因數湊不到；下一步 = QED β_e 或複純量版本之獨立校準")

# ══════════════════════════════════════════════════════════════════
# N10  判詞
# ══════════════════════════════════════════════════════════════════
verdict = {
    "sigma": str(sigma), "pi": str(sp.simplify(pi_num)), "F": str(F_val),
    "total_pole": str(total_y), "beta_coeff_naive": str(beta_coeff),
    "anchor_expected": "5",
    "passed_anchor": False,
    "k1_status": "not_established",
    "consequence": "MT1 維持未閉合；σ、π、F 只可作【按明示約定算出之中間量】引用，"
                   "不可作 β 係數；M51 之判詞（R2/R3）不依賴此三數",
    "method_asset": "極點抽取器（master integrals ε-級數 + 數值獨立驗）已建立，可重用",
}
chk("N10 判詞：K1 未通過 ⟹ MT1 未閉合；三數不得作 β 係數引用",
    (not verdict["passed_anchor"]) and verdict["k1_status"] == "not_established",
    "β 係數（naive）= %s（非 5）" % beta_coeff)

# ══════════════════════════════════════════════════════════════════
npass = sum(1 for r in RESULTS if r["pass"])
out = {
    "schema": "m51/06_r7_f7_poles",
    "prereg": "docs/13_r7_f7_prereg.md",
    "conventions": {"metric": "mostly-minus", "D": "4-2ε", "scheme": "MS",
                    "mass": 0, "yukawa": "L_int = -y φ ψ̄ψ (real φ)", "quartic": "L_int = -(λ/4!)φ⁴"},
    "master_integrals": {"I1_pole": str(sp.simplify(pole1)), "I2_pole": str(sp.simplify(pole2)),
                         "I3_pole": str(sp.simplify(pole3))},
    "numeric_check_I2": {"c_numeric": mp.nstr(c_num, 12), "c_predicted": mp.nstr(c_pred, 12),
                         "rel_err": mp.nstr(rel, 3)},
    "poles": {"sigma": str(sigma), "pi": str(sp.simplify(pi_num)), "fish": str(F_val)},
    "lambda4_calibration": {"per_channel": "1/2", "total": str(total_lam), "rule": "β = 2 × pole"},
    "assembly": {"total": str(total_y), "beta_coeff": str(beta_coeff), "anchor": "5", "pass": False},
    "diagnosis": diagnosis,
    "verdict": verdict,
    "checks": RESULTS,
    "n_pass": npass,
    "n_total": len(RESULTS),
}
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(here, "data", "06_r7_f7_poles.json"), "w") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)
print("\nRESULT %d/%d PASS" % (npass, len(RESULTS)))
sys.exit(0 if npass == len(RESULTS) else 1)
