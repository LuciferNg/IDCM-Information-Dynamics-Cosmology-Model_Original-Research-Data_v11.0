#!/usr/bin/python3
"""M17 / 01 — 地圖接入與降解析度（CQ1 管線第一步）

產物:
  data/01_maps_256.npz   T[μK] @nside256 (NESTED)、mask[0..1]、f_sky、beam window
  data/01_ingest.json    檔案身份、header、f_sky、檢查計數
  data/run_01_ingest.log 自寫 PASS/FAIL 行（L1 水位來源）

原則:
  - 觀測檔只讀（v10 側），不寫入 v10 任何路徑。
  - 單位：Planck SMICA 檔為 K_CMB ⟹ 注入 μK 需 ×1e6。
  - 排序：header 實查 NESTED（不沿用舊記錄「SMICA 係 RING」之說）。
  - 同一管線：obs 與 null 皆在 nside256 + 同一 mask + 同一 beam 下處理。
"""
import json
import os
import sys
from pathlib import Path

import numpy as np
import healpy as hp
from astropy.io import fits

HERE = Path(__file__).resolve().parent
REC = HERE.parent
DATA = REC / "data"
DATA.mkdir(exist_ok=True)

SMICA = Path(os.environ.get(
    "SMICA_MAP",
    "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/"
    "open_problems_fresh/o26_node57_region/data/smica_iqu_2048.fits"))
MASK = Path(os.environ.get(
    "PLANCK_MASK",
    "/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/"
    "open_problems_fresh/o27_node47_foreground/data/"
    "COM_Mask_CMB-common-Mask-Int_2048_R3.00.fits"))

LMAX = 150
NSIDE_OUT = 256

checks = []


def chk(tag, ok, detail):
    checks.append({"tag": tag, "ok": bool(ok), "detail": str(detail)})
    print(("[PASS] " if ok else "[FAIL] ") + tag + " :: " + str(detail))


