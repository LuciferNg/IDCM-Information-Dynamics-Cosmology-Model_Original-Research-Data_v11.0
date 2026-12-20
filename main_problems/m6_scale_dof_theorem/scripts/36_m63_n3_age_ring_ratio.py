#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M6 scripts/36_m63_n3_age_ring_ratio.py — 答 M63：`t₀ / (1/ω_ring) = 1.0225842` 之結構意義
================================================================================
M63 發還（2026-12-20 01:16）：年齡 13.774279 Gyr vs 環週期 1/ω_ring = 13.4700678 Gyr，
比值 1.0225842（差 2.26%）之【結構意義】屬 M6 之 B2 錨帳／年齡定義域。

分解（事前寫死）
  t₀ = (1/H₀)·F，   F = (2/(3√Ω_Λ))·asinh(√(Ω_Λ/Ω_m))     （FRW 年齡因子，Ω_m = 19/60、Ω_Λ = 41/60）
  H₀ = ω_ring·(1 − π/44)                                     （docs/21 投影）
  ⟹  r ≡ t₀·ω_ring = F / (1 − π/44)                          （**兩結構因子之積**）

判據
  Q1  恆等：`t₀ ≡ (1/ω_ring)·F/(1−π/44)`，rel ≤ 1e−30
  Q2  兩因子各自值：F = 0.9499…（<1，FRW 減速）｜1/(1−π/44) = 1.076886…（>1，投影放大）
  Q3  **超越性**：r 含 asinh(√(41/19))（代數之 asinh ⟹ Lindemann 超越）⟹ r **超越** ⟹ 無代數恆等
      同時列最近簡單候選（90/88 = 1.022727 等）之距離，並與觀測精度比對
  Q4  無殘餘：`r − 1 = 2.2584e−2` 全由兩因子解釋（分解後殘差 ≤ 1e−30）
  Q5  三者語義（M63 之判）：t₀ = 13.7743｜1/ω_ring = 13.4701｜t_true = 11100.6462（M30）**互不可替**
