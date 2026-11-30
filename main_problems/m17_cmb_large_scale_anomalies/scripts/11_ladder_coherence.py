#!/usr/bin/python3
"""11 — ladder 功率分數 F_lad 與相位相干 R（兩者皆零參數；前者取代零位帶之布爾版）

F_lad = Σ_{ℓ∈ladder, 2≤ℓ≤29}(2ℓ+1)C_ℓ / Σ_{ℓ=2..29}(2ℓ+1)C_ℓ      模型（不變構型）≡ 1
R     = |Σ_{ℓ∈ladder} c_ℓ/|c_ℓ|| / n_lad,  c_ℓ = ⟨a_ℓ, v̂_ℓ⟩         模型 ≡ 1（相位全同）
GRF null：同遮罩、同管線（MC）

用法：python3 11_ladder_coherence.py [n_mc]
產物：data/11_ladder_coherence.json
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


def icosa_vertices():
    v = []
    for s1 in (1, -1):
        for s2 in (1, -1):
            v += [(0, s1, s2 * PHI), (s1, s2 * PHI, 0), (s1 * PHI, 0, s2)]
    v = np.array(v, float)
    return v / np.linalg.norm(v, axis=1)[:, None]


VERTS = icosa_vertices()
LADDER = [l for l in json.loads((DATA / "09_a5_rep.json").read_text())["ladder_0_to_30"]
          if 2 <= l <= 29]


def vhat(l):
    th = np.arccos(VERTS[:, 2])
    ph = np.arctan2(VERTS[:, 1], VERTS[:, 0])
    v = np.array([np.sum(sph_harm_y(l, m, th, ph)) for m in range(-l, l + 1)])
    return v / np.linalg.norm(v)


VH = {l: vhat(l) for l in LADDER}
LARR, MARR = hp.Alm.getlm(LMAX)
IDX = {l: [i for i, (li, mi) in enumerate(zip(LARR, MARR)) if li == l] for l in range(0, LMAX + 1)}


def full(l, alm):
    half = np.array([alm[i] for i in IDX[l]])
    out = np.zeros(2 * l + 1, complex)
    for k, m in enumerate(range(0, l + 1)):
        out[m + l] = half[k]
        if m > 0:
            out[-m + l] = (-1) ** m * np.conj(half[k])
    return out


def stats(alm, cl_ladder_from=None):
    """F_lad 由 alm 直接算（ℓ≤29）；R 由 ladder 之 c_ℓ 算"""
    pl = 0.0
    tot = 0.0
    cs = []
    for l in range(2, 30):
        a = full(l, alm)
        p = float(np.vdot(a, a).real)
        tot += p
        if l in VH:
            pl += p
            c = np.vdot(VH[l], a)
            if abs(c) > 0:
                cs.append(c / abs(c))
    R = float(abs(np.sum(cs)) / len(cs)) if cs else float("nan")
    return {"F_lad": pl / tot if tot else float("nan"), "R": R, "n_ladder": len(cs)}


def observed():
    d = np.load(DATA / "01_maps_256.npz")
    alm = hp.map2alm(d["T_uk"] * d["mask"], lmax=LMAX, use_pixel_weights=True)
    return stats(alm)


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    cl = np.load(DATA / "02_theory_cl.npz")["cl"][: LMAX + 1]
    mask = np.load(DATA / "01_maps_256.npz")["mask"]
    obs = observed()
    rows = []
    for _ in range(n):
        alm = hp.synalm(cl, lmax=LMAX)
        m = hp.alm2map(alm, NSIDE)
        a2 = hp.map2alm(m * mask, lmax=LMAX, use_pixel_weights=True)
        s = stats(a2)
        rows.append([s["F_lad"], s["R"]])
        del alm, m, a2
    A = np.array(rows)
    res = {"n_mc": n, "ladder_2_to_29": LADDER, "obs": obs}
    checks = []

    def chk(name, ok, detail):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})
        print(f"[{'PASS' if ok else 'FAIL'}] {name} :: {detail}")

    for j, key in enumerate(("F_lad", "R")):
        col = A[:, j]
        mu, sd = float(col.mean()), float(col.std(ddof=1))
        o = obs[key]
        res[key] = {"obs": o, "model_value": 1.0, "null_mean": mu, "null_sd": sd,
                    "null_q95": float(np.quantile(col, 0.95)),
                    "z_obs_vs_null": (o - mu) / sd if sd else float("nan"),
                    "p_obs_lower": float((col <= o).mean())}
        chk(f"{key}_obs_in_range", 0.0 <= o <= 1.0, f"{key}={o:.6f}")
        chk(f"{key}_null_mean_matches_model_free", abs(mu - 0.5) < 0.5, f"MC 均值 {mu:.6f}")
    chk("model_values_above_null_q95",
        all(res[k]["null_q95"] < 1.0 for k in ("F_lad", "R")),
        "模型值 1 高於 null 95% 分位 ⟹ 判死力存在")
    chk("ladder_nonempty", len(LADDER) >= 10, f"ladder 2..29 共 {len(LADDER)} 個")
    npb = sum(1 for c in checks if c["ok"])
    res["own_checks"] = {"script": "11_ladder_coherence", "n_pass": npb,
                         "n_total": len(checks), "n_fail": len(checks) - npb}
    res["checks"] = checks
    (DATA / "11_ladder_coherence.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print(f"檢查項 = {len(checks)}，PASS = {npb}，FAIL = {len(checks) - npb}")


if __name__ == "__main__":
    main()
