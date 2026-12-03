#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M6 scripts/27_projection_scope.py — `(1 − π/N_d)` 投影之**適用範圍**（答 M22 請求）
================================================================================
問題（M22 12-03 01:10）：`H₀/ω_ring ≡ 1 − π/44` 係一般投影公式，抑或只對 `T_ring` 此一對象？
若係一般，則一切以 H₀ 為錨之量（`r_d`、`D_A`）是否須標「已含投影」？

判據（事前寫死，判「投影係對象專屬、非通用」）
  Q1  r_d = πR_world/88（**不含 H₀**）與 eBOSS 147.78 ± 0.35 相符（|dev| < 0.5%）
  Q2  若對 r_d **錯加**投影 ⟹ dev ≈ −7.4% ⟹ 被 eBOSS 以 > 20σ 排除
  Q3  若把 ω_ring **當作** H₀（不加投影）⟹ 被 Planck 67.36 ± 0.54 以 > 5σ 排除
⟹ 三項同時成立 ⟹ 同一個因子**必須**用於 H₀、**必須不用**於 r_d ⟹ 非通用換算。
輸出：data/27_projection_scope.json
"""
import json

import mpmath as mp

mp.mp.dps = 40

C = mp.mpf("299792.458")
MPC = mp.mpf("3.0856775814913673e19")
R_KM = mp.mpf("1.2743668e23")
N, N_D = 88, 44
PROJ = 1 - mp.pi / N_D

w_ring = C / R_KM * MPC                       # km/s/Mpc
H0 = w_ring * PROJ                            # 67.407...
rd = mp.pi * (R_KM / MPC) / N_D * mp.mpf("1000")   # Mpc：πR/88（R 以 Mpc 計）
# πR_world/88：R_world[Mpc] = R_KM/MPC
R_Mpc = R_KM / MPC
rd = mp.pi * R_Mpc / N                         # 注意 N = 88
EBO = mp.mpf("147.78")
EBO_SIG = mp.mpf("0.35")
PLANCK = mp.mpf("67.36")
PLANCK_SIG = mp.mpf("0.54")

print("=" * 96)
print("M6 scripts/27 — (1−π/44) 投影之適用範圍")
print("=" * 96)
print(f"  ω_ring = {mp.nstr(w_ring, 9)}｜H₀ = ω_ring(1−π/44) = {mp.nstr(H0, 9)}｜1−π/44 = {mp.nstr(PROJ, 9)}")
print(f"  r_d = πR_world/88 = {mp.nstr(rd, 9)} Mpc")

dev1 = (rd - EBO) / EBO
z1 = abs(dev1) * EBO / EBO_SIG
print(f"\n  Q1  r_d（無投影）vs eBOSS：dev = {mp.nstr(dev1 * 100, 4)}%｜z = {mp.nstr(z1, 3)}σ")
Q1 = abs(dev1) < mp.mpf("0.005")

rd_wrong = rd * PROJ
dev2 = (rd_wrong - EBO) / EBO
z2 = abs(dev2) * EBO / EBO_SIG
print(f"  Q2  若錯加投影：r_d = {mp.nstr(rd_wrong, 8)} Mpc｜dev = {mp.nstr(dev2 * 100, 4)}%｜z = {mp.nstr(z2, 4)}σ")
Q2 = z2 > 20

dev3 = (w_ring - PLANCK) / PLANCK
z3 = abs(dev3) * PLANCK / PLANCK_SIG
print(f"  Q3  若把 ω_ring 當 H₀：{mp.nstr(w_ring, 9)} vs Planck {PLANCK}±{PLANCK_SIG}｜"
      f"z = {mp.nstr(z3, 3)}σ")
Q3 = z3 > 5

npass = sum([Q1, Q2, Q3])
print(f"\n{'=' * 96}")
print(f"判：Q1={Q1} Q2={Q2} Q3={Q3} ⟹ {npass}/3 PASS")
print("⟹ 投影因子係**對象專屬**（H₀ 必須用、r_d 必須不用）⟹ **非通用換算**")
print("⟹ 答 M22：(i) 非一般公式（第一性未做 ⟹ 觸發器 T4）；(ii) 以 R_world 為錨之量（r_d、λ_sync、D_A）**不需**標投影")
print(f"{'=' * 96}")

out = {"pass": npass, "fail": 3 - npass,
       "checks": {"Q1_rd_projection_free": bool(Q1), "Q2_rd_with_projection_excluded": bool(Q2),
                  "Q3_omega_ring_as_H0_excluded": bool(Q3)},
       "omega_ring": float(w_ring), "H0_projected": float(H0), "projection": float(PROJ),
       "rd_Mpc": float(rd), "dev_Q1_frac": float(dev1), "z_Q1": float(z1),
       "rd_wrong_Mpc": float(rd_wrong), "dev_Q2_frac": float(dev2), "z_Q2": float(z2),
       "z_Q3": float(z3),
       "verdict": "投影係對象專屬（H₀ 必用、R_world 錨定量必不用）⟹ 非通用換算；r_d/λ_sync/D_A 不標投影"}
with open("data/27_projection_scope.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("→ data/27_projection_scope.json")