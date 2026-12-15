#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""Probe（不入檔；只為回答『MERA 開啟條件』提供事實核）
核：① 88 譜是否為 176 譜之子集（m=2n）⟹ 分形恆等式是否恆真
    ② 176 之新模（odd m）數目與其和
    ③ even/odd 扇區和（O84 L0：90/88）
    ④ 中樞軸 γ_{N−n} = γ_n
"""
import mpmath as mp
mp.mp.dps = 60

def spec(N):
    return [4 * mp.sin(mp.pi * n / N) ** 2 for n in range(0, N + 1)]

g88 = spec(88)
g176 = spec(176)

# ① 88 譜 ⊂ 176 譜（m=2n）
dev = max(abs(g88[n] - g176[2 * n]) for n in range(0, 89))
print("① max|γ_n(88) − γ̃_2n(176)| =", mp.nstr(dev, 3))

new = [g176[m] for m in range(1, 176) if m % 2 == 1]
print("② 176 新模（odd m）數目 =", len(new), " 其和 =", mp.nstr(sum(new), 20))

# ③ even/odd 扇區和（n=1..44）
ev = [g88[n] for n in range(1, 45) if n % 2 == 0]
od = [g88[n] for n in range(1, 45) if n % 2 == 1]
print("③ n=1..44：Σ_even =", mp.nstr(sum(ev), 20), "｜Σ_odd =", mp.nstr(sum(od), 20),
      "｜Σ =", mp.nstr(sum(ev) + sum(od), 20))
# 全環 0..87
ev2 = [g88[n] for n in range(0, 88) if n % 2 == 0]
od2 = [g88[n] for n in range(0, 88) if n % 2 == 1]
print("   全環 n=0..87：Σ_even =", mp.nstr(sum(ev2), 20), "｜Σ_odd =", mp.nstr(sum(od2), 20),
      "｜Σ =", mp.nstr(sum(ev2) + sum(od2), 20))

# ④ 中樞軸
print("④ max|γ_{88−n} − γ_n| =", mp.nstr(max(abs(g88[88 - n] - g88[n]) for n in range(0, 89)), 3))

# ⑤ 任意 N 是否皆成立（N=44, 88, 176 嵌套）
for a, b in ((44, 88), (88, 176), (176, 352)):
    ga, gb = spec(a), spec(b)
    d = max(abs(ga[n] - gb[2 * n]) for n in range(0, a + 1))
    print(f"⑤ N={a}→{b}: max dev =", mp.nstr(d, 3), "（⟹ 恆真，帶零信息）")
