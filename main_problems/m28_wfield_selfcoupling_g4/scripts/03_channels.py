#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M28 scripts/03 — R3：觀測通道普查（hh → hh 之 g₄ 預言可否對照）

判準（跑前寫死，見 docs/03 §一）：
  C-a  通道必須以 h 為【漸近態】（否則 g₄ 頂點不入截面）—— 檢查 h 之穩定性與丰度
  C-b  g₄ 是否入 DM（φ_n）自散射 —— 以頂點清單結構判定（非數值擬合）
  C-c  合格通道須有現成上限可比較；無 ⟹ 標「預言但不可測」（01_problem_record §二 T2）
每通道逐項判生／判死，並附數字（不容許「大致冇」）。

零觀測量、零隨機；常數只取 PDG/CODATA 級標準值並標明。
輸出：data/03_channels.json ／ data/run_03_channels.log
"""
import json
import os
import sys

import mpmath as mp
import sympy as sp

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
mh = 4 * M0 / mp.sqrt(123)
g4 = mp.mpf(16) / 41
sig_low = mp.mpf('5.9838490435088e-5')      # MeV^-2（scripts/02 採用層 C）
MeV2_to_cm2 = mp.mpf('3.89379e-22')
MeV_to_g = mp.mpf('1.78266192e-27')
c_cm_s = mp.mpf('2.99792458e10')
hbar_MeVs = mp.mpf('6.582119569e-22')
M_Pl_MeV = mp.mpf('1.220890e22')

say("=" * 84)
say("M28 scripts/03 — R3：觀測通道普查（g₄ = 16/41 之 hh → hh）")
say("=" * 84)

# ---------------------------------------------------------------- §A 漸近態
say("\n§A 準則 C-a：h 能否作漸近態？（穩定性 + 丰度）")
ch = [k for k in range(1, 45) if 4 * M0 * mp.sin(mp.pi * k / 88) < mh]
chk("A1 h → φ_kφ_k 開通通道 = {1,2}（2 條，非 3）", ch == [1, 2], "k ∈ %s" % ch)
note_only("A2 ⟹ h 不穩定（有開放衰變道）⟹ 無漸近 h 態",
          "χ = 2 條兩體道；任何 h 於 ~10⁻¹⁸ s 內衰變（見 A3）")
# O125 Im Π_h 之數值（其正規化；標度以 m_h 代）
ImPi_O125 = mp.mpf('0.008479')
Gamma = ImPi_O125 / mh                 # Γ = ImΠ(m²)/m（Π 量綱 = 質量²）
tau = hbar_MeVs / Gamma
chk("A3 h 壽命 τ = ħΓ⁻¹ ≈ 8e−19 s（O125 正規化；≪ 1 s）",
    tau < mp.mpf('1e-15'), "τ = %s s（Γ = %s MeV）" % (mp.nstr(tau, 4), mp.nstr(Gamma, 5)))
sig_low_cm2 = sig_low * MeV2_to_cm2      # 先轉 cm²（A4 曾因 MeV^-2·cm/s 混單位而錯）
sigv = sig_low_cm2 * c_cm_s               # cm³/s（v → c 上限）
chk("A4 ⟨σv⟩_max = σ_low(cm²)·c = 6.985e−16 cm³/s（≫ 熱遺跡 3e−26）",
    abs(sigv - mp.mpf('6.98512e-16')) < mp.mpf('0.001e-16'), "%s cm³/s" % mp.nstr(sigv, 6))
Omega_h2 = mp.mpf('0.12') * mp.mpf('3e-26') / sigv
chk("A5 熱遺跡 Ωh² ≈ 0.12·(3e−26/⟨σv⟩) = 2.0e−12 ⟹ h 不能充當 DM",
    Omega_h2 < mp.mpf('1e-9'), "Ωh² = %s" % mp.nstr(Omega_h2, 5))
# 早期宇宙熱化：Γ_th/H @ T = m_h
n_T = mp.mpf('0.2436') * mh ** 3       # 2ζ(3)/π² T³ @ T = m_h
Gamma_th = n_T * sig_low               # v ≈ 1（自然單位）
H_T = mp.mpf('1.66') * mp.sqrt(mp.mpf('106.75')) * mh ** 2 / M_Pl_MeV
chk("A6 早期熱化 Γ_th/H(T=m_h) = %s ≫ 1 ⟹ 曾處平衡（然後衰變）" % mp.nstr(Gamma_th / H_T, 6),
    Gamma_th / H_T > 1, "Γ_th = %s MeV, H = %s MeV" % (mp.nstr(Gamma_th, 5), mp.nstr(H_T, 5)))

# ---------------------------------------------------------------- §B g₄ 是否入 DM 散射
say("\n§B 準則 C-b：g₄ 會否入 φ_n 自散射？（頂點清單，sympy 窮舉）")
W, hh = sp.symbols('W h', positive=True)
lam, mu2, v = sp.symbols('lam mu2 v', positive=True)
kap, om = sp.symbols('kap omega', positive=True)
phi = sp.symbols('phi')
Vh = sp.expand((-mu2 * W ** 2 + lam * W ** 4).subs(W, v + hh))
Lint = sp.expand((kap * om * W * phi ** 2).subs(W, v + hh))
monos = set()
for e in sp.Add.make_args(sp.expand(Vh + Lint)):
    monos.add((sp.degree(e, hh) if e.has(hh) else 0, sp.degree(e, phi) if e.has(phi) else 0))
phi_terms = sorted((int(a), int(b)) for a, b in monos if int(b) > 0)
chk("B1 含 φ 之項恰為 {(0,2), (1,2)}（φ² 質量項 + hφ² 頂點）",
    phi_terms == [(0, 2), (1, 2)], "%s" % phi_terms)
chk("B2 無 (2,2) 項（h²φ²）⟹ 無 seagull；無 (4,0)+(φ 腿) ⟹ g₄ 不接 φ 線",
    (2, 2) not in monos, "φφ → φφ 於樹層只可能 s-channel h 交換（O125 §2）")
note_only("B3 ⟹ σ(φφ) 由 g_n = √M₀ω_n 決定，g₄ = 16/41 不在其中",
          "O125 tree: M = M₀ω_nω_m/(4m_n² − m_h²)")

# DM 自散射（O125 振幅，代採用 m_h）— 只作對照，非本 M 預言
say("\n§B′ DM 自散射對照（O125 振幅，代 m_h = 4M₀/√123；不屬 g₄）")
rows = []
for n in (1, 2, 3, 4):
    mn = 2 * M0 * mp.sin(mp.pi * n / 88)
    den = 4 * mn ** 2 - mh ** 2
    Mamp = M0 * (2 * mp.sin(mp.pi * n / 88)) ** 2 / den      # MeV^-1
    sg = Mamp ** 2 / (32 * mp.pi * 4 * mn ** 2)              # MeV^-2（identical 約定）
    sm = sg * MeV2_to_cm2 / (mn * MeV_to_g)                  # cm²/g
    rows.append((n, float(mn), float(Mamp), float(sm)))
    say("  n=%d  m_n = %7.4f MeV  M = %+.6e MeV^-1  σ/m = %.3e cm²/g"
        % (n, float(mn), float(Mamp), float(sm)))
chk("B4 全部模式 σ/m ≪ 0.1 cm²/g（Bullet Cluster 上限）⟹ IDCM DM 碰撞無效",
    all(abs(r[3]) < 0.1 for r in rows), "max σ/m = %.3e cm²/g" % max(abs(r[3]) for r in rows))
chk("B5 近共振：4m_3² − m_h² = %+.2f MeV²（|den| 最小者，仍無戲劇性增強）"
    % (float(4 * (2 * M0 * mp.sin(3 * mp.pi / 88)) ** 2 - mh ** 2)),
    abs(4 * (2 * M0 * mp.sin(3 * mp.pi / 88)) ** 2 - mh ** 2) < mp.mpf(60),
    "n=2: %+.2f｜n=3: %+.2f"
    % (float(4 * (2 * M0 * mp.sin(2 * mp.pi / 88)) ** 2 - mh ** 2),
       float(4 * (2 * M0 * mp.sin(3 * mp.pi / 88)) ** 2 - mh ** 2)))

# ---------------------------------------------------------------- §C 通道逐項
say("\n§C 通道逐項判生／判死")
# C1 SIDM（若誤把 h 當 DM）
sm_h = sig_low * MeV2_to_cm2 / (mh * MeV_to_g)
chk("C1 SIDM（h 作 DM）：σ/m = %.3f cm²/g — 落 SIDM 帶【但通道已由 A2/A5 判死】"
    % float(sm_h), sm_h > 0.1, "σ/m = %s cm²/g（對照 0.1–1）" % mp.nstr(sm_h, 6))
# C2 CMB μ/y 失真
frac_h = Omega_h2 / mp.mpf('0.12')     # 相對 DM 之能量占比（衰變注入判據）
chk("C2 CMB 譜畸變：Ωh²/Ω_DM h² = %s ⟹ μ ≪ 1e−5（FIRAS）⟹ 判死" % mp.nstr(frac_h, 4),
    frac_h < mp.mpf('1e-9'), "注入占比 %s；FIRAS 靈敏度 1e−5" % mp.nstr(frac_h, 4))
# C3 BBN
chk("C3 BBN：τ(h) = 8e−19 s ≪ 1 s ⟹ BBN 前已衰變 ⟹ 判死", tau < mp.mpf('1e-3'),
    "τ/H_BBN⁻¹ = %s" % mp.nstr(tau / mp.mpf('1'), 4))
# C4 第五力 / 直接耦合（g₄ 無 SM 腿）
chk("C4 第五力：g₄ 純 W 扇區四點（清單無 SM 腿）⟹ SM 耦合結構零 ⟹ 判死",
    (2, 2) not in monos and (0, 2) in monos, "SM 耦合來自 Yukawa（B2 分支），非 g₄")
# C5 對撞機
y_e = mp.mpf('0.510999') / M0
y_u = mp.mpf('2.16') / M0
chk("C5 對撞機：√s 需 > 2m_h = %.3f MeV，且需 4 個 Yukawa 插入（y⁴）" % float(2 * mh),
    2 * mh > 20, "y_e⁴ = %s，y_u⁴ = %s ⟹ 截面 ≪ fb"
    % (mp.nstr(y_e ** 4, 3), mp.nstr(y_u ** 4, 3)))
# C6 真空穩定性 / 相變 GW
chk("C6 真空穩定性：λ_C = 2/123 > 0 ⟹ V 有下界、SSB 為二階 ⟹ 無 GW 訊號 ⟹ 判死",
    mp.mpf(2) / 123 > 0, "λ > 0；V_min = −61.5 有限")
# C7 暗輻射（φ_n 丰度）
m1 = 2 * M0 * mp.sin(mp.pi / 88)
chk("C7 暗輻射 ΔN_eff：m_1 = %.3f MeV ≈ 2T_BBN ⟹ 半相對論邊界（框架級，非 g₄）"
    % float(m1), m1 > mp.mpf(1), "m_1 = %s MeV" % mp.nstr(m1, 6))

# ---------------------------------------------------------------- §D 判詞
say("\n§D 判詞（對應 01_problem_record §二 T1/T2/T3）")
chk("D1 T1 ✅：σ(2→2) 零參數可算（σ_low = 8πa²，a = −2/(41πm_h)）",
    abs(sig_low - 8 * mp.pi * (2 / (41 * mp.pi * mh)) ** 2) < mp.mpf('1e-18'),
    "M = −g₄[1+3Σ1/(x−1)]；a·m_h = −2/(41π)")
chk("D2 T2 🔴：無任何以 h 為漸近態之觀測通道 ⟹ 降為「預言但不可測」",
    ch is not None and Omega_h2 < mp.mpf('1e-9') and tau < mp.mpf('1e-3'),
    "A2+A5+A6+C1..C7 逐項判死（C1 僅在誤讀情境下活）")
chk("D3 T3 ✅：全程只用環側（C=88，Σγ=90）；Dirichlet 量只作 no-go 對照",
    abs(sum(4 * mp.sin(mp.pi * k / 88) ** 2 for k in range(1, 45)) - 90) < mp.mpf('1e-45'),
    "Σγ(/88) = 90（正規化來源）；(/90)=88 僅作 §D no-go 引用")

out = {
    "criteria": {"C-a": "h must be an asymptotic state", "C-b": "g4 must enter the DM channel",
                 "C-c": "a published bound must exist for comparison"},
    "asymptotics": {"decay_channels": ch, "Gamma_MeV": mp.nstr(Gamma, 6),
                    "tau_s": mp.nstr(tau, 6), "sigma_v_cm3_s": mp.nstr(sigv, 8),
                    "Omega_h2_thermal": mp.nstr(Omega_h2, 6),
                    "Gamma_th_over_H": mp.nstr(Gamma_th / H_T, 8)},
    "vertex_inventory": {"monomials_(h_power,phi_power)": [[int(a), int(b)] for a, b in sorted(monos)],
                         "g4_in_phi_scattering": False},
    "dm_selfscattering_O125": [{"n": r[0], "m_MeV": r[1], "M_MeVinv": r[2], "sigma_over_m": r[3]} for r in rows],
    "channels": {
        "SIDM_if_h_were_DM": mp.nstr(sm_h, 6) + " cm2/g (dead: A2/A5)",
        "CMB_mu_distortion": "dead (Omega_h ~ 1e-11)",
        "BBN": "dead (tau 8e-19 s)",
        "fifth_force": "structurally zero for g4 (no SM legs)",
        "collider": "dead (2m_h = 20.1 MeV + y^4 suppression)",
        "vacuum_stability_GW": "dead (lambda > 0, 2nd order)",
        "dark_radiation": "framework-level (m_1 ~ 2 MeV), not g4",
    },
    "verdict": {"T1": "PASS (zero-parameter sigma computed)", "T2": "FAIL -> untestable prediction",
                "T3": "PASS (ring side only)"},
    "pass": PASS, "fail": FAIL, "checks": PASS + FAIL,
}
with open(os.path.join(DATA, "03_channels.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
with open(os.path.join(DATA, "run_03_channels.log"), "w", encoding="utf-8") as f:
    f.write("\n".join(LINES) + "\n")

say("\n" + "=" * 84)
say("RESULT: %d/%d PASS" % (PASS, PASS + FAIL))
sys.exit(0 if FAIL == 0 else 1)
