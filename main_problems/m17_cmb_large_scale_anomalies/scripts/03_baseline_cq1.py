#!/usr/bin/python3
"""M17 / 03 — CQ1：v11 自家 11 異常基線（SMICA I × 官方 common mask × 內建 beam）

只做觀測，不引入任何 IDCM 常數（CQ1 輸入門 = 免輸入）。
產物: data/03_baseline.json, data/03_cl.npz, data/run_03_baseline.log
"""
import json
import sys
from pathlib import Path

import numpy as np
import healpy as hp

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib_m17 as L  # noqa: E402

HERE = Path(__file__).resolve().parent
REC = HERE.parent
DATA = REC / "data"

checks = []


def chk(tag, ok, detail):
    checks.append({"tag": tag, "ok": bool(ok), "detail": str(detail)})
    print(("[PASS] " if ok else "[FAIL] ") + tag + " :: " + str(detail))


def main():
    T, mask, fsky, beam, lmax, nside = L.load_maps(DATA)
    chk("inputs", T.size == 12 * nside ** 2,
        f"npix={T.size} nside={nside} lmax={lmax} f_sky={fsky:.6f}")

    alm, k256 = L.masked_alm(T, mask, beam, lmax=lmax, nside=nside)
    idx = L.packed_index(lmax)
    chk("alm_packed_size", alm.size == (lmax + 1) * (lmax + 2) // 2,
        f"size={alm.size} expect={(lmax+1)*(lmax+2)//2}")
    # 索引表自檢：a_20 = 1 ⟹ 圖應為 Y_20（極大 = sqrt(5/16π)·2）
    a_probe = np.zeros_like(alm)
    a_probe[idx[2, 0]] = 1.0
    y20 = hp.alm2map(a_probe, nside=nside, lmax=lmax, verbose=False)
    analytic = float(np.sqrt(5 / (16 * np.pi)) * 2.0)
    chk("index_convention", abs(float(y20.max()) - analytic) < 1e-3,
        f"max(Y_20)={y20.max():.6f} 解析={analytic:.6f}")

    cl = L.cls_from_alm(alm)
    chk("cl_finite", bool(np.all(np.isfinite(cl[2:]))),
        f"min={cl[2:].min():.3e} max={cl[2:].max():.3e}")

    # --- 通道 1: f ---
    f, fnum, fden = L.stat_f(cl)
    chk("f_definition", 0.0 <= f <= 1.0, f"f={f:.6f} num={fnum:.6e} den={fden:.6e}")

    # --- 通道 2: κ₃ ---
    chk("cb_norm_l6_convention", abs(L.cb_norm(6) - (-1.230469384)) < 1e-8,
        f"C_6={L.cb_norm(6):.9f}（M22 docs/13 §3.1 之 -1.230469384）")
    k3 = {}
    for l in L.KAPPA3_ELLS:
        val, I1, I3 = L.kappa3(alm, idx, l)
        k3[str(l)] = {"kappa3": val, "I1": I1, "I3": I3, "cb_norm": L.cb_norm(l)}
    chk("kappa3_finite", all(np.isfinite(v["kappa3"]) for v in k3.values()),
        " ".join(f"l{l}={k3[str(l)]['kappa3']:+.6f}" for l in L.KAPPA3_ELLS[:5]))
    # 幅度不變性（κ₃ 對 a→c·a 應不變）
    c = 3.7
    v2, _, _ = L.kappa3(alm * c, idx, 6)
    chk("kappa3_scale_invariance", abs(v2 - k3["6"]["kappa3"]) < 1e-10 * max(1.0, abs(v2)),
        f"κ₃(6) 原={k3['6']['kappa3']:+.10f} ×{c}={v2:+.10f}")

    # --- 通道 3: 零位帶 ---
    zb = {str(l): L.stat_zero_band(cl, l, lmax) for l in L.ZERO_BAND}
    chk("zero_band_sum_le_1", sum(zb.values()) <= 1.0, f"sum={sum(zb.values()):.6f}")

    # --- 觀測基線量 ---
    cl150 = cl[:lmax + 1]
    d2, d3 = L.dl(cl150, 2), L.dl(cl150, 3)
    c_pi = float(L.ctheta_curve(cl150, [180.0])[0])
    s_half = L.stat_s_half(cl150, lmax=lmax)
    r27 = L.stat_r27(cl150)
    var16, var16_n = L.stat_sigma16(T, mask, nside=nside)
    qo_ang = L.quad_oct_angle(alm, idx, lmax=lmax, nside=nside)

    # 冷斑：4.17° FWHM 平滑後之最小值（與 P4 同定義，v11 重算）
    # 全部按 RING（hp.smoothing 輸出 RING；T 已於 01 轉 RING）
    sm = hp.smoothing(T, fwhm=np.deg2rad(4.17), lmax=lmax, verbose=False)
    th_cs, ph_cs = hp.pix2ang(nside, hp.ang2pix(nside, 209.0, -57.0, lonlat=True),
                              lonlat=True)
    chk("coldspot_ordering_guard", abs(th_cs - 209.0) < 0.3 and abs(ph_cs + 57.0) < 0.3,
        f"冷斑方向回查 (l,b)=({th_cs:.4f},{ph_cs:.4f})（nside256 像素 13.7′，容差 0.3°）")
    t_cs = float(sm[hp.ang2pix(nside, 209.0, -57.0, lonlat=True)])
    chk("coldspot_value_at_known_position", abs(t_cs - (-134.19)) / 134.19 < 0.01,
        f"4.17° 平滑 @(209°,−57°) = {t_cs:.3f} μK（已立事實 −134.19，偏差 "
        f"{100*abs(t_cs+134.19)/134.19:.3f}%）")
    sm_masked = np.where(k256 > 0.5, sm, np.inf)
    ipix = int(np.argmin(sm_masked))
    tmin = float(sm_masked[ipix])
    lon, lat = hp.pix2ang(nside, ipix, lonlat=True)
    chk("coldspot_exists", tmin < -100,
        f"T_min={tmin:.4f} μK @ (l,b)=({lon:.2f}°,{lat:.2f}°)")

    # 對照：全天空（無 mask）以量化 mask 效應
    alm_fs = hp.map2alm(T, lmax=lmax, use_pixel_weights=True)
    alm_fs = hp.almxfl(alm_fs, 1.0 / L.deconv_factor(beam, nside, lmax))
    cl_fs = L.cls_from_alm(alm_fs)
    f_fs, _, _ = L.stat_f(cl_fs)
    var16_fs, _ = L.stat_sigma16(T, np.ones_like(mask), nside=nside)

    # 遮罩 vs 全天空 C_ℓ（供 docs/02 §5 表；衍生值必須落 data，禁只在文檔手打）
    cmp_ells = [2, 3, 4, 10, 27, 150]
    cls_cmp = {}
    for l in cmp_ells:
        cm, cf = float(cl[l]), float(cl_fs[l])
        cls_cmp[str(l)] = {"masked": cm, "fullsky": cf, "ratio": cm / cf}

    # 慣例自檢之解析常數（供 docs/02 §3 引用；衍生值必須落 data）
    y20_max_analytic = float(np.sqrt(5 / (16 * np.pi)) * 2.0)
    y20_cube_analytic = float(2 * np.pi * (27 * 2 / 7 - 27 * 2 / 5 + 9 * 2 / 3 - 2)
                              * (5 / (16 * np.pi)) ** 1.5)
    lib_selfcheck = {"y20_max_analytic": y20_max_analytic,
                     "y20_cube_analytic": y20_cube_analytic}

    npass = sum(1 for c in checks if c["ok"])
    var_tot = float(np.var(T))
    out = {
        "pipeline": {"map": "SMICA I (K→μK)", "mask": "COM_Mask_CMB-common-Mask-Int_2048_R3.00",
                     "nside": nside, "lmax": lmax, "f_sky": fsky,
                     "beam": "INT_BEAM in-file", "deconv": "beam×pixwin",
                     "mask_apply": "map×mask then map2alm(use_pixel_weights)"},
        "channel_f": {"f": f, "num": fnum, "den": fden, "f_fullsky": f_fs},
        "channel_kappa3": k3,
        "channel_zero_band": zb,
        "baseline": {
            "D2": d2, "D3": d3, "C_pi": c_pi, "S_half": s_half, "R27": r27,
            "sigma2_16": var16, "sigma2_16_north": var16_n, "sigma2_16_fullsky": var16_fs,
            "quad_oct_angle_deg": qo_ang,
            "coldspot_Tmin_uk": tmin, "coldspot_lon": lon, "coldspot_lat": lat,
            "coldspot_at_known_uk": t_cs,
            "sigma2_total": var_tot, "ratio_sigma16_total": var16 / var_tot,
            "cl_masked_vs_fullsky": cls_cmp,
            "lib_selfcheck": lib_selfcheck,
        },
        "own_checks": {"script": "03_baseline", "n_pass": npass,
                       "n_total": len(checks), "n_fail": len(checks) - npass},
        "checks": checks,
    }
    (DATA / "03_baseline.json").write_text(json.dumps(out, indent=2, ensure_ascii=False))
    np.savez(DATA / "03_cl.npz", cl=cl150, cl_fullsky=cl_fs[:lmax + 1])
    log = [("[PASS] " if c["ok"] else "[FAIL] ") + c["tag"] + " :: " + c["detail"] for c in checks]
    log.append(f"檢查項 = {len(checks)}，PASS = {npass}，FAIL = {len(checks)-npass}")
    (DATA / "run_03_baseline.log").write_text("\n".join(log) + "\n")
    print(log[-1])
    return 0 if npass == len(checks) else 1


if __name__ == "__main__":
    sys.exit(main())
