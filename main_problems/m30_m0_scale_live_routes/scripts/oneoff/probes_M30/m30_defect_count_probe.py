#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""probe：缺陷／阻挫「類數 k」版本之整數障礙（M₀ 標度側）
若 N_O38 = b^k（b = 結構底，k = 類數／維數），k 必須為整數。
"""
import mpmath as mp
mp.mp.dps = 40
N = mp.mpf("1.8018823340071709e40")
bases = [2, 4, 5, 6, 15, 16, 20, 24, 30, 44, 60, 88, 90, 176, 421]
print(f"{'base':>6} {'log_b N':>18} {'nearest int':>12} {'dev(k)':>10} {'b^k/N−1':>12}")
for b in bases:
    k = mp.log(N) / mp.log(b)
    ki = mp.nint(k)
    dev_k = abs(k - ki) / k
    val = mp.mpf(b) ** ki
    print(f"{b:>6} {mp.nstr(k,12):>18} {int(ki):>12} {mp.nstr(dev_k,4):>10} {mp.nstr(val/N-1,6):>12}")

# 若 k 取整，值偏差：2^134 / N 等
print("\n類數版本之命中門檻：k 需精確整數 ⟹ 偏差須 ≤ 測量精度 2e−5")
devs = [abs(mp.log(N)/mp.log(b) - mp.nint(mp.log(N)/mp.log(b))) / (mp.log(N)/mp.log(b)) for b in bases]
print("任一底之最小相對 k 偏差 =", mp.nstr(min(devs), 4))
