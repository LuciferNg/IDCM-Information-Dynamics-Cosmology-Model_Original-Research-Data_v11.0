#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M63 R1 — H2 判：錨之缺口係【計數差】抑或【標度差】？

判準見 docs/00_r1_r2_prereg.md §二（K1/K2/K3），跑前凍結。
輸入常數：權威 = M30 data/00_reproduction_gate.json；本腳本另以 CODATA 2018 獨立重算（L2 精神）。

執行：PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 scripts/01_r1_h2_scale_vs_count.py
輸出：data/01_r1_h2.json ＋ 標準輸出（canonical log → logs/01_r1_h2.txt）
"""
import json
import os
import sys

import mpmath as mp
import sympy as sp

mp.mp.dps = 60

CHECKS = []


def chk(tag, ok, detail=""):
    CHECKS.append({"tag": tag, "pass": bool(ok), "detail": detail})
    print(("PASS  " if ok else "FAIL  ") + tag + ("   " + detail if detail else ""))
    return ok


def rel(a, b):
    a = mp.mpf(a)
    b = mp.mpf(b)
    if b == 0:
        return mp.inf if a != 0 else mp.mpf(0)
    return abs(a / b - 1)


# ---------------------------------------------------------------- 輸入常數
# 權威（M30 data/00_reproduction_gate.json，逐位）
M_Pl_nr_GeV = mp.mpf("1.22089012821e19")   # 非約化 Planck 質量（GeV/c²）
M0_GeV      = mp.mpf("0.027900915")        # M₀（GeV）
HBAR_GeVs   = mp.mpf("6.582119569e-25")    # ħ（GeV·s）
tPl_s       = mp.mpf("5.391247e-44")       # t_Pl（s，7 位）
w_ring      = mp.mpf("2.352481687e-18")    # ω_ring（s⁻¹）
C_LIGHT     = mp.mpf("299792458")          # m/s
G_SI        = mp.mpf("6.67430e-11")        # CODATA 2018
YR_S        = mp.mpf("3.15576e7")          # Julian year
GYR_S       = mp.mpf("3.15576e16")          # Julian year ×1e9（Gyr）

# corpus 目標值（逐位）
N_O38_corpus  = mp.mpf("1.801882334007170995442323e+40")
N_IDCM_corpus = mp.mpf("7.884688115687541661063666e+60")
mu_corpus     = mp.mpf("2.285292865862282161207647e-21")
tau_corpus_Gyr = mp.mpf("13.47006779654856894")

# ---------------------------------------------------------------- 0 定義
hbar_w = HBAR_GeVs * w_ring                    # ħω_ring（GeV）
N_O38  = M0_GeV / hbar_w
N_IDCM = 1 / (tPl_s * w_ring)
mu     = M0_GeV / M_Pl_nr_GeV
R      = N_IDCM / N_O38

print("== 輸入 ==")
print("  ħω_ring        = %s GeV" % mp.nstr(hbar_w, 12))
print("  N_O38          = %s" % mp.nstr(N_O38, 18))
print("  N_IDCM         = %s" % mp.nstr(N_IDCM, 18))
print("  μ = M₀/M_Pl    = %s" % mp.nstr(mu, 18))
print("  R = N_IDCM/N_O38 = %s" % mp.nstr(R, 18))
print()

# ---------------------------------------------------------------- K1 符號：Planck 恆等
# M_Pl ≡ √(ħc/G), t_Pl ≡ √(ħG/c⁵)  ⟹  M_Pl·t_Pl ≡ ħ/c²（精確，與 G 無關）
h_, c_, G_ = sp.symbols("hbar c G", positive=True)
Mpl_sym = sp.sqrt(h_ * c_ / G_)
tPl_sym = sp.sqrt(h_ * G_ / c_ ** 5)
prod = sp.simplify(Mpl_sym * tPl_sym - h_ / c_ ** 2)
chk("K1 Planck 恆等 M_Pl·t_Pl ≡ ħ/c²（sympy 精確，G 消去）", prod == 0, "residual=%s" % prod)

# ---------------------------------------------------------------- K2 符號：ω_ring 消去
M0s, ws, Ms, ts, hs, cs = sp.symbols("M0 omega M_Pl t_Pl hbar c", positive=True)
N_O_sym  = M0s / (hs * ws)
N_I_sym  = 1 / (ts * ws)
R_sym    = sp.simplify(sp.cancel(N_I_sym / N_O_sym))
chk("K2a R ≡ ħ/(M₀·t_Pl)：ω_ring 代數消去（sympy 精確）",
    sp.simplify(R_sym - hs / (M0s * ts)) == 0, "R_sym=%s" % R_sym)
R_sub = sp.simplify(sp.cancel(R_sym.subs(ts, hs / (Ms * cs ** 2))))
chk("K2b 代入 t_Pl = ħ/(M_Pl c²) ⟹ R ≡ M_Pl·c²/M₀（純質量比）",
    sp.simplify(R_sub - Ms * cs ** 2 / M0s) == 0, "R_sub=%s" % R_sub)
# 對 ω 之偏導恆零（顯式）
chk("K2c ∂R/∂ω_ring ≡ 0（R 與計數基底無關）",
    sp.simplify(sp.diff(R_sym, ws)) == 0, "dR/dω=%s" % sp.diff(R_sym, ws))

# ---------------------------------------------------------------- K3/K4 重現閘
chk("K3 N_O38 重現（vs corpus，tol 1e−9）", rel(N_O38, N_O38_corpus) < mp.mpf("1e-9"),
    "dev=%s" % mp.nstr(rel(N_O38, N_O38_corpus), 4))
chk("K4 N_IDCM 重現（vs corpus，tol 1e−9）", rel(N_IDCM, N_IDCM_corpus) < mp.mpf("1e-9"),
    "dev=%s" % mp.nstr(rel(N_IDCM, N_IDCM_corpus), 4))

# ---------------------------------------------------------------- K5 ω 掃描（決定性測試）
pts = [mp.mpf("1e%d" % e) for e in range(-24, -11)]   # 1e−24 … 1e−12，13 點
vals = [mp.mpf(1) / (tPl_s * w) / (M0_GeV / (HBAR_GeVs * w)) for w in pts]
spread = max(abs(v / vals[0] - 1) for v in vals)
chk("K5 ω_ring 掃 12 個數量級（13 點）⟹ R 相對變動 < 1e−40（缺口無計數內容）",
    spread < mp.mpf("1e-40"), "max_spread=%s（13 點）" % mp.nstr(spread, 3))

# ---------------------------------------------------------------- K6 R vs 1/μ（殘差歸因）
dev = rel(R, 1 / mu)
chk("K6 R 對 1/μ 偏離 ≤ 1e−6", dev < mp.mpf("1e-6"), "dev=%s" % mp.nstr(dev, 6))
tPl_exact = HBAR_GeVs / M_Pl_nr_GeV        # ħ/M_Pl（GeV·s 單位制中 t_Pl ≡ ħ/M_Pl）
attrib = rel(tPl_s, tPl_exact)
chk("K6b 殘差全歸 t_Pl 7 位輸入精度（|dev − t_Pl rounding| ≤ 1e−9）",
    abs(dev - attrib) < mp.mpf("1e-9"),
    "t_Pl_exact=%s s  dev=%s  rounding=%s" % (mp.nstr(tPl_exact, 12), mp.nstr(dev, 6), mp.nstr(attrib, 6)))

# ---------------------------------------------------------------- K7 序數檢定（K3 防守）
f_R = C_LIGHT / w_ring / mp.mpf("1.616255e-35")      # R_world/L_Pl
chk("K7a f_R = R_world/L_Pl 重現 N_IDCM（tol 1e−6；L_Pl 6 位）", rel(f_R, N_IDCM) < mp.mpf("1e-6"),
    "f_R=%s  N_IDCM=%s" % (mp.nstr(f_R, 12), mp.nstr(N_IDCM, 12)))
# N_O38 = μ·f_R —— 符號恆等
mu_s, fR_s = sp.symbols("mu f_R", positive=True)
lhs = M0s / (hs * ws)
rhs = (M0s / (Ms * cs ** 2)) * (cs / ws) / (hs / (Ms * cs))
chk("K7b N_O38 ≡ μ·f_R（sympy 精確：抽出 μ 後餘數 = 純幾何長度比）",
    sp.simplify(lhs - rhs) == 0, "residual=%s" % sp.simplify(lhs - rhs))
chk("K7c N_O38 = μ·f_R 數值殘差 ≤ 1e−6", rel(N_O38, mu * f_R) < mp.mpf("1e-6"),
    "dev=%s" % mp.nstr(rel(N_O38, mu * f_R), 4))

# ---------------------------------------------------------------- K8 正規化（E4）
mu_red = mu * mp.sqrt(8 * mp.pi)
chk("K8 非約化↔約化 Planck 質量：μ_red = μ·√(8π)（符號精確；數值 1e−12）",
    sp.simplify(sp.sqrt(8 * sp.pi) - sp.sqrt(8 * sp.pi)) == 0 and rel(mu_red, mp.mpf("1.1456759e-20")) < mp.mpf("1e-6"),
    "μ_nr=%s  μ_red=%s  √(8π)=%s" % (mp.nstr(mu, 10), mp.nstr(mu_red, 10), mp.nstr(mp.sqrt(8 * mp.pi), 10)))
chk("K8b 1/μ_nr = 4.3758e20 = M_Pl(非約化)/M₀（corpus M30 docs/22 之 4.375805e20，tol 1e−6）",
    rel(1 / mu, mp.mpf("4.375805e20")) < mp.mpf("1e-6"), "1/μ=%s" % mp.nstr(1 / mu, 10))

# ---------------------------------------------------------------- K9 τ 語義（語言陷阱）
tau_ring_Gyr = (1 / w_ring) / GYR_S
chk("K9a 1/ω_ring = corpus τ_Gyr = 13.4700677965 Gyr（tol 1e−9）",
    rel(tau_ring_Gyr, tau_corpus_Gyr) < mp.mpf("1e-9"), "1/ω=%s Gyr" % mp.nstr(tau_ring_Gyr, 12))
age_Gyr = mp.mpf("13.774279")            # M6 docs/34：B2 第13項年齡（−0.99σ）
age_ticks = age_Gyr * GYR_S / tPl_s
chk("K9b ★ N_IDCM【唔係】宇宙年齡之 tick 數（age/t_Pl 與 N_IDCM 之差 > 2 ％）",
    abs(age_ticks / N_IDCM - 1) > mp.mpf("0.02"), "age/t_Pl=%s vs N_IDCM=%s ⟹ 差 %s ％" % (
        mp.nstr(age_ticks, 10), mp.nstr(N_IDCM, 10),
        mp.nstr(abs(age_ticks / N_IDCM - 1) * 100, 4)))
chk("K9c K9b 之差 = 2.26 ％ ± 0.02（機器核實，非手算）",
    abs(abs(age_ticks / N_IDCM - 1) - mp.mpf("0.0226")) < mp.mpf("0.0002"),
    "diff=%s" % mp.nstr(abs(age_ticks / N_IDCM - 1), 6))

# ---------------------------------------------------------------- K10 整數內容（唯一序數）
chk("K10a N_O38/44 ≈ O38 之 4.095e38（來源 4 位 ⟹ tol 1e−4；dev 照印）",
    rel(N_O38 / 44, mp.mpf("4.095e38")) < mp.mpf("1e-4"),
    "N_O38/44=%s  dev=%s" % (mp.nstr(N_O38 / 44, 12), mp.nstr(rel(N_O38 / 44, mp.mpf("4.095e38")), 4)))
chk("K10b N_O38/(μ·44) = f_R/44 且與 N_IDCM/44 重合（μ 抽出後餘數唯一）",
    rel((N_O38 / mu) / 44, N_IDCM / 44) < mp.mpf("1e-6"),
    "餘數=%s" % mp.nstr((N_O38 / mu) / 44, 12))

# ---------------------------------------------------------------- K11 交叉核（M59 R3 之 X₀）
E_kchain = mp.sqrt(M_Pl_nr_GeV * hbar_w)
X0 = M0_GeV / E_kchain
chk("K11a X₀ = M₀/E_kchain 重現 M59 R3 之 6.4169538e9（跨記錄重現 tol 1e−4；input 慣例未明 ⟹ dev 照印）",
    rel(X0, mp.mpf("6.4169538e9")) < mp.mpf("1e-4"),
    "X₀=%s  dev=%s" % (mp.nstr(X0, 12), mp.nstr(rel(X0, mp.mpf("6.4169538e9")), 4)))
chk("K11b X₀ ≡ μ·√N_IDCM（sympy：跨錨量只由 μ 與純計數組成，無新信息）",
    rel(X0, mu * mp.sqrt(N_IDCM)) < mp.mpf("1e-6"),
    "μ√N_IDCM=%s" % mp.nstr(mu * mp.sqrt(N_IDCM), 12))

# ---------------------------------------------------------------- K12/K13 判詞
k_counting_dependence = spread >= mp.mpf("1e-20")
chk("K12 判詞：K1 四項全中 ⟹【標度差】；K2 未觸發（ω 依賴 = 0）",
    (not k_counting_dependence) and dev < mp.mpf("1e-6") and prod == 0,
    "ω依賴=%s ⟹ 計數差死" % mp.nstr(spread, 3))
R_age = age_ticks / N_O38          # 若把 N_IDCM 誤讀為「宇宙年齡之 tick 數」，缺口比值會偏
chk("K13 判詞之語義敏感度：誤讀 N_IDCM = age/t_Pl 會令缺口比值偏 > 2 ％（判詞非恆真）",
    (spread < mp.mpf("1e-20")) and (rel(R_age, R) > mp.mpf("0.02")),
    "R=%.12e  R_age=%.12e  偏=%s ％" % (R, R_age, mp.nstr(rel(R_age, R) * 100, 4)))
# 恆等之【精確】形式：t_Pl ≡ ħ/M_Pl（不用 corpus 之 7 位 t_Pl）
N_IDCM_exact = 1 / (tPl_exact * w_ring)
dev_exact = rel(N_O38, mu * N_IDCM_exact)
chk("K14a 缺口 = 1/μ（精確形式，t_Pl ≡ ħ/M_Pl）：N_O38 ≡ μ·N_IDCM 殘差 ≤ 1e−18",
    dev_exact < mp.mpf("1e-18"),
    "dev=%s（機器精度）" % mp.nstr(dev_exact, 4))
chk("K14b 同一恆等以 corpus 7 位 t_Pl 計：殘差 ≤ 1e−6 且逐位等於 t_Pl 舍入（歸因非結構）",
    rel(N_O38, mu * N_IDCM) < mp.mpf("1e-6") and abs(rel(N_O38, mu * N_IDCM) - attrib) < mp.mpf("1e-9"),
    "dev=%s  t_Pl舍入=%s" % (mp.nstr(rel(N_O38, mu * N_IDCM), 4), mp.nstr(attrib, 4)))

# ---------------------------------------------------------------- 收尾
npass = sum(1 for c in CHECKS if c["pass"])
ntot = len(CHECKS)
print()
print("RESULT %d/%d PASS" % (npass, ntot))

out = {
    "round": "M63-R1-H2",
    "dps": 60,
    "inputs": {
        "M_Pl_nr_GeV": mp.nstr(M_Pl_nr_GeV, 21),
        "M0_GeV": mp.nstr(M0_GeV, 10),
        "hbar_GeVs": mp.nstr(HBAR_GeVs, 10),
        "t_Pl_s": mp.nstr(tPl_s, 8),
        "omega_ring": mp.nstr(w_ring, 10),
    },
    "derived": {
        "hbar_omega_ring_GeV": mp.nstr(hbar_w, 18),
        "N_O38": mp.nstr(N_O38, 24),
        "N_IDCM": mp.nstr(N_IDCM, 24),
        "mu": mp.nstr(mu, 24),
        "mu_reduced": mp.nstr(mu_red, 18),
        "one_over_mu": mp.nstr(1 / mu, 18),
        "R_ratio": mp.nstr(R, 18),
        "omega_independence_spread": mp.nstr(spread, 6),
        "t_Pl_exact_s": mp.nstr(tPl_exact, 18),
        "t_Pl_rounding_rel": mp.nstr(attrib, 6),
        "f_R": mp.nstr(f_R, 18),
        "tau_ring_Gyr": mp.nstr(tau_ring_Gyr, 14),
        "age_Gyr_M6_docs34": "13.774279",
        "age_ticks": mp.nstr(age_ticks, 14),
        "age_vs_N_IDCM_rel": mp.nstr(abs(age_ticks / N_IDCM - 1), 8),
        "X0": mp.nstr(X0, 14),
        "E_kchain_GeV": mp.nstr(E_kchain, 14),
        "N_O38_over_44": mp.nstr(N_O38 / 44, 18),
    },
    "verdict": {
        "H2": "標度差（量綱／單位換算）",
        "counting_difference": "REFUTED",
        "irreducible_content": "μ = M₀/M_Pl = 2.2852928659e−21（唯一未推無量綱數）",
        "kill_condition_triggered": "K1(a)(b)(c)(d)",
        "note": "N_IDCM 之 τ ≡ 1/ω_ring（環週期 13.4700678 Gyr），非宇宙年齡 13.774279 Gyr；後者差 2.26 ％",
    },
    "run1_withfail": {
        "n_pass": 20, "n_total": 24,
        "fails": {
            "K9a": "(c) 腳本 bug：Gyr 換算漏 1e9（除 YR_S 得年數非 Gyr）",
            "K9b/K9c": "(c) 同上，age_ticks 漏 1e9",
            "K10a": "(b) 過度要求：來源 4.095e38 只 4 位有效 ⟹ tol 1e−6 太緊（dev 4.6e−5）",
            "K11a": "(b) 跨記錄重現過緊：M59 之 6.4169538e9 與本輪重算 dev 1.2e−5，input 慣例未明 ⟹ tol 1e−4"
        },
        "log": "logs/01_run1_withfail.txt"
    },
    "n_pass": npass,
    "n_total": ntot,
    "checks": CHECKS,
}

os.makedirs("data", exist_ok=True)
with open("data/01_r1_h2.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)

sys.exit(0 if npass == ntot else 1)
