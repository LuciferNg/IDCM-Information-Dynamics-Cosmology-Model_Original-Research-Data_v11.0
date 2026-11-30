#!/usr/bin/python3
"""M17 / 02 — GRF null 之理論 C_ℓ（Planck 2018 TT,TE,EE+lowE+lensing best fit）

產物: data/02_theory_cl.npz (ell, cl TT lensed [μK²]), data/02_theory_cl.json, run_02_theory_cl.log

用途: 只作 null 分佈之輸入（觀測不得用理論譜）；參數凍結於此檔，不得事後調整。
"""
import json
import sys
from pathlib import Path

import numpy as np
import camb

HERE = Path(__file__).resolve().parent
REC = HERE.parent
DATA = REC / "data"
DATA.mkdir(exist_ok=True)

LMAX = 300  # 生成用（統計只到 150；多算避免 synfast 邊界）

# Planck 2018 最佳擬合（TT,TE,EE+lowE+lensing, Table 2 of A&A 641 A6）
PARAMS = dict(H0=67.36, ombh2=0.02237, omch2=0.1200, tau=0.0544,
              As=2.1e-9, ns=0.9649, mnu=0.06, omk=0.0)

checks = []


def chk(tag, ok, detail):
    checks.append({"tag": tag, "ok": bool(ok), "detail": str(detail)})
    print(("[PASS] " if ok else "[FAIL] ") + tag + " :: " + str(detail))


def main():
    p = camb.set_params(**PARAMS, WantCls=True, WantTransfer=False,
                        lens_potential_accuracy=1, lmax=LMAX)
    res = camb.get_results(p)
    cls = np.asarray(res.get_lensed_scalar_cls(lmax=LMAX, CMB_unit="muK"), dtype=np.float64)
    # ★ 實測校正（2026-11-30）：camb 2.0.1 之 get_lensed_scalar_cls 回傳
    #   D_ℓ = ℓ(ℓ+1)C_ℓ/2π（μK²），非 C_ℓ。判別：ℓ=200 之原值 5605 若當 C_ℓ
    #   則 D_200 ≈ 3.6e7 μK²（荒謬）；當 D_ℓ 則 5605 ✓ 第一峰。故下方轉回 C_ℓ。
    raw = cls[:, 0] if cls.shape[0] == LMAX + 1 else cls[0]
    ls = np.arange(LMAX + 1).astype(np.float64)
    chk("cl_shape", raw.size == LMAX + 1, f"raw_shape={cls.shape} len={raw.size}")
    with np.errstate(divide="ignore", invalid="ignore"):
        tt = np.where(ls >= 2, 2 * np.pi * raw / (ls * (ls + 1)), 0.0)
    chk("convention_D_to_C", abs(raw[200] * 2 * np.pi / (200 * 201) - tt[200]) < 1e-9,
        f"D_200={raw[200]:.4f} μK² ⟹ C_200={tt[200]:.6e} μK²")
    chk("cl_positive", bool(np.all(tt[2:] > 0)), f"min={tt[2:].min():.6e}")
    # 已知 Planck TT 譜量級：D_ℓ 峰 ~ 5500 μK² 於 ℓ≈160–230
    dl = ls * (ls + 1) * tt / (2 * np.pi)  # 應逐位回到 raw
    chk("roundtrip_D", float(np.max(np.abs(dl[2:] - raw[2:]))) < 1e-9,
        f"max|D−raw|={np.max(np.abs(dl[2:] - raw[2:])):.3e}")
    lpeak = int(np.argmax(raw[2:]) + 2)
    chk("dl_peak_range", 150 <= lpeak <= 230, f"ℓ_peak={lpeak} D_peak={raw[lpeak]:.1f} μK²")
    chk("dl_peak_amplitude", 4800 <= raw[lpeak] <= 6000, f"D_peak={raw[lpeak]:.2f}")
    # 低 ℓ：ΛCDM 理論四極 D_2 ~ 1e3 μK²（觀測四極 ~2.3e2 屬「低四極」異常，非本檢查對象）
    chk("dl_quadrupole_sane", 800 <= raw[2] <= 1500, f"D_2(model)={raw[2]:.2f}")
    chk("dl_octupole_sane", 600 <= raw[3] <= 1800, f"D_3(model)={raw[3]:.2f}")

    np.savez(DATA / "02_theory_cl.npz", ell=ls.astype(np.int64), cl=tt)
    npass = sum(1 for c in checks if c["ok"])
    out = {"params": {k: (str(v) if not isinstance(v, (int, float)) else v) for k, v in PARAMS.items()},
           "lmax": LMAX, "cmb_unit": "muK^2",
           "dl_peak_ell": lpeak, "dl_peak": float(dl[lpeak]),
           "cl2": float(tt[2]), "cl3": float(tt[3]), "cl10": float(tt[10]),
           "own_checks": {"script": "02_theory_cl", "n_pass": npass,
                          "n_total": len(checks), "n_fail": len(checks) - npass},
           "checks": checks}
    (DATA / "02_theory_cl.json").write_text(json.dumps(out, indent=2, ensure_ascii=False))
    log = [("[PASS] " if c["ok"] else "[FAIL] ") + c["tag"] + " :: " + c["detail"] for c in checks]
    log.append(f"檢查項 = {len(checks)}，PASS = {npass}，FAIL = {len(checks)-npass}")
    (DATA / "run_02_theory_cl.log").write_text("\n".join(log) + "\n")
    print(log[-1])
    return 0 if npass == len(checks) else 1


if __name__ == "__main__":
    sys.exit(main())
