#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M31 scripts/02 — 精確算術核（S1/S3/S4 之 headline 數字）

判準見 docs/01_criteria_frozen.md §六：整數／Fraction／ℚ(√5) 精確，浮點只作顯示。
輸出：data/02_exact_identities.json（每項 value / exact / dev / verdict）
"""
import json
import os
from fractions import Fraction as F

import mpmath as mp
from sympy import Rational, sqrt, simplify, expand, nsimplify, S

mp.mp.dps = 60
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(HERE, "data", "02_exact_identities.json")

rows = []


def rec(key, claim, exact_repr, value, verdict, note=""):
    rows.append({"key": key, "claim": claim, "exact": exact_repr,
                 "value": value, "verdict": verdict, "note": note})
    print(f"[{verdict}] {key}: {claim}\n        exact={exact_repr}\n        value={value}"
          + (f"\n        note={note}" if note else ""))


def mpf(x):
    if isinstance(x, F):
        x = mp.mpf(x.numerator) / x.denominator
    if hasattr(x, "evalf"):
        x = mp.mpf(str(x.evalf(50)))
    return mp.nstr(mp.mpf(x), 30)


# ---------------- A. 三層 λ ----------------
lamC = F(2, 123)
rec("A1", "λ_C = μ²/(2⟨W⟩²) = 2/123（能量預算層）", "Fraction(2,123)",
    f"{lamC} = {mpf(F(2,123))}", "EXACT")
rec("A2", "1/λ_C = ⟨W⟩² = 61.5 = 123/2", "Fraction(123,2)",
    f"{1/lamC}", "PASS" if 1 / lamC == F(123, 2) else "FAIL")

phi = (1 + sqrt(5)) / 2
lamB = expand((phi**4 - 1) / 4)
lamB_s = simplify(lamB)                       # (3√5+5)/8
rec("A4", "λ_B = (φ⁴−1)/4（場值層）", "simplify((φ⁴−1)/4)",
    str(lamB_s) + " = " + mpf(lamB_s), "EXACT",
    "ℚ(√5) 元素：0.625 + 0.375√5")

inv_lamB = simplify(1 / lamB_s)               # (3√5? ) → 4/(3√5+1)
inv_lamB_s = simplify(expand(inv_lamB))
rec("A5", "1/λ_B（代數封閉形）", "simplify(1/λ_B)",
    str(inv_lamB_s) + " = " + mpf(inv_lamB_s), "EXACT")

omL = Rational(41, 60)
diff5 = simplify(inv_lamB_s - omL)
rel5 = simplify(diff5 / omL)
rec("A6", "★ 1/λ_B = Ω_Λ = 41/60 ?", "simplify(1/λ_B − 41/60)",
    f"{diff5} = {mpf(diff5)}",
    "PASS" if simplify(diff5) == 0 else "FAIL",
    "FAIL ⟹ §四十八 §48.2 之「1/λ_B = 0.68328157299974763569 = Ω_Λ」不是恆等；"
    f"相對偏差 = {mpf(rel5)}")

# λ_B/λ_C 精確
ratio = simplify(lamB_s / (F(2, 123)))
ratio_s = simplify(expand(ratio))
rec("A7", "λ_B/λ_C", "λ_B·(1/λ_C) = λ_B·123/2",
    str(ratio_s) + " = " + mpf(ratio_s), "EXACT",
    "ℚ(√5)：615/16 + 369√5/16")
d90 = simplify(ratio_s - 90)
rec("A8", "★ λ_B/λ_C = 90（Σγ(/88)）?", "simplify(λ_B/λ_C − 90)",
    f"{d90} = {mpf(d90)}",
    "PASS" if simplify(d90) == 0 else "FAIL",
    "FAIL ⟹ 90.0068177310889 只係 90＋殘差；殘差 = (369√5−825)/16")

rec("A9", "★ 61.5/Ω_Λ = 3690/41", "Fraction(3690,41)",
    f"{F(3690,41)} = 90", "EXACT",
    "⟹ M28 scripts/00 chk 標籤「λ_B/λ_C = 90.0068…（= 61.5/Ω_Λ）」之括號恆等不成立："
    "61.5/Ω_Λ 恰為 90，非 90.0068…")

rec("A10", "24λ_C = 48/123 = 16/41（g₄，能量預算層）", "Fraction(16,41)",
    f"{24*lamC} = {mpf(F(16,41))}", "PASS" if 24 * lamC == F(16, 41) else "FAIL")
rec("A11", "24λ_B", "simplify(24·λ_B)",
    str(simplify(expand(24 * lamB_s))) + " = " + mpf(simplify(expand(24 * lamB_s))),
    "EXACT", "≠ 16/41；比值 = λ_B/λ_C = 90.0068177…（層不可互換）")
rec("A12", "λ = 1/32 = κ/2（M₀ 標度層，O37）", "Fraction(1,32)",
    f"{F(1,32)} = {mpf(F(1,32))}", "EXACT（數值；層標籤見 docs/03）")

# ---------------- B. 16/41 雙對象 ----------------
omDM_over_omL = F(16, 60) / F(41, 60)
rec("B1", "★ g₄ = 16/41（耦合） vs Ω_DM/Ω_Λ = (16/60)/(41/60)（份額）",
    "Fraction(16,41) vs Fraction(16,41)",
    f"g₄ = {24*lamC}｜Ω_DM/Ω_Λ = {omDM_over_omL}",
    "SHARED-VALUE（同有理值，不同對象）",
    "兩者皆精確且同值；推導來源不同（24·2/123 vs 16/60÷41/60）⟹ 引用必標對象，不得互換")

# ---------------- C. 三類量 ----------------
path = F(19242720, 58442310)
rec("C1", "路徑層負份額 = 19,242,720 / 58,442,310", "Fraction(19242720,58442310)",
    f"{path} = {mpf(F(path.numerator, path.denominator))}", "EXACT", "32.9260…%")
sig = F(18592, 667920)
rec("C2", "簽名層 w<0 份額 = 18,592/667,920", "Fraction(18592,667920)",
    f"{sig} = {mpf(F(sig.numerator, sig.denominator))}", "EXACT",
    "= 1162/41745（約分）；T3 之定義值")
rec("C3", "簽名層 = 1162/41745 ?", "Fraction(1162,41745)",
    f"{F(1162,41745)} = {mpf(F(1162,41745))}",
    "PASS" if sig == F(1162, 41745) else "FAIL")
elem = F(18310100, 54532500)
rec("C4", "元素層負份額 = 18,310,100 / 54,532,500", "Fraction(18310100,54532500)",
    f"{elem} = {mpf(F(elem.numerator, elem.denominator))}", "EXACT", "0.33576491…")
rec("C5", "路徑／元素平均 = 58,442,310 / 54,532,500", "Fraction(58442310,54532500)",
    f"{F(58442310,54532500)} = {mpf(F(58442310,54532500))}", "EXACT",
    "= 1948077/1817750（§三十七 P2）⟹ 58,442,310 係【路徑數】，非『非零元』；"
    "§16.2「算子層（58,442,310 非零元）」為層級／單位誤標")

# ---------------- D. γ 兩約定 ----------------
def sum_gamma(N, kmax, half=False):
    if not half:
        return sum(4 * mp.sin(mp.pi * k / N) ** 2 for k in range(1, kmax + 1))
    return sum(4 * mp.sin(mp.pi * (k + mp.mpf(1) / 2) / N) ** 2 for k in range(0, kmax))


s88 = sum_gamma(88, 44)
s90 = sum_gamma(90, 44)
sh88 = sum_gamma(88, 44, half=True)
rec("D1", "Σγ(/88, k=1..44)", "4Σsin²(kπ/88)",
    mp.nstr(s88, 25), "PASS" if abs(s88 - 90) < mp.mpf('1e-40') else "FAIL", "= 90 精確")
rec("D2", "Σγ(/90, n=1..44)", "4Σsin²(nπ/90)",
    mp.nstr(s90, 25), "PASS" if abs(s90 - 88) < mp.mpf('1e-40') else "FAIL", "= 88 精確")
rec("D3", "★ Σγ(/88, 半整數 n+½, n=0..43)", "4Σsin²((n+½)π/88)",
    mp.nstr(sh88, 25), "PASS" if abs(sh88 - 88) < mp.mpf('1e-40') else "FAIL",
    "= 88 精確 ⟹ Σγ=88 有兩個精確實現（/90 整數 ‖ /88 半整數）⟹ 值 88 不辨約定")
g1_88 = 4 * mp.sin(mp.pi / 88) ** 2
g1_90 = 4 * mp.sin(mp.pi / 90) ** 2
rec("D4", "γ₁ 兩約定", "4sin²(π/88) vs 4sin²(π/90)",
    f"/88 {mp.nstr(g1_88, 25)}｜/90 {mp.nstr(g1_90, 25)}",
    "DIFF", f"相對差 {mp.nstr((g1_90-g1_88)/g1_88*100, 8)}%")
g44_88 = 4 * mp.sin(44 * mp.pi / 88) ** 2
g44_90 = 4 * mp.sin(44 * mp.pi / 90) ** 2
sp88 = g44_88 / g1_88
sp90 = g44_90 / g1_90
rec("D5", "span = γ₄₄/γ₁ 兩約定", "γ₄₄/γ₁",
    f"/88 γ₄₄={mp.nstr(g44_88,12)} span={mp.nstr(sp88, 18)}｜/90 γ₄₄={mp.nstr(g44_90,12)} span={mp.nstr(sp90, 18)}",
    "DIFF", f"以 /90 為基：(span88−span90)/span90 = {mp.nstr((sp88-sp90)/sp90*100, 8)}%"
            f"（M26 記 −4.27669%）｜以 /88 為基：{mp.nstr((sp90-sp88)/sp88*100, 8)}%")
rec("D6", "γ₂₂ 兩約定", "4sin²(22π/88) vs 4sin²(22π/90)",
    f"/88 {mp.nstr(4*mp.sin(22*mp.pi/88)**2, 22)}｜/90 {mp.nstr(4*mp.sin(22*mp.pi/90)**2, 22)}",
    "DIFF", "/88 恰 2（= μ² 來源）；/90 ≠ 2")

ok = sum(1 for r in rows if r["verdict"].startswith(("EXACT", "PASS")))
bad = sum(1 for r in rows if r["verdict"] == "FAIL")
print()
print(f"TOTAL {len(rows)} 項｜EXACT/PASS {ok}｜FAIL {bad}")
with open(OUT, "w", encoding="utf-8") as f:
    json.dump({"mp_dps": mp.mp.dps, "rows": rows,
               "summary": {"total": len(rows), "pass": ok, "fail": bad}}, f,
              ensure_ascii=False, indent=1)
print("written:", OUT)
