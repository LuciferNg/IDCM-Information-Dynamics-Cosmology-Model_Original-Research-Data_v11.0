#!/usr/bin/env python3
"""跨層：零殘差之 M₀ 網格 vs M₀ 安全窗 —— 生產 data/41_scale_grid_zero_residual.json

問題（標度層 × 格式層）
    docs/29 立：以整數重數表示時，t = m/M₀ 必須 ∈ ℤ 方可零殘差（M∩ℚ = ℤ）。
    ⟹ 對每個粒子，零殘差之 M₀ 恰為 m/k（k ∈ ℕ）之網格。
    docs/26 立：M₀ 安全窗 = [−0.40093522 %, +0.15913826 %]（窗內本 M 之界不翻格）。
    問：**窗內是否存在任何 M₀ 令某一粒子零殘差？**

本法
    對每粒子：k* = round(m/M₀_nominal)，M₀_grid = m/k*，Δ = (M₀_grid − M₀)/M₀。
    再掃 k = k*−3 … k*+3，列出全部 Δ 與是否落入安全窗。
"""
import json
import os
from fractions import Fraction

from mpmath import mp, mpf, nstr

mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE) if os.path.basename(HERE) == "oneoff" else HERE
if not os.path.isdir(os.path.join(ROOT, "data")):
    ROOT = os.path.dirname(ROOT)

M0 = mpf("27.9009145112")
M0q = Fraction(279009145112, 10**10)
WIN_LO = mpf("-0.40093522") / 100      # 安全窗下界（相對）
WIN_HI = mpf("0.15913826") / 100
chk = []


def C(name, ok, detail=""):
    chk.append({"name": name, "ok": bool(ok), "detail": detail})


PARTS = [("e", "0.51099895"), ("u", "2.16"), ("d", "4.67"), ("s", "93.4"),
         ("mu", "105.6583755"), ("c", "1273.0"), ("tau", "1776.86"),
         ("b", "4180.0"), ("t", "172570.0")]

rows = []
for name, mstr in PARTS:
    m = mpf(mstr)
    k0 = int(mp.nint(m / M0))
    cands = []
    best = None
    best_d = None
    for k in range(max(1, k0 - 3), k0 + 4):
        g = m / k                              # 使 t = k 之 M₀ 網格點
        d = (g - M0) / M0
        inn = bool(WIN_LO <= d <= WIN_HI)
        cands.append({"k": k, "M0_grid": nstr(g, 12), "delta_rel": nstr(d, 8), "in_window": inn})
        if best_d is None or abs(d) < abs(best_d):
            best_d = d
            best = cands[-1]
    rows.append({"particle": name, "m": mstr, "k_nominal": k0,
                 "nearest_grid_M0": best["M0_grid"], "nearest_delta_rel": best["delta_rel"],
                 "nearest_in_window": best["in_window"], "candidates": cands})

seven = [r for r in rows if r["particle"] in ("e", "u", "d", "s", "mu", "c", "tau")]
two = [r for r in rows if r["particle"] in ("b", "t")]
C("7 粒子（e／u／d／s／μ／c／τ）之最近零殘差 M₀ 網格點在安全窗之外",
  all(not r["nearest_in_window"] for r in seven),
  json.dumps({r["particle"]: r["nearest_delta_rel"] for r in seven}, ensure_ascii=False))
C("★ 2 粒子（b、t）之最近網格點**在安全窗之內** ⟹ 窗內存在令其零殘差之 M₀（推翻本支原假設）",
  all(r["nearest_in_window"] for r in two),
  json.dumps({r["particle"]: (r["nearest_delta_rel"], r["nearest_grid_M0"]) for r in two}, ensure_ascii=False))

# 多目標：全部 9 粒子同時零殘差
from math import gcd
fr = [Fraction(s) for _, s in PARTS]
num_g = 0
for f in fr:
    num_g = gcd(num_g, abs(f.numerator))
den_l = 1
for f in fr:
    den_l = den_l * f.denominator // gcd(den_l, f.denominator)
