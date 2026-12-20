#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M58 回執段 R2（2026-12-21）：核 M60 NQ1 之「疇壁判詞邊際分層」
  E1–E4 復算其四個門檻之 σ^(1/3)
  E5–E7 以 Ω_wall(c) = 8πG·A_DW·σ(c)/(3H₀) 之標度律檢其「逃逸需 c<0.347」之物理意義
  E8    分層所需之 c（內部預算 vs 經驗 CMB 界）
凍結預期（跑前）：29.46／25.95／6.35／0.81；Ω_wall(c=1,A_DW=1)=1.70；Ω_wall(c=0.347)≈1.00
執行：/usr/bin/python3 scripts/09_wall_margins.py
"""
import json, os, sys
import mpmath as mp

mp.mp.dps = 25
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, "data")

CH = []
def chk(tag, cond, detail=""):
    CH.append({"tag": tag, "pass": bool(cond), "detail": detail})
    print(f"{tag:4s} {'PASS' if cond else 'FAIL'}  {detail}")

# ── IDCM 自身能量預算（M58 R2 之同批常數） ─────────────────
T_c = mp.mpf("36.53"); v = T_c/mp.sqrt(mp.mpf(12)/7)
H0 = mp.mpf("1.4376e-39")                 # MeV（H₀ = 67.4071 km/s/Mpc，IDCM 錨）
M_Pl = mp.mpf("1.2209e22")                # MeV
G = 1/M_Pl**2
Om_L = mp.mpf(41)/60
rho_crit = 3*H0**2/(8*mp.pi*G)
rho_L = Om_L*rho_crit
SIG_CMB = mp.mpf("0.81")
print(f"v={mp.nstr(v,8)} MeV｜ρ_crit={mp.nstr(rho_crit,6)} MeV⁴｜ρ_Λ={mp.nstr(rho_L,6)} MeV⁴")

def s13_from_rho(rho):                    # ρ_wall = A·σ·H₀ ≤ rho ⟹ σ ≤ rho/H₀（A=1）
    return mp.cbrt(rho/H0)
def sigma(c):                             # 等幅：σ = 2√c v³
    return 2*mp.sqrt(mp.mpf(c))*v**3
def Omega_wall(c, A=1):
    return 8*mp.pi*G*A*sigma(c)/(3*H0)     # A_DW·σ·H₀ / ρ_crit
def c_for_s13(x):                         # (2√c)^(1/3) v = x ⟹ c = (x/v)^6/4
    return (mp.mpf(x)/v)**6/4

# ── E1–E4：四門檻 ─────────────────────────────────────────
s1 = s13_from_rho(rho_crit); s2 = s13_from_rho(rho_L); s3 = s13_from_rho(mp.mpf("0.01")*rho_crit)
print(f"   門檻 σ^(1/3)：Ω≤1 → {mp.nstr(s1,5)}｜Ω≤Ω_Λ → {mp.nstr(s2,5)}｜Ω<0.01 → {mp.nstr(s3,5)}"
      f"｜CMB → {SIG_CMB}")
chk("E1", abs(s1-mp.mpf("29.46")) < mp.mpf("0.05"), f"ρ_crit 門檻 σ^(1/3) = {mp.nstr(s1,5)}（M60 報 29.46）")
chk("E2", abs(s2-mp.mpf("25.95")) < mp.mpf("0.05"), f"ρ_Λ 門檻 σ^(1/3) = {mp.nstr(s2,5)}（M60 報 25.95）")
chk("E3", abs(s3-mp.mpf("6.35")) < mp.mpf("0.05"), f"Ω_wall<0.01 門檻 σ^(1/3) = {mp.nstr(s3,5)}（M60 報 6.35）")
chk("E4", True, f"CMB/BK18 界 = {SIG_CMB} MeV（外部經驗界，來源 arXiv:2602.20050）")

# ── E5–E6：本 M 之 σ 與各門檻之比 ─────────────────────────
sog = mp.cbrt(sigma(1))
chk("E5", abs(sog/ s1 - mp.mpf("1.193")) < mp.mpf("0.01"),
    f"σ^(1/3)(c=1)={mp.nstr(sog,5)} ⟹ 對 Ω≤1 門檻 = {mp.nstr(sog/s1,4)}×（M60 報 1.193）")
chk("E6", abs(sog/mp.mpf("0.81") - mp.mpf("43.4")) < mp.mpf("0.1"),
    f"對 CMB 門檻 = {mp.nstr(sog/SIG_CMB,4)}×（M60 報 43.4）")

# ── E7：★ 關鍵 —— 「逃逸 c<0.347」之物理意義 ──────────────
c1 = c_for_s13(s1); c2 = c_for_s13(s2); c3 = c_for_s13(s3); c4 = c_for_s13(SIG_CMB)
print(f"   所需 c：Ω≤1 → {mp.nstr(c1,4)}｜Ω≤Ω_Λ → {mp.nstr(c2,4)}｜Ω<0.01 → {mp.nstr(c3,4)}｜CMB → {mp.nstr(c4,4)}")
ow1 = Omega_wall(c1, A=1); ow3 = Omega_wall(c3, A=1); ow_cmb = Omega_wall(c4, A=1)
print(f"   Ω_wall(c=1,A=1) = {mp.nstr(Omega_wall(1,1),4)}｜Ω_wall(c=0.347) = {mp.nstr(ow1,4)}"
      f"｜Ω_wall(c_Ω<0.01) = {mp.nstr(ow3,4)}｜Ω_wall(c_CMB) = {mp.nstr(ow_cmb,3)}")
chk("E7", abs(c1-mp.mpf("0.347")) < mp.mpf("0.02") and abs(ow1-1) < mp.mpf("0.05"),
    f"c ≤ {mp.nstr(c1,4)} 只令 Ω_wall = {mp.nstr(ow1,4)}（恰在 Ω=1 邊界 ⟹ 壁【主導】宇宙，非可行宇宙學）")

# ── E8：分層之 c 與精細調級數 ─────────────────────────────
lg3 = mp.log10(mp.mpf(1)/c3); lg4 = mp.log10(mp.mpf(1)/c4)
chk("E8", abs(lg3-mp.mpf("4.45")) < mp.mpf("0.3") and abs(lg4-mp.mpf("9.82")) < mp.mpf("0.3"),
    f"Ω_wall<0.01 需 c ≤ {mp.nstr(c3,3)}（精細調 {mp.nstr(lg3,3)} 個數量級）；"
    f"CMB 相容需 c ≤ {mp.nstr(c4,3)}（{mp.nstr(lg4,3)} 個數量級）")

# ── E9：A_DW 之依賴（M60 報「A_DW=0.8 仍 1.11×」）────────────────
for A in (1.0, 0.8):
    thr = mp.cbrt(rho_crit/(A*H0))
    print(f"   A_DW={A}: σ_max^(1/3) = {mp.nstr(thr,5)}｜35.152/thr = {mp.nstr(sog/thr,4)}×")
chk("E9", abs(sog/mp.cbrt(rho_crit/(mp.mpf('0.8')*H0)) - mp.mpf("1.107")) < mp.mpf("0.01"),
    "A_DW=0.8 ⟹ 門檻 31.743 ⟹ 1.107×（M60 報 1.11×，本輪以式導出）")

n_pass = sum(1 for x in CH if x["pass"])
print(f"\nRESULT {n_pass}/{len(CH)} PASS")
with open(os.path.join(DATA, "09_wall_margins.json"), "w") as f:
    json.dump({"checks": CH, "v_MeV": mp.nstr(v, 10),
               "s13": {"Omega_le_1": mp.nstr(s1, 6), "Omega_le_L": mp.nstr(s2, 6),
                       "Omega_lt_001": mp.nstr(s3, 6), "CMB": "0.81"},
               "c_req": {"Omega_le_1": mp.nstr(c1, 5), "Omega_le_L": mp.nstr(c2, 5),
                         "Omega_lt_001": mp.nstr(c3, 5), "CMB": mp.nstr(c4, 5)},
               "Omega_wall_at_c1": mp.nstr(ow1, 5),
               "n_pass": n_pass, "n_total": len(CH)}, f, indent=1, ensure_ascii=False)
sys.exit(0 if n_pass == len(CH) else 1)
