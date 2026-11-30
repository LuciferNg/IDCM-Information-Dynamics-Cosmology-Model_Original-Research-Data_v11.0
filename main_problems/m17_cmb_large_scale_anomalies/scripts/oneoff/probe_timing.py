#!/usr/bin/python3
"""probe: 單一 null 實現各步耗時"""
import time
import numpy as np
import healpy as hp

d = np.load("data/01_maps_256.npz")
mask = d["mask"]
beam = d["beam"]
cl = np.load("data/02_theory_cl.npz")["cl"]
lmax, nside, LG = int(d["lmax"]), int(d["nside"]), 200
pw = hp.pixwin(nside, lmax=LG)
full = beam[:LG + 1] * pw[:LG + 1]
full[0] = full[1] = 1.0
est = (beam[:lmax + 1] * hp.pixwin(nside, lmax=lmax))[:lmax + 1]

t = time.time(); alm_t = hp.synalm(cl[:LG + 1], lmax=LG, new=True); print("synalm", time.time() - t)
t = time.time(); m = hp.alm2map(hp.almxfl(alm_t, full), nside=nside, lmax=LG, verbose=False); print("alm2map", time.time() - t)
t = time.time(); a = hp.map2alm(m * mask, lmax=lmax, use_pixel_weights=True); print("map2alm(True)", time.time() - t)
wgt = hp.pixweight(nside)
t = time.time(); a2 = hp.map2alm(m * mask, lmax=lmax, use_pixel_weights=wgt); print("map2alm(precomp)", time.time() - t)
t = time.time(); t16 = hp.ud_grade(m * mask, 16); print("ud_grade16", time.time() - t)
