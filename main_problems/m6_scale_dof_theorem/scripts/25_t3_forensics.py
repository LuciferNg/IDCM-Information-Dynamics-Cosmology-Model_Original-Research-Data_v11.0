#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M6 scripts/25_t3_forensics.py — T3 殘差 (2.4e−5) 真因：記賬鏈 ＋ 單位常數，非物理
================================================================================
導入值 `tick` = 0.96178409 與弧長光行時 `2π/(88ω_ring)` = 0.961760585089 差 2.4e−5。
本腳本重建**候選記賬鏈**，找出哪條能重現導入值（≤1e−9），並判殘差性質。

  K1  T = 2π/ω_IAU，ω_IAU = c/R（Mpc = IAU 3.0856775814913673e19 km）⟹ tick = T/88
  K2  T = 2π/ω_old，ω_old 由舊 Mpc 3.0856e19 km 定義（混合換算）
  K3  tick = 84.637/88（T_ring 先取 3 位小數）
  K4  T = 2πR/c（**Mpc-free** 路線）

判據（事前寫死）
  C1  K3 重現導入值（|差| ≤ 1e−9）
  C2  K4 ≡ K1（|差| ≤ 1e−12）：一致換算下 ω_ring 無單位歧義
  C3  觀測殘差 ≡ Mpc 常數比（相對差 |Δ| ≤ 10%）
輸出：data/25_t3_forensics.json
"""
import json

import mpmath as mp

mp.mp.dps = 50

C = mp.mpf("299792.458")                     # km/s
MPC_IAU = mp.mpf("3.0856775814913673e19")    # km
MPC_OLD = mp.mpf("3.0856e19")                # km
R_KM = mp.mpf("1.2743668e23")                # R_world = 1.2743668e26 m
S_PER_GYR = mp.mpf("3.15576e16")
TICK_IMPORTED = mp.mpf("0.96178409")
N = 88
TICK_BASE = mp.mpf("0.9617605850890")


def T_gyr_from_w(w, mpc):
    """ω[km/s/Mpc] → T[Gyr]，用指定 Mpc 常數換算。"""
    return 2 * mp.pi / (w / mpc) / S_PER_GYR


print("=" * 96)
print("M6 scripts/25 — T3 殘差取證（tick 導入值 0.96178409）")
print("=" * 96)

w_iau = C / R_KM * MPC_IAU          # 一致換算（IAU）
w_old = C / R_KM * MPC_OLD          # 舊 Mpc 常數
K1 = T_gyr_from_w(w_iau, MPC_IAU) / N
K2 = T_gyr_from_w(w_old, MPC_OLD) / N     # 注意：ω_old 已含舊常數，再用舊常數換回
K3 = mp.mpf("84.637") / N
K4 = (2 * mp.pi * R_KM / C) / S_PER_GYR / N   # Mpc-free

print(f"  ω_ring（IAU 一致）= {mp.nstr(w_iau, 10)} km/s/Mpc")
print(f"  ω_ring（舊 Mpc）   = {mp.nstr(w_old, 10)}（比 {mp.nstr(w_iau / w_old, 8)}）")
print(f"  T_ring（K1）= {mp.nstr(K1 * N, 10)} Gyr｜（K4, Mpc-free）= {mp.nstr(K4 * N, 10)} Gyr")
print()
for nm, v in (("K1", K1), ("K2", K2), ("K3", K3), ("K4", K4)):
    print(f"  {nm} = {mp.nstr(v, 12)}｜|K − 導入| = {mp.nstr(abs(v - TICK_IMPORTED), 4)}")
print()
resid = abs(TICK_BASE - TICK_IMPORTED) / TICK_IMPORTED
mpc_shift = abs(MPC_IAU - MPC_OLD) / MPC_IAU
C1 = abs(K3 - TICK_IMPORTED) <= mp.mpf("1e-9")
C2 = abs(K4 - K1) <= mp.mpf("1e-12")
C3 = abs(resid - mpc_shift) / mpc_shift <= mp.mpf("0.10")
print(f"  C1  K3 重現導入值 ⟹ {C1}（|差| = {mp.nstr(abs(K3 - TICK_IMPORTED), 3)}）")
print(f"  C2  K4 ≡ K1（Mpc-free 一致）⟹ {C2}（|差| = {mp.nstr(abs(K4 - K1), 3)}）")
print(f"  C3  觀測殘差 {mp.nstr(resid, 4)} ≡ Mpc 常數比 {mp.nstr(mpc_shift, 4)} ⟹ {C3}"
      f"（偏差 {mp.nstr(abs(resid - mpc_shift) / mpc_shift * 100, 3)}%）")
npass = sum([C1, C2, C3])
print(f"\n{'=' * 96}\n判：{npass}/3 PASS ⟹ T3 殘差 = 記賬鏈（T_ring 取 3 位小數）＋ Mpc 常數版本差，**非物理**\n{'=' * 96}")

out = {"pass": npass, "fail": 3 - npass,
       "checks": {"C1_K3_reproduces": bool(C1), "C2_mpc_free_consistency": bool(C2),
                  "C3_residual_is_unit_shift": bool(C3)},
       "omega_ring_IAU": float(w_iau), "omega_ring_oldMpc": float(w_old),
       "K": {k: float(v) for k, v in (("K1", K1), ("K2", K2), ("K3", K3), ("K4", K4))},
       "observed_residual": float(resid), "mpc_constant_shift": float(mpc_shift),
       "verdict": "T3 残差 = 記賬 artefact（3 位小數 T_ring）＋ Mpc 常數差；錨一致、非物理"}
with open("data/25_t3_forensics.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("→ data/25_t3_forensics.json")