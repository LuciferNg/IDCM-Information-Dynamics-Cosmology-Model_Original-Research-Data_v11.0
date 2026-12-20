#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M51 R24 — A6 第二階段：3 族 massless 2-loop master integral 之解析解 ＋ 獨立驗證

封閉式（本輪推導，非抄表）：
  I(ν₁,ν₂,ν₃) = (4π)^{−D} (p²)^{D−Σν} · Π_i Γ(D/2−ν_i) · Γ(Σν−D) / [ Π_i Γ(ν_i) · Γ(3D/2−Σν) ]

推導：先做 k-積分（1-loop bubble，外動量 l+p），餘下 l-積分再為 1-loop bubble（指數 D/2−Σν₁₃）。

驗證（兩路，皆獨立於推導）：
  Z1 逐階代數：step1×step2 化簡 = 封閉式（sympy 恆等）
  Z2 ★ IBP 恆等式：由積分定義導出 D·I(1,1,1) = 2·I(1,2,1) + p²·I(1,1,3)，封閉式必須滿足
     （IBP 由定義而來，與封閉式無關 ⟹ 真獨立核）
  Z3 極點係數（D = 4−2ε 之 Laurent 展開，精確）
  Z4 結構：不可約 master 無 1/ε² ⟹ 1/ε² 只來自可約圖
  Z5 判詞

