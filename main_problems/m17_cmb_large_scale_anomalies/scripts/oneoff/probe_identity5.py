#!/usr/bin/python3
"""probe: 純 Y_60 cube 積分（解析 vs 數值）"""
import numpy as np
import healpy as hp
from sympy.physics.wigner import wigner_3j as W


def aidx(l, m):
    return l * (l + 1) // 2 + abs(m)


for l in (2, 6, 10):
    lmax_m = 3 * l + 4
    a1 = np.zeros((lmax_m + 1) * (lmax_m + 2) // 2)
    a1[aidx(l, 0)] = 1.0  # 只有 a_{l0}=1
    fmap = hp.alm2map(a1, nside=512, lmax=lmax_m, verbose=False)
    pix = float(np.sum(fmap ** 3) * (4 * np.pi / (12 * 512 ** 2)))
    Cb = np.sqrt((2 * l + 1) ** 3 / (4 * np.pi)) * float(W(l, l, l, 0, 0, 0))
    analytic = Cb * float(W(l, l, l, 0, 0, 0))
    print(f"l={l}: pix={pix:+.8e} analytic={analytic:+.8e} ratio={pix/analytic:.6f}")