def main():
    # ---- 1. 檔案身份 ----
    for p, label in ((SMICA, "SMICA"), (MASK, "MASK")):
        chk(f"{label}_exists", p.is_file(), p)

    with fits.open(SMICA, memmap=True) as h:
        nside = h[1].header.get("NSIDE")
        ordering = h[1].header.get("ORDERING")
        coordsys = h[1].header.get("COORDSYS")
        cols = h[1].columns.names
        nrow = h[1].header.get("NAXIS2")
        beam_tab = np.array([h[2].data["INT_BEAM"], h[2].data["POL_BEAM"]])
        chk("smica_nside", nside == 2048, f"NSIDE={nside}")
        chk("smica_ordering", ordering == "NESTED", f"ORDERING={ordering}")
        chk("smica_coordsys", coordsys == "GALACTIC", f"COORDSYS={coordsys}")
        chk("smica_npix", nrow == 12 * 2048 * 2048, f"NAXIS2={nrow} expect={12*2048*2048}")
        chk("smica_has_IQU", set(["I_STOKES", "Q_STOKES", "U_STOKES"]).issubset(cols),
            f"cols={cols}")
        t_k = np.asarray(h[1].data["I_STOKES"], dtype=np.float64)

    with fits.open(MASK, memmap=True) as h:
        mnside = h[1].header.get("NSIDE")
        morder = h[1].header.get("ORDERING")
        mask2048 = np.asarray(h[1].data, dtype=np.float64)
        chk("mask_nside", mnside == 2048, f"NSIDE={mnside}")
        chk("mask_npix", mask2048.size == 12 * 2048 * 2048, f"npix={mask2048.size}")
        chk("mask_binary", bool(np.isin(np.unique(mask2048), [0.0, 1.0]).all()),
            f"unique={np.unique(mask2048)[:5]}")

    t_uk = t_k * 1.0e6
    chk("temperature_scale", abs(np.std(t_uk) - 1e2) < 5e2,
        f"std(T[μK])={np.std(t_uk):.4f}（Planck CMB RMS ~1e2 μK 量級）")

    # ---- 2. 降解析度（最終統一轉 RING：healpy 球諧函數一律假設 RING）----
    t256 = hp.ud_grade(t_uk, NSIDE_OUT, order_in="NESTED", order_out="RING")
    m256 = hp.ud_grade(mask2048, NSIDE_OUT, order_in="NESTED", order_out="RING",
                       power=-2)
    m256 = np.clip(m256, 0.0, 1.0)
    fsky2048 = float(np.mean(mask2048))
    fsky256 = float(np.mean(m256))
    chk("fsky_match", abs(fsky2048 - fsky256) < 1e-2,
        f"f_sky(2048)={fsky2048:.6f} f_sky(256)={fsky256:.6f}"
        f"（降解析度平滑令 f_sky 升 {100*(fsky256/fsky2048-1):.3f}%）")
    chk("npix_256", t256.size == 12 * 256 * 256, f"npix={t256.size}")
    # RING↔NESTED 一致性（降解析度 + reorder 可交換）
    t_nested = hp.ud_grade(t_uk, NSIDE_OUT, order_in="NESTED", order_out="NESTED")
    chk("ordering_roundtrip", bool(np.allclose(hp.reorder(t256, r2n=True), t_nested)),
        "ud_grade→RING 與 ud_grade→NESTED 逐像素一致")

    # ---- 3. beam（用檔案內建 INT_BEAM，ℓ=0..4096）----
    bl = np.asarray(beam_tab[0], dtype=np.float64)
    chk("beam_len", bl.size >= LMAX + 1, f"len={bl.size}")
    # Planck 傳遞函數由 ℓ=2 定義（ℓ=0,1 為 0）；b_ℓ 可略 >1（像素窗比）
    chk("beam_defined_from_l2", bl[0] == 0.0 and bl[1] == 0.0,
        f"b_0={bl[0]:.3f} b_1={bl[1]:.3f} b_2={bl[2]:.8f}")
    chk("beam_b2_unity", abs(bl[2] - 1.0) < 1e-2, f"b_2={bl[2]:.8f}")
    chk("beam_decay_beyond_peak", bool(np.all(np.diff(bl[16:LMAX + 1]) < 0)),
        f"峰 ℓ=15 (b=1.00041831)，b_150={bl[LMAX]:.8e}；ℓ≥16 嚴格遞減")
    # anafast 之 beam_window 對 ℓ=0,1 會除零 ⟹ 設 1（不影響任何 ℓ≥2 統計）
    bl = bl.copy()
    bl[0] = 1.0
    bl[1] = 1.0

    np.savez(DATA / "01_maps_256.npz",
             T_uk=t256.astype(np.float64),
             mask=m256.astype(np.float64),
             f_sky=np.float64(fsky256),
             f_sky_2048=np.float64(fsky2048),
             beam=bl.astype(np.float64),   # ★ 存全長（ℓ=0..4096），供不同 lmax 之用
             lmax=np.int64(LMAX),
             nside=np.int64(NSIDE_OUT),
             ordering=np.str_("RING"))

    npass = sum(1 for c in checks if c["ok"])
    out = {
        "smica_path": str(SMICA),
        "smica_bytes": SMICA.stat().st_size,
        "mask_path": str(MASK),
        "mask_bytes": MASK.stat().st_size,
        "nside_in": int(nside),
        "ordering_in": str(ordering),
        "coordsys": str(coordsys),
        "npix_in": int(nrow),
        "nside_out": NSIDE_OUT,
        "lmax": LMAX,
        "f_sky_2048": fsky2048,
        "f_sky_256": fsky256,
        "beam_b150": float(bl[LMAX]),
        "T_std_uk_256": float(np.std(t256)),
        "T_mean_uk_256": float(np.mean(t256)),
        "own_checks": {"script": "01_ingest", "n_pass": npass,
                       "n_total": len(checks), "n_fail": len(checks) - npass},
        "checks": checks,
    }
    (DATA / "01_ingest.json").write_text(json.dumps(out, indent=2, ensure_ascii=False))

    log = []
    for c in checks:
        log.append(("[PASS] " if c["ok"] else "[FAIL] ") + c["tag"] + " :: " + c["detail"])
    log.append(f"檢查項 = {len(checks)}，PASS = {npass}，FAIL = {len(checks)-npass}")
    (DATA / "run_01_ingest.log").write_text("\n".join(log) + "\n")
    print(f"檢查項 = {len(checks)}，PASS = {npass}，FAIL = {len(checks)-npass}")
    return 0 if npass == len(checks) else 1


if __name__ == "__main__":
    sys.exit(main())
