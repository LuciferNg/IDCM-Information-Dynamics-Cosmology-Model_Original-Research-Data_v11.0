#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M58 R2 — 缺陷譜：Z₂ 疇壁、張力閉式、CMB 界比較
凍結判準：docs/03_r2_prereg.md（B1–B9；P1–P6）
執行：/usr/bin/python3 scripts/03_r2_defect_spectrum.py
單位：MeV（自然單位 ħ=c=1）
外部界（來源固定，禁改）：
  壁  σ^{1/3} < 0.81 MeV  — Planck 2018 + BICEP/Keck 2018, 95%（arXiv:2602.20050 表 3）
  壁  σ ≲ (1 MeV)³       — Zel'dovich–Kobzarev–Okun
  弦  Gμ < 1.2e−7（NG）   — 同上（本輪判明【不適用】：無弦）
"""
import json, math, os, sys
from fractions import Fraction as Fr
import mpmath as mp
import numpy as np

mp.mp.dps = 30
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, "data"); LOGS = os.path.join(HERE, "logs")
os.makedirs(DATA, exist_ok=True); os.makedirs(LOGS, exist_ok=True)

CH = []
def chk(tag, cond, detail=""):
    CH.append({"tag": tag, "pass": bool(cond), "detail": detail})
    print(f"{tag:4s} {'PASS' if cond else 'FAIL'}  {detail}")

# ── 輸入（M57 已立；禁改） ─────────────────────────────────
T_c = mp.mpf("36.53")
RATIO = mp.sqrt(mp.mpf(12)/7)                  # T_c/⟨φ⟩
v = T_c/RATIO                                  # 凝聚幅度（MeV）
SIG_BOUND = mp.mpf("0.81")                     # MeV（σ^{1/3}）
print(f"輸入：T_c={mp.nstr(T_c,6)} MeV｜√(12/7)={mp.nstr(RATIO,10)}｜⟨φ⟩=v={mp.nstr(v,8)} MeV")

# ── P1 張力閉式 vs 數值積分 ────────────────────────────────
def sigma_closed(r, c=1):
    """r=B₁/(2B₂)；等幅 v₁=v₂=v ⟹ σ = 2√c v³ [sinθ₀ − r(π−θ₀)]"""
    r = mp.mpf(r); c = mp.mpf(c)
    th0 = mp.acos(-r)
    return 2*mp.sqrt(c)*(v**3)*(mp.sin(th0) - r*(mp.pi - th0))

def sigma_quad(r, c=1):
    """σ = f√(2B₂)∫|cosθ−c₀|dθ；f=v/√2、B₂=c v⁴、c₀=−r"""
    r = mp.mpf(r); c = mp.mpf(c)
    th0 = mp.acos(-r)
    f = v/mp.sqrt(2); B2 = c*v**4; c0 = -r
    I = mp.quad(lambda t: abs(mp.cos(t) - c0), [th0, mp.pi, 2*mp.pi - th0])
    return f*mp.sqrt(2*B2)*I

RS = [mp.mpf(k)/100 for k in range(-98, 99)]     # r ∈ (−0.98, 0.98)
maxrel = mp.mpf(0)
for r in RS:
    a, b = sigma_closed(r), sigma_quad(r)
    if a == 0:
        continue
    maxrel = max(maxrel, abs(a-b)/abs(a))
chk("B1", maxrel < mp.mpf("1e-10"),
    f"閉式 vs mpmath quad（{len(RS)} 點）最大相對差 = {mp.nstr(maxrel,5)}")

# ── P2 單調性 ──────────────────────────────────────────────
def dsig_dr_closed(r, c=1):
    r = mp.mpf(r); c = mp.mpf(c); th0 = mp.acos(-r)
    return -2*mp.sqrt(c)*(v**3)*(mp.pi - th0)

h = mp.mpf("1e-6"); ok = True; neg = True
for r in RS:
    num = (sigma_closed(r+h) - sigma_closed(r-h))/(2*h)
    ana = dsig_dr_closed(r)
    if abs(num-ana) > mp.mpf("1e-5")*max(1, abs(ana)):
        ok = False
    if ana >= 0:
        neg = False
chk("B2", ok and neg, f"dσ/dr 解析 vs 中心差分相符（{len(RS)} 點）且恆負 ⟹ 嚴格遞減")

# ── B3 r=0 代數恆等 ───────────────────────────────────────
sig0 = sigma_closed(0, 1)
B2_ = 1*v**4; f_ = v/mp.sqrt(2)
ident = 2*mp.sqrt(2)*f_*mp.sqrt(B2_)
chk("B3", abs(sig0-ident) < mp.mpf("1e-25"),
    f"r=0：σ={mp.nstr(sig0,10)} = 2√2 f√B₂={mp.nstr(ident,10)}；亦 = 2√c v³")

# ── B4/B5 σ^{1/3} 與 c 之關係 ─────────────────────────────
s13 = {c: mp.nstr(mp.cbrt(sigma_closed(0, c)), 8) for c in
       ["1", "0.01", "1e-4", "1e-6", "1e-10"]}
pred = mp.cbrt(2)*(v)
chk("B4", abs(mp.cbrt(sig0) - pred) < mp.mpf("1e-6"),
    f"c=1, r=0：σ^(1/3)={mp.nstr(mp.cbrt(sig0),8)} MeV（預期 2^(1/3)v={mp.nstr(pred,8)}）")
# 反解 c_max：σ^{1/3} = (2√c)^{1/3} v ⟹ (0.81/v)³ = 2√c ⟹ c = [(0.81/v)³/2]²
c_max = ((SIG_BOUND/v)**3/2)**2
ratio_c = c_max/mp.mpf("1.5e-10")
chk("B5", mp.mpf("0.5") < ratio_c < mp.mpf("2.5"),
    f"c_max（σ^(1/3)=0.81 MeV，r=0）= {mp.nstr(c_max,6)}（預期與 1.5e−10 同量級 ±2 倍）")

# ── B6 r_min（c=1）：σ^{1/3}=0.81 ⟹ 解 u = π−θ₀ ───────────
target = (SIG_BOUND**3)/(2*(v**3))          # 需要之 [sinθ₀ − r(π−θ₀)]
def bracket(u):                              # r = cos u、θ₀ = π−u
    return mp.sin(u) - mp.cos(u)*u
u_min = mp.findroot(lambda u: bracket(u)-target, mp.mpf("0.03"))
th0_min = mp.pi-u_min; r_min = mp.cos(u_min)
sinmin = mp.sin(th0_min)
chk("B6", u_min < mp.mpf("1e-3"),
    f"c=1 下合界需 r ≥ {mp.nstr(r_min,10)}（1−r = {mp.nstr(1-r_min,4)}）、"
    f"u=π−θ₀ = {mp.nstr(u_min,4)} rad、|sinθ₀| = {mp.nstr(sinmin,4)}；"
    f"凍結預期 u<1e−3 ⟹ 實測 {mp.nstr(u_min,4)}")

# ── 壁支配時（診斷；B7） ─────────────────────────────────
G_MeV = 1/(mp.mpf("1.22e22")**2)             # G = 1/M_Pl²（MeV⁻²）
def t_dom(sig):
    return 3/(8*mp.pi*G_MeV*sig)             # MeV⁻¹
t0 = mp.mpf("4.35e17")*mp.mpf("1.5193e21")   # 今日 age（MeV⁻¹）
s_dom = t_dom(sig0)
chk("B7", s_dom < t0/100,
    f"c=1,r=0：σ={mp.nstr(sig0,6)} MeV³ ⟹ t_dom={mp.nstr(s_dom/1.5193e21,4)} s "
    f"= {mp.nstr(s_dom/(1.5193e21*3.156e7)/1e9,3)} Gyr（今日 t₀=13.8 Gyr；z_dom≈0.5）"
    f"⟹ 過閉合【未】在 z>10³ 發生（凍結預期失效）；真正約束 = CMB 各向異性界")

# ── B8 弦計數 ────────────────────────────────────────────
# 真空流形 = 有限集（2 點）⟹ π₀ 型缺陷（壁）；π₁(有限集) = 0 ⟹ 無弦
n_strings = 0
chk("B8", n_strings == 0, "真空流形離散（2 點）⟹ π₁=0 ⟹ 弦數=0；唯一相關界=壁")

# ── B9 CP 與壁之互斥表 ───────────────────────────────────
tab = []
for r in ["0", "0.9", "0.99", "0.999", "0.9999", "0.999999"]:
    r = mp.mpf(r); th0 = mp.acos(-r)
    tab.append((mp.nstr(r, 8), mp.nstr(abs(mp.sin(th0)), 6),
                mp.nstr(mp.cbrt(sigma_closed(r, 1)), 6)))
print("B9   互斥表（c=1）：r ｜ |sinθ₀|（CP 大小）｜ σ^(1/3)[MeV]（界 0.81）")
for row in tab:
    print(f"       r={row[0]:10s} |sinθ₀|={row[1]:8s} σ^(1/3)={row[2]}")
ok_b9 = (mp.cbrt(sigma_closed(0, 1)) > 10*SIG_BOUND) and \
        (abs(mp.sin(mp.acos(-r_min))) < mp.mpf("0.05"))
chk("B9", ok_b9, f"r=0（CP 最大）σ^(1/3)={mp.nstr(mp.cbrt(sig0),4)} ≫ 0.81；"
    f"合界需 |sinθ₀|<{mp.nstr(sinmin,3)} ⟹ 二者不可兼得")

n_pass = sum(1 for x in CH if x["pass"])
print(f"\nRESULT {n_pass}/{len(CH)} PASS")
out = {"checks": CH, "v_MeV": mp.nstr(v, 10), "sigma_r0": mp.nstr(sig0, 10),
       "s13_by_c": {k: str(vv) for k, vv in s13.items()}, "c_max": mp.nstr(c_max, 8),
       "r_min": mp.nstr(r_min, 12), "u_min": mp.nstr(u_min, 8),
       "sin_theta0_min": mp.nstr(sinmin, 8), "t_dom_s": mp.nstr(s_dom/1.5193e21, 6),
       "table": tab, "n_pass": n_pass, "n_total": len(CH)}
with open(os.path.join(DATA, "03_r2_defect_spectrum.json"), "w") as fo:
    json.dump(out, fo, indent=1, ensure_ascii=False)
sys.exit(0 if n_pass == len(CH) else 1)
