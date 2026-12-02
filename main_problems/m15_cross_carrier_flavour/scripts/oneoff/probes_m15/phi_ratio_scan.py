#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""probes_m15/phi_ratio_scan.py — 獨立核 φ^x = γ_a/γ_b（/90、/45、/88），不引 M9 數字。"""
import mpmath as mp

mp.mp.dps = 40
phi = (1 + mp.sqrt(5)) / 2


def gam(n, L):
    return 4 * mp.sin(mp.pi * n / L) ** 2


for L, top in ((90, 44), (45, 22), (88, 44)):
    g = {n: gam(n, L) for n in range(1, top + 1)}
    hits = []
    for a in g:
        for b in g:
            r = g[a] / g[b]
            for x in range(-12, 13):
                if x == 0:
                    continue
                if abs(r - phi ** x) < mp.mpf("1e-25"):
                    hits.append((x, a, b))
    xs = sorted({h[0] for h in hits})
    print(f"L={L}｜配對 {top*top}｜撞擊 {len(hits)}｜x 集 {xs}")
    for x, a, b in hits:
        print(f"   x = {x:+d}   γ({a:>2})/γ({b:>2})")
    # 扇形相異值集
    vals = sorted({mp.nstr(g[n], 20) for n in g})
    print(f"   相異譜值 {len(vals)}")
    print()
