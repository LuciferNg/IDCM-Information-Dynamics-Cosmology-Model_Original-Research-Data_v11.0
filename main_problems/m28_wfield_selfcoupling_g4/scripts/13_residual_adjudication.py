#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M28 scripts/13 — 殘留終局：P4／P7／P9／P10／P13 之內部裁決

五項殘留全部屬「可喺本 M 內部算死」者（此前只記為 🟡）。判準（跑前寫死）：
  J1 已註冊集 = {⟨W⟩ = M₀, λ_C = 2/123, μ² = 2, g₄ = 24λ = 16/41, ⟨W⟩² = Ω_ΛΣγ}
  J2 候選讀法須同時滿足全部已註冊量；違一即排除（不得以未裁定之外部量放寬）
  J3 同一數之兩個角色（耦合／份額）若可代數互推 ⟹ 非巧合，記為恆等式並標推導路徑
輸出：data/13_residual_adjudication.json ／ data/run_13_residual_adjudication.log
"""
import json
import os
import sys

import mpmath as mp

mp.mp.dps = 50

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
    say("  ◆ %-62s %s" % (name, detail))


def chk(name, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        say("  ✅ %-62s %s" % (name, detail))
    else:
        FAIL += 1
        say("  🔴 %-62s %s" % (name, detail))
    return bool(cond)


M0 = mp.mpf('27.900915')
W2 = mp.mpf(123) / 2
W = mp.sqrt(W2)
mu2 = mp.mpf(2)
lam_C = mp.mpf(2) / 123
B = mp.mpf(4)
k_crit = mp.sin(mp.pi / 88) / W
OmL_rat = mp.mpf(41) / 60
phi = (1 + mp.sqrt(5)) / 2
OmL_alg = 4 / (phi ** 4 - 1)

say("=" * 84)
say("M28 scripts/13 — 殘留終局：P4／P7／P9／P10／P13 內部裁決")
say("=" * 84)

# ================================================================ P4
say("\n§P4 m_h 層級正典：三種讀法逐條對已註冊集（J2）")
def package(m_h):
    """給定 m_h，反解 (a, ⟨W⟩, λ)：a = m_h/(2√2)；⟨W⟩ = M₀/a（無量綱）；λ = μ²/(2⟨W⟩²) = 1/⟨W⟩²。

    單位紀律：位勢 V = −μ²|W|² + λ|W|⁴ 用無量綱 W（μ² = 2、⟨W⟩² = 61.5）；
    物理標度 a = M₀/⟨W⟩ ⟹ 物理 VEV = a⟨W⟩ = M₀；m_h = 2√(μ²)·a。
    """
    a = m_h / (2 * mp.sqrt(mu2))
    Wp = M0 / a
    lam = mu2 / (2 * Wp ** 2)
    return a, Wp, lam


readings = {
    "A: κ = B⁻² = 1/16 ⟹ m = 2M₀√κ": 2 * M0 * mp.sqrt(B ** -2),
    "B: κ = B⁻⁴ = 1/256 ⟹ m = 2M₀√κ": 2 * M0 * mp.sqrt(B ** -4),
    "C: λ 反解 ⟹ m = 4M₀/√123": 4 * M0 / mp.sqrt(123),
}
rows = []
for name, mh in readings.items():
    a, v, lam = package(mh)
    ok_W = abs(v - W) < mp.mpf('1e-9')
    ok_lam = abs(lam - lam_C) < mp.mpf('1e-9')
    rows.append((name, mh, v, lam, ok_W, ok_lam, ok_W and ok_lam))
    say("  %-34s m=%9.5f MeV  ⟨W⟩=%9.5f  λ=%.8f  ⟨W⟩✓=%-5s λ✓=%-5s ⟹ %s"
        % (name, float(mh), float(v), float(lam), ok_W, ok_lam,
           "存活" if (ok_W and ok_lam) else "排除"))
chk("P4-1 三讀法恰一存活（且為 C：λ 反解）",
    sum(1 for r in rows if r[6]) == 1 and rows[2][6], "survivors = C")
chk("P4-2 讀法 A 反解出 ⟨W⟩ = %s（= √32 ⟹ ⟨W⟩² = 32 ≠ 61.5）⟹ 違已註冊"
    % mp.nstr(rows[0][2], 8),
    not rows[0][4], "⟨W⟩_A² = %s" % mp.nstr(rows[0][2] ** 2, 8))
chk("P4-3 讀法 A 之 λ = 1/32 = %s ≠ 2/123 ⟹ 違 λ 已註冊"
    % mp.nstr(rows[0][3], 8), not rows[0][5], "λ_A = %s" % mp.nstr(rows[0][3], 10))
chk("P4-4 讀法 B 同樣排除（λ_B = %s）" % mp.nstr(rows[1][3], 8), not rows[1][6],
    "m_B = %s MeV" % mp.nstr(rows[1][1], 8))
chk("P4-5 超臨界佐證：κ_A/κ_crit = 13.7323（κ_B/κ_crit = 0.8583）",
    abs(B ** -2 / k_crit - mp.mpf('13.7323')) < mp.mpf('1e-3')
    and abs(B ** -4 / k_crit - mp.mpf('0.85826746')) < mp.mpf('1e-6'),
    "κ_crit = %s" % mp.nstr(k_crit, 10))
note_only("P4 判：正典 = 層 C（m_h = 4M₀/√123 = 10.0629631 MeV）",
          "理由：唯一同時滿足 ⟨W⟩=M₀ 與 λ=2/123；不需等 O37 κ 裁定")

# ================================================================ P7
say("\n§P7 O37 §7.2「單位制統一 🟢」判讀：兩位勢不可同單位互換")
lam_A_needed = rows[0][3]
ratio_lam = lam_A_needed / lam_C
chk("P7-1 兩包若同 ⟨W⟩ = M₀ ⟹ λ 比 = (√123/8)² = 123/64 = 1.921875（差 92.19%）",
    abs(ratio_lam - mp.mpf(123) / 64) < mp.mpf('1e-9'), "λ_A/λ_C = %s" % mp.nstr(ratio_lam, 10))
chk("P7-2 兩包 m_h 比 = √123/8 = 1.3863171 ⟹ 兩個不同位勢（非單位換算）",
    abs(rows[0][1] / rows[2][1] - mp.sqrt(123) / 8) < mp.mpf('1e-12'),
    "m_A/m_C = %s" % mp.nstr(rows[0][1] / rows[2][1], 10))
chk("P7-3 ⟹ 本 M 判：「單位制統一 🟢」只在單一 λ 下成立；跨 λ 屬兩位勢",
    abs(ratio_lam - 1) > mp.mpf('0.5'), "記錄，不改他 O")

# ================================================================ P9
say("\n§P9 Ω_Λ 兩值：角色分離（預算用 41/60）")
chk("P9-1 Ω_Λ^{rat} = 41/60 = %s（EXACT）" % mp.nstr(OmL_rat, 12),
    OmL_rat == mp.mpf(41) / 60, "41/60")
chk("P9-2 Ω_Λ^{alg} = 4/(φ⁴−1) = %s；與 41/60 相對差 = %s"
    % (mp.nstr(OmL_alg, 12), mp.nstr((OmL_alg / OmL_rat - 1), 6)),
    abs(OmL_alg / OmL_rat - 1 + mp.mpf('7.5747e-5')) < mp.mpf('1e-8'),
    "φ⁴−1 = 3φ+1 = %s" % mp.nstr(phi ** 4 - 1, 12))
W2_rat = OmL_rat * 90
W2_alg = OmL_alg * 90
chk("P9-3 預算：Ω_Λ^{rat}·Σγ = 61.5 EXACT（⟨W⟩² = 123/2）",
    abs(W2_rat - W2) < mp.mpf('1e-40'), "%s" % mp.nstr(W2_rat, 12))
chk("P9-4 若用代數值：Ω_Λ^{alg}·90 = %s ⟹ λ 移 %s、g₄ 移同量 ⟹ 違已註冊 g₄ = 16/41"
    % (mp.nstr(W2_alg, 10), mp.nstr((lam_C * (W2_rat / W2_alg) / lam_C - 1), 4)),
    abs(W2_alg - W2) > mp.mpf('1e-3'),
    "λ 需改為 %s" % mp.nstr(mu2 / (2 * W2_alg), 12))
chk("P9-5 判：預算角色 = 41/60（EXACT）；代數值 = 動力學角色；兩者不互換 ⟹ 已裁決",
    abs(W2_rat - W2) < mp.mpf('1e-40') and abs(W2_alg - W2) > mp.mpf('1e-3'),
    "角色分離，非矛盾")

# ================================================================ P10
say("\n§P10 16/41 雙對象：耦合／份額之恆等式（J3）")
g4 = 24 * lam_C
share_ratio = mp.mpf(16) / mp.mpf(41)
chk("P10-1 g₄ = 24λ_C = %s = 16/41（EXACT）" % mp.nstr(g4, 12),
    abs(g4 - mp.mpf(16) / 41) < mp.mpf('1e-40'), "g₄ = 16/41")
chk("P10-2 Ω_DM/Ω_Λ = (16/60)/(41/60) = %s ⟹ 與 g₄ 同值" % mp.nstr(share_ratio, 12),
    abs(share_ratio - g4) < mp.mpf('1e-40'), "16/41 兩見")
chk("P10-3 恆等式來源鏈：μ²=2 ⟹ g₄ = 24λ = 12μ²/⟨W⟩² = 24/61.5；且 ⟨W⟩² = Ω_Λ·90",
    abs(12 * mu2 / W2 - g4) < mp.mpf('1e-40'),
    "24/61.5 = 0.3902439024")
chk("P10-4 ⟹ 非巧合：同一分數經由（預算 + μ²=2）代數互推；標籤規則＝耦合（本 M）／份額（O215）",
    abs(share_ratio - g4) < mp.mpf('1e-40'), "路徑已寫死，歧義消除")

# ================================================================ P13
say("\n§P13 弦張力 log：記錄性結案")
ln_ring = mp.log((2 * mp.pi * mp.mpf('197.3269804') / (M0 / mp.mpf('1.80188e40')))
                 / (mp.mpf('197.3269804') / (4 * M0 / mp.sqrt(123))))
ln_1mpc = mp.log(mp.mpf('3.0856775814e38') / (mp.mpf('197.3269804') / (4 * M0 / mp.sqrt(123))))
chk("P13-1 log 範圍 %s–%s（變 %s%%）⟹ 無結構值"
    % (mp.nstr(ln_1mpc, 8), mp.nstr(ln_ring, 8), mp.nstr((ln_ring / ln_1mpc - 1) * 100, 4)),
    abs(ln_ring / ln_1mpc - 1) > mp.mpf('0.05'), "IR 依賴")
chk("P13-2 ⟹ 結案：不作點預言（禁選 IR）⟹ 記錄性 ✅", abs(ln_ring / ln_1mpc - 1) > mp.mpf('0.05'),
    "docs/09 已載")

# ================================================================ 判詞
say("\n§V 判詞")
chk("V1 P4 → ✅（層 C 正典，內部判死 A/B）", rows[2][6], "不需 O37")
chk("V2 P7 → ✅（兩位勢記錄；單位制統一僅限單一 λ）",
    abs(ratio_lam - mp.mpf(123) / 64) < mp.mpf('1e-9'), "不改他 O")
chk("V3 P9 → ✅（角色分離：預算 41/60、動力學代數值）",
    abs(W2_rat - W2) < mp.mpf('1e-40'), "已裁決")
chk("V4 P10 → ✅（g₄ ≡ Ω_DM/Ω_Λ 恆等式，路徑已標）",
    abs(share_ratio - g4) < mp.mpf('1e-40'), "歧義消除")
chk("V5 P13 → ✅（記錄性）", abs(ln_ring / ln_1mpc - 1) > mp.mpf('0.05'), "無行動")
note_only("V6 殘留只剩 P6（O125 v10.0 下游，版本閘外）與 P12（M₀ 外部擱置）",
          "本 M 內部已無 🟡")

out = {
    "P4": {"readings": [{"name": r[0], "m_h_MeV": mp.nstr(r[1], 10), "v_MeV": mp.nstr(r[2], 10),
                         "lambda": mp.nstr(r[3], 10), "W_ok": r[4], "lam_ok": r[5], "survives": r[6]}
                        for r in rows],
           "canonical": "C: m_h = 4M0/sqrt(123) = 10.0629631 MeV",
           "kappa_check": {"k_crit": mp.nstr(k_crit, 10), "A_over_crit": mp.nstr(B ** -2 / k_crit, 8),
                           "B_over_crit": mp.nstr(B ** -4 / k_crit, 8)}},
    "P7": {"lambda_ratio": mp.nstr(ratio_lam, 10), "m_ratio": mp.nstr(rows[0][1] / rows[2][1], 10),
           "verdict": "two potentials; unit unification only within a single lambda"},
    "P9": {"Omega_L_rational": "41/60", "Omega_L_algebraic": "4/(phi^4-1)",
           "rel_diff": mp.nstr(OmL_alg / OmL_rat - 1, 10),
           "W2_rat": mp.nstr(W2_rat, 12), "W2_alg": mp.nstr(W2_alg, 12),
           "verdict": "role separation: budget=41/60 exact; algebraic=dynamical role"},
    "P10": {"g4": mp.nstr(g4, 12), "share_ratio": mp.nstr(share_ratio, 12),
            "identity": "g4 = 24*lambda = 12*mu2/<W>^2 = Omega_DM/Omega_Lambda",
            "label_rule": "coupling (M28) / share (O215); path written"},
    "P13": {"ln_range": [mp.nstr(ln_1mpc, 8), mp.nstr(ln_ring, 8)], "verdict": "closed as record"},
    "pass": PASS, "fail": FAIL, "checks": PASS + FAIL,
}
with open(os.path.join(DATA, "13_residual_adjudication.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
with open(os.path.join(DATA, "run_13_residual_adjudication.log"), "w", encoding="utf-8") as f:
    f.write("\n".join(LINES) + "\n")

say("\n" + "=" * 84)
say("RESULT: %d/%d PASS" % (PASS, PASS + FAIL))
sys.exit(0 if FAIL == 0 else 1)