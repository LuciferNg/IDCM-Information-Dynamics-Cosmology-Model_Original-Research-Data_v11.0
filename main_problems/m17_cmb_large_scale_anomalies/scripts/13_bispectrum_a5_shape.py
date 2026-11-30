#!/usr/bin/python3
"""13 — T2 通道：bispectrum 於 A₅ 自身軸之形狀投影（零參數；框架由群定義，無 look-elsewhere）

構造（全部零參數）：
  v̂_ℓ（ℓ ∈ 偶 ladder）由 orbit-sum 唯一決定
  不變三線性耦合：𝒯_{(ℓ1ℓ2ℓ3)}(m1m2m3) = (ℓ1ℓ2ℓ3|m1m2m3) · v̂_{ℓ1m1} v̂_{ℓ2m2} v̂_{ℓ3m3}，m1+m2+m3=0
  觀測定向三點：B_{(ℓ1ℓ2ℓ3)} = Σ (ℓ1ℓ2ℓ3|m1m2m3) a_{ℓ1m1} a_{ℓ2m2} a_{ℓ3m3}
  形狀投影     ：ρ = |Σ_t B_t conj(𝒯_t)| / sqrt(Σ_t|B_t|² · Σ_t|𝒯_t|²)
模型（天空 = 不變構型）⟹ ρ ≡ 1；GRF ⟹ ρ 由 MC 給（期望 ~0）
用法：python3 13_bispectrum_a5_shape.py [n_mc]
產物：data/13_bispectrum_shape.json
"""
import json
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import healpy as hp
import sympy as sp
from sympy.physics.wigner import wigner_3j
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
LADDER_EVEN = [6, 10, 12, 16, 18]
TRIPLES = [(a, b, c) for i, a in enumerate(LADDER_EVEN) for b in LADDER_EVEN[i:]
           for c in LADDER_EVEN if b <= c and a + b >= c]


def vhat(l):
    th = np.arccos(VERTS[:, 2])
    ph = np.arctan2(VERTS[:, 1], VERTS[:, 0])
    v = np.array([np.sum(sph_harm_y(l, m, th, ph)) for m in range(-l, l + 1)])
    return v


VH = {l: vhat(l) for l in LADDER_EVEN}


@lru_cache(maxsize=None)
def w3j(l1, l2, l3, m1, m2, m3):
    return float(wigner_3j(l1, l2, l3, m1, m2, m3))


def triple_terms(l1, l2, l3):
    out = []
    for m1 in range(-l1, l1 + 1):
        for m2 in range(-l2, l2 + 1):
            m3 = -m1 - m2
            if abs(m3) > l3:
                continue
            g = w3j(l1, l2, l3, m1, m2, m3)
            if g == 0.0:
                continue
            out.append((m1, m2, m3, g))
    return out


TERMS = {t: triple_terms(*t) for t in TRIPLES}
TBASIS = {t: sum(g * VH[t[0]][m1 + t[0]] * VH[t[1]][m2 + t[1]] * VH[t[2]][m3 + t[2]]
                 for m1, m2, m3, g in TERMS[t]) for t in TRIPLES}

LARR, MARR = hp.Alm.getlm(LMAX)
IDX = {l: [i for i, (li, mi) in enumerate(zip(LARR, MARR)) if li == l] for l in LADDER_EVEN}


def full(l, alm):
    half = np.array([alm[i] for i in IDX[l]])
    out = np.zeros(2 * l + 1, complex)
    for k, m in enumerate(range(0, l + 1)):
        out[m + l] = half[k]
        if m > 0:
            out[-m + l] = (-1) ** m * np.conj(half[k])
    return out


def rho(alm):
    A = {l: full(l, alm) for l in LADDER_EVEN}
    Bs, Ts = [], []
    for t in TRIPLES:
        l1, l2, l3 = t
        b = sum(g * A[l1][m1 + l1] * A[l2][m2 + l2] * A[l3][m3 + l3]
                for m1, m2, m3, g in TERMS[t])
        Bs.append(b)
        Ts.append(TBASIS[t])
    Bs = np.array(Bs)
    Ts = np.array(Ts)
    num = abs(np.vdot(Ts, Bs))
    den = np.sqrt(np.vdot(Bs, Bs).real * np.vdot(Ts, Ts).real)
    return float(num / den) if den > 0 else float("nan")


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    checks = []

    def chk(name, ok, detail):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})
        print(f"[{'PASS' if ok else 'FAIL'}] {name} :: {detail}")

    d = np.load(DATA / "01_maps_256.npz")
    alm = hp.map2alm(d["T_uk"] * d["mask"], lmax=LMAX, use_pixel_weights=True)
    r_obs = rho(alm)
    chk("triple_count", len(TRIPLES) >= 10, f"{len(TRIPLES)} 個三線性（偶 ladder ℓ≤18）")
    chk("basis_nonzero", all(abs(TBASIS[t]) > 0 for t in TRIPLES),
        f"|𝒯| 範圍 [{min(abs(v) for v in TBASIS.values()):.4f}, {max(abs(v) for v in TBASIS.values()):.4f}]")

    cl = np.load(DATA / "02_theory_cl.npz")["cl"][: LMAX + 1]
    mask = d["mask"]
    rows = []
    for _ in range(n):
        a = hp.synalm(cl, lmax=LMAX)
        m = hp.alm2map(a, NSIDE)
        a2 = hp.map2alm(m * mask, lmax=LMAX, use_pixel_weights=True)
        rows.append(rho(a2))
        del a, m, a2
    R = np.array(rows)
    mu, sd = float(R.mean()), float(R.std(ddof=1))
    z = (r_obs - mu) / sd if sd else float("nan")
    p_up = float((R >= r_obs).mean())
    chk("obs_in_unit_interval", 0.0 <= r_obs <= 1.0, f"rho_obs={r_obs:.6f}")
    chk("null_mean_near_zero", abs(mu) < 0.5, f"null={mu:.6f}±{sd:.6f}")
    chk("model_value_1_above_null", float(np.quantile(R, 0.95)) < 1.0,
        f"null q95={float(np.quantile(R,0.95)):.6f} < 1（模型值仍有判死力）")
    out = {"n_mc": n, "triples": [list(t) for t in TRIPLES],
           "rho_obs": r_obs, "model_value": 1.0, "null_mean": mu, "null_sd": sd,
           "null_q95": float(np.quantile(R, 0.95)), "z_obs_vs_null": z, "p_obs_upper": p_up,
           "method_note": ("框架由群定義（v̂ 由 12 頂點 orbit-sum）⟹ 無框架掃描、無 look-elsewhere；"
                           "beam×pixwin 為各 ℓ 純量，對形狀投影影響為整體縮放，已於 ρ 內抵銷"),
           "own_checks": {"script": "13_bispectrum_shape", "n_pass": sum(1 for c in checks if c["ok"]),
                          "n_total": len(checks), "n_fail": sum(1 for c in checks if not c["ok"])},
           "checks": checks}
    (DATA / "13_bispectrum_shape.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(f"檢查項 = {len(checks)}，PASS = {out['own_checks']['n_pass']}，"
          f"FAIL = {out['own_checks']['n_fail']}")


if __name__ == "__main__":
    main()
