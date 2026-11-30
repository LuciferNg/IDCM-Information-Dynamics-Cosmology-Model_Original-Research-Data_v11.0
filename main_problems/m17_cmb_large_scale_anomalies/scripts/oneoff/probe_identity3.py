#!/usr/bin/python3
"""probe: 實場 alm 慣例 + ∫f³dΩ = C_ℓ·I₃ 恆等式"""
import numpy as np
import healpy as hp
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import lib_m17 as L  # noqa: E402


def aidx(l, m):
    """實場 healpy alm（m>=0 儲存）之平坦索引"""
    return l * (l + 1) // 2 + abs(m)


def aget(alm, l, m):
    v = alm[aidx(l, m)]
    if m < 0:
        return ((-1) ** abs(m)) * np.conj(v)
    return v


lmax, nside = 12, 128
idx_max = (lmax + 1) * (lmax + 2) // 2
rng = np.random.default_rng(7)
m_map = rng.normal(size=12 * nside ** 2)
alm_ref = hp.map2alm(m_map, lmax=lmax)
print("alm size:", alm_ref.size, "expect", idx_max)

for l in (2, 6, 10):
    a1 = np.zeros_like(alm_ref)
    for mm in range(0, l + 1):
        a1[aidx(l, mm)] = alm_ref[aidx(l, mm)]
    fmap = hp.alm2map(a1, nside=nside, lmax=lmax, verbose=False)
    integ = float(np.sum(fmap ** 3) * (4 * np.pi / (12 * nside ** 2)))
    I1 = float(abs(aget(a1, l, 0)) ** 2 + 2 * sum(abs(aget(a1, l, mm)) ** 2 for mm in range(1, l + 1)))
    I3 = 0j
    for m1 in range(-l, l + 1):
        for m2 in range(-l, l + 1):
            m3 = -m1 - m2
            if abs(m3) > l:
                continue
            I3 += L._w3j(l, l, l, m1, m2, m3) * aget(a1, l, m1) * aget(a1, l, m2) * aget(a1, l, m3)
    Cb = L.cb_norm(l)
    print(f"l={l}: integ={integ:.6e}  Cb*ReI3={Cb*np.real(I3):.6e}  ratio={integ/(Cb*np.real(I3)):.9f}")
    print(f"      kappa_map={integ/(Cb*I1**1.5):.8f}  kappa_3j={np.real(I3)/I1**1.5:.8f}")
