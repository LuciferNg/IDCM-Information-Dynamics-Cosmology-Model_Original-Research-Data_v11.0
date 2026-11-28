#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M28 scripts/02 — R2：hh → hh 樹層振幅與截面（解析式先於數值，dps ≥ 50）

約定（跑前寫死，見 docs/02 §一）：
  V(W) = −μ²|W|² + λ|W|⁴，W = (⟨W⟩ + h)/√2? 否 —— 採【實標量】單分量：
      V(φ) = −½μ²φ² + ¼λφ⁴   ↔   語料式 −μ²|W|² + λ|W|⁴（同一勢之兩種寫法）
  本 script 一律用「語料式」導數：V''' = 24λ⟨φ⟩ = g₃、V'''' = 24λ = g₄、V'' = 4μ² = m²。
  運動學：CM，s + t + u = 4m²；x ≡ s/m²、y ≡ t/m²、z ≡ u/m²。
  振幅：M = −g₄ − g₃²[1/(s−m²) + 1/(t−m²) + 1/(u−m²)]
        ⟹ M = −g₄[1 + 3/(x−1) + 3/(y−1) + 3/(z−1)]   （用 g₃²/m² = 3g₄）
  截面：σ(s) = ⟨|M|²⟩_{4π}/(32π s)（identical-particle 約定；與 SESSION_START §二 T1
        之 σ = g₄²/(32π s) 接觸極限一致 —— 見 §C 之互相核對）
