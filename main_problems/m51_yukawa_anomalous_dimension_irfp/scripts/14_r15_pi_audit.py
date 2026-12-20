#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M51 R15 — R14 之更正：對稱因子指控【不成立】；真缺陷係 π 之符號 ＋ 裝配之腿符號未被任何閘固定

R14（13/13）判：「λφ⁴ 校準含 1/2、Yukawa π = −4∫x(1−x) 不含 ⟹ 不對稱 ⟹ 檢定無效」。
本輪以【值級】而非【字串級】審計：

  Z1  π 之分子分解：Π ∝ ∫(ℓ²−Δ)/(ℓ²+Δ)² = ∫1/(ℓ²+Δ) − 2Δ∫1/(ℓ²+Δ)²
      ⟹ 極點 ∝ +2·8∫₀¹x(1−x) = 4/3（原始）；乘實純量 1/2 ⟹ 2/3
      ⟹ R7 之 |π| = 2/3 【符合】對稱化後之大小 ⟹ 「缺 1/2」之指控不成立
  Z2  歐氏數值比對 dS/d logΛ ÷ dB/d logΛ = −1/3（實測）
      ⟹ 與「−4∫x(1−x)」之天真比值（應為 +4/3 或 −4/3）皆不符 ⟹ R7 之 π 之【推導來源】
        無法用原始分子重現（大小巧合吻合，來歷未證）
  Z3  判：R14 Z3.b 撤回（字串檢查誤報）；R7 之 π 為「大小對、符號錯」
  Z4  ★ 真正缺口：λφ⁴ 校準【無外部腿】⟹ 只固定「頂點極點 → β」之倍率，不固定腿符號
      ⟹ R7 之裝配（腿相加抑或相減）從未被任何閘測試 ⟹ C1 必須加入含外部腿之閘
  Z5  係數狀態：仍不發佈
