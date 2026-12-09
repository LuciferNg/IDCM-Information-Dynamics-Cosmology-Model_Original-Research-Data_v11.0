#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""M6 scripts/34_b2_age_prediction.py — 新 B2 台賬項：宇宙年齡（零參數）＋ R2 供給曲線
================================================================================
兩部分
  A  **年齡預言**：框架給 `Ω_b:Ω_DM:Ω_Λ = 3:16:41`（O168）＋ `h = 0.67407087`（`docs/21` 投影）
     ⟹ 平坦 FRW 之年齡 `t₀ = (2/(3H₀√Ω_Λ))·asinh(√(Ω_Λ/Ω_m))`，**零新參數**。
     雙路互核：解析公式 vs 數值積分（dps 40），一致至 1e−20；再比 Planck 2018 `13.797 ± 0.023 Gyr`。
  B  **R2 供給曲線**：以真 PDG 156 條質量行，數「rel δ ≤ x」之個數隨 x 變化，
     對照 `docs/32` 之門檻 `1.88e−6`（size ≤ 0.05）⟹ 距可判有幾遠。

判據（事前寫死）
  P1  解析 vs 積分：`|t_analytic − t_integral| / t ≤ 1e−18`
  P2  年齡對 Planck：`|t₀ − 13.797| / 0.023 ≤ 2.0`（2σ 內）
  P3  供給：`rel δ ≤ 1.88e−6` 之**唯一** PDG 質量數 < 21 ⟹ 確認 R2 仍阻塞（非「等」而係「缺」）
  P4  供給曲線單調且於 `x = 1e−5` 時仍 < 21 ⟹ 門檻即使放寬 5× 亦不足
  P5  可行區（`n ≥ 21` ∧ `size ≤ 0.05`）在現有 PDG 表上 = **空集**
