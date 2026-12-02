#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""probes_m15/three_term_scope.py — 作用域探針：三值組合是否出奇階 φ 冪（抽樣載體）"""
import itertools
import mpmath as mp

mp.mp.dps = 30
phi = (1 + mp.sqrt(5)) / 2
POWERS = {p: phi ** p for p in (-4, -3, -2, -1, 1, 2, 3, 4)}

for N in (10, 20, 30, 40, 50):
    g = {n: 4 * mp.sin(mp.pi * n / N) ** 2 for n in range(1, N // 2 + 1)}
    hits_odd, hits_even = [], []
    for a, b, c in itertools.product(g, g, g):
        v = g[a] + g[b] - g[c]
        if v <= 0:
            continue
        for p, tgt in POWERS.items():
            if abs(v - tgt) < mp.mpf("1e-20") * max(1, abs(tgt)):
                (hits_odd if abs(p) % 2 else hits_even).append((p, a, b, c))
    print(f"N={N:>3}｜a+b−c 命中：偶階 {len(hits_even)}｜奇階 {len(hits_odd)}"
          f"｜奇階樣本 {hits_odd[:3]}")
# 二值比值對照（同載體）
for N in (10, 20, 30, 40, 50):
    g = {n: 4 * mp.sin(mp.pi * n / N) ** 2 for n in range(1, N // 2 + 1)}
    odd = 0
    for a, b in itertools.product(g, g):
        if a == b:
            continue
        r = g[a] / g[b]
        for p, tgt in POWERS.items():
            if abs(p) % 2 and abs(r - tgt) < mp.mpf("1e-20") * max(1, abs(tgt)):
                odd += 1
    print(f"N={N:>3}｜二值比值 奇階命中 = {odd}")