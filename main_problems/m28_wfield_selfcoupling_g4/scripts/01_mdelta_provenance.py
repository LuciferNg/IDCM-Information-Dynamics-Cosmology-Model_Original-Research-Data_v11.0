#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M28 scripts/01 — R1：m_δW 出處審計 + 三層 λ 帳 + 採用約定裁定

問題（SESSION_START §二 R1）：核 m_δW = 13.9505 MeV 出處；寫死運動學約定。
本 script 只做「出處追溯 + 層級自洽檢定 + 裁定」，不引入任何新參數。

判準（跑前寫死，見 docs/01 §二）：
  P1  13.9505 可由 m = 2M₀√κ, κ = B⁻² = 1/16 精確復現          [預期 ✅]
  P2  κ_lat = 1/16 之結構地位：κ_crit = sin(π/88)/⟨W⟩ 比較      [預期 超臨界 13.73×]
  P3  兩包 (m, λ) 各自內部自洽：λ = m²/(8⟨φ⟩²)                  [預期 兩者皆 ✅]
  P4  只有一包之 λ 有結構推導（λ_C 由 μ²=Σγ_even−Σγ_odd 與 ⟨W⟩²=Ω_ΛΣγ 強迫）
                                                               [預期 λ_C ✅ / λ_A 🔴]
  P5  裁定：採用 ⟨φ⟩ = M₀ 之能量層 C ⟹ m_h = 4M₀/√123
  P6  下游衝擊：h → φ_kφ_k 通道數（m_h = M₀/2 → 3；m_h = 4M₀/√123 → 2）
輸出：data/01_mdelta_provenance.json ／ data/run_01_mdelta_provenance.log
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


phi = (1 + mp.sqrt(5)) / 2
B = 4                                   # = φ³ − φ⁻³（MERA 分支因子，O34）
M0 = mp.mpf('27.900915')                # O38 權威值
W2_C = mp.mpf(123) / 2                  # 能量層 C
W2_B = mp.mpf(41) / 60                  # 場值層 B（Ω_Λ）
lamC = F(2, 123)
lamB = (phi ** 4 - 1) / 4
lamA = F(1, 32)
g4 = 24 * lamC
g4_mp = mp.mpf(g4.numerator) / g4.denominator

say("=" * 82)
say("M28 scripts/01 — R1：m_δW 出處審計與層級裁定")
say("=" * 82)

# ------------------------------------------------------------ §A 出處追溯
say("\n§A 13.9505 MeV 之出處鏈（O37 §4c.3 / scripts/08）")
chk("P1a B = φ³ − φ⁻³ = 4（MERA 分支因子，O34）",
    abs(phi ** 3 - phi ** -3 - B) < mp.mpf('1e-40'), "B = %s" % mp.nstr(phi ** 3 - phi ** -3, 20))
kappa_lat = mp.mpf(1) / B ** 2
chk("P1b κ_lat = B⁻² = 1/16", abs(kappa_lat - mp.mpf('0.0625')) < mp.mpf('1e-50'), "κ_lat = 0.0625")
mh_A = 2 * M0 * mp.sqrt(kappa_lat)
chk("P1c m_δW[A] = 2M₀√κ_lat = 2M₀·(1/4) = M₀/2 = 13.9504575 MeV（值可復現）",
    abs(mh_A - M0 / 2) < mp.mpf('1e-40'), "%s MeV" % mp.nstr(mh_A, 12))
chk("P1d 語料值 13.9505 與 M₀/2 一致（1e−4 級）", abs(mh_A - mp.mpf('13.9505')) < mp.mpf('1e-4'),
    "|13.9504575 − 13.9505| = %s" % mp.nstr(abs(mh_A - mp.mpf('13.9505')), 3))

say("\n§B κ_lat = B⁻² 之結構地位（O37 SESSION_START κ 裁決 + O81 §10.2）")
k_crit = mp.sin(mp.pi / 88) / mp.sqrt(W2_C)
chk("P2a κ_crit = ω₁/(2⟨W⟩) = sin(π/88)/⟨W⟩ = 0.0045513202（微擾穩定上界）",
    abs(k_crit - mp.mpf('0.004551320178')) < mp.mpf('1e-12'), "%s" % mp.nstr(k_crit, 12))