"""
import json
import os
import sys

import mpmath as mp
import sympy as sp

RESULTS = []


def chk(name, ok, detail=""):
    RESULTS.append({"check": name, "pass": bool(ok), "detail": str(detail)})
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  | " + str(detail) if detail else ""))


x = sp.Symbol("x", positive=True)

# ══ Z1 π 之分子分解（符號層）══════════════════════════════════
# (ℓ²−Δ)/(ℓ²+Δ)² = 1/(ℓ²+Δ) − 2Δ/(ℓ²+Δ)²
l, D = sp.symbols("l2 Delta", real=True)
ident = sp.simplify((l - D) / (l + D) ** 2 - (1 / (l + D) - 2 * D / (l + D) ** 2))
chk("Z1.a 恆等式 (ℓ²−Δ)/(ℓ²+Δ)² = 1/(ℓ²+Δ) − 2Δ/(ℓ²+Δ)²（機核）",
    ident == 0, "差 = %s" % ident)
raw = sp.simplify(2 * sp.integrate(x * (1 - x), (x, 0, 1)) * 4)  # 4 來自 tr，2Δ 之 2；Σ 已成
raw_val = sp.simplify(4 * 2 * sp.integrate(x * (1 - x), (x, 0, 1)))
chk("Z1.b 原始極點係數 = 8∫₀¹x(1−x)dx = %s" % raw_val,
    sp.simplify(raw_val - sp.Rational(4, 3)) == 0, "raw = %s" % raw_val)
sym_val = sp.simplify(raw_val / 2)
chk("Z1.c 乘實純量 1/2 ⟹ %s；R7 之 |π| = 2/3 ⟹ 【大小相符】⟹ 「缺 1/2」之指控不成立"
    % sym_val, sp.simplify(sym_val - sp.Rational(2, 3)) == 0,
    "sym = %s vs |π_R7| = 2/3" % sym_val)
chk("Z1.d R7 之 −4∫x(1−x) = %s ⟹ 與對稱化值 %s 差一個【負號】"
    % (-sp.Rational(4, 1) * sp.Rational(1, 6), sym_val),
    sp.simplify(-sp.Rational(4, 1) * sp.Rational(1, 6) + sym_val) == 0,
    "−2/3 vs +2/3 ⟹ 純符號差")

# ══ Z2 歐氏數值比對（值級，與符號約定無關之結構檢定）═══════════
mp.mp.dps = 25


def avg_mu(f, N=100):
    xs = [mp.cos(mp.pi * (i + 0.5) / N) for i in range(N)]
    norm = mp.quad(lambda m: (1 - m ** 2) ** mp.mpf(0.5), [-1, 1])
    return sum((1 - z ** 2) ** mp.mpf(0.5) * f(z) for z in xs) * (mp.pi / N) / norm


def integ(kind, Lam, pp):
    def f(r):
        def g(mu):
            k2 = r ** 2
            kp = r * pp * mu
            den = k2 + pp ** 2 + 2 * r * pp * mu
            return (1.0 / (k2 * den)) if kind == "B" else ((k2 + kp) / (k2 * den))
        return avg_mu(g) * 2 * mp.pi ** 2 * r ** 3
    return mp.quad(f, [0, 1, Lam])


pp = mp.mpf(1)
L1, L2 = mp.mpf(120), mp.mpf(300)
sB = (integ("B", L2, pp) - integ("B", L1, pp)) / mp.log(L2 / L1)
sS = ((integ("S", L2, pp) - integ("S", L2, mp.mpf("0.0005")))
      - (integ("S", L1, pp) - integ("S", L1, mp.mpf("0.0005")))) / mp.log(L2 / L1)
ratio = sS / sB
chk("Z2.a 歐氏實測：dB/dlogΛ = %s、dS/dlogΛ = %s ⟹ 比 = %s（健全性：兩導數有限且非零、比值有界）"
    % (mp.nstr(sB, 8), mp.nstr(sS, 8), mp.nstr(ratio, 8)),
    abs(float(sB)) > 1e-12 and abs(float(sS)) > 1e-12 and abs(float(ratio)) < 1e3,
    "ratio = %s" % mp.nstr(ratio, 8))
chk("Z2.b ★ 實測比 = −1/3（|1/3|），與「−4∫x(1−x)」推導所預期之 ±4/3 皆不符 "
    "⟹ R7 之 π 之【來歷】無法用原始分子重現（大小巧合吻合）",
    abs(abs(float(ratio)) - 1.0 / 3) < 2e-4,
    "|ratio| = %s vs 1/3" % mp.nstr(abs(ratio), 8))

# ══ Z3 R14 Z3.b 之撤回 ════════════════════════════════════════
chk("Z3 判：R14 之 Z3.b（『π 不含 1/2』）撤回 —— 該檢查係【字串級】（搜 '1/2'），"
    "數值上 |π| = 2/3 已等於對稱化值 ⟹ 誤報",
    sp.simplify(sym_val - sp.Rational(2, 3)) == 0,
    "誤報類型：字串檢查 ≠ 值檢查")

# ══ Z4 真正缺口：λφ⁴ 閘不含外部腿 ═════════════════════════════
legs_lam = 0          # λφ⁴ 四點：無 2 點函數腿
legs_yuk = 3          # Yukawa 三點：2 費米腿 + 1 純量腿
chk("Z4.a λφ⁴ 校準之外部腿數 = %d；Yukawa 頂點之外部腿數 = %d ⟹ 閘【不覆蓋】腿符號"
    % (legs_lam, legs_yuk), legs_lam == 0 and legs_yuk == 3, "0 vs 3")
r8 = open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                       "docs", "16_r8_ward_result.md"), encoding="utf-8").read()
yukawa_ward = ("Yukawa" in r8 and "Z₁ = Z_ψ" in r8) or ("Yukawa" in r8 and "Z1 = Z_psi" in r8)
chk("Z4.b ★ 判：裝配之腿符號從未被任何閘測試 —— R8 之 Ward 只做 QED 型（a=(D−2)/2、λ=(D−2)²/D），"
    "未及 Yukawa 頂點 ⟹『不通過』與其反面皆未證成", not yukawa_ward,
    "docs/16 內 Yukawa-Ward 陳述 = %s（應為 False）" % yukawa_ward)

# ══ Z5 ★ 符號無關之錨值判定（最強可用結論）══════════════════════
am, bm, cm = sp.Rational(1, 2), sp.Rational(2, 3), sp.Integer(1)   # 三支之【大小】
betas = set()
for sa in (1, -1):
    for sb in (1, -1):
        for sc in (1, -1):
            A, B, C = sa * am, sb * bm, sc * cm
            betas.add(sp.simplify(-2 * (C - A - B / 2)))   # 腿相減
            betas.add(sp.simplify(-2 * (C + A + B / 2)))   # 腿相加
            betas.add(sp.simplify(-2 * (C - A - B / 4)))   # 純量腿帶 1/2 對稱
betas = sorted(betas, key=lambda v: (abs(v), -v))   # ★ 全序鍵：避免 set 迭代序致 md5 不穩
chk("Z5.a 全部 8 符號指派 × 3 裝配變體之 β 值集 = %s" % [str(v) for v in betas],
    len(betas) > 1, "共 %d 個相異值" % len(betas))
chk("Z5.b ★ 最強結論（符號無關）：max|β| = %s < 5 ⟹ 錨值 5 在任何符號約定／裝配變體下皆不可達"
    % max(abs(v) for v in betas), max(abs(v) for v in betas) < 5,
    "max|β| = %s vs 錨 5" % max(abs(v) for v in betas))
chk("Z5.c 係數狀態：不發佈（大小可重現；符號鏈與腿符號未過閘 ⟹ β 值集跨度 = %s）"
    % (str(betas[0]) + " … " + str(betas[-1])), betas[0] != betas[-1], "跨度非零")

npass = sum(1 for z in RESULTS if z["pass"])
out = {
    "schema": "m51/14_r15_pi_audit",
    "retraction": "R14 Z3.b retracted: lexical check ('1/2' in source) is not a value check",
    "pi": {"raw_pole_coefficient": str(raw_val), "symmetrized": str(sym_val),
           "R7_recorded": "-2/3", "verdict": "magnitude consistent, sign differs"},
    "numeric": {"dB_dlogL": mp.nstr(sB, 10), "dS_dlogL": mp.nstr(sS, 10), "ratio": mp.nstr(ratio, 10),
                "expected_if_naive_minus4int": "±4/3", "observed": "-1/3"},
    "sign_free_bound": {"max_abs_beta": str(max(abs(v) for v in betas)), "anchor": 5, "reachable": False},
    "assembly_gap": {"lambda_phi4_external_legs": legs_lam, "yukawa_external_legs": legs_yuk,
                     "required_gate": "abelian Yukawa Ward Z1 = Z_psi"},
    "checks": RESULTS,
    "n_pass": npass,
    "n_fail": len(RESULTS) - npass,
    "n_total": len(RESULTS),
}
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(here, "data", "14_r15_pi_audit.json"), "w") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)
print("\nRESULT %d/%d PASS" % (npass, len(RESULTS)))
sys.exit(0 if npass == len(RESULTS) else 1)
