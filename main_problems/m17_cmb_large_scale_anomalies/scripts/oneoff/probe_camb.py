#!/usr/bin/python3
"""probe: camb 輸出形狀與單位（只印）"""
import numpy as np, camb
LMAX = 300
p = camb.set_params(H0=67.36, ombh2=0.02237, omch2=0.1200, tau=0.0544,
                    As=2.1e-9, ns=0.9649, mnu=0.06, omk=0.0, lmax=LMAX, lens_potential_accuracy=1)
r = camb.get_results(p)
for unit in ("muK", None):
    cls = np.asarray(r.get_lensed_scalar_cls(lmax=LMAX, CMB_unit=unit))
    print("unit", unit, "shape", cls.shape)
    ls = np.arange(cls.shape[0]) if cls.shape[0] == LMAX + 1 else np.arange(cls.shape[1])
    for j in range(cls.shape[1] if cls.shape[0] == LMAX + 1 else cls.shape[0]):
        col = cls[:, j] if cls.shape[0] == LMAX + 1 else cls[j]
        dl = ls * (ls + 1) * col / (2 * np.pi)
        print("  spec", j, "D2=%.3f D3=%.3f peak l=%d Dpeak=%.1f" % (dl[2], dl[3], int(np.argmax(dl[2:])) + 2, dl[2:].max()))
    print("  cls[2,0..3]", cls[2, :] if cls.shape[0] == LMAX + 1 else cls[:, 2])