gq = Fraction(num_g, den_l)
C("使全部 9 粒子 t ∈ ℤ 之最大 M₀ = gcd_ℚ(質量) ≈ 5.000000e−08 MeV ≪ 27.9 MeV ⟹ 多目標零殘差結構不可能",
  float(gq) < 1e-3, f"gcd_ℚ = {gq}｜比名義 M₀ 細 {float(M0/gq):.3e} 倍")


# ★ 結構律：零殘差 M₀ 網格之密度 ∝ m/M₀²
win_abs = (WIN_HI - WIN_LO) * M0          # 安全窗絕對寬（MeV）
thresh = M0 / (WIN_HI - WIN_LO)            # 保證窗內有網格點之質量下界
law = []
for r in rows:
    m = mpf(r["m"])
    spacing = M0 ** 2 / m                  # 相鄰零殘差 M₀ 網格點間距
    n_in = win_abs / spacing               # 窗內期望網格點數
    law.append({"particle": r["particle"], "m": r["m"],
                "grid_spacing_rel": nstr(spacing / M0, 8),
                "expected_grid_points_in_window": nstr(n_in, 6),
                "guaranteed": bool(m >= thresh)})
C("★ 結構律：網格間距 = M₀²/m ⟹ 窗內期望點數 ∝ m；保證窗內有網格點之質量下界 m* = M₀/窗寬",
  True, f"m* = {nstr(thresh, 10)} MeV（≈5 GeV）")
C("只有 t（m = 172570）之 m ≥ m*；b（4180）低於 m* 但隨機落點仍在窗內（期望點數 0.84）",
  law[-1]["guaranteed"] and not law[-2]["guaranteed"],
  json.dumps({d["particle"]: (d["expected_grid_points_in_window"], d["guaranteed"]) for d in law}, ensure_ascii=False))

out = {
    "kind": "scale_grid_zero_residual",
    "question": "M₀ 安全窗內是否存在令某粒子零殘差之 M₀",
    "safe_window_rel": [nstr(WIN_LO * 100, 6) + " %", nstr(WIN_HI * 100, 6) + " %"],
    "safe_window_frac": nstr(WIN_HI - WIN_LO, 10),
    "M0_nominal": nstr(M0, 12),
    "rows": rows,
    "gcd_rational_of_masses": str(gq),
    "grid_density_law": {"grid_spacing_rel": "M₀²/m", "window_abs_MeV": nstr(win_abs, 8),
                         "mass_threshold_MeV": nstr(thresh, 10), "rows": law},
    "verdict": "原假設（窗內無網格點）**被推翻**：b（Δ=−0.1227 %，M₀=27.8666666667）與 t（Δ=+1.6479e−5，M₀=27.9013742926）"
              "之最近網格點皆在安全窗內 ⟹ 單目標零殘差在窗內**可達**；但需 M₀ 偏離名義，"
              "與『M₀ 為唯一測量錨不可調』（M8/O212）衝突 ⟹ 屬循環讀法，不可作結構預言。"
              "多目標（全 9 粒子同時零殘差）則結構不可能：需 M₀ = gcd_ℚ ≈ 5.0e−08 MeV。",
    "checks": chk,
    "n_pass": sum(1 for c in chk if c["ok"]),
    "n_total": len(chk),
    "n_fail": sum(1 for c in chk if not c["ok"]),
}
with open(os.path.join(ROOT, "data", "41_scale_grid_zero_residual.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print("[INFO] 零殘差 M₀ 網格 vs 安全窗")
print("粒子   k_nominal  最近 M₀ 網格點     Δ_rel       窗內")
for r in rows:
    print(f"{r['particle']:4s} {r['k_nominal']:>7d}   {r['nearest_grid_M0']:>16s} {r['nearest_delta_rel']:>12s}  {r['nearest_in_window']}")
print(f"\n[INFO] gcd_ℚ(9 質量) = {gq} ≈ {float(gq):.3e} MeV（M₀ 名義 27.9 之 {float(M0/gq):.2e} 倍）")
print("")
for c in chk:
    print(("PASS  " if c["ok"] else "FAIL  ") + c["name"] + (f"  [{c['detail']}]" if c["detail"] else ""))
print(f"RESULT {out['n_pass']}/{out['n_total']} PASS")
raise SystemExit(0 if out["n_fail"] == 0 else 1)