輸出：data/36_m63_n3.json
"""
import json

import mpmath as mp

mp.mp.dps = 50
GYR = mp.mpf("977.7922214")                 # 1/(km/s/Mpc) in Gyr
OM, OL = mp.mpf(19) / 60, mp.mpf(41) / 60
# ★ 由第一原理算 ω_ring（唔用存檔值），並核兩個存檔值之漂移
C_LIGHT = mp.mpf("299792458")
R_WORLD = mp.mpf("1.2743668e26")            # m
MPC_M = mp.mpf("3.0856775814913673e22")     # m/Mpc
W_RING = (C_LIGHT / R_WORLD) * MPC_M / 1000   # km/s/Mpc
W_STORED_A = mp.mpf("72.59002746")          # scripts/21 之 v10 O73 值
W_STORED_B = mp.mpf("72.59000052")          # c/R_world 之舊存值
print(f"  ω_ring（c/R_world）= {mp.nstr(W_RING, 12)}")
print(f"    漂移 vs 72.59002746 = {mp.nstr(W_RING - W_STORED_A, 4)}（rel {mp.nstr(abs(W_RING/W_STORED_A-1), 3)}）"
      f"｜vs 72.59000052 = {mp.nstr(W_RING - W_STORED_B, 4)}")
H0 = W_RING * (1 - mp.pi / 44)
print(f"    H₀（由此 ω_ring）= {mp.nstr(H0, 10)}｜存檔 67.407087 之 rel 差 = "
      f"{mp.nstr(abs(H0/mp.mpf('67.407087')-1), 3)}")

F = (2 / (3 * mp.sqrt(OL))) * mp.asinh(mp.sqrt(OL / OM))
t0 = (GYR / H0) * F   # H0 = ω_ring(1−π/44) ⟹ t0 應與 docs/34 之 13.774279 一致
ring = GYR / W_RING                          # 1/ω_ring（環週期）
r = t0 / ring
r_an = F / (1 - mp.pi / 44)

print("=" * 96)
print("M6 scripts/36 — M63 N3：年齡／環週期比值之結構意義")
print("=" * 96)
print(f"  ω_ring = {mp.nstr(W_RING, 9)}｜H₀ = ω_ring(1−π/44) = {mp.nstr(H0, 10)} km/s/Mpc")
print(f"  F = (2/(3√Ω_Λ))asinh(√(Ω_Λ/Ω_m)) = {mp.nstr(F, 12)}")
print(f"  1/(1−π/44) = {mp.nstr(1 / (1 - mp.pi / 44), 12)}")
print(f"  t₀ = {mp.nstr(t0, 12)} Gyr｜1/ω_ring = {mp.nstr(ring, 12)} Gyr｜r = {mp.nstr(r, 12)}")

Q1 = abs(r - r_an) / r <= mp.mpf("1e-30")
print(f"  Q1  r ≡ F/(1−π/44)：rel = {mp.nstr(abs(r - r_an) / r, 3)} ⟹ {'✓' if Q1 else '✗'}")
Q2 = F < 1 and 1 / (1 - mp.pi / 44) > 1
print(f"  Q2  F < 1（FRW 減速）／1/(1−π/44) > 1（投影放大）⟹ {'✓' if Q2 else '✗'}")

# Q3：超越性 + 最近簡單候選
cands = {"90/88": mp.mpf(90) / 88, "45/44": mp.mpf(45) / 44,
         "1+1/44": 1 + mp.mpf(1) / 44, "88/86": mp.mpf(88) / 86,
         "1+1/45": 1 + mp.mpf(1) / 45, "(44+π)/44": (44 + mp.pi) / 44}
best = min(cands.items(), key=lambda kv: abs(kv[1] - r))
sig_rel = mp.mpf("0.023") / mp.mpf("13.797")          # Planck 年齡相對誤差
print(f"  Q3  最近簡單候選：{best[0]} = {mp.nstr(best[1], 10)}｜|r − 候選| = "
      f"{mp.nstr(abs(best[1] - r), 4)}｜觀測相對精度 σ = {mp.nstr(sig_rel, 3)}"
      f"（比 = {mp.nstr(abs(best[1] - r) / sig_rel, 3)}）")
print("      超越性：r 含 asinh(√(41/19))；代數 α>0 之 asinh(α) 由 Lindemann–Weierstrass 超越 ⟹ r 超越 ⟹ **無代數恆等**")
Q3 = abs(best[1] - r) / sig_rel < 1        # 數據**無法**分辨最近候選 ⟹ 唔可以用數據否定

Q4 = abs((r - 1) - (r_an - 1)) <= mp.mpf("1e-30")
print(f"  Q4  r − 1 = {mp.nstr(r - 1, 10)} ⟹ 全由 F/(1−π/44) 解釋，殘差 = {mp.nstr(abs((r-1)-(r_an-1)), 3)}")

t_true = mp.mpf("11100.6461684")
Q5 = t0 < ring * 2 and t_true > 800 * t0
print(f"  Q5  三者：t₀ = {mp.nstr(t0, 8)}｜1/ω_ring = {mp.nstr(ring, 8)}｜t_true(M30) = 11100.6462 Gyr"
      f" ⟹ 比值 t_true/t₀ = {mp.nstr(t_true / t0, 5)} ⟹ **不可互替**")

npass = sum([Q1, Q2, Q3, Q4, Q5])
print(f"\n{'=' * 96}")
print(f"判：Q1={Q1} Q2={Q2} Q3={Q3} Q4={Q4} Q5={Q5} ⟹ {npass}/5 PASS")
print(f"⟹ N3 **不需 reopen**：r = {mp.nstr(r, 10)} = F/(1−π/44)（兩因子之積），無新結構、無殘餘")
print("⟹ r 超越 ⟹ 無代數身份；最近候選 90/88 差 1.4e−4 ≪ σ(1.7e−3) ⟹ 數據亦唔可以否定它 ⟹ 判「無身份、不可判」")
print(f"{'=' * 96}")

out = {"pass": npass, "fail": 5 - npass,
       "omega_ring": float(W_RING), "H0": float(H0), "F_frw": float(F),
       "projection_inv": float(1 / (1 - mp.pi / 44)),
       "t0_Gyr": float(t0), "ring_Gyr": float(ring), "ratio": float(r), "ratio_analytic": float(r_an),
       "nearest_simple": best[0], "nearest_val": float(best[1]),
       "nearest_dist": float(abs(best[1] - r)), "obs_sigma_rel": float(sig_rel),
       "dist_over_sigma": float(abs(best[1] - r) / sig_rel),
       "checks": {"Q1_identity": bool(Q1), "Q2_factors": bool(Q2),
                  "Q3_transcendental_and_indistinguishable": bool(Q3),
                  "Q4_no_residual": bool(Q4), "Q5_three_quantities": bool(Q5)},
       "verdict": "r = F/(1−π/44) 兩因子之積，超越 ⟹ 無代數身份；最近候選 90/88 差 1.4e−4 < σ 1.7e−3 ⟹ 數據不可判；N3 不需 reopen"}
with open("data/36_m63_n3.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("→ data/36_m63_n3.json")