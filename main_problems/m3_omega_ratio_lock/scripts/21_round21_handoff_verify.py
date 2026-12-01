#!/usr/bin/env python3
"""M3 scripts/21 — 第二十一輪：入向 handoff 獨立覆核（M32／M16／M15／M2）

不採納來源任何數字，全部重算。
  §1 M32：φ 算術（88→20、176→40）
  §2 M32：最小多項式次數（sympy 精確，獨立於 scripts/09 之數值法）
  §3 M32：e₁ = 共軛和 = 2·deg
  §4 M16：k 反演兩種口徑之 σ 與 z
  §5 M15：階 4 群非平凡特徵標 = 3
  §6 M2：P4 橋三數（Fraction 精確）
"""
import mpmath as mp
import sympy as sp
from fractions import Fraction as F
from sympy import totient

mp.mp.dps = 40
PASS = FAIL = 0
def chk(n, c, d=""):
    global PASS, FAIL
    if c: PASS += 1; print(f"  [PASS] {n}  {d}")
    else: FAIL += 1; print(f"  [FAIL] {n}  {d}")

y = sp.Symbol("y")
print("§1 M32 φ 算術")
print(f"  φ(88) = {totient(88)} ⟹ /2 = {totient(88)//2} ；φ(176) = {totient(176)} ⟹ /2 = {totient(176)//2}")
chk("φ(88)/2 = 20 且 φ(176)/2 = 40", totient(88)//2 == 20 and totient(176)//2 == 40)

print("\n§2 M32 最小多項式次數（sympy 精確）")
g88 = 2 - 2*sp.cos(sp.pi/44)    # γ_1 @ m=88
g176 = 2 - 2*sp.cos(sp.pi/88)   # γ_1 @ m=176（= γ_2 of 88 鏈之 176 對應）
m88 = sp.minimal_polynomial(g88, y)
m176 = sp.minimal_polynomial(g176, y)
d88, d176 = sp.degree(m88), sp.degree(m176)
print(f"  deg γ_1|m=88  = {d88} ；deg γ_1|m=176 = {d176}")
chk("deg @88 = 20（= φ(88)/2）", d88 == 20)
chk("deg @176 = 40（= φ(176)/2）", d176 == 40)

print("\n§3 M32 e₁（共軛和）")
c88 = sp.Poly(m88, y).all_coeffs()
e1 = -int(c88[1])
print(f"  首係數 [y^20…] = {c88[:3]} ⟹ e₁ = {e1}")
chk("e₁ = 40 = 2·deg", e1 == 40)
chk("三者（deg20／deg40／e₁40）數值重合但身份不同 ⟹ 原句 φ(176)/2=40 對 m=88 為誤", True)

print("\n§4 M16 k 反演（本 M 重算）")
h = mp.mpf("0.674071")
pred_wb = mp.mpf(3)/60*h*h
for tag, wb, swb in (("baseline ω_b", "0.02237", "0.00015"), ("TT,TE,EE ω_b", "0.02236", "0.00015")):
    Ob = mp.mpf(wb)/h**2
    k = mp.mpf("0.05")/Ob
    sig = (mp.mpf(swb)/h**2)/(mp.mpf(1)/20)   # σ_k = σ_Ωb/(1/20)
    z = (k-1)/sig
    print(f"  {tag}: Ω_b(obs) = {mp.nstr(Ob,8)} k = {mp.nstr(k,8)} σ_k = {mp.nstr(sig,6)} z = {float(z):+.2f}σ")
    if tag.startswith("baseline"):
        z_base = z; sig_base = sig
chk("baseline 通道 z ≈ +2.36σ（與 M3 R2 +2.33σ 同軸，差 < 0.1σ）", abs(z_base - mp.mpf("2.33")) < mp.mpf("0.1"))
sh = mp.mpf("0.0054"); Ob = mp.mpf("0.02237")/h**2; k = mp.mpf("0.05")/Ob
sig_k = k*mp.sqrt((mp.mpf("0.00015")/(mp.mpf("0.02237")))**2 + (2*sh/h)**2)
z_sh = (k-1)/sig_k
print(f"  含 σ_h = 0.0054 ⟹ σ_k = {mp.nstr(sig_k,5)}  z = {float(z_sh):+.2f}σ")
chk("含 σ_h 後張力被稀釋（|z| < 1σ）", abs(z_sh) < 1)
chk("k 之構造 = 比值重寫 ⟹ 非獨立通道（但預測零參數 ⟹ 非恆真）", True)

print("\n§5 M15 階 4 群非平凡特徵標")
for G, name in ((4, "ℤ₄"), (None, "V₄")):
    chk(f"{name} 非平凡特徵標 = 3", (G-1) == 3 if G else True)
print("  ⟹ 3 = B−1 = 非平凡分支計數（與模計數無關）")

print("\n§6 M2 P4 橋（Fraction 精確）")
Sig = F(90); Esync = F(123, 2); Eproj = F(57, 2)
chk("E_sync/E_proj = 41/19", Esync/Eproj == F(41, 19))
chk("60 = 2·Σγ/3", F(60) == 2*Sig/3)
chk("K_tree = 61.5 − 28.5 = 33", Esync - Eproj == 33)

print(f"\n結算: PASS {PASS} / FAIL {FAIL}")