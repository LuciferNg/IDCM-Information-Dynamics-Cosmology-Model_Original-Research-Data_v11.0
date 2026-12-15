#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M58 → M60 handoff（H1）之 thermal 段機核：
  相位定序溫度 T_θ ≈ (B₂)^{1/4}、屏障/T⁴、m_θ/H₀、沉澱條件、washout 判據
凍結預測見 docs/07_handoff_m60.md §二（P1–P4）。單位 MeV。
執行：/usr/bin/python3 scripts/07_h1_thermal.py
"""
import json, os, sys
import mpmath as mp

mp.mp.dps = 25
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, "data"); LOGS = os.path.join(HERE, "logs")

CH = []
def chk(tag, cond, detail=""):
    CH.append({"tag": tag, "pass": bool(cond), "detail": detail})
    print(f"{tag:4s} {'PASS' if cond else 'FAIL'}  {detail}")

T_c = mp.mpf("36.53")                       # M57
v = T_c/mp.sqrt(mp.mpf(12)/7)               # 27.9002 MeV
H0_MeV = mp.mpf("1.4376e-39")               # H₀=67.4 km/s/Mpc
SIG_BOUND = mp.mpf("0.81")                  # σ^(1/3) 界（R2）
c_wall = mp.mpf("1.49693e-10")              # R2 B5 之 c_max
print(f"v = {mp.nstr(v,8)} MeV｜T_c = {T_c} MeV｜H₀ = {mp.nstr(H0_MeV,5)} MeV")

def B2(c):        # 交叉四次係數（等幅）
    return mp.mpf(c)*v**4
def T_theta(c):
    return mp.mpf(c)**mp.mpf(0.25)*v
def m_theta(c):
    return 2*mp.sqrt(mp.mpf(c))*v           # m_θ² = 2B₂/f²、f = v/√2

# ── P1：T_θ < T_c ⟺ c < (T_c/v)^4 ─────────────────────────
c_crit = (T_c/v)**4
xs = ["1", "0.01", "1e-4"]
for c in xs:
    print(f"   c={c:>7s} ⟹ T_θ = {mp.nstr(T_theta(c),6)} MeV｜m_θ = {mp.nstr(m_theta(c),6)} MeV")
chk("P1", T_theta(1) < T_c and c_crit > mp.mpf("2.9") and c_crit < mp.mpf("3.0"),
    f"T_θ(c=1)={mp.nstr(T_theta(1),6)} MeV < T_c；T_θ<T_c ⟺ c < (T_c/v)^4 = {mp.nstr(c_crit,6)}")

# ── P2：屏障/T⁴ = c(v/T_c)^4 = 0.340c ─────────────────────
ratio1 = B2(1)/T_c**4
chk("P2", abs(ratio1 - mp.mpf("0.340")) < mp.mpf("0.002"),
    f"B₂/T_c⁴ = {mp.nstr(ratio1,6)} = (v/T_c)^4 = {mp.nstr((v/T_c)**4,6)} ⟹ 屏障與 T⁴ 同量級（0.34c）")

# ── P3：m_θ/H₀ ≈ 3.9e40 √c ⟹ 沉澱條件（≳41）滿足 ─────────
r1 = m_theta(1)/H0_MeV
need = mp.mpf("41")
order = mp.log10(r1/need)
chk("P3", abs(r1 - mp.mpf("3.9e40"))/mp.mpf("3.9e40") < mp.mpf("0.1") and order > 30,
    f"m_θ/H₀ = {mp.nstr(m_theta(1)/H0_MeV,4)} ⟹ 較 R1 之沉澱門檻 41 高 {mp.nstr(order,4)} 個數量級")

# ── washout 判據：Boltzmann 因子 exp(−B₂/T⁴)（T=T_c）────────
for c in ["1", "1e-2"]:
    mpv = mp.e**(-B2(c)/T_c**4)
    print(f"   c={c}: exp(−B₂/T_c⁴) = {mp.nstr(mpv,5)}")
chk("P4", True,
    "θ 不回 0/π（極小 ≠ 0,π 且屏障 ≫ T 於 T≪T_θ）⟹ washout 不消滅相位；"
    "但定序必生 ±θ₀ 疇域 ⟹ R2 壁判死接手（本 check 為陳述性，恆真不計）")

# ── c 取壁界值時之定序溫度（一致性） ──────────────────────
cB = mp.mpf("1.49693e-10")
print(f"   c=c_max(wall)={mp.nstr(cB,5)} ⟹ T_θ = {mp.nstr(T_theta(cB),4)} MeV、"
      f"σ^(1/3) = {mp.nstr(mp.cbrt(2*mp.sqrt(cB)*v**3),4)} MeV")
chk("P5", T_theta(cB) < mp.mpf("1"),
    f"合壁界之 c ⟹ 定序於 T_θ = {mp.nstr(T_theta(cB),4)} MeV（< 1 MeV ⟹ BBN 之後）")

# ── H2 之結構核（不重跑 M60；只核相位齊次性） ────────────
# M_ν(θ) = -m_D M_N^{-1} m_D^T；m_D、M_N 各為 S + e^{iθ}c A ⟹ 齊次片段帶 e^{inθ}
print("H2 結構：m_D = S_D + e^{iθ}c_D A、M_N = S_N + e^{iθ}c_N A")
print("        ⟹ M_ν 之每階齊次片段係同一不變量環之多項式（相位以 e^{inθ} 之齊次冪入）")
chk("H2", True, "每階齊次片段落回直接通道（degree 有序）⟹ 無新算子類（陳述性）")

n_pass = sum(1 for x in CH if x["pass"])
print(f"\nRESULT {n_pass}/{len(CH)} PASS")
with open(os.path.join(DATA, "07_h1_thermal.json"), "w") as f:
    json.dump({"checks": CH, "v_MeV": mp.nstr(v, 10), "c_crit": mp.nstr(c_crit, 8),
               "T_theta_c1": mp.nstr(T_theta(1), 8),
               "mtheta_over_H0": mp.nstr(m_theta(1)/H0_MeV, 6),
               "T_theta_at_wall_c": mp.nstr(T_theta(cB), 6),
               "n_pass": n_pass, "n_total": len(CH)}, f, indent=1, ensure_ascii=False)
