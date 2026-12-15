#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""probe：核 M26 對 ZK1 之機制級判死數字（rebuilt，不跑其 script）"""
import mpmath as mp
mp.mp.dps = 60

B = mp.mpf(4)
def g1(N): return 4 * mp.sin(mp.pi / N) ** 2
def span(N): return 1 / mp.sin(mp.pi / N) ** 2      # γ_max/γ_min = 4/(4sin²) = 1/sin²

R = span(176) / span(88)
print("R = span176/span88 =", mp.nstr(R, 15))
print("  4cos²(π/176)     =", mp.nstr(4 * mp.cos(mp.pi / 176) ** 2, 15))
print("  B − γ₁(176)      =", mp.nstr(B - g1(176), 15))
print("  |R − (B−γ₁)|     =", mp.nstr(abs(R - (B - g1(176))), 3))
print("  |R − 4cos²|      =", mp.nstr(abs(R - 4 * mp.cos(mp.pi / 176) ** 2), 3))

d_eff = mp.log(R) / mp.log(B)
print("d_eff = lnR/lnB   =", mp.nstr(d_eff, 12))

M_Pl, M0 = mp.mpf("1.22089012821e19"), mp.mpf("0.027900915")
T = M_Pl / M0
l4 = mp.log(T) / mp.log(B)
print("log₄(M_Pl/M₀)     =", mp.nstr(l4, 15))
for D in (33, 34):
    print(f"  R^{D}/T−1 = {mp.nstr((R**D)/T-1,8)}   B^{D}/T−1 = {mp.nstr((B**D)/T-1,8)}")
print("  整數深度最近者 =", "B^34" if abs((B**34)/T-1) < abs((R**34)/T-1) else "R^34")
print("  實數深度需 = lnT/lnR =", mp.nstr(mp.log(T)/mp.log(R), 12))
print("  frac part of log₄ =", mp.nstr(l4 - 34, 12))
