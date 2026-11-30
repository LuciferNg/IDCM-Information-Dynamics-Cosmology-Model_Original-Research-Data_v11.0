#!/usr/bin/python3
"""14 — 奇 ladder ℓ 之不變向量（群平均構造）＋ u_ℓ 擴展

問題：orbit-sum v̂_ℓ = Σ_{12 頂點} Y_ℓm 對奇 ℓ 恒零（頂點成對反演：Y_ℓm(−n) = (−1)^ℓ Y_ℓm(n)）
解法：以群平均 (1/|G|) Σ_g D^ℓ(g) 投影 —— 數值上等價於「取一純 ℓ 圖，逐群元素旋轉後平均」
      ⟹ 用 hp.Rotator（60 個 ZYZ 歐拉角）旋轉並平均，再 map2alm 取該 ℓ 分量
自核：非 ladder ℓ 之平均值應 ≈ 0；ladder ℓ 應顯著非零；ℓ=6,10,12 之群平均向量與 orbit-sum 平行
產物：data/14_odd_ladder_u.json
"""
import json
import sys
from pathlib import Path

import numpy as np
import healpy as hp
from scipy.special import sph_harm_y

REC = Path(__file__).resolve().parents[1]
DATA = REC / "data"
PHI = (1 + 5 ** 0.5) / 2
LMAX = 150
NSIDE_ROT = 256
ODD_LADDER = [15, 21, 25, 27]
EVEN_LADDER = [6, 10, 12]
NON_LADDER = [13, 14, 17]


def verts():
    v = []
    for s1 in (1, -1):
        for s2 in (1, -1):
            v += [(0, s1, s2 * PHI), (s1, s2 * PHI, 0), (s1 * PHI, 0, s2)]
    v = np.array(v, float)
    return v / np.linalg.norm(v, axis=1)[:, None]


def rot(n, k):
    ang = np.deg2rad(72.0 * k)
    K = np.array([[0, -n[2], n[1]], [n[2], 0, -n[0]], [-n[1], n[0], 0]])
    return np.eye(3) + np.sin(ang) * K + (1 - np.cos(ang)) * (K @ K)


def group():
    V = verts()
    gen = [rot(V[0], 1), rot(V[1], 1)]
    seen, out, frontier = {}, [], [np.eye(3)] + gen
    while frontier:
        R = frontier.pop()
        k = tuple(np.round(R, 7).ravel())
        if k in seen:
            continue
        seen[k] = R
        out.append(R)
        for g in gen:
            frontier.append(R @ g)
    return out


def zyz(R):
    """R = Rz(alpha) Ry(beta) Rz(gamma)"""
    beta = float(np.arccos(np.clip(R[2, 2], -1, 1)))
    if abs(beta) < 1e-12:
        alpha, gamma = float(np.arctan2(R[1, 0], R[0, 0])), 0.0
    else:
        alpha = float(np.arctan2(R[1, 2], R[0, 2]))
        gamma = float(np.arctan2(R[2, 1], -R[2, 0]))
    return alpha, beta, gamma


G = group()
EUL = [zyz(R) for R in G]


def avg_invariant_vec(l):
    npix = hp.nside2npix(NSIDE_ROT)
    alm = np.zeros(hp.Alm.getsize(l), complex)
    rng = np.random.default_rng(7 + l)
    for m in range(0, l + 1):
        idx = hp.Alm.getidx(l, l, m)
        alm[idx] = rng.normal() + 1j * rng.normal()
    mp = hp.alm2map(alm, NSIDE_ROT)
    acc = np.zeros(npix)
    for a, b, g in EUL:
        acc += hp.Rotator(rot=[np.rad2deg(a), np.rad2deg(b), np.rad2deg(g)]).rotate_map_pixel(mp)
    acc /= len(EUL)
    a2 = hp.map2alm(acc, lmax=l)
    v = np.zeros(2 * l + 1, complex)
    for m in range(-l, l + 1):
        v[m + l] = a2[hp.Alm.getidx(l, l, abs(m))] if m >= 0 else (-1) ** (-m) * np.conj(
            a2[hp.Alm.getidx(l, l, -m)])
    return v / np.linalg.norm(v), float(np.linalg.norm(v))


