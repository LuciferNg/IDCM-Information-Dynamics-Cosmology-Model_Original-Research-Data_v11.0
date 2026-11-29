#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M28 scripts/00 — 重現閘（frozen）：上游全部常數 + 精確恆等式

判準全部跑前寫死於 SESSION_START §二/§三 與 01_problem_record §二/§三。
零觀測量、零隨機。N_trials = 0。

約定（本 script 只核，不改）：
  μ² = 2 = Σγ_even − Σγ_odd（/88 鏈，k = 1..44）
  ⟨W⟩² = Ω_Λ·Σγ = 61.5 = 123/2（能量預算層 C）
  λ_C = μ²/(2⟨W⟩²) = 2/123；g₄ = 24λ_C = 16/41
  M₀ = 27.900915 MeV（O38）
輸出：data/00_repro_gate.json ／ data/run_00_repro_gate.log
"""
import json
import os
import sys
from fractions import Fraction as F

import mpmath as mp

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


def chk(name, cond, detail=""):
    global PASS, FAIL
    if cond:
        PASS += 1
        say("  ✅ %-60s %s" % (name, detail))
    else:
        FAIL += 1
        say("  🔴 %-60s %s" % (name, detail))
    return bool(cond)


N = 44
C88 = 88
C90 = 90


def gam(n, C):
    return 4 * mp.sin(mp.pi * n / C) ** 2


say("=" * 80)
say("M28 scripts/00 — 重現閘：環側零參數 g₄ = 16/41（上游覆核）")
say("=" * 80)

# ------------------------------------------------------------------ §A 環鏈譜
say("\n§A 環鏈 /88 譜（γ_k = 4sin²(kπ/88)）")
g88 = [gam(k, C88) for k in range(1, N + 1)]
S88 = sum(g88)
chk("Σγ(/88, k=1..44) = 90 EXACT", abs(S88 - 90) < mp.mpf('1e-50'),
    "dev = %s" % mp.nstr(abs(S88 - 90), 5))
chk("γ_22 = 4sin²(π/4) = 2 EXACT（μ² 之來源）",
    abs(g88[21] - 2) < mp.mpf('1e-55'), "γ_22 = %s" % mp.nstr(g88[21], 20))
chk("γ_{44−k} + γ_k = 4（對徑配對）",
    all(abs(g88[43 - k] + g88[k - 1] - 4) < mp.mpf('1e-45') for k in range(1, 44)),
    "43/43")

# 奇偶分解 ⟹ μ²
S_even = sum(g88[k] for k in range(N) if (k + 1) % 2 == 0)
S_odd = sum(g88[k] for k in range(N) if (k + 1) % 2 == 1)
chk("Σγ_even = 46 EXACT", abs(S_even - 46) < mp.mpf('1e-50'),
    "= %s" % mp.nstr(S_even, 20))
chk("Σγ_odd = 44 EXACT", abs(S_odd - 44) < mp.mpf('1e-50'),
    "= %s" % mp.nstr(S_odd, 20))
chk("μ² = Σγ_even − Σγ_odd = 2 EXACT", abs((S_even - S_odd) - 2) < mp.mpf('1e-50'),
    "%s − %s = %s" % (mp.nstr(S_even, 10), mp.nstr(S_odd, 10), mp.nstr(S_even - S_odd, 10)))

# ------------------------------------------------------------------ §B 能量層
say("\n§B 能量預算層 C（λ_C = 2/123）")
Omega_L = F(41, 60)
W2 = Omega_L * 90                      # = ⟨W⟩²（能量層）
lamC = F(2) / (2 * W2)                 # μ²/(2⟨W⟩²), μ² = 2
g4 = 24 * lamC
chk("⟨W⟩² = Ω_Λ·Σγ = 41/60·90 = 123/2", W2 == F(123, 2), "= %s = %.10f" % (W2, float(W2)))
chk("⟨W⟩ = 7.8422（= √61.5）", abs(mp.sqrt(mp.mpf(123) / 2) - mp.mpf('7.84219357068')) < mp.mpf('1e-11'),
    "%s" % mp.nstr(mp.sqrt(mp.mpf(123) / 2), 14))
chk("λ_C = μ²/(2⟨W⟩²) = 2/123 EXACT", lamC == F(2, 123), "= %s" % lamC)
chk("g₄ = 24λ_C = 16/41 EXACT", g4 == F(16, 41), "= %s = %.16f" % (g4, float(g4)))
chk("1/λ_C = ⟨W⟩² = 61.5 EXACT", 1 / lamC == W2, "%s" % (1 / lamC))
chk("V_min = −μ⁴/(4λ_C) = −⟨W⟩² = −61.5（能量層自洽）",
    F(-(2 ** 2), 4 * F(2, 123) * 1) == -W2, "= %s" % float(-F(4, 1) / (4 * lamC)))
chk("★ g₄·⟨W⟩² = 24 EXACT（= 12μ²，由 λ = μ²/2⟨W⟩² 強迫）", g4 * W2 == 24,
    "%s × %s = %s" % (g4, W2, g4 * W2))

# ------------------------------------------------------------------ §C 三層 λ
say("\n§C 三層 λ 帳（禁搬字）")
phi = (1 + mp.sqrt(5)) / 2
lamB = (phi ** 4 - 1) / 4
lamA = F(1, 32)                        # κ/2, κ = 1/16 = B⁻²（O37 §4c.3 層）
chk("λ_B = (φ⁴−1)/4 = 1.4635254915624211362…",
    abs(lamB - mp.mpf('1.4635254915624211361534401257742285882902318848543')) < mp.mpf('1e-40'),
    "%s" % mp.nstr(lamB, 22))
chk("λ_A = κ/2 = 1/32（M₀ 標度層，κ = B⁻² = 1/16）", lamA == F(1, 32), "= %s = %.10f" % (lamA, float(lamA)))
chk("λ_B/λ_C = 123(φ⁴−1)/8 = 90.0068177310888998734…（≠ 90；Ω_Λ 兩值見 docs/05 §四）",
    abs(lamB / (mp.mpf(2) / 123) - mp.mpf('90.0068177310888998734365677351')) < mp.mpf('1e-20'),
    "%s" % mp.nstr(lamB / (mp.mpf(2) / 123), 20))
chk("24λ_B = 35.1246117974981（≠ 16/41；層不可互換）",
    abs(24 * lamB - mp.mpf('35.1246117974981072676825630189')) < mp.mpf('1e-26'),
    "%s" % mp.nstr(24 * lamB, 18))
chk("重標度不變量 μ²/λ = 2⟨W⟩²：2/(2/123) = 123 = 2×61.5",
    F(2) / lamC == 2 * W2, "%s" % (F(2) / lamC))

# ------------------------------------------------------------------ §D 雙鏈 no-go
say("\n§D 雙鏈 no-go（M14 §四十九，只核不重推）")
sols = [(k, n) for k in range(1, 45) for n in range(1, 45) if 45 * k == 44 * n]
chk("45k = 44n 於 1≤k,n≤44 無解（譜不相交）", sols == [], "解集 = %s" % sols)
chk("4 ∤ 90 ⟹ Dirichlet 鏈無 γ = 2（四分一週期模不存在）", 90 % 4 != 0, "90 mod 4 = 2")
g90 = [gam(n, C90) for n in range(1, N + 1)]
chk("Σγ(/90) = 88 EXACT（角色互換）", abs(sum(g90) - 88) < mp.mpf('1e-50'),
    "%s" % mp.nstr(sum(g90), 20))
chk("γ_22(/90) = 1.9302010065949980567…（≠ 2）",
    abs(g90[21] - mp.mpf('1.9302010065949980567')) < mp.mpf('1e-16'),
    "%s" % mp.nstr(g90[21], 20))

# ------------------------------------------------------------------ §E 標度錨
say("\n§E 標度錨（M₀ 與 m_h 之出處）")
E_kchain_eV = mp.mpf('4.060265e-3')
M0_formula = E_kchain_eV * phi ** (mp.mpf(47) + mp.mpf(37) / 528) * mp.mpf('1e-6')
M0 = mp.mpf('27.900915')                 # 語料權威值（O38，6 dp）
chk("M₀ = E_kchain·φ^(47+37/528) 復現 27.900915 MeV（O38）",
    abs(M0_formula - M0) < mp.mpf('1e-5'), "%s MeV（公式）vs %s（權威）"
    % (mp.nstr(M0_formula, 10), mp.nstr(M0, 10)))
Vpp = 4 * mp.mpf(2)                     # V''(⟨W⟩) = 4μ²
chk("V''(⟨W⟩) = 4μ² = 8（dimensionless 場單位）", abs(Vpp - 8) < mp.mpf('1e-40'), "V'' = 8")
a_scale = M0 / mp.sqrt(mp.mpf(123) / 2)  # ⟨W⟩_phys = M₀ 之標度變換（O39）
chk("標度變換 a = M₀/√61.5 = 3.5577947354 Mev（⟨W⟩_phys = M₀）",
    abs(a_scale - mp.mpf('3.5577947354319182')) < mp.mpf('1e-15'), "%s MeV" % mp.nstr(a_scale, 14))
mh_C = mp.sqrt(Vpp) * a_scale
chk("m_h[C] = √8·a = 4M₀/√123 = 10.0629631340 MeV",
    abs(mh_C - mp.mpf('10.0629631339748326')) < mp.mpf('1e-14'), "%s MeV" % mp.nstr(mh_C, 14))
mh_A = M0 / 2
chk("m_δW[A] = 2M₀√κ = M₀/2 = 13.9504575 MeV（O37 §4c.3）",
    abs(mh_A - mp.mpf('13.9504575')) < mp.mpf('1e-7'), "%s MeV" % mp.nstr(mh_A, 12))
chk("★ 兩層比 = √123/8 = 1.3863170633（≠ 1 ⟹ 非同一物理量）",
    abs(mh_A / mh_C - mp.sqrt(mp.mpf(123)) / 8) < mp.mpf('1e-15'),
    "%s" % mp.nstr(mh_A / mh_C, 14))
k_crit = mp.sin(mp.pi / 88) / mp.sqrt(mp.mpf(123) / 2)
chk("κ_crit = sin(π/88)/⟨W⟩ = 0.00455132（O81 §10.2）",
    abs(k_crit - mp.mpf('0.00455132')) < mp.mpf('1e-8'), "%s" % mp.nstr(k_crit, 10))
chk("κ_lat = 1/16 超臨界 13.73×（O37 §4c.3 之值）",
    abs(mp.mpf(1) / 16 / k_crit - mp.mpf('13.7323')) < mp.mpf('1e-3'),
    "%s" % mp.nstr(mp.mpf(1) / 16 / k_crit, 8))

# ------------------------------------------------------------------ §F 核心恆等式
say("\n§F 散射指紋恆等式（本 M 之核心）")
g3 = g4 * M0                            # g₃ = g₄⟨φ⟩
chk("g₃ = g₄⟨φ⟩ = (16/41)·M₀", abs(g3 - (mp.mpf(16) / 41) * M0) < mp.mpf('1e-20'),
    "%s MeV" % mp.nstr(g3, 12))
chk("★ g₃²/m_h² = 3g₄ = 48/41 EXACT（minimisation 強迫）",
    abs(g3 ** 2 / mh_C ** 2 - (mp.mpf(48) / 41)) < mp.mpf('1e-40'),
    "%s" % mp.nstr(g3 ** 2 / mh_C ** 2, 20))
g4_mp = mp.mpf(g4.numerator) / g4.denominator
chk("★ g₄/m_h² = 3/⟨φ⟩² = 3/M₀²（標度不變量）",
    abs(g4_mp / mh_C ** 2 - 3 / M0 ** 2) < mp.mpf('1e-40'),
    "g₄/m² = %s vs 3/M₀² = %s" % (mp.nstr(g4_mp / mh_C ** 2, 20), mp.nstr(3 / M0 ** 2, 20)))
chk("★ g₄ = 3m_h²/⟨φ⟩² ⟹ 16/41 = 3·(16/123) 代數恆等",
    abs(3 * mh_C ** 2 / M0 ** 2 - g4_mp) < mp.mpf('1e-40'),
    "%s" % mp.nstr(3 * mh_C ** 2 / M0 ** 2, 20))

out = {
    "conventions": {
        "chain": "/88 ring, k=1..44, gamma=4sin^2(k pi/88), Sigma gamma=90",
        "mu2": "2 = Sigma gamma_even - Sigma gamma_odd",
        "W2": "123/2 = Omega_L * Sigma gamma (energy-budget layer C)",
        "lambda_C": "2/123",
        "g4": "24 lambda_C = 16/41",
        "M0_MeV": mp.nstr(M0, 12),
        "field_scale_a_MeV": mp.nstr(a_scale, 14),
        "m_h_C_MeV": mp.nstr(mh_C, 14),
        "m_h_A_MeV": mp.nstr(mh_A, 12),
        "layer_ratio_A_over_C": mp.nstr(mh_A / mh_C, 14),
    },
    "spectrum": {"sum88": mp.nstr(S88, 20), "sum90": mp.nstr(sum(g90), 20),
                 "gamma22_88": mp.nstr(g88[21], 20), "gamma22_90": mp.nstr(g90[21], 20),
                 "sum_even": mp.nstr(S_even, 20), "sum_odd": mp.nstr(S_odd, 20)},
    "lambda_layers": {"lambda_C": "2/123 = 0.0162601626",
                      "lambda_B": mp.nstr(lamB, 22),
                      "lambda_A": "1/32 = 0.03125",
                      "lambdaB_over_lambdaC": mp.nstr(lamB / (mp.mpf(2) / 123), 18)},
    "dual_chain_nogo": {"solutions_1_44": 0, "4_divides_90": False},
    "identity_fingerprint": {
        "g4_W2": "24 (exact)",
        "g3sq_over_m2": "3 g4 = 48/41 (exact)",
        "g4_over_m2": "3/M0^2 (exact)",
        "g4_equals_3m2_over_phi2": "16/41 = 3*(16/123)",
    },
    "pass": PASS,
    "fail": FAIL,
    "verdict": "重現閘 %d/%d" % (PASS, PASS + FAIL),
    "checks": PASS + FAIL,
}

with open(os.path.join(DATA, "00_repro_gate.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
with open(os.path.join(DATA, "run_00_repro_gate.log"), "w", encoding="utf-8") as f:
    f.write("\n".join(LINES) + "\n")

say("\n" + "=" * 80)
say("RESULT: %d/%d PASS" % (PASS, PASS + FAIL))
sys.exit(0 if FAIL == 0 else 1)
