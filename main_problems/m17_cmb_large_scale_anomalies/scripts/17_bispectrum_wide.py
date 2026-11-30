#!/usr/bin/python3
"""17 — T2 形狀通道（寬 ℓ 集）：ℓ ∈ {6,10,12,16,18,20,22,24,26,28}（偶 ladder）

與 13 之差異：三線性之 ℓ 集由 5 個擴至 10 個 ⟹ 獨立三線性數目大增 ⟹ null 分佈收窄 ⟹
             「部分不變分量」上界（= null q95²）收緊
構造與定義同 13（v̂ 由 12 頂點 orbit-sum；𝒯 由 3j × v̂ 三乘；ρ = 投影）
向量化：每三線性預先儲 (m1,m2,m3,g) 之 numpy 陣列，ρ 內以 gather 求和（避免 Python 逐項）
用法：python3 17_bispectrum_wide.py [n_mc]
產物：data/17_bispectrum_wide.json
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import healpy as hp
from scipy.special import gammaln, sph_harm_y

REC = Path(__file__).resolve().parents[1]
DATA = REC / "data"
LMAX = 150
NSIDE = 256
PHI = (1 + 5 ** 0.5) / 2
ELLS = [6, 10, 12, 16, 18, 20, 22, 24, 26, 28]


def icosa_vertices():
    v = []
    for s1 in (1, -1):
        for s2 in (1, -1):
            v += [(0, s1, s2 * PHI), (s1, s2 * PHI, 0), (s1 * PHI, 0, s2)]
    v = np.array(v, float)
    return v / np.linalg.norm(v, axis=1)[:, None]


VERTS = icosa_vertices()
TRIPLES = [(a, b, c) for i, a in enumerate(ELLS) for b in ELLS[i:]
           for c in ELLS if b <= c and a + b >= c]

TH = np.arccos(VERTS[:, 2])
PH = np.arctan2(VERTS[:, 1], VERTS[:, 0])
VH = {l: np.array([np.sum(sph_harm_y(l, m, TH, PH)) for m in range(-l, l + 1)]) for l in ELLS}

def lfac(n):
    """ln(n!)；n<0 ⟹ -inf（遮罩）"""
    arr = np.asarray(n, float)
    out = gammaln(arr + 1.0)
    return np.where(arr >= 0, out, np.inf)


def w3j_arr(l1, l2, l3, M1, M2, M3):
    """Racah 公式（向量化；float64；經 sympy 抽樣自核）"""
    M1 = np.asarray(M1, float); M2 = np.asarray(M2, float); M3 = np.asarray(M3, float)
    logpre = (lfac(l1 + l2 - l3) + lfac(l1 - l2 + l3) + lfac(-l1 + l2 + l3)
              - lfac(l1 + l2 + l3 + 1)
              + lfac(l1 + M1) + lfac(l1 - M1) + lfac(l2 + M2) + lfac(l2 - M2)
              + lfac(l3 + M3) + lfac(l3 - M3))
    pref = (-1.0) ** (l1 - l2 - M3) * np.exp(0.5 * logpre)
    zmin = np.maximum(0.0, np.maximum(l2 - l3 - M1, l1 - l3 + M2))
    zmax = np.minimum(l1 + l2 - l3, np.minimum(l1 - M1, l2 + M2))
    tot = np.zeros_like(M1)
    if zmax.max() >= zmin.min():
        for z in range(int(max(0.0, zmin.min())), int(zmax.max()) + 1):
            ok = (z >= zmin) & (z <= zmax)
            if not ok.any():
                continue
            logt = (lfac(z) + lfac(l1 + l2 - l3 - z) + lfac(l1 - M1 - z) + lfac(l2 + M2 - z)
                    + lfac(l3 - l2 + M1 + z) + lfac(l3 - l1 - M2 + z))
            tot = tot + np.where(ok, (-1.0) ** z * np.exp(-logt), 0.0)
    return pref * tot


def build(t):
    l1, l2, l3 = t
    M1, M2, M3 = [], [], []
    for m1 in range(-l1, l1 + 1):
        for m2 in range(-l2, l2 + 1):
            m3 = -m1 - m2
            if abs(m3) > l3:
                continue
            M1.append(m1); M2.append(m2); M3.append(m3)
    I1 = np.array(M1, int) + l1
    I2 = np.array(M2, int) + l2
    I3 = np.array(M3, int) + l3
    G = w3j_arr(l1, l2, l3, np.array(M1), np.array(M2), np.array(M3))
    keep = np.abs(G) > 1e-14
    I1, I2, I3, G = I1[keep], I2[keep], I3[keep], G[keep]
    I1 = np.array(I1, int)
    I2 = np.array(I2, int)
    I3 = np.array(I3, int)
    G = np.array(G, float)
    T = complex(np.sum(G * VH[l1][I1] * VH[l2][I2] * VH[l3][I3]))
    return I1, I2, I3, G, T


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


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    t0 = time.time()
    checks = []

    def chk(name, ok, detail):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})
        print(f"[{'PASS' if ok else 'FAIL'}] {name} :: {detail}")

    BUILT = {t: build(t) for t in TRIPLES}
    print(f"[precompute] {len(TRIPLES)} 個三線性，費時 {time.time()-t0:.1f}s")
    # 自核：Racah 向量式 vs sympy 精算式（抽樣）
    try:
        from sympy.physics.wigner import wigner_3j as _w3s
        rng = np.random.default_rng(11)
        dev = 0.0
        nchk = 0
        for t in TRIPLES[::max(1, len(TRIPLES) // 12)]:
            I1, I2, I3, G, _ = BUILT[t]
            if len(G) == 0:
                continue
            for j in rng.choice(len(G), size=min(6, len(G)), replace=False):
                ref = float(_w3s(t[0], t[1], t[2], int(I1[j]) - t[0], int(I2[j]) - t[1], int(I3[j]) - t[2]))
                if abs(ref) > 1e-12:
                    dev = max(dev, abs(G[j] - ref) / abs(ref))
                nchk += 1
        chk("w3j_racah_vs_sympy", dev < 1e-9, f"抽樣 {nchk} 項，最大相對差 {dev:.3e}")
    except ImportError:
        chk("w3j_racah_vs_sympy", False, "sympy 不可用，未能自核")
    TSHAPE = {t: BUILT[t][4] for t in TRIPLES}
    imag_ratio = max(abs(v.imag) / max(abs(v), 1e-300) for v in TSHAPE.values())
    chk("shape_amplitude_real", imag_ratio < 1e-10,
        f"𝒯 虛部／模之最大比 = {imag_ratio:.3e}（偶 ℓ＋m 和為 0 ⟹ 實）")
    TSHAPE = {t: complex(v.real) for t, v in TSHAPE.items()}
    TARR = np.array([TSHAPE[t] for t in TRIPLES])
    TNORM2 = float(np.vdot(TARR, TARR).real)

    def rho(alm):
        A = {l: full(l, alm) for l in ELLS}
        Bs = np.empty(len(TRIPLES), complex)
        for j, t in enumerate(TRIPLES):
            I1, I2, I3, G, _ = BUILT[t]
            Bs[j] = np.sum(G * A[t[0]][I1] * A[t[1]][I2] * A[t[2]][I3])
        num = abs(np.vdot(TARR, Bs))
        den = np.sqrt(np.vdot(Bs, Bs).real * TNORM2)
        return float(num / den) if den > 0 else float("nan")

    d = np.load(DATA / "01_maps_256.npz")
    mask = d["mask"]
    alm = hp.map2alm(d["T_uk"] * mask, lmax=LMAX, use_pixel_weights=True)
    r_obs = rho(alm)
    chk("triple_count_wide", len(TRIPLES) > 20, f"{len(TRIPLES)} 個三線性（ℓ 集 10 個）")
    chk("basis_shape_nonzero", all(abs(v) > 1e-12 for v in TSHAPE.values()),
        f"|𝒯| 範圍 [{min(abs(v) for v in TSHAPE.values()):.3e}, {max(abs(v) for v in TSHAPE.values()):.3e}]")
    chk("obs_in_unit_interval", 0.0 <= r_obs <= 1.0, f"rho_obs = {r_obs:.9f}")

    cl = np.load(DATA / "02_theory_cl.npz")["cl"][: LMAX + 1]
    rows = []
    t1 = time.time()
    for i in range(n):
        a = hp.synalm(cl, lmax=LMAX)
        m = hp.alm2map(a, NSIDE)
        a2 = hp.map2alm(m * mask, lmax=LMAX, use_pixel_weights=True)
        rows.append(rho(a2))
        del a, m, a2
    print(f"[mc] {n} 實現，費時 {time.time()-t1:.1f}s")
    R = np.array(rows)
    mu, sd = float(R.mean()), float(R.std(ddof=1))
    q95 = float(np.quantile(R, 0.95))
    z = (r_obs - mu) / sd if sd else float("nan")
    p_up = float((R >= r_obs).mean())
    chk("null_mean_near_zero", abs(mu) < 0.5, f"null = {mu:.9f} ± {sd:.9f}")
    chk("model_value_1_above_null", q95 < 1.0, f"null q95 = {q95:.9f} < 1（模型仍有判死力）")
    # 13（5 個 ℓ）之 q95 作對照；本支上界 = q95²
    try:
        old = json.loads((DATA / "13_bispectrum_shape.json").read_text())
        q95_old = old["null_q95"]
    except Exception:
        q95_old = None
    chk("wide_wider_constraint", q95_old is None or q95 <= q95_old,
        f"q95 新 {q95:.9f} vs 舊(5 ℓ) {q95_old if q95_old is None else round(q95_old, 9)}")

    out = {"n_mc": n, "ells": ELLS, "n_triples": len(TRIPLES),
           "rho_obs": r_obs, "model_value": 1.0, "null_mean": mu, "null_sd": sd,
           "null_q95": q95, "z_obs_vs_null": z, "p_obs_upper": p_up,
           "partial_invariant_energy_upper": q95 ** 2,
           "q95_previous_5ell": q95_old,
           "previous_upper": None if q95_old is None else q95_old ** 2,
           "method_note": ("ℓ 集 10 個（偶 ladder 6..28）⟹ 三線性數目 "
                           f"{len(TRIPLES)}；框架仍由群定義（v̂ = 12 頂點 orbit-sum）⟹ 無 look-elsewhere；"
                           "上界 = q95²（部分不變分量之能量分數，95%）"),
           "own_checks": {"script": "17_bispectrum_wide", "n_pass": sum(1 for c in checks if c["ok"]),
                          "n_total": len(checks), "n_fail": sum(1 for c in checks if not c["ok"])},
           "checks": checks}
    (DATA / "17_bispectrum_wide.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(f"檢查項 = {len(checks)}，PASS = {out['own_checks']['n_pass']}，"
          f"FAIL = {out['own_checks']['n_fail']}")


if __name__ == "__main__":
    main()
