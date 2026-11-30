#!/usr/bin/python3
"""probe: 冷斑位置之平滑值與 mask 狀態"""
import numpy as np
import healpy as hp

d = np.load("data/01_maps_256.npz")
T, mask, beam, lmax = d["T_uk"], d["mask"], d["beam"], int(d["lmax"])
sm = hp.smoothing(T, fwhm=np.deg2rad(4.17), lmax=lmax, verbose=False)
for lon, lat in [(209, -57), (209.0, -57.0), (325.2, -10.05), (0, 90), (0, -90)]:
    vec = hp.ang2vec(lon, lat, lonlat=True)
    pix = hp.vec2pix(256, *vec)
    print(f"(l,b)=({lon},{lat}) pix={pix} T={T[pix]:.3f} sm={sm[pix]:.3f} mask={mask[pix]:.3f}")
order = np.argsort(np.where(mask > 0.5, sm, np.inf))[:6]
lon, lat = hp.pix2ang(256, order, nest=True, lonlat=True)
for i, p in zip(range(6), order):
    print(f"min#{i} pix={p} sm={sm[p]:.3f} (l,b)=({lon[i]:.2f},{lat[i]:.2f}) mask={mask[p]:.3f}")
print("global min (no mask):", sm.min(), "at", hp.pix2ang(256, int(np.argmin(sm)), nest=True, lonlat=True))
