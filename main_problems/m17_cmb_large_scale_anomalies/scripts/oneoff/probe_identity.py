#!/usr/bin/python3
"""probe: ∫f³dΩ 與 C_ℓ·I₃ 恆等式（合成 alm 互核）"""
import numpy as np
import healpy as hp
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import lib_m17 as L  # noqa: E402

lmax = 12
nside = 128
rng = np.random.default_rng(7)
real_alm = hp.synalm(np.ones(lmax + 1) * 1e-5, lmax=lmax, new=True)  # 實場 alm
for l in (2, 6, 10):
    a1 = np.zeros_like(real_alm)
    a1[l * l:(l + 1) * (l + 1)] = real_alm[l * l:(l + 1) * (l + 1)]
    fmap = hp.alm2map(a1, nside=nside, lmax=lmax, verbose=False)
    integ = float(np.sum(fmap ** 3) * (4 * np.pi / (12 * nside ** 2)))
    I1 = float(np.sum(np.abs(a1[l * l:(l + 1) * (l + 1)]) ** 2))
    ms = np.arange(-l, l + 1)
    a = a1[l * l:(l + 1) * (l + 1)]
    I3 = 0j
    for m1 in ms:
        for m2 in ms:
            m3 = -m1 - m2
            if abs(m3) > l:
                continue
            I3 += L._w3j(l, l, l, m1, m2, m3) * a[m1 + l] * a[m2 + l] * a[m3 + l]
    Cb = L.cb_norm(l)
    print(f"l={l}: integ={integ:.6e}  Cb*Re(I3)={Cb*np.real(I3):.6e}  ratio={integ/(Cb*np.real(I3)):.6f}")
    print(f"      I1={I1:.6e}  kappa_map={integ/(Cb*I1**1.5):.6f}  kappa_3j={np.real(I3)/I1**1.5:.6f}")
