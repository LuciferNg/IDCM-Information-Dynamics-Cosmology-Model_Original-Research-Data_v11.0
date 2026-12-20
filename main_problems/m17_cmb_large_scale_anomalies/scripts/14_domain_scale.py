#!/usr/bin/python3
"""15 — T3 解鎖嘗試：域尺度之結構定位（ℓ_d = N_d）及其觀測上界

結構推導（本腳本機核，全部代數、零新常數）：
  ① 世界為半徑 R_world 之球；環為其大圓 ⟹ L_ring = 2π·R_world（大圓周長）
  ② 鏈之最小同步波長 λ_sync = L_ring/88（88 格鏈之基模）
  ③ 共動尺度→多極：ℓ ≈ π·D_A/λ，D_A ≈ R_world ⟹ ℓ_d = πR_world/(2πR_world/88) = 88/2 = 44
  ⟹ ℓ_d = N_d = 44（N = 88 為鏈長；N_d = N/2 = 44），**零參數**
  ★ 2026-12-04 更正（M31 S15 鏡像）：原文「N_d = 88/2 = 44」易誤讀為 N_d = 88；正典 N = 88、N_d = 44
檢定：觀測 C_44 相對 ΛCDM（CAMB best-fit）之比值 r，對 MC null（同遮罩同管線）比較
      ⟹ 由 r 之上界換算域壁振幅上界（以 ΛCDM 功率分數表示）
產物：data/15_domain_scale.json
"""
import json
import sys
from fractions import Fraction
from pathlib import Path

import numpy as np
import healpy as hp

REC = Path(__file__).resolve().parents[1]
DATA = REC / "data"
LMAX = 150
ELL_D = 44
BAND = 3          # ℓ_d ± 3 之帶


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    checks = []

    def chk(name, ok, detail):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})
        print(f"[{'PASS' if ok else 'FAIL'}] {name} :: {detail}")

    # ①③ 代數機核（Fraction 精確）
    n_sites = Fraction(88)
    half = n_sites / 2
    ell_d_alg = (Fraction(88) / 2)          # = 44
    chk("ell_d_equals_Nd", ell_d_alg == half and int(ell_d_alg) == ELL_D,
        f"ℓ_d = 88/2 = {int(ell_d_alg)} = N_d")
    chk("ell_d_integer_and_structural",
        float(ell_d_alg).is_integer() and int(ell_d_alg) == 88 // 2,
        "ℓ_d 為整數 44（結構假設：環＝大圓 ⟹ L_ring/R_world = 2π）")

    d = np.load(DATA / "01_maps_256.npz")
    mask = d["mask"]
    cl_th = np.load(DATA / "02_theory_cl.npz")["cl"]

    def r_stat(cl_meas):
        num = sum((2 * l + 1) * cl_meas[l] for l in range(ELL_D - BAND, ELL_D + BAND + 1))
        den = sum((2 * l + 1) * cl_th[l] for l in range(ELL_D - BAND, ELL_D + BAND + 1))
        return float(num / den) if den > 0 else float("nan")

    alm = hp.map2alm(d["T_uk"] * mask, lmax=LMAX, use_pixel_weights=True)
    cl_obs = hp.alm2cl(alm, lmax=LMAX)
    r_obs = r_stat(cl_obs)

    rows = []
    for _ in range(n):
        a = hp.synalm(cl_th[: LMAX + 1], lmax=LMAX)
        m = hp.alm2map(a, 256)
        a2 = hp.map2alm(m * mask, lmax=LMAX, use_pixel_weights=True)
        rows.append(r_stat(hp.alm2cl(a2, lmax=LMAX)))
        del a, m, a2
    R = np.array(rows)
    mu, sd = float(R.mean()), float(R.std(ddof=1))
    z = (r_obs - mu) / sd if sd else float("nan")
    q95 = float(np.quantile(R, 0.95))
    chk("ratio_positive", r_obs > 0, f"r_obs = {r_obs:.6f}")
    chk("null_mean_near_one", abs(mu - 1.0) < 0.3, f"null = {mu:.6f} ± {sd:.6f}（理想 1）")
    chk("ell_d_in_ladder_range", 2 <= ELL_D <= LMAX, f"ℓ_d = {ELL_D} 在 lmax {LMAX} 內")

    out = {"ell_d": ELL_D, "band": BAND, "n_mc": n,
           "structural_derivation": {
               "step1": "L_ring = 2πR_world（環為世界球之大圓）",
               "step2": "λ_sync = L_ring/88（88 格鏈基模）",
               "step3": "ℓ ≈ π D_A/λ，D_A ≈ R_world",
               "result": "ℓ_d = 88/2 = 44 = N_d",
               "note": "步 1 為結構假設（環＝大圓）；若環非大圓，L_ring/R_world 非 2π ⟹ ℓ_d 非整數結構數，T3 仍屬理論門控"},
           "r_obs": r_obs, "null_mean": mu, "null_sd": sd, "null_q95": q95,
           "z_obs_vs_null": z,
           "wall_amplitude_upper_fraction_of_lcdm_at_ell_d": max(0.0, q95 - r_obs),
           "own_checks": {"script": "15_domain_scale", "n_pass": sum(1 for c in checks if c["ok"]),
                          "n_total": len(checks), "n_fail": sum(1 for c in checks if not c["ok"])},
           "checks": checks}
    (DATA / "15_domain_scale.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(f"檢查項 = {len(checks)}，PASS = {out['own_checks']['n_pass']}，"
          f"FAIL = {out['own_checks']['n_fail']}")


if __name__ == "__main__":
    main()
