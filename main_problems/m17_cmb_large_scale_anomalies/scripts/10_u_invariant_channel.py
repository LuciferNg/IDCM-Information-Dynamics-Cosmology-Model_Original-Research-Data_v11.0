#!/usr/bin/python3
"""09/10 — u_ℓ 通道：A₅ 不變模重疊分數（框架無關之判別統計量）

u_ℓ = |⟨a_ℓ, v̂_ℓ⟩|² / |a_ℓ|²        v_ℓm := Σ_{i=1..12} Y_ℓm(n_i)（orbit-sum ⟹ A₅ 不變）
模型（天空 = 不變構型）⟹ u_ℓ ≡ 1
GRF null ⟹ 分佈由本腳本 MC 給（同遮罩、同管線），非 Beta 解析（遮罩會 ℓ-混合）

用法：
  python3 10_u_invariant_channel.py            # 觀測值 + 合併 null
  python3 10_u_invariant_channel.py shard i n per
產物：data/10_u_invariant.json、data/10_u_null_{i}.npz、data/run_10_u.log
"""
import json
import sys
from pathlib import Path

import numpy as np
import healpy as hp
from scipy.special import sph_harm_y

REC = Path(__file__).resolve().parents[1]
DATA = REC / "data"
LMAX = 150
NSIDE = 256
ELLS = [6, 10, 12]
PHI = (1 + 5 ** 0.5) / 2


def icosa_vertices():
    v = []
    for s1 in (1, -1):
        for s2 in (1, -1):
            v += [(0, s1, s2 * PHI), (s1, s2 * PHI, 0), (s1 * PHI, 0, s2)]
    v = np.array(v, float)
    return v / np.linalg.norm(v, axis=1)[:, None]


VERTS = icosa_vertices()


def invariant_vector(l):
    th = np.arccos(VERTS[:, 2])
    ph = np.arctan2(VERTS[:, 1], VERTS[:, 0])
    v = np.zeros(2 * l + 1, complex)
    for m in range(-l, l + 1):
        v[m + l] = np.sum(sph_harm_y(l, m, th, ph))
    n = np.linalg.norm(v)
    return v / n, n


VHAT = {l: invariant_vector(l)[0] for l in ELLS}
VNORM = {l: invariant_vector(l)[1] for l in ELLS}


def u_from_alm(alm, lmax=LMAX):
    """healpy 實場 alm 為 m>=0 半包裝 ⟹ 用實數性重建全 m"""
    larr, marr = hp.Alm.getlm(lmax)
    out = {}
    for l in ELLS:
        idx = [i for i, (li, mi) in enumerate(zip(larr, marr)) if li == l]
        half = np.array([alm[i] for i in idx])
        full = np.zeros(2 * l + 1, complex)
        for k, m in enumerate(range(0, l + 1)):
            full[m + l] = half[k]
            if m > 0:
                full[-m + l] = (-1) ** m * np.conj(half[k])
        out[l] = float(abs(np.vdot(VHAT[l], full)) ** 2 / np.vdot(full, full).real)
    return out


def observed():
    d = np.load(DATA / "01_maps_256.npz")
    T, mask = d["T_uk"], d["mask"]
    alm = hp.map2alm(T * mask, lmax=LMAX, use_pixel_weights=True)
    return u_from_alm(alm)


def theory_cl():
    d = np.load(DATA / "02_theory_cl.npz")
    return d["cl"]


def shard(i, n, per):
    cl = theory_cl()
    rng = np.random.default_rng(20261130 + 977 * i)
    npix = hp.nside2npix(NSIDE)
    d = np.load(DATA / "01_maps_256.npz")
    mask = d["mask"]
    rows = []
    for _ in range(per):
        alm = hp.synalm(cl, lmax=LMAX, new=True) if False else hp.synalm(cl[: LMAX + 1], lmax=LMAX)
        m = hp.alm2map(alm, NSIDE, verbose=False)
        a2 = hp.map2alm(m * mask, lmax=LMAX, use_pixel_weights=True)
        rows.append([u_from_alm(a2)[l] for l in ELLS])
        del alm, m, a2
    arr = np.array(rows)
    np.savez(DATA / f"10_u_null_{i}.npz", u=arr)
    print(f"[shard {i}] {per} 實現完成，shape={arr.shape}")


def merge():
    obs = observed()
    files = sorted(DATA.glob("10_u_null_*.npz"))
    U = np.vstack([np.load(f)["u"] for f in files]) if files else np.zeros((0, len(ELLS)))
    res = {"n_mc": int(U.shape[0]), "shards": [f.name for f in files],
           "orbit_sum_selfcheck": {str(l): float(vn) for l, vn in
                                   ((l, invariant_vector(l)[1]) for l in (2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13))},
           "u": {}}
    checks = []

    def chk(name, ok, detail):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})
        print(f"[{'PASS' if ok else 'FAIL'}] {name} :: {detail}")

    for j, l in enumerate(ELLS):
        col = U[:, j] if U.size else np.zeros(0)
        mean = float(col.mean()) if col.size else float("nan")
        sd = float(col.std(ddof=1)) if col.size > 1 else float("nan")
        uo = obs[l]
        z = (uo - mean) / sd if sd and np.isfinite(sd) else float("nan")
        p_lo = float((col <= uo).mean()) if col.size else float("nan")
        res["u"][str(l)] = {"u_obs": uo, "model_value": 1.0, "null_mean": mean,
                            "null_sd": sd, "null_q95": float(np.quantile(col, 0.95)) if col.size else None,
                            "z_obs_vs_null": z, "p_obs_lower": p_lo,
                            "analytic_mean_1_over_2l1": 1.0 / (2 * l + 1)}
        chk(f"u_obs_in_range_l{l}", 0.0 <= uo <= 1.0, f"u={uo:.6f}")
        chk(f"null_mean_matches_analytic_l{l}", abs(mean - 1.0 / (2 * l + 1)) < 0.25 / (2 * l + 1),
            f"MC {mean:.6f} vs 解析 {1.0/(2*l+1):.6f}")
    # 模型值 1 之判死力：u=1 在 null 內之外 ⟹ 任何實現皆拒模型（天花板效應）
    chk("model_value_outside_null", all(res["u"][str(l)]["null_q95"] < 1.0 for l in ELLS),
        "u 模型值 1 高於各 ℓ 之 null 95% 分位")
    off = {l: invariant_vector(l)[1] for l in (2, 3, 4, 5, 7, 8, 9, 11, 13)}
    chk("orbit_sum_zero_off_ladder", all(abs(v) < 1e-12 for v in off.values()),
        "ℓ ∉ {6,10,12} 之 orbit-sum 模長 ≈ 0")
    chk("orbit_sum_nonzero_on_ladder",
        all(VNORM[l] > 1e-3 for l in ELLS), f"{[round(VNORM[l],6) for l in ELLS]}")
    npass = sum(1 for c in checks if c["ok"])
    res["own_checks"] = {"script": "10_u_invariant", "n_pass": npass,
                         "n_total": len(checks), "n_fail": len(checks) - npass}
    res["checks"] = checks
    res["method_note"] = ("同一遮罩、同一管線；beam×pixwin 係各 ℓ 純量 ⟹ 在 u 內精確抵銷，故兩側皆不施加")
    (DATA / "10_u_invariant.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print(f"檢查項 = {len(checks)}，PASS = {npass}，FAIL = {len(checks) - npass}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "shard":
        shard(int(a[1]), int(a[2]), int(a[3]))
    else:
        merge()
