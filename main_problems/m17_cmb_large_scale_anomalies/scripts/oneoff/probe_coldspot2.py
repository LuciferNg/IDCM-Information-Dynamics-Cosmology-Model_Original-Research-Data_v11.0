#!/usr/bin/python3
"""probe: 冷斑數值（正確 ordering）與遮罩狀態"""
import numpy as np
import healpy as hp

d = np.load("data/01_maps_256.npz")
T, mask, lmax = d["T_uk"], d["mask"], int(d["lmax"])
sm = hp.smoothing(hp.reorder(T, n2r=True), fwhm=np.deg2rad(4.17), lmax=lmax, verbose=False)
sm = hp.reorder(sm, r2n=True)
pix = hp.ang2pix(256, 209.0, -57.0, lonlat=True, nest=True)
print("cold spot pixel", pix, "T=", T[pix], "sm=", sm[pix], "mask=", mask[pix])
lon, lat = hp.pix2ang(256, np.arange(12 * 256 ** 2), nest=True, lonlat=True)
good = (mask > 0.5)
for label, sel in [("all-mask", good), ("|b|>25", good & (np.abs(lat) > 25))]:
    i = int(np.argmin(np.where(sel, sm, np.inf)))
    print(label, "min=%.3f at (%.2f,%.2f) mask=%.3f" % (sm[i], lon[i], lat[i], mask[i]))
# 統計：mask=1 區域之最小值分佈（Top 5）
s = np.where(good, sm, np.inf)
ordr = np.argsort(s)[:5]
for p in ordr:
    print("  top-min sm=%.3f (l,b)=(%.2f,%.2f) mask=%.2f" % (sm[p], lon[p], lat[p], mask[p]))
