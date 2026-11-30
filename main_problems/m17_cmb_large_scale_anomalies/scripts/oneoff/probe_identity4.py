#!/usr/bin/python3
"""probe: ∫f³ 之三種算法（像素和 / map2alm ℓ=0 / Cb·I₃）"""
import numpy as np
import healpy as hp


def aidx(l, m):
    return l * (l + 1) // 2 + abs(m)


def aget(alm, l, m):
    v = alm[aidx(l, m)]
    return ((-1) ** abs(m)) * np.conj(v) if m < 0 else v


from sympy.physics.wigner import wigner_3j as W
from functools import lru_cache

@lru_cache(maxsize=None)
def w3j(a, b, c, x, y, z):
    return float(W(a, b, c, x, y, z))


lmax = 12
rng = np.random.default_rng(11)
m_map = rng.normal(size=12 * 64 ** 2)
alm_ref = hp.map2alm(m_map, lmax=lmax)

for l in (2, 6, 10):
    lmax_m = 3 * l + 2
    a1 = np.zeros((lmax_m + 1) * (lmax_m + 2) // 2)
    for mm in range(0, l + 1):
        a1[aidx(l, mm)] = alm_ref[aidx(l, mm)]
    I1 = float(abs(aget(a1, l, 0)) ** 2 + 2 * sum(abs(aget(a1, l, mm)) ** 2 for mm in range(1, l + 1)))
    I3 = 0j
    for m1 in range(-l, l + 1):
        for m2 in range(-l, l + 1):
            m3 = -m1 - m2
            if abs(m3) > l:
                continue
            I3 += w3j(l, l, l, m1, m2, m3) * aget(a1, l, m1) * aget(a1, l, m2) * aget(a1, l, m3)
    Cb = np.sqrt((2 * l + 1) ** 3 / (4 * np.pi)) * w3j(l, l, l, 0, 0, 0)
    for nside in (128, 512, 1024):
        fmap = hp.alm2map(a1, nside=nside, lmax=lmax_m, verbose=False)
        pix = float(np.sum(fmap ** 3) * (4 * np.pi / (12 * nside ** 2)))
        a00 = hp.map2alm(fmap ** 3, lmax=lmax_m)[0]
        ring = float(np.real(a00) * np.sqrt(4 * np.pi))
        print(f"l={l} nside={nside}: pix={pix:+.6e} ring={ring:+.6e} CbI3={Cb*np.real(I3):+.6e} "
              f"ratio_ring={ring/(Cb*np.real(I3)):.6f}")
