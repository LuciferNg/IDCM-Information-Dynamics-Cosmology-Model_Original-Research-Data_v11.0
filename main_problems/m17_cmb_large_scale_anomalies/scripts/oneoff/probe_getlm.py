#!/usr/bin/python3
"""probe: hp.Alm.getlm 與 Y_20 反查（確立 1D packed → 2D 轉換）"""
import numpy as np
import healpy as hp

lmax = 6
nside = 64
npix = 12 * nside ** 2
th, ph = hp.pix2ang(nside, np.arange(npix))
y20 = np.sqrt(5 / (16 * np.pi)) * (3 * np.cos(th) ** 2 - 1)
alm1 = hp.map2alm(y20, lmax=lmax)
print("size", alm1.size)
l, m = hp.Alm.getlm(lmax, np.arange(alm1.size))
print("first 10 (l,m):", list(zip(l[:10], m[:10])))
a2d = np.zeros((lmax + 1, lmax + 1), dtype=complex)
for i in range(alm1.size):
    if m[i] >= 0:
        a2d[l[i], m[i]] = alm1[i]
    else:
        a2d[l[i], -m[i]] = ((-1) ** (-m[i])) * np.conj(alm1[i])
print("a2d[2,:]", np.round(a2d[2, :3], 6))
# 由 2D a1 造純 ℓ=2 圖並量 cube 積分
for l in (2, 6, 10):
    L2 = 3 * l + 4
    a1 = np.zeros((L2 + 1, L2 + 1), dtype=complex)
    a1[l, 0] = 1.0
    fmap = hp.alm2map(a1, nside=512, lmax=L2, verbose=False)
    print(f"l={l} pure a_l0=1: map max={fmap.max():.6f} min={fmap.min():.6f}")