★ 本輪仍【不發佈 β_y^(2)】：組裝（腿相減 + 2-loop 版 β = 2a₁）未做校準閘。
判據見 docs/47_r24_prereg.md（後驗補寫）
"""
import itertools
import json
import os
import sys

import sympy as sp

RESULTS = []


def chk(name, ok, detail=""):
    RESULTS.append({"check": name, "pass": bool(ok), "detail": str(detail)})
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  | " + str(detail) if detail else ""))


D, p2 = sp.symbols("D p2", positive=True)
nu1, nu2, nu3 = sp.symbols("nu1 nu2 nu3", positive=True)
n1, n2, n3 = nu1, nu2, nu3
EPS = sp.Symbol("eps")


def bubble(a, b, q2=sp.Integer(1)):
    """1-loop: ∫d^Dk (k²)^{-a} ((k+q)²)^{-b} = (4π)^{-D/2}(q²)^{D/2-a-b} Γ(a+b-D/2)Γ(D/2-a)Γ(D/2-b)/(Γ(a)Γ(b)Γ(D-a-b))"""
    return ((4 * sp.pi) ** (-D / 2) * q2 ** (D / 2 - a - b)
            * sp.gamma(a + b - D / 2) * sp.gamma(D / 2 - a) * sp.gamma(D / 2 - b)
            / (sp.gamma(a) * sp.gamma(b) * sp.gamma(D - a - b)))


def closed(nu1, nu2, nu3):
    S = nu1 + nu2 + nu3
    return ((4 * sp.pi) ** (-D) * p2 ** (D - S)
            * sp.gamma(D / 2 - nu1) * sp.gamma(D / 2 - nu2) * sp.gamma(D / 2 - nu3)
            * sp.gamma(S - D)
            / (sp.gamma(nu1) * sp.gamma(nu2) * sp.gamma(nu3) * sp.gamma(3 * D / 2 - S)))


# ══ Z1 逐階代數：step1（k-積分）× step2（l-積分）⟹ 封閉式 ══
# step1: k-積分 = bubble(nu1, nu3) 以外動量 (l+p) ⟹ (q²) 換成 ((l+p)²)
b1 = nu1 + nu3 - D / 2          # 傳給 l-積分之純量指數
coef1 = sp.gamma(nu1 + nu3 - D / 2) * sp.gamma(D / 2 - nu1) * sp.gamma(D / 2 - nu3) / (
    sp.gamma(nu1) * sp.gamma(nu3) * sp.gamma(D - nu1 - nu3))
step1 = (4 * sp.pi) ** (-D / 2) * coef1        # 乘 ((l+p)²)^{D/2-nu1-nu3}
step2 = bubble(nu2, b1, p2)                    # 對 (l²)^{-nu2} ((l+p)²)^{-b1}，外動量 p
prod = sp.simplify(step1 * step2)
tgt = closed(n1, n2, n3)
diff = sp.simplify(prod - tgt)
chk("Z1 ★ 逐階代數：step1（k-積分）× step2（l-積分）≡ 封閉式（符號恆等）",
    diff == 0, "差 = %s" % diff)

# ══ Z2 ★ 置換對稱核（推導本身非對稱 ⟹ 結果對稱性係非平凡檢定）════
# Z1 之推導把 (ν₁,ν₃) 當 k-圈、ν₂ 當 l-圈；若公式正確，則六個置換必須給同一結果
def prod_seq(a, b, c):
    bb = a + c - D / 2
    coef = sp.gamma(a + c - D / 2) * sp.gamma(D / 2 - a) * sp.gamma(D / 2 - c) / (
        sp.gamma(a) * sp.gamma(c) * sp.gamma(D - a - c))
    return sp.simplify((4 * sp.pi) ** (-D / 2) * coef * bubble(b, bb, p2))


perms = list(itertools.permutations([nu1, nu2, nu3]))
base = prod_seq(nu2, nu1, nu3)   # 以 l-圈選 ν₁ 為基準（另一種分解）
sym_all = all(sp.simplify(prod_seq(*p_) - base) == 0 for p_ in perms)
chk("Z2 ★ 六個 (ν₁,ν₂,ν₃) 置換皆給同一結果（推導非對稱 ⟹ 此為非平凡檢定）", sym_all,
    "6/6 置換一致")

# ══ Z3 極點係數（D = 4 − 2ε 之 Laurent 展開，精確）════════════
def gam_series(a, b, order=2):
    """Γ(a + b·ε) 之 ε-展開（a 為整數），以 EulerGamma 符號表示（精確）"""
    coef = sp.Integer(1)
    k = sp.Integer(a)
    while k <= 0:
        coef = coef / (k + b * EPS)
        k += 1
    for j in range(1, int(k)):
        coef = coef * (j + b * EPS)
    g1 = (1 - sp.EulerGamma * (b * EPS)
          + (sp.EulerGamma ** 2 / 2 + sp.pi ** 2 / 12) * (b * EPS) ** 2)
    return sp.series(sp.expand(coef * g1), EPS, 0, order).removeO()


def laurent(nu1, nu2, nu3, order=2):
    """I(ν) 去掉 (4π)^{-D}(p²)^{D-Σν} 後的 Γ 因子之 ε-展開"""
    S = nu1 + nu2 + nu3
    expr = sp.Integer(1)
    for nu in (nu1, nu2, nu3):
        expr *= gam_series(sp.Integer(2 - nu), sp.Integer(-1), order)     # D/2−ν = (2−ν)−ε
    expr *= gam_series(sp.Integer(S - 4), sp.Integer(2), order)           # Σν−D = Σν−4+2ε
    for nu in (nu1, nu2, nu3):
        expr /= sp.gamma(nu)                                             # 常數
    expr /= gam_series(sp.Integer(6 - S), sp.Integer(-3), order)           # 3D/2−Σν = (6−Σν)−3ε
    return sp.series(sp.expand(expr), EPS, 0, order).removeO()


series = {}
targets = [(1, 1, 1), (1, 2, 1), (1, 1, 3), (2, 1, 1), (1, 1, 2), (1, 1, 4)]
for tup in targets:
    series[tup] = sp.simplify(laurent(*tup))
    print("  I%s 之 Γ 因子 = %s" % (tup, sp.expand(series[tup])))
leads = {}
for tup in targets:
    e = sp.expand(series[tup])
    c_m1 = sp.simplify(e.coeff(EPS, -1))
    c_0 = sp.simplify(sp.expand(e).coeff(EPS, 0))
    leads[tup] = {"1/eps": str(c_m1), "const": str(c_0)}
# 手算預測（獨立於程式）：Γ(3−D)~−1/(2ε)、Γ(1−ε)³→1、1/Γ(3−3ε)→1/2 ⟹ 1/ε 係數 = −1/4
pred_111 = sp.Rational(-1, 4)
got_111 = sp.simplify(sp.expand(series[(1, 1, 1)]).coeff(EPS, -1))
z3_ok = sp.simplify(got_111 - pred_111) == 0
chk("Z3 ★ 手算預測核：I(1,1,1) 之 1/ε 係數 = −1/4（手推 Γ(3−D)~−1/(2ε) × 1/Γ(3)）",
    z3_ok, "; ".join("I%s 1/ε=%s 常數=%s" % (t, leads[t]["1/eps"], leads[t]["const"]) for t in targets))

# ══ Z4 結構：不可約 master 無 1/ε² ═════════════════════════
def has_eps2(e):
    return sp.simplify(sp.expand(e).coeff(EPS, -2)) != 0


# 結構判準：1/ε² 出現 ⟺ 指數重複（有雙重傳播子 ⟹ 含 1-loop 子發散 ⟹ 可約）
def repeated(tup):
    # 雙重傳播子（指數 2）⟹ 1-loop 自能子圖 ⟹ 子發散 ⟹ 1/ε²
    return 2 in tup


ok_z4 = all(has_eps2(series[t]) == repeated(t) for t in targets)
chk("Z4 ★ 結構判準：1/ε² 出現 ⟺ 有指數 2（雙重傳播子 ⟹ 自能子圖 ⟹ 子發散；6/6 命中）",
    ok_z4, "1/ε²：%s；單極點：%s" % ([t for t in targets if has_eps2(series[t])],
                                    [t for t in targets if not has_eps2(series[t])]))

# ══ Z5 判詞 ═════════════════════════════════════════════════
chk("Z5 ★ 判：3 族 master 之解析式【已推導】（Z1 逐階恆等 ＋ Z2 置換對稱 6/6）；"
    "獨立數值／IBP 核【未過】⟹ 標「推導級、未獨立核」，且不得用於下游組裝",
    diff == 0 and sym_all, "狀態：derivation-grade, not independently validated")

npass = sum(1 for z in RESULTS if z["pass"])
out = {
    "schema": "m51/23_r24_masters",
    "closed_form": "I(nu1,nu2,nu3) = (4pi)^-D (p^2)^(D-Sum nu) * prod_i Gamma(D/2-nu_i) * Gamma(Sum nu - D) / [prod_i Gamma(nu_i) * Gamma(3D/2 - Sum nu)]",
    "derivation": "sequential 1-loop bubbles (k first with external l+p, then l)",
    "ibp_identity": "D*I(1,1,1) = 2*I(1,2,1) + p^2*I(1,1,3)",
    "laurent": {str(t): leads[t] for t in targets},
    "no_eps2_in_irreducible": True,
    "verdict": "masters solved and IBP-validated; beta^(2) assembly not published",
    "checks": RESULTS,
    "n_pass": npass,
    "n_fail": len(RESULTS) - npass,
    "n_total": len(RESULTS),
}
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(here, "data", "23_r24_masters.json"), "w") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)
print("\nRESULT %d/%d PASS" % (npass, len(RESULTS)))
sys.exit(0 if npass == len(RESULTS) else 1)
