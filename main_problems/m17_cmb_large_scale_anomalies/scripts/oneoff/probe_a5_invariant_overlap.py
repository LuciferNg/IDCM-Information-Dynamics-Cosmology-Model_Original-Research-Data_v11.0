#!/usr/bin/python3
"""唯讀可行性診斷（非本記錄結論；供新記錄承接）：
A₅-不變模之重疊分數 u_ℓ —— 框架無關之判別統計量。

理由：v_ℓm := Σ_{i=1..12} Y_ℓm(n_i)（n_i = 正二十面體 12 頂點）在 A₅ 下不變
      ⟹ 由 orbit-sum 構造出唯一不變向量（ℓ=6,10,12 各 1 維），**不需任何框架選擇**。
      u_ℓ = |⟨a_ℓ, v̂_ℓ⟩|² / |a_ℓ|²
      模型（天空本身 = 不變構型）⟹ u_ℓ ≡ 1
      GRF null ⟹ u_ℓ ~ Beta(1, 2ℓ) ⟹ 均值 1/(2ℓ+1)、P(u ≥ u_obs) = (1−u_obs)^{2ℓ}
輸出：stdout only（不寫 data/，屬診斷非結論）
"""
import json
from pathlib import Path

import numpy as np
import healpy as hp
from scipy.special import sph_harm_y

REC = Path(__file__).resolve().parents[2]
PHI = (1 + 5 ** 0.5) / 2
LMAX = 150
ELLS = [6, 10, 12]


def icosa_vertices():
    v = []
    for s1 in (1, -1):
        for s2 in (1, -1):
            v += [(0, s1, s2 * PHI), (s1, s2 * PHI, 0), (s1 * PHI, 0, s2)]
    v = np.array(v, float)
    v /= np.linalg.norm(v, axis=1)[:, None]
    return v


def invariant_vector(l, verts):
    """v_m = Σ_i Y_lm(n_i)（orbit-sum ⟹ A₅ 不變）"""
    th = np.arccos(verts[:, 2])
    ph = np.arctan2(verts[:, 1], verts[:, 0])
    v = np.zeros(2 * l + 1, complex)
    for m in range(-l, l + 1):
        v[m + l] = np.sum(sph_harm_y(l, m, th, ph))
    return v


def main():
    d = np.load(REC / "data" / "01_maps_256.npz")
    T = d["T_uk"]
    mask = d["mask"]
    alm = hp.map2alm(T * mask, lmax=LMAX, use_pixel_weights=True)

    verts = icosa_vertices()
    # 對稱性自檢：orbit-sum 在 ℓ ∉ {6,10,12} 應為零
    chk = {}
    for l in (2, 3, 4, 5, 7, 8, 9, 11, 13):
        chk[l] = float(np.linalg.norm(invariant_vector(l, verts)))

    out = {"checks_orbit_sum_zero": chk, "u": {}}
    # healpy 實場 alm 為 m>=0 半包裝（size=(lmax+1)(lmax+2)/2）⟹ 由實數性重建全 m 向量
    # 實場：a_{l,-m} = (-1)^m conj(a_{lm})
    larr, marr = hp.Alm.getlm(LMAX)

    def full_vector(l, av_half):
        out = np.zeros(2 * l + 1, complex)
        for k, m in enumerate(range(0, l + 1)):
            out[m + l] = av_half[k]
            if m > 0:
                out[-m + l] = (-1) ** m * np.conj(av_half[k])
        return out

    for l in ELLS:
        idx = [i for i, (li, mi) in enumerate(zip(larr, marr)) if li == l]   # m = 0..l
        av = full_vector(l, np.array([alm[i] for i in idx]))
        v = invariant_vector(l, verts)
        u = float(abs(np.vdot(v / np.linalg.norm(v), av)) ** 2 / np.vdot(av, av).real)
        out["u"][str(l)] = {
            "u": u,
            "model_value": 1.0,
            "grf_mean": 1.0 / (2 * l + 1),
            "p_grf_upper": (1 - u) ** (2 * l),
        }
    out["note"] = "唯讀診斷：診斷前除以 beam×pixwin 屬各 ℓ 純量 ⟹ 在 u 內抵銷，不需去卷積"
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