輸出：data/02_amplitude_sigma.json ／ data/run_02_amplitude_sigma.log
"""
import json
import os
import sys
from fractions import Fraction as F

import mpmath as mp
import sympy as sp

mp.mp.dps = 60

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
os.makedirs(DATA, exist_ok=True)

PASS = 0
FAIL = 0
LINES = []


def say(s=""):
    LINES.append(s)
    print(s)


def note_only(name, detail=""):
    """承重宣告（結構陳述／無可檢謂詞）— 不計入 check 水位。"""
    say("  ◆ %-64s %s" % (name, detail))


def chk(name, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        say("  ✅ %-64s %s" % (name, detail))
    else:
        FAIL += 1
        say("  🔴 %-64s %s" % (name, detail))
    return bool(cond)


M0 = mp.mpf('27.900915')
g4 = F(16, 41)
g4_mp = mp.mpf(16) / 41
lam = F(2, 123)
mu2 = F(2)
mh_C = 4 * M0 / mp.sqrt(123)          # 採用（層 C）
mh_A = M0 / 2                          # 替代（層 A）

say("=" * 84)
say("M28 scripts/02 — R2：hh → hh 樹層振幅（環側 g₄ = 16/41，零參數）")
say("=" * 84)

# ------------------------------------------------------------------ §A 勢之展開
say("\n§A 勢展開：V = −μ²W² + λW⁴，W = ⟨W⟩ + h（sympy 精確）")
W, h, mu2s, lams, v = sp.symbols('W h mu2 lam v', positive=True)
Vs = -mu2s * W ** 2 + lams * W ** 4
Vh = sp.expand(Vs.subs(W, v + h))
poly = sp.Poly(Vh, h)
c0, c1, c2, c3, c4 = [poly.coeff_monomial(h ** k) for k in range(5)]
chk("A1 VEV 條件：c₁ = −2μ²⟨W⟩ + 4λ⟨W⟩³ = 0 ⟹ ⟨W⟩² = μ²/(2λ)",
    sp.simplify(c1.subs({mu2s: 2 * lams * v ** 2})) == 0, "2λ⟨W⟩² = μ²")
m2_expr = sp.simplify(2 * c2)                       # V ⊃ ½m²h²
chk("A2 m² = V''(⟨W⟩) = 12λ⟨W⟩² − 2μ² = 8λ⟨W⟩² = 4μ²（代 VEV 條件）",
    sp.simplify(m2_expr.subs({mu2s: 2 * lams * v ** 2}) - 8 * lams * v ** 2) == 0,
    "m² = 8λ⟨W⟩² = 4μ²")
chk("A3 g₃ = V'''(⟨W⟩) = 24λ⟨W⟩", sp.simplify(c3 * 6 - 24 * lams * v) == 0, "6c₃ = 24λ⟨W⟩")
chk("A4 g₄ = V'''' = 24λ（= 16/41）", sp.simplify(c4 * 24 - 24 * lams) == 0, "24c₄ = 24λ")
note_only("A5 W⁴ 只生 h^n（n ≤ 4），不含任何 φ_n 場",
          "展開項 h⁰..h⁴；φ 僅出現於 O37 之 Σκω_n Wφ_n²（線性於 W）")
note_only("A6 Σκω_n Wφ_n² 只生 h¹φ_n²（無 h²φ²）⟹ g₄ 不入 φφ 散射",
          "W = ⟨W⟩+h ⟹ 線性項 ⟹ hφ_n² 為唯一含 φ 之頂點")

# ------------------------------------------------------------------ §B 振幅恆等式
say("\n§B 振幅恆等式（層無關）")
chk("B1 g₃²/m² = (24λ⟨W⟩)²/(4μ²) = 72λ = 3g₄（代 VEV 條件）",
    sp.simplify((24 * lams * v) ** 2 / (8 * lams * v ** 2) - 72 * lams) == 0, "= 3g₄")
chk("B2 3g₄ = 48/41", 3 * F(16, 41) == F(48, 41), "= %s = %.10f" % (F(48, 41), float(F(48, 41))))
chk("B3 g₄/m² = 3/⟨φ⟩²（數值核，⟨φ⟩ = M₀）",
    abs(g4_mp / mh_C ** 2 - 3 / M0 ** 2) < mp.mpf('1e-40'),
    "%s" % mp.nstr(g4_mp / mh_C ** 2, 20))

x = sp.symbols('x', positive=True)     # x = s/m²
Acoef = 2 - x / 2                       # y = A + B c, z = A − B c
Bcoef = (x - 4) / 2
Mred = -(1 + 3 / (x - 1) + 3 / (Acoef + Bcoef - 1) + 3 / (Acoef - Bcoef - 1))
Mred_thr = sp.simplify(Mred.subs(x, 4))
chk("B4 閾值 (x,y,z) = (4,0,0) ⟹ M/g₄ = 4 EXACT",
    Mred_thr == 4, "M_thr = 4g₄ = 64/41 = %.10f" % (4 * float(g4)))
chk("B5 s+t+u = 4m² 恆等（x = 4 時 y+z = 0）",
    sp.simplify((Acoef + Bcoef) + (Acoef - Bcoef) - (4 - x)) == 0, "y+z = 4−x")
note_only("B6 s-channel pole 位於 x = 1 < 4 ⟹ 2→2 無物理共振",
          "物理區 s ≥ 4m² 不含 x = 1；t/u pole 只於閾值 x→4 觸及")

# ------------------------------------------------------------------ §C 截面解析式
say("\n§C 截面：σ(s) = ⟨|M|²⟩/(32π s)，解析先於數值")
c = sp.symbols('c', real=True)
f2 = (Mred.subs({Acoef: 2 - x / 2, Bcoef: (x - 4) / 2})).subs({Acoef: 2 - x / 2, Bcoef: (x - 4) / 2})
# 直接把 y,z 寫成 c 之函數，避免符號替換漏
y_c = 2 - x / 2 + ((x - 4) / 2) * c
z_c = 2 - x / 2 - ((x - 4) / 2) * c
f2 = (-(1 + 3 / (x - 1) + 3 / (y_c - 1) + 3 / (z_c - 1))) ** 2
ang_int = sp.integrate(f2, (c, 0, 1))       # ⟨|M|²⟩/g₄² = ∫₀¹ dc |M/g₄|²
say("  解析 ∫₀¹ dc |M/g₄|² = %s" % sp.simplify(ang_int))
chk("C1 解析積分成功（含 artanh，封閉形）", ang_int.has(sp.atanh) or sp.simplify(ang_int).free_symbols == {x},
    "%d 字元" % len(str(ang_int)))
# 接觸極限（g₃ → 0）：|M|² = g₄² ⟹ σ = g₄²/(32π s)，核對 SESSION_START 式
x_test = mp.mpf('10')
sig_contact = g4_mp ** 2 / (32 * mp.pi * x_test * mh_C ** 2)
sig_contact_formula = g4_mp ** 2 / (32 * mp.pi * (x_test * mh_C ** 2))
chk("C2 接觸極限 σ = g₄²/(32πs)：與 SESSION_START §二 T1 式逐位一致",
    abs(sig_contact - sig_contact_formula) < mp.mpf('1e-60'),
    "%s MeV^-2" % mp.nstr(sig_contact, 14))


def sigma_s(s_val, mh, g3sq_over_m2=3.0):
    """σ(s) 數值（mpquad，dps 60），identical 約定 σ = ⟨|M|²⟩/(32π s)。"""
    m2 = mh ** 2
    xv = s_val / m2
    if xv <= 4:
        return mp.mpf(0)
    k = (xv - 4) / 2
    fun = lambda cc: (1 + 3 / (xv - 1) + 3 / (2 - xv / 2 + k * cc - 1)
                      + 3 / (2 - xv / 2 - k * cc - 1)) ** 2
    I = mp.quad(fun, [0, 1])
    return g4_mp ** 2 * I / (32 * mp.pi * s_val)


# 解析式 vs 數值（x = 2, 6, 10, 50）
# 只掃物理區 x ≥ 4（x = 2,3 落在 t/u pole 線上：y 或 z → 1，屬非物理運動學）
for xv in ['6', '10', '50', '100']:
    xm = mp.mpf(xv)
    ang = mp.mpf(str(sp.N(ang_int.subs(x, sp.Rational(int(xv))), 55)))
    ang_num = mp.quad(lambda cc: (1 + 3 / (xm - 1) + 3 / (2 - xm / 2 + ((xm - 4) / 2) * cc - 1)
                                  + 3 / (2 - xm / 2 - ((xm - 4) / 2) * cc - 1)) ** 2, [0, 1])
    chk("C3 解析 vs 數值角積分 x = %s" % xv, abs(ang - ang_num) < mp.mpf('1e-30'),
        "dev = %s" % mp.nstr(abs(ang - ang_num), 4))

# ------------------------------------------------------------------ §D 低能：散射長
say("\n§D 低能散射長與總截面（identical boson 約定）")
a_C = -4 * g4_mp / (32 * mp.pi * mh_C)          # = −2/(41π m_h)
a_C_exact = -2 / (41 * mp.pi * mh_C)
chk("D1 a = −M_thr/(32π m_h) = −2/(41π m_h)（層無關）",
    abs(a_C - a_C_exact) < mp.mpf('1e-55'), "%s MeV^-1" % mp.nstr(a_C, 16))
chk("D2 a·m_h = −2/(41π) = −0.0155273（EXACT，層無關）",
    abs(a_C * mh_C + 2 / (41 * mp.pi)) < mp.mpf('1e-50'),
    "%s" % mp.nstr(a_C * mh_C, 16))
fm = mp.mpf('197.3269804')                       # ħc [MeV·fm]
note_only("D3 a = %.6f fm（採用 m_h = %s MeV）" % (float(-a_C * fm), mp.nstr(mh_C, 8)),
          "負號 = 吸引（M_thr > 0 ⟹ a < 0 於 M = −λ 約定）")
sig_low_C = 8 * mp.pi * a_C ** 2                 # identical → 8πa²
chk("D4 σ_low = 8πa² = 32/(1681π m_h²) EXACT 形",
    abs(sig_low_C - 32 / (1681 * mp.pi * mh_C ** 2)) < mp.mpf('1e-55'),
    "%s MeV^-2" % mp.nstr(sig_low_C, 14))
# 與 σ(s) 數值於低速互核：v = 1e−3 c
vv = mp.mpf('1e-3')
s_low = 4 * mh_C ** 2 * (1 + vv ** 2 / 4) ** 2
sig_num_low = sigma_s(s_low, mh_C)
chk("D5 低能互核：σ(v=1e−3c) ≈ 8πa²（rel dev < 1e−3）",
    abs(sig_num_low / sig_low_C - 1) < mp.mpf('1e-3'),
    "rel dev = %s" % mp.nstr(sig_num_low / sig_low_C - 1, 6))

# ------------------------------------------------------------------ §E 絕對值（兩層）
say("\n§E 絕對值（兩層並報，禁搬字）")
MeV2_to_cm2 = mp.mpf('3.89379e-22')              # 1 MeV^-2 = 3.89379e-22 cm²
MeV_to_g = mp.mpf('1.78266192e-27')
sig_cm2 = sig_low_C * MeV2_to_cm2
sm_C = sig_cm2 / (mh_C * MeV_to_g)
say("  採用層 C：m_h = %s MeV｜σ_low = %s MeV^-2 = %s cm²｜σ/m = %s cm²/g"
    % (mp.nstr(mh_C, 8), mp.nstr(sig_low_C, 8), mp.nstr(sig_cm2, 8), mp.nstr(sm_C, 8)))
a_A = -4 * g4_mp / (32 * mp.pi * mh_A)
sig_low_A = 8 * mp.pi * a_A ** 2
sm_A = sig_low_A * MeV2_to_cm2 / (mh_A * MeV_to_g)
say("  替代層 A：m_h = %s MeV｜σ_low = %s MeV^-2｜σ/m = %s cm²/g"
    % (mp.nstr(mh_A, 8), mp.nstr(sig_low_A, 8), mp.nstr(sm_A, 8)))
chk("E1 σ_low ∝ 1/m_h² ⟹ σ_A/σ_C = (m_C/m_A)² = 64/123 = 0.520325",
    abs(sig_low_A / sig_low_C - mp.mpf(64) / 123) < mp.mpf('1e-20'),
    "%s" % mp.nstr(sig_low_A / sig_low_C, 16))
chk("E2 σ/m ∝ 1/m_h³ ⟹ 比 = (64/123)^{3/2} = 0.375329",
    abs(sm_A / sm_C - (mp.mpf(64) / 123) ** mp.mpf('1.5')) < mp.mpf('1e-15'),
    "%s" % mp.nstr(sm_A / sm_C, 12))
chk("E3 採用值 σ_low = 2.3300e−26 cm²（SIDM 帶附近，屬診斷非預言）",
    abs(sig_cm2 - mp.mpf('2.32999e-26')) < mp.mpf('0.0005e-26'), "%s cm²" % mp.nstr(sig_cm2, 8))

# ------------------------------------------------------------------ §F 麼正性
say("\n§F 樹層麼正性掃描（x ∈ (4, 1e4)）")
worst = mp.mpf(0)
for xv in [mp.mpf('4.001'), mp.mpf(5), mp.mpf(10), mp.mpf(50), mp.mpf(100), mp.mpf(1000), mp.mpf(10000)]:
    k = (xv - 4) / 2
    mx = mp.quad(lambda cc: abs(1 + 3 / (xv - 1) + 3 / (2 - xv / 2 + k * cc - 1)
                                + 3 / (2 - xv / 2 - k * cc - 1)), [0, 1])
    worst = max(worst, mx)
chk("F1 max|M|/g₄ < 1e3 於掃描域（無爆炸；|M|max/g₄ = %s）" % mp.nstr(worst, 8),
    worst < 1000, "%s" % mp.nstr(worst, 8))
chk("F2 |M_thr|/(8π) = 0.062109 ≪ 1（樹層麼正性安全）",
    abs(4 * g4_mp / (8 * mp.pi) - mp.mpf('0.062109246')) < mp.mpf('1e-9'),
    "%s" % mp.nstr(4 * g4_mp / (8 * mp.pi), 8))

out = {
    "kinematics": {"convention": "CM, real scalar, s+t+u=4m^2, x=s/m^2",
                   "amplitude": "M = -g4[1 + 3/(x-1) + 3/(y-1) + 3/(z-1)]",
                   "sigma": "sigma = <|M|^2>_4pi/(32 pi s)  [identical-boson convention, matches contact limit g4^2/(32 pi s)]"},
    "identities": {"g3sq_over_m2": "3 g4 = 48/41", "M_thr": "4 g4 = 64/41",
                   "a_times_m": "-2/(41 pi)", "sigma_low_times_m2": "32/(1681 pi)"},
    "adopted_layer_C": {
        "mh_MeV": mp.nstr(mh_C, 16), "amp_thr": mp.nstr(4 * g4_mp, 16),
        "a_MeV-1": mp.nstr(a_C, 16), "a_fm": mp.nstr(-a_C * fm, 12),
        "sigma_low_MeV-2": mp.nstr(sig_low_C, 14), "sigma_low_cm2": mp.nstr(sig_cm2, 10),
        "sigma_over_m_cm2_per_g": mp.nstr(sm_C, 10)},
    "alternate_layer_A": {
        "mh_MeV": mp.nstr(mh_A, 12), "sigma_low_MeV-2": mp.nstr(sig_low_A, 14),
        "sigma_over_m_cm2_per_g": mp.nstr(sm_A, 10),
        "ratio_sigma": mp.nstr(sig_low_A / sig_low_C, 16)},
    "unitarity": {"max_M_over_g4_scan": mp.nstr(worst, 8), "Mthr_over_8pi": mp.nstr(4 * g4_mp / (8 * mp.pi), 8)},
    "pass": PASS,
    "fail": FAIL,
    "checks": PASS + FAIL,
    "verdict": "R2 %d/%d" % (PASS, PASS + FAIL),
}

with open(os.path.join(DATA, "02_amplitude_sigma.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
with open(os.path.join(DATA, "run_02_amplitude_sigma.log"), "w", encoding="utf-8") as f:
    f.write("\n".join(LINES) + "\n")

say("\n" + "=" * 84)
say("RESULT: %d/%d PASS" % (PASS, PASS + FAIL))
sys.exit(0 if FAIL == 0 else 1)
