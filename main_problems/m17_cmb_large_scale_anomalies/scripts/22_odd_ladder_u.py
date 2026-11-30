#!/usr/bin/python3
"""22 — NA-9：奇 ladder ℓ 之不變向量（改用多項式基底，取代失敗嘅群平均）

背景（docs/07 §9）：orbit-sum 對奇 ℓ 恒零；群平均（hp.Rotator）因歐拉角序不一致自核失敗
解法：改用 scripts/20 之**多項式基底** —— 逐 ℓ 已與字符法核對（ℓ≤48），奇 ℓ 亦有（dim 1）
統計量：u_ℓ = |⟨b_ℓ, a_ℓ⟩|²/|a_ℓ|²（b 為該 ℓ 之不變向量；dim=1 ⟹ 唯一至相位）
自核：偶 ladder ℓ=6/10/12 之 u 必須與 scripts/16（orbit-sum）**逐位一致**
產物：data/22_odd_ladder_u.json
"""
import json
import sys
from pathlib import Path

import numpy as np
import healpy as hp

REC = Path(__file__).resolve().parents[1]
DATA = REC / "data"
LMAX = 150
NSIDE = 256
EVEN_FOR_CROSSCHECK = [6, 10, 12]
ODD = [15, 21, 25, 27]
ELLS = EVEN_FOR_CROSSCHECK + ODD


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    checks = []

    def chk(tag, ok, detail):
        checks.append({"tag": tag, "ok": bool(ok), "detail": str(detail)})
        print(("[PASS] " if ok else "[FAIL] ") + tag + " :: " + str(detail))

    BM = np.load(DATA / "20_invariant_basis.npz")
    BASIS, dims = {}, {}
    for l in ELLS:
        key = str(l)
        if key not in BM:
            raise SystemExit(f"基底缺 ℓ={l}")
        BASIS[l] = BM[key][0]          # dim 必須 = 1
        dims[str(l)] = int(BM[key].shape[0])
    chk("all_dims_one", all(v == 1 for v in dims.values()),
        f"ℓ 集 {ELLS} 之 dim = {dims}（皆 1 ⟹ 不變向量唯一至相位）")

    LARR, MARR = hp.Alm.getlm(LMAX)
    IDX = {l: [i for i, (li, mi) in enumerate(zip(LARR, MARR)) if li == l] for l in ELLS}

    def full(l, alm):
        half = np.array([alm[i] for i in IDX[l]])
        out = np.zeros(2 * l + 1, complex)
        for k, m in enumerate(range(0, l + 1)):
            out[m + l] = half[k]
            if m > 0:
                out[-m + l] = (-1) ** m * np.conj(half[k])
        return out

    def u_of(alm, l):
        a = full(l, alm)
        return float(abs(np.vdot(BASIS[l], a)) ** 2 / np.vdot(a, a).real)

    d = np.load(DATA / "01_maps_256.npz")
    mask = d["mask"]
    alm = hp.map2alm(d["T_uk"] * mask, lmax=LMAX, use_pixel_weights=True)
    u_obs = {l: u_of(alm, l) for l in ELLS}

    # 自核：偶 ladder 與 scripts/16（orbit-sum）逐位一致
    ref = json.loads((DATA / "16_u_profile.json").read_text())["u"]
    devs = {str(l): abs(u_obs[l] - ref[str(l)]["u_obs"]) for l in EVEN_FOR_CROSSCHECK}
    chk("even_matches_orbit_sum_channel", max(devs.values()) < 1e-9,
        f"ℓ=6/10/12 之 u 與 16 之差 = {devs}")

    cl = np.load(DATA / "02_theory_cl.npz")["cl"][: LMAX + 1]
    rows = []
    for _ in range(n):
        a = hp.synalm(cl, lmax=LMAX)
        m = hp.alm2map(a, NSIDE)
        a2 = hp.map2alm(m * mask, lmax=LMAX, use_pixel_weights=True)
        rows.append([u_of(a2, l) for l in ELLS])
        del a, m, a2
    A = np.array(rows)
    res = {"n_mc": n, "ells": ELLS, "odd": ODD, "dims": dims, "u": {}}
    for j, l in enumerate(ELLS):
        col = A[:, j]
        mu, sd = float(col.mean()), float(col.std(ddof=1))
        res["u"][str(l)] = {"u_obs": u_obs[l], "null_mean": mu, "null_sd": sd,
                            "z_obs_vs_null": (u_obs[l] - mu) / sd if sd else float("nan"),
                            "p_obs_lower": float((col <= u_obs[l]).mean()),
                            "analytic_mean_1_over_2l1": 1.0 / (2 * l + 1)}
        tol = 0.5 / (2 * l + 1)
        chk(f"null_mean_ok_l{l}", abs(mu - 1.0 / (2 * l + 1)) < tol,
            f"MC {mu:.6f} vs 解析 {1.0/(2*l+1):.6f}")
    # 奇 ladder 合成量
    # ★ 修正：應沿「實現軸」求和（A[realisation, ℓ]）；首版誤用 A[:, j].sum() ⟹ 變成對實現求和
    odd_idx = [j for j, l in enumerate(ELLS) if l in ODD]
    odd_cols = A[:, odd_idx].sum(axis=1)
    U_odd = float(sum(u_obs[l] for l in ODD))
    mu_o, sd_o = float(np.mean(odd_cols)), float(np.std(odd_cols, ddof=1))
    res["U_odd"] = {"U_obs": U_odd, "model_extreme": len(ODD), "null_mean": mu_o,
                    "null_sd": sd_o, "z_obs_vs_null": (U_odd - mu_o) / sd_o if sd_o else float("nan")}
    chk("U_odd_below_model_extreme", U_odd < len(ODD),
        f"U_odd = {U_odd:.9f} vs 模型極值 {len(ODD)}")
    chk("U_odd_null_scale_reasonable", 0.02 < mu_o < 0.5,
        f"null 均值 = {mu_o:.9f}（應 ~Σ 1/(2ℓ+1) = "
        f"{sum(1.0/(2*l+1) for l in ODD):.6f}；首版曾誤成 ~4.67）")
    npb = sum(1 for c in checks if c["ok"])
    res["own_checks"] = {"script": "22_odd_ladder_u", "n_pass": npb,
                         "n_total": len(checks), "n_fail": len(checks) - npb}
    res["checks"] = checks
    res["method_note"] = ("奇 ladder 之不變向量改用多項式基底（scripts/20，ℓ≤48 與字符法核對）；"
                          "取代 docs/07 §9 失敗之群平均法（hp.Rotator 歐拉角序不一致）")
    (DATA / "22_odd_ladder_u.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print(f"檢查項 = {len(checks)}，PASS = {npb}，FAIL = {len(checks) - npb}")


if __name__ == "__main__":
    main()
