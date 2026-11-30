#!/usr/bin/python3
"""16 — u_ℓ 剖面：全部偶 ladder ℓ ≤ 28 之不變模佔比＋合成統計量

u_ℓ = |⟨a_ℓ, v̂_ℓ⟩|²/|a_ℓ|²，v̂_ℓ = orbit-sum（12 頂點；偶 ℓ 適用）
合成統計量 U = Σ_{ℓ∈even ladder, 6..28} u_ℓ（等權；模型極值 = 10）
GRF null：MC（同遮罩同管線）
產物：data/16_u_profile.json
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
PHI = (1 + 5 ** 0.5) / 2
ELLS = [6, 10, 12, 16, 18, 20, 22, 24, 26, 28]


def verts():
    v = []
    for s1 in (1, -1):
        for s2 in (1, -1):
            v += [(0, s1, s2 * PHI), (s1, s2 * PHI, 0), (s1 * PHI, 0, s2)]
    v = np.array(v, float)
    return v / np.linalg.norm(v, axis=1)[:, None]


VERTS = verts()


def vhat(l):
    th, ph = np.arccos(VERTS[:, 2]), np.arctan2(VERTS[:, 1], VERTS[:, 0])
    v = np.array([np.sum(sph_harm_y(l, m, th, ph)) for m in range(-l, l + 1)])
    n = np.linalg.norm(v)
    return v / n, n


VH, VN = {}, {}
for l in ELLS:
    VH[l], VN[l] = vhat(l)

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


def stats(alm):
    us = []
    for l in ELLS:
        a = full(l, alm)
        us.append(float(abs(np.vdot(VH[l], a)) ** 2 / np.vdot(a, a).real))
    return us, float(np.sum(us))


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    checks = []

    def chk(name, ok, detail):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})
        print(f"[{'PASS' if ok else 'FAIL'}] {name} :: {detail}")

    chk("orbit_sum_nonzero_all_even_ladder", all(VN[l] > 1e-3 for l in ELLS),
        f"|orbit-sum| = {[round(VN[l], 4) for l in ELLS]}")
    d = np.load(DATA / "01_maps_256.npz")
    mask = d["mask"]
    alm = hp.map2alm(d["T_uk"] * mask, lmax=LMAX, use_pixel_weights=True)
    u_obs, U_obs = stats(alm)
    cl = np.load(DATA / "02_theory_cl.npz")["cl"][: LMAX + 1]
    rows = []
    for _ in range(n):
        a = hp.synalm(cl, lmax=LMAX)
        m = hp.alm2map(a, NSIDE)
        a2 = hp.map2alm(m * mask, lmax=LMAX, use_pixel_weights=True)
        us, U = stats(a2)
        rows.append(us + [U])
        del a, m, a2
    A = np.array(rows)
    res = {"n_mc": n, "ells": ELLS, "u": {}, "U": {}}
    for j, l in enumerate(ELLS):
        col = A[:, j]
        mu, sd = float(col.mean()), float(col.std(ddof=1))
        res["u"][str(l)] = {"u_obs": u_obs[j], "null_mean": mu, "null_sd": sd,
                            "z_obs_vs_null": (u_obs[j] - mu) / sd if sd else float("nan"),
                            "p_obs_lower": float((col <= u_obs[j]).mean()),
                            "model_extreme": 1.0, "analytic_mean_1_over_2l1": 1.0 / (2 * l + 1)}
        chk(f"null_mean_ok_l{l}", abs(mu - 1.0 / (2 * l + 1)) < 0.3 / (2 * l + 1),
            f"MC {mu:.6f} vs 解析 {1.0/(2*l+1):.6f}")
    col = A[:, -1]
    mu, sd = float(col.mean()), float(col.std(ddof=1))
    res["U"] = {"U_obs": U_obs, "model_extreme": float(len(ELLS)),
                "null_mean": mu, "null_sd": sd,
                "z_obs_vs_null": (U_obs - mu) / sd if sd else float("nan"),
                "p_obs_lower": float((col <= U_obs).mean())}
    chk("U_obs_below_model_extreme", U_obs < len(ELLS),
        f"U_obs = {U_obs:.6f} vs 模型極值 {len(ELLS)}")
    chk("U_null_consistent_with_sum_of_means",
        abs(mu - sum(1.0 / (2 * l + 1) for l in ELLS)) < 0.4 * sum(1.0 / (2 * l + 1) for l in ELLS),
        f"MC {mu:.6f} vs 解析和 {sum(1.0/(2*l+1) for l in ELLS):.6f}")
    npb = sum(1 for c in checks if c["ok"])
    res["own_checks"] = {"script": "16_u_profile", "n_pass": npb,
                         "n_total": len(checks), "n_fail": len(checks) - npb}
    res["checks"] = checks
    (DATA / "16_u_profile.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print(f"檢查項 = {len(checks)}，PASS = {npb}，FAIL = {len(checks) - npb}")


if __name__ == "__main__":
    main()