chk("P2b κ_lat/κ_crit = 13.7323 ⟹ 超臨界（φ_n 有效頻率轉虛，理論無下界）",
    abs(kappa_lat / k_crit - mp.mpf('13.732279')) < mp.mpf('1e-5'),
    "%s×" % mp.nstr(kappa_lat / k_crit, 8))
note_only("P2c κ_lat 為【晶格制】耦合（a=1 單位），非物理位勢之 λ（量綱/層不同）",
          "O37 SESSION_START §問題1：κ_eff²=M₀（MeV 制）vs κ_lat=1/16（晶格制）")
chk("P2d 若改 B⁻⁴ = 1/256 則亞臨界 0.858×，但無獨立導出來源（O37 原文）",
    abs((mp.mpf(1) / 256) / k_crit - mp.mpf('0.85826746')) < mp.mpf('1e-8'),
    "%s×" % mp.nstr((mp.mpf(1) / 256) / k_crit, 8))

say("\n§C 兩包 (m_h, λ) 之內部自洽：λ = m²/(8⟨φ⟩²)（由 g₄ = 3m²/⟨φ⟩² 與 λ = g₄/24）")
note_only("C0 代數：λ = g₄/24 = 3m²/(24⟨φ⟩²) = m²/(8⟨φ⟩²)", "恆等（由 g₄ = 3m²/⟨φ⟩²）")
lam_from_mA = (M0 / 2) ** 2 / (8 * M0 ** 2)
chk("P3a 包 A：(m = M₀/2) ⟹ λ = 1/32 = κ/2（自洽）",
    abs(lam_from_mA - mp.mpf(1) / 32) < mp.mpf('1e-45'), "%s" % mp.nstr(lam_from_mA, 20))
mh_C = 4 * M0 / mp.sqrt(123)
lam_from_mC = mh_C ** 2 / (8 * M0 ** 2)
chk("P3b 包 C：(m = 4M₀/√123) ⟹ λ = 2/123（自洽）",
    abs(lam_from_mC - mp.mpf(2) / 123) < mp.mpf('1e-45'), "%s" % mp.nstr(lam_from_mC, 20))
chk("P3c 兩包之 m 比 = √123/8 = 1.3863170633（同一 ⟨φ⟩=M₀，不同 λ ⟹ 不同物理）",
    abs(mh_A / mh_C - mp.sqrt(123) / 8) < mp.mpf('1e-40'),
    "%s" % mp.nstr(mh_A / mh_C, 16))

say("\n§D 唯一性：哪個 λ 有結構推導？")
gam = [4 * mp.sin(mp.pi * k / 88) ** 2 for k in range(1, 45)]
S_even = sum(gam[k] for k in range(44) if (k + 1) % 2 == 0)
S_odd = sum(gam[k] for k in range(44) if (k + 1) % 2 == 1)
chk("P4a μ² = Σγ_even − Σγ_odd = 46 − 44 = 2（譜恆等式，精確）",
    abs((S_even - S_odd) - 2) < mp.mpf('1e-45'), "%s" % mp.nstr(S_even - S_odd, 20))
chk("P4b ⟨W⟩² = Ω_ΛΣγ = (41/60)·90 = 123/2（能量預算，精確）",
    F(41, 60) * 90 == F(123, 2), "41/60 × 90 = %s" % (F(41, 60) * 90))
chk("P4c λ_C = μ²/(2⟨W⟩²) = 2/123 由 P4a+P4b 強迫（零自由度）",
    lamC == F(2) / (2 * F(123, 2)), "λ_C = %s" % lamC)
note_only("P4d λ_A = κ/2 = 1/32 之 κ = B⁻² 無獨立推導（O37 原文「無獨立導出來源」族）",
          "κ ∈ {B⁻², B⁻⁴} 未裁定；B⁻² 另超臨界 13.73×")
chk("P4e 裁定：λ_C 為結構層 ⟹ m_h = 4M₀/√123 = 10.0629631340 MeV（採用）",
    abs(mh_C - mp.mpf('10.0629631339748326')) < mp.mpf('1e-13'), "%s MeV" % mp.nstr(mh_C, 14))
note_only("P4f 13.9505 MeV 降為【替代約定】（層 A：κ_lat=B⁻²，超臨界＋未裁定）",
          "保留作對照，不作本 M 主值")

