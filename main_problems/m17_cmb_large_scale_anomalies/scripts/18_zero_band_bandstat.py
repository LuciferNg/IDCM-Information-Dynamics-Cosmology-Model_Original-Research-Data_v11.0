#!/usr/bin/python3
"""18 — RA-2：零位帶合併統計量（band-averaged）—— 用法與判準**先於計算固定**

背景（docs/06 RA-2）：零位帶 10 個 ℓ（ℓ∉𝒟，ℓ≤29）逐 ℓ 檢定，4 個（7,8,13,23）未達判死門檻；
逐 ℓ 檢定消耗多重比較自由度，且低 ℓ 之 null 變異大。改用**單一合併統計量**（免多重比較）。

統計量（事前固定，非事後選）：
  𝒵 = { ℓ ∈ [2,29] : ℓ ∉ 𝒟 }（𝒟 = A₅ 不變子空間非零之 ℓ；由 scripts/09 機核）
  ZF(C) = Σ_{ℓ∈𝒵} (2ℓ+1) C_ℓ  /  Σ_{ℓ∈𝒵} (2ℓ+1) C_ℓ^ΛCDM
  模型預言（零位帶恰零、其餘 ΛCDM）⟹ ZF_model = 由同一管線傳播之期望值（M·C_model → corrected）
判向：模型預言 ZF 偏低 ⟹ 取**下尾**（obs 低於模型 = 模型被否證；obs 高於模型 = 模型可活）
資料來源：全部複用 data/06_master.npz（M、cl_null_corr）＋ data/06_master.json（cl_corrected），
          **不需新 MC**（null 已含遮罩耦合與 MASTER 校正全程）
產物：data/18_zero_band_bandstat.json
"""
import json
import sys
from pathlib import Path

import numpy as np

REC = Path(__file__).resolve().parents[1]
DATA = REC / "data"
LC = 30


def main():
    checks = []

    def chk(tag, ok, detail):
        checks.append({"tag": tag, "ok": bool(ok), "detail": str(detail)})
        print(("[PASS] " if ok else "[FAIL] ") + tag + " :: " + str(detail))

    m6 = json.loads((DATA / "06_master.json").read_text())
    npz = np.load(DATA / "06_master.npz")
    M = npz["M"]
    CLN = npz["cl_null_corr"]
    rep = json.loads((DATA / "09_a5_rep.json").read_text())
    ladder = set(rep["ladder_0_to_30"])
    cl_obs = np.array([m6["cl_corrected"][str(l)] for l in range(2, LC + 1)])
    cl_th = np.array([m6["cl_theory"][str(l)] for l in range(2, LC + 1)])
    cl_th_full = np.load(DATA / "02_theory_cl.npz")["cl"][: M.shape[1]].astype(np.float64)

    Z = [l for l in range(2, LC + 1) if l not in ladder]
    chk("zero_band_matches_09", set(Z) == {l for l in range(2, 30) if l not in ladder} ,
        f"𝒵(ℓ≤30) = {Z}（與 scripts/09 之 𝒟 補集一致）")
    chk("null_shape", CLN.shape[1] == LC + 1, f"cl_null_corr shape = {CLN.shape}")

    zp = np.array([l - 2 for l in Z])            # 索引偏移（第 0 欄 = ℓ2）
    w = np.array([2 * l + 1 for l in Z], float)

    def zf(cl_vec):
        num = float(np.sum(w * cl_vec[zp]))
        den = float(np.sum(w * cl_th[zp]))
        return num / den if den > 0 else float("nan")

    g_obs = zf(cl_obs)
    g_null = np.array([zf(CLN[i, 2:LC + 1]) for i in range(CLN.shape[0])])

    # 模型期望：零位帶恰零、其餘 ΛCDM ⟹ 經 M（遮罩耦合）與 corrected（反卷積）傳播
    cl_model_full = cl_th_full.copy()
    cl_model_full[[l for l in Z]] = 0.0
    cut_model = (M @ cl_model_full)[2:LC + 1]
    # corrected() 之最小二乘（與 06 相同，獨立重寫以自核）
    A = M[2:LC + 1, 2:M.shape[1]]
    x, *_ = np.linalg.lstsq(A, cut_model, rcond=None)
    cl_model_corr = np.zeros(LC + 1)
    cl_model_corr[2:LC + 1] = x[:LC - 1]
    g_model = zf(cl_model_corr[2:LC + 1])

    # 自核：ΛCDM 輸入經同一傳播 ⟹ ZF 應 ≈ 1
    cut_th = (M @ cl_th_full)[2:LC + 1]
    x2, *_ = np.linalg.lstsq(A, cut_th, rcond=None)
    cl_th_corr = np.zeros(LC + 1)
    cl_th_corr[2:LC + 1] = x2[:LC - 1]
    g_th_roundtrip = zf(cl_th_corr[2:LC + 1])
    chk("roundtrip_lcdm_is_unity", abs(g_th_roundtrip - 1.0) < 0.05,
        f"ΛCDM → M → corrected → ZF = {g_th_roundtrip:.6f}（應 ≈ 1）")

    mu, sd = float(g_null.mean()), float(g_null.std(ddof=1))
    q05, q95 = float(np.quantile(g_null, 0.05)), float(np.quantile(g_null, 0.95))
    z_obs = (g_obs - mu) / sd
    z_model = (g_model - mu) / sd
    p_model_lower = float(np.mean(g_null <= g_model))
    p_obs_lower = float(np.mean(g_null <= g_obs))
    chk("null_mean_reasonable", abs(mu - 1.0) < 0.15, f"null mean = {mu:.6f} ± {sd:.6f}")
    chk("band_has_kill_power", z_model < -3.0,
        f"模型預言 ZF = {g_model:.6f} ⟹ z = {z_model:.3f}σ（< −3 ⟹ 合併統計量有判死力）")

    verdict = ("模型被否證（觀測 ZF 高於模型預言）" if g_obs > g_model
               else "模型存活（觀測 ZF 低於或等於模型預言）")
    out = {"zero_band": Z, "n_zero_band": len(Z),
           "g_obs": float(g_obs), "g_model": float(g_model),
           "g_null_mean": mu, "g_null_sd": sd, "g_null_q05": q05, "g_null_q95": q95,
           "z_obs_vs_null": z_obs, "z_model_vs_null": z_model,
           "p_model_lower": p_model_lower, "p_obs_lower": p_obs_lower,
           "g_th_roundtrip": g_th_roundtrip,
           "verdict": verdict,
           "statistic_note": ("ZF = Σ_{ℓ∈𝒵}(2ℓ+1)C_ℓ / Σ_{ℓ∈𝒵}(2ℓ+1)C_ℓ^ΛCDM；"
                              "𝒵 = 𝒟 之補集（ℓ≤30）；單一統計量 ⟹ 免多重比較；"
                              "統計量與判向於計算前固定（docs/08 §1）"),
           "own_checks": {"script": "18_zero_band_bandstat",
                          "n_pass": sum(1 for c in checks if c["ok"]),
                          "n_total": len(checks),
                          "n_fail": sum(1 for c in checks if not c["ok"])},
           "checks": checks}
    (DATA / "18_zero_band_bandstat.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(f"檢查項 = {len(checks)}，PASS = {out['own_checks']['n_pass']}，"
          f"FAIL = {out['own_checks']['n_fail']}")


if __name__ == "__main__":
    sys.exit(main())
