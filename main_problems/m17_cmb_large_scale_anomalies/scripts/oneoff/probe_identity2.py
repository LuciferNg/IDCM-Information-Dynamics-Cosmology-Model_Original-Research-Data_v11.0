#!/usr/bin/python3
"""probe: ∫f³dΩ 與 C_ℓ·I₃ 恆等式（用 hp.Alm.getidx 正確索引）"""
import numpy as np
import healpy as hp
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import lib_m17 as L  # noqa: E402

lmax = 12
nside = 128
# 全尺寸 alm（(lmax+1)^2），由 map2alm 取得以確保索引慣例一致
rng = np.random.default_rng(7)
m = rng.normal(size=12 * nside ** 2)
alm_ref = hp.map2alm(m, lmax=lmax)
print("alm size:", alm_ref.size, "expect", (lmax + 1) ** 2)

for l in (2, 6, 10):
    a1 = np.zeros_like(alm_ref)
    for mm in range(-l, l + 1):
        a1[hp.Alm.getidx(lmax, l, mm)] = alm_ref[hp.Alm.getidx(lmax, l, mm)]
    fmap = hp.alm2map(a1, nside=nside, lmax=lmax, verbose=False)
    integ = float(np.sum(fmap ** 3) * (4 * np.pi / (12 * nside ** 2)))
    I1 = float(np.sum(np.abs(a1) ** 2))
    I3 = 0j
    for m1 in range(-l, l + 1):
        for m2 in range(-l, l + 1):
            m3 = -m1 - m2
            if abs(m3) > l:
                continue
            I3 += (L._w3j(l, l, l, m1, m2, m3) *
                   a1[hp.Alm.getidx(lmax, l, m1)] *
                   a1[hp.Alm.getidx(lmax, l, m2)] *
                   a1[hp.Alm.getidx(lmax, l, m3)])
    Cb = L.cb_norm(l)
    print(f"l={l}: integ={integ:.6e} Cb*Re(I3)={Cb*np.real(I3):.6e} ratio={integ/(Cb*np.real(I3)):.6f}")
    print(f"      kappa_map={integ/(Cb*I1**1.5):.6f} kappa_3j={np.real(I3)/I1**1.5:.6f}")