say("\n§E 不變量（與層無關，散射指紋之真正承載）")
chk("P5a g₄ = 24λ_C = 16/41 精確（能量層）", g4 == F(16, 41), "%s" % g4)
chk("P5b g₄/m_h² = 3/⟨φ⟩² = 3/M₀²（層無關恆等）",
    abs(g4_mp / mh_C ** 2 - 3 / M0 ** 2) < mp.mpf('1e-40'),
    "%s" % mp.nstr(g4_mp / mh_C ** 2, 22))
chk("P5c g₃²/m_h² = 3g₄ = 48/41（層無關恆等）",
    abs((g4_mp * M0) ** 2 / mh_C ** 2 - 3 * g4_mp) < mp.mpf('1e-40'),
    "%s" % mp.nstr((g4_mp * M0) ** 2 / mh_C ** 2, 22))
note_only("P5d 閾值振幅 M_thr = 4g₄ = 64/41（層無關；見 scripts/02）", "64/41 = 1.5609756")

say("\n§F 下游衝擊（只記錄，不寫入他 O：版本閘 v11↛v10）")
def n_channels(mh):
    return sum(1 for k in range(1, 45) if 2 * M0 * 2 * mp.sin(mp.pi * k / 88) < mh)

nA = n_channels(mh_A)
nC = n_channels(mh_C)
chk("P6a m_h = M₀/2 ⟹ h → φ_kφ_k 開通 k = 1,2,3（O125 §5.2 之 3）", nA == 3, "n = %d" % nA)
chk("P6b m_h = 4M₀/√123 ⟹ 只 k = 1,2（n = 2）⟹ 「3 = N_gen」🟡 候選失去載體",
    nC == 2, "n = %d" % nC)
chk("P6c 邊界模：k = 2 臨界 m_h = 4M₀sin(2π/88) = 7.9508 MeV < 10.063",
    2 * 2 * M0 * mp.sin(2 * mp.pi / 88) < mh_C,
    "2m_2 = %s MeV" % mp.nstr(4 * M0 * mp.sin(2 * mp.pi / 88), 8))
chk("P6d k = 3 臨界 m_h = 4M₀sin(3π/88) = 11.9296 MeV > 10.063 ⟹ 關閉",
    4 * M0 * mp.sin(3 * mp.pi / 88) > mh_C,
    "4M₀sin(3π/88) = %s MeV" % mp.nstr(4 * M0 * mp.sin(3 * mp.pi / 88), 8))

out = {
    "R1_verdict": {
        "13.9505_MeV_provenance": "O37 §4c.3 / scripts/08: m = 2 M0 sqrt(kappa_lat), kappa_lat = B^-2 = 1/16 (lattice units a=1)",
        "status": "alternate convention only; lambda_A = 1/32 has no independent derivation and kappa_lat is 13.73x supercritical",
        "adopted": "lambda_C = 2/123 (structural: mu2 = Sum gamma_even - Sum gamma_odd = 2; <W>^2 = Omega_L*Sum gamma = 123/2)",
        "adopted_mh_MeV": mp.nstr(mh_C, 16),
        "alternate_mh_MeV": mp.nstr(mh_A, 12),
        "layer_ratio": mp.nstr(mh_A / mh_C, 16),
        "physical_VEV": "M0 = 27.900915 MeV (a = M0/sqrt(61.5) = 3.5577947354 MeV)",
    },
    "invariants": {
        "g4": "16/41",
        "g3_over_phi": "(16/41) M0",
        "g3sq_over_m2": "3 g4 = 48/41",
        "g4_over_m2": "3/M0^2",
        "lambda_from_m": "lambda = m^2/(8 <phi>^2)",
    },
    "downstream": {
        "O125_tree_table": "uses m_h = 13.9505 -> numbers shift with adopted m_h; O125 own session must re-verify (v11 no-push-to-v10)",
        "O125_channel_count": {"mh_A": nA, "mh_C": nC,
                               "note": "3 = N_gen candidate loses its carrier under adopted m_h"},
    },
    "pass": PASS,
    "fail": FAIL,
    "checks": PASS + FAIL,
    "verdict": "R1 %d/%d" % (PASS, PASS + FAIL),
}

with open(os.path.join(DATA, "01_mdelta_provenance.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
with open(os.path.join(DATA, "run_01_mdelta_provenance.log"), "w", encoding="utf-8") as f:
    f.write("\n".join(LINES) + "\n")

say("\n" + "=" * 82)
say("RESULT: %d/%d PASS" % (PASS, PASS + FAIL))
sys.exit(0 if FAIL == 0 else 1)