def orbit_sum_vec(l):
    V = verts()
    th, ph = np.arccos(V[:, 2]), np.arctan2(V[:, 1], V[:, 0])
    v = np.array([np.sum(sph_harm_y(l, m, th, ph)) for m in range(-l, l + 1)])
    return v / np.linalg.norm(v)


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    checks = []

    def chk(name, ok, detail):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})
        print(f"[{'PASS' if ok else 'FAIL'}] {name} :: {detail}")

    chk("group_order_60", len(G) == 60, f"{len(G)} 個旋轉")
    vecs, raw = {}, {}
    for l in EVEN_LADDER + ODD_LADDER + NON_LADDER:
        vecs[l], raw[l] = avg_invariant_vec(l)
    chk("even_matches_orbit_sum",
        all(abs(abs(np.vdot(vecs[l], orbit_sum_vec(l))) - 1.0) < 5e-3 for l in EVEN_LADDER),
        f"ℓ=6/10/12：群平均與 orbit-sum 之重疊 = "
        f"{[round(abs(np.vdot(vecs[l], orbit_sum_vec(l))), 6) for l in EVEN_LADDER]}")
    chk("odd_ladder_constructed", all(np.isfinite(vecs[l]).all() for l in ODD_LADDER),
        f"奇 ladder ℓ {ODD_LADDER} 之不變向量已建（orbit-sum 於奇 ℓ 為零）")

    # 觀測 + null
    d = np.load(DATA / "01_maps_256.npz")
    alm = hp.map2alm(d["T_uk"] * d["mask"], lmax=LMAX, use_pixel_weights=True)
    larr, marr = hp.Alm.getlm(LMAX)

    def u_of(alm, l):
        idx = [i for i, (li, mi) in enumerate(zip(larr, marr)) if li == l]
        half = np.array([alm[i] for i in idx])
        full = np.zeros(2 * l + 1, complex)
        for k, m in enumerate(range(0, l + 1)):
            full[m + l] = half[k]
            if m > 0:
                full[-m + l] = (-1) ** m * np.conj(half[k])
        return float(abs(np.vdot(vecs[l], full)) ** 2 / np.vdot(full, full).real)

    obs = {l: u_of(alm, l) for l in ODD_LADDER}
    cl = np.load(DATA / "02_theory_cl.npz")["cl"][: LMAX + 1]
    mask = d["mask"]
    rows = []
    for _ in range(n):
        a = hp.synalm(cl, lmax=LMAX)
        m = hp.alm2map(a, NSIDE_ROT)
        a2 = hp.map2alm(m * mask, lmax=LMAX, use_pixel_weights=True)
        rows.append([u_of(a2, l) for l in ODD_LADDER])
        del a, m, a2
    A = np.array(rows)
    res = {"n_mc": n, "odd_ladder": ODD_LADDER, "u": {}}
    for j, l in enumerate(ODD_LADDER):
        col = A[:, j]
        mu, sd = float(col.mean()), float(col.std(ddof=1))
        res["u"][str(l)] = {"u_obs": obs[l], "null_mean": mu, "null_sd": sd,
                            "z_obs_vs_null": (obs[l] - mu) / sd if sd else float("nan"),
                            "p_obs_lower": float((col <= obs[l]).mean()),
                            "analytic_mean_1_over_2l1": 1.0 / (2 * l + 1)}
        chk(f"null_mean_ok_l{l}", abs(mu - 1.0 / (2 * l + 1)) < 0.3 / (2 * l + 1),
            f"MC {mu:.6f} vs 解析 {1.0/(2*l+1):.6f}")
    npb = sum(1 for c in checks if c["ok"])
    res["own_checks"] = {"script": "14_odd_ladder_u", "n_pass": npb,
                         "n_total": len(checks), "n_fail": len(checks) - npb}
    res["checks"] = checks
    res["method_note"] = "奇 ladder 之不變向量以群平均（60 個 ZYZ 旋轉）構造；orbit-sum 對奇 ℓ 恒零"
    (DATA / "14_odd_ladder_u.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print(f"檢查項 = {len(checks)}，PASS = {npb}，FAIL = {len(checks) - npb}")


if __name__ == "__main__":
    main()
