#!/usr/bin/python3
"""M43 scripts/_probe_ds — 探針：d_s 之 convention（判別 1.01658 vs 本輪 1.2177）。

變體：
  P88  88 站環：γ_n = 4 sin²(πn/88)，n = 0..87（重數：0 與 44 各 1，其餘 2）
  O88  88 站開鏈：λ_n = 4 sin²(πn/176)，n = 0..87
  H44  半譜：γ_n = 4 sin²(πn/88)，n = 0..43（即環之 44 代表值，含 0 與 4）
  P44  44 站環：4 sin²(πn/44)，n = 0..43
"""
import mpmath as mp

mp.mp.dps = 40


def spec(kind, N=88):
    lam = []
    if kind == "P88":
        for n in range(N):
            lam.append(4 * mp.sin(mp.pi * n / N) ** 2)
    elif kind == "O88":
        for n in range(N):
            lam.append(4 * mp.sin(mp.pi * n / (2 * N)) ** 2)
    elif kind == "H44":
        for n in range(N // 2):
            lam.append(4 * mp.sin(mp.pi * n / N) ** 2)
    elif kind == "P44":
        for n in range(44):
            lam.append(4 * mp.sin(mp.pi * n / 44) ** 2)
    return lam


def ds_max(lam, lo=-6, hi=6, steps=1200):
    N = len(lam)
    best = (mp.mpf(0), mp.mpf(0))
    for k in range(steps + 1):
        t = mp.mpf(10) ** (mp.mpf(lo) + (mp.mpf(hi) - mp.mpf(lo)) * k / steps)
        K = sum(mp.e ** (-t * l) for l in lam) / N
        Kp = sum(-l * mp.e ** (-t * l) for l in lam) / N
        d = -2 * t * Kp / K
        if d > best[0]:
            best = (d, t)
    return best


for kind in ("P88", "O88", "H44", "P44"):
    lam = spec(kind)
    v, t = ds_max(lam)
    print("%-4s  N=%3d  max d_s = %s  @ t = %s" % (kind, len(lam), mp.nstr(v, 10), mp.nstr(t, 6)))