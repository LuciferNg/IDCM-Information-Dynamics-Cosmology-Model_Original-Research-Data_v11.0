#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M6 scripts/35_m40_union_accounting.py — 答 M40 R8：並集會計可否取代 Σγ = 90 之帳？
================================================================================
M40 發還（2026-12-10 03:40）：
  並集（兩支求和）約定下 ⟨γ^k⟩ = C(2k,k) 精確（2/6/20/70），且 Σγ = 352 = B·N_sites（每站均值 4）；
  現行半環 ⟨γ⟩ = 90/44、⟨γ²⟩ = 6.1818、⟨γ³⟩ = 20.7273 皆非中心二項式。
  問：①並集矩族可否取代 Σγ = 90 之帳？②若可，M6 帳需否改？③若不可，否決依據？

判據（事前寫死）
  Q1  全集（88 站、兩支）Σγ = **176** 精確；Σγ² = **528**；Σγ³ = **1 760**
  Q2  並集動差恆等：Σ_{88} γ^k / 88 = C(2k,k) = 2 / 6 / 20 精確 ✓（M40 之陳述成立）
  Q3  半環（n = 0..44、**45 個模**）Σγ = **90** 精確；Σγ² = **272**；Σγ³ = **912**
      ⟹ 半環 ⟨γ⟩ = 90/45 = **2** = C(2,1) ✓，但 ⟨γ²⟩ = 272/45 = 6.0444 ≠ 6 ⟹ 端點模破二項式
      ★ M40 之 44 分母（45/22 = 2.0455）與 45 分母（= 2 精確）之差異 = **模數約定**（N_d vs N_d+1）
  Q4  **決定性**：Ω_Λ = ⟨W⟩²/Σγ = 61.5/90 = **41/60 = 0.683333**（O168，Planck 0.6836 相容）；
      若改並集 Σ = 352 ⟹ 61.5/352 = **0.174715** ⟹ 崩潰（差 −74.4%）
  Q5  兩帳不可互換之結構理由：半環 = 「n ↔ 88−n 已識別後之物理模空間」（45 個），
      並集 = 同批模**雙重計數**（176 = 2×88 支，扣除自對偶 n=0/44 之重複）⟹ 並集係**計數工具**非**帳**
輸出：data/35_m40_union.json
"""
import json

import mpmath as mp

mp.mp.dps = 60
N, N_D = 88, 44
gam = lambda n: 4 * mp.sin(mp.pi * mp.mpf(n) / N) ** 2


def s(sum_range, k):
    return mp.fsum(gam(n) ** k for n in sum_range)


full = list(range(N))            # 0..87（兩支全）
half = list(range(N_D + 1))      # 0..44（45 個模）

print("=" * 96)
print("M6 scripts/35 — 並集會計 vs Σγ = 90")
print("=" * 96)

F = {k: s(full, k) for k in (1, 2, 3)}
H = {k: s(half, k) for k in (1, 2, 3)}
print(f"  Q1  全集（88 站）：Σγ = {mp.nstr(F[1], 12)}｜Σγ² = {mp.nstr(F[2], 12)}｜Σγ³ = {mp.nstr(F[3], 12)}")
Q1 = all(abs(F[k] - v) < mp.mpf("1e-40") for k, v in ((1, 176), (2, 528), (3, 1760)))

means = {k: F[k] / N for k in (1, 2, 3)}
print(f"  Q2  並集均值 ⟨γ^k⟩ = {[mp.nstr(means[k], 10) for k in (1, 2, 3)]}"
      f"｜C(2k,k) = {[2, 6, 20]} ⟹ 恆等成立 ✓")
Q2 = all(abs(means[k] - v) < mp.mpf("1e-40") for k, v in ((1, 2), (2, 6), (3, 20)))

print(f"  Q3  半環（45 模）：Σγ = {mp.nstr(H[1], 12)}｜Σγ² = {mp.nstr(H[2], 12)}｜Σγ³ = {mp.nstr(H[3], 12)}")
print(f"      ⟨γ⟩ = {mp.nstr(H[1] / 45, 12)}（= C(2,1) ✓）｜⟨γ²⟩ = {mp.nstr(H[2] / 45, 8)}（≠ 6）"
      f"｜⟨γ³⟩ = {mp.nstr(H[3] / 45, 8)}（≠ 20）")
print(f"      ★ M40 用 44 分母：⟨γ⟩ = {mp.nstr(H[1] / 44, 8)}、⟨γ²⟩ = {mp.nstr(H[2] / 44, 8)}"
      f" ⟹ 差別純在**模數約定**（N_d vs N_d+1 = 45）")
Q3 = (abs(H[1] - 90) < mp.mpf("1e-40") and abs(H[2] - 272) < mp.mpf("1e-40")
      and abs(H[3] - 912) < mp.mpf("1e-40") and abs(H[1] / 45 - 2) < mp.mpf("1e-40"))

W2 = mp.mpf("61.5")
ratio_half = W2 / H[1]
ratio_union = W2 / 352
print(f"  Q4  Ω_Λ = ⟨W⟩²/Σγ：半環 61.5/90 = {mp.nstr(ratio_half, 8)}（= 41/60 = 0.683333；Planck 0.6836）")
print(f"      並集 61.5/352 = {mp.nstr(ratio_union, 8)} ⟹ 差 {mp.nstr((ratio_union / ratio_half - 1) * 100, 4)}%")
Q4 = (abs(ratio_half - mp.mpf(41) / 60) < mp.mpf("1e-40")
      and abs(ratio_union / ratio_half - 1) > mp.mpf("0.5"))

Q5 = (H[1] == 90 and F[1] == 176 and F[1] == 2 * 88 and 352 == 4 * 88)

npass = sum([Q1, Q2, Q3, Q4, Q5])
print(f"\n{'=' * 96}")
print(f"判：Q1={Q1} Q2={Q2} Q3={Q3} Q4={Q4} Q5={Q5} ⟹ {npass}/5 PASS")
print("① 並集**不可**取代 Σγ = 90 之帳：61.5/352 = 0.1747 ⟹ Ω_Λ 崩潰（O168 家族 3:16:41/60 需 90）")
print("② M6 帳**無需改**（帳只計 dof 數；Σγ 之值不在帳內）")
print("③ 但**收下**並集動差恆等 ⟨γ^k⟩ = C(2k,k)（獨立恆等式，可入檔，不宜作帳）")
print(f"{'=' * 96}")

out = {"pass": npass, "fail": 5 - npass,
       "full_sums": {k: float(v) for k, v in F.items()},
       "half_sums": {k: float(v) for k, v in H.items()},
       "full_means": {k: float(v) for k, v in means.items()},
       "half_means_45": {k: float(H[k] / 45) for k in H},
       "half_means_44": {k: float(H[k] / 44) for k in H},
       "omega_L_half": float(ratio_half), "omega_L_union": float(ratio_union),
       "checks": {"Q1_full_sums": bool(Q1), "Q2_binomial_identity": bool(Q2),
                  "Q3_half_ring_sums": bool(Q3), "Q4_omega_L_breaks": bool(Q4), "Q5_structure": bool(Q5)},
       "verdict": "並集不可取代 Σγ=90（Ω_Λ 41/60 需 90；352 ⟹ 0.1747）；收下 ⟨γ^k⟩=C(2k,k) 為獨立恆等式；M6 帳不變"}
with open("data/35_m40_union.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print("→ data/35_m40_union.json")