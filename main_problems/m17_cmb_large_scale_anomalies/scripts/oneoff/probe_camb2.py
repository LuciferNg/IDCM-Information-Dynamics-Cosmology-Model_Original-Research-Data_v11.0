#!/usr/bin/python3
"""probe: camb TT 高 ℓ 行為（只印）"""
import numpy as np, camb
LMAX = 300
p = camb.set_params(H0=67.36, ombh2=0.02237, omch2=0.1200, tau=0.0544,
                    As=2.1e-9, ns=0.9649, mnu=0.06, omk=0.0, lmax=LMAX, lens_potential_accuracy=1)
r = camb.get_results(p)
cls = np.asarray(r.get_lensed_scalar_cls(lmax=LMAX, CMB_unit="muK"))
ls = np.arange(LMAX + 1)
dl = ls * (ls + 1) * cls[:, 0] / (2 * np.pi)
for l in (2, 10, 100, 160, 200, 220, 250, 270, 286, 300):
    print(l, "C_l=%.6e D_l=%.3f" % (cls[l, 0], dl[l]))
print("tail cls:", cls[295:301, 0])