輸出：data/34_b2_age.json
"""
import json

import mpmath as mp

mp.mp.dps = 40

H0 = mp.mpf("67.407087")          # km/s/Mpc（docs/21 投影：ω_ring(1−π/44)）
OM, OL = mp.mpf(19) / 60, mp.mpf(41) / 60      # Ω_m, Ω_Λ（O168 家族 3:16:41）
GYR = mp.mpf("977.7922214")       # 1/(km/s/Mpc) in Gyr（IAU：3.0856775814913673e19 km/Mpc）

print("=" * 96)
print("M6 scripts/34 — B2 年齡預言 ＋ R2 供給曲線")
print("=" * 96)

# ── A：年齡，雙路互核 ─────────────────────────────────────────────────
t_an = (2 / (3 * H0 * mp.sqrt(OL))) * mp.asinh(mp.sqrt(OL / OM)) * GYR
f = lambda z: 1 / ((1 + z) * mp.sqrt(OM * (1 + z) ** 3 + OL))
t_int = (GYR / H0) * mp.quad(f, [0, 1, 10, 100, 1000, mp.inf])
rel = abs(t_an - t_int) / t_an
print(f"  A  解析 t₀ = {mp.nstr(t_an, 12)} Gyr｜積分 = {mp.nstr(t_int, 12)} Gyr｜rel = {mp.nstr(rel, 3)}")
P1 = rel <= mp.mpf("1e-18")

PL, PL_E = mp.mpf("13.797"), mp.mpf("0.023")
z_age = (t_an - PL) / PL_E
print(f"     對 Planck 2018：{mp.nstr(PL, 5)} ± {mp.nstr(PL_E, 3)} Gyr ⟹ **{mp.nstr(z_age, 4)}σ**"
      f"（差 {mp.nstr(t_an - PL, 4)} Gyr）")
P2 = abs(z_age) <= 2

# ── B：R2 供給曲線（真 PDG 表）────────────────────────────────────────
rows = json.load(open("/home/wsl/.hermes/cache/scratch/pdg2024/masses.json"))
uniq = {}
for r in rows:
    uniq.setdefault(round(r["m"], 2), r)
print(f"  B  PDG 2024 摘要表：{len(rows)} 條質量行 ⟹ 按值去重 {len(uniq)}")

curve = {}
for x in ("1e-7", "3e-7", "1e-6", "1.88e-6", "5e-6", "1e-5", "3e-5", "1e-4"):
    e = float(x)
    k = sum(1 for r in uniq.values() if r["rel"] <= e)
    curve[x] = k
    print(f"     rel δ ≤ {x:<8} 之質量數 = {k}")
THR = "1.88e-6"
n_thr = curve[THR]

# ── 可行性：n ≥ 21 ∧ size ≤ 0.05 是否存在於現有 PDG 表 ──────────────
span = max(r["m"] for r in uniq.values()) - min(r["m"] for r in uniq.values())
feas = []
for x in ("1.88e-6", "5e-6", "1e-5", "3e-5", "1e-4"):
    e = float(x)
    sub = [r for r in uniq.values() if r["rel"] <= e]
    nn = len(sub)
    if nn < 3:
        feas.append((x, nn, None)); continue
    dm = sum(r["e"] for r in sub) / nn
    ncand = nn * (nn - 1) * (nn - 2) // 6
    sz = 10 * 3 * dm / span * ncand      # Σ 10σ_eff/跨度 ≈ 10·√3·δ̄·N
    feas.append((x, nn, float(sz)))
print("  B' 可行區（n ≥ 21 ∧ size ≤ 0.05）：")
for x, nn, sz in feas:
    print(f"     δ ≤ {x:<8} n = {nn:>3}｜size ≈ {sz if sz is None else round(sz, 4)}"
          + ("  ← 可判" if (sz is not None and sz <= 0.05 and nn >= 21) else ""))
Q = [1 for x, nn, sz in feas if sz is not None and sz <= 0.05 and nn >= 21]
P3 = n_thr < 21
P4 = curve["1e-7"] <= curve["1e-6"] <= curve["1e-5"] and curve["1e-5"] < 21
print(f"  P3  門檻 {THR} 供給 = {n_thr}/21 ⟹ 仍缺 {21 - n_thr}")
print(f"  P4  曲線單調；x = 1e−5 時 = {curve['1e-5']}/21 ⟹ 放寬 5× 仍不足")

P5 = len(Q) == 0
print(f"  P5  可行區存在？{'是' if Q else '**否（空集）**'} ⟹ 現有 PDG 數據下 R2 **結構上不可判**（非「等」）")
npass = sum([P1, P2, P3, P4, P5])
print(f"\n{'=' * 96}")
print(f"判：P1={P1} P2={P2} P3={P3} P4={P4} P5={P5} ⟹ {npass}/5 PASS")
print(f"⟹ **新 B2 項**：`t₀ = {mp.nstr(t_an, 8)} Gyr`（零參數）vs Planck `13.797 ± 0.023` ⟹ {mp.nstr(z_age, 3)}σ")
print(f"⟹ R2 供給：門檻處只有 {n_thr} 個 ⟹ 阻塞語維持「缺 {21 - n_thr} 個 ~1.9e−6 質量」")
print(f"{'=' * 96}")

out = {"pass": npass, "fail": 5 - npass,
       "H0": float(H0), "Omega_m": float(OM), "Omega_L": float(OL),
       "age_analytic": float(t_an), "age_integral": float(t_int), "rel_diff": float(rel),
       "planck_age": 13.797, "planck_err": 0.023, "z_age": float(z_age),
       "supply_curve": curve, "n_at_threshold": n_thr, "shortfall": 21 - n_thr,
       "checks": {"P1_analytic_vs_integral": bool(P1), "P2_age_vs_planck": bool(P2),
                  "P3_supply_below_21": bool(P3), "P4_curve_monotone": bool(P4), "P5_no_feasible_region": bool(P5)},
       "feasible": [{"delta": x, "n": nn, "size": sz} for x, nn, sz in feas],
       "verdict": f"t0={float(t_an):.6f} Gyr 零參數（{float(z_age):+.2f}σ）；R2 門檻供給僅 {n_thr}/21"}
with open("data/34_b2_age.json", "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)
print("→ data/34_b2_age.json")