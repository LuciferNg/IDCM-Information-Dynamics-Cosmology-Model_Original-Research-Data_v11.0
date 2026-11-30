#!/usr/bin/python3
"""probe: healpy 實場 alm 索引慣例（由 Y_20 解析圖反查）"""
import numpy as np
import healpy as hp

nside = 64
npix = 12 * nside ** 2
th, ph = hp.pix2ang(nside, np.arange(npix))
y20 = np.sqrt(5 / (16 * np.pi)) * (3 * np.cos(th) ** 2 - 1)
alm = hp.map2alm(y20, lmax=6)
print("len(alm) =", alm.size, " (lmax+1)^2 =", 49, " packed =", (6 + 1) * (6 + 2) // 2)
nz = np.argsort(np.abs(alm))[::-1][:6]
for i in nz:
    print("idx", i, "val", alm[i])
print("alm[3] =", alm[3], " alm[6] =", alm[6], " alm[8] =", alm[8])
print("expect a_20 = 1.0")
# 反向：由 a1[3]=1 造圖，量返 ℓ 含量
for idx in (3, 6, 8, 20, 21):
    if idx < alm.size:
        a = np.zeros_like(alm)
        a[idx] = 1.0
        m = hp.alm2map(a, nside=nside, lmax=6, verbose=False)
        print(f"set idx {idx}: map RMS={np.std(m):.6f}, max={m.max():.4f}, min={m.min():.4f}")
