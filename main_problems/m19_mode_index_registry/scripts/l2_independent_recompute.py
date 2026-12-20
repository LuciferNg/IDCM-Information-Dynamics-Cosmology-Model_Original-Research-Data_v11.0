#!/usr/bin/env python3
"""
M19 / l2 — 獨立重算（零 import 本輪任何腳本；閉式推算）

判據（跑前凍結）:
  L2.1  ρ_struct = 4·3!·6! 閉式 = 17,280（唔用枚舉）
  L2.2  9! = 362,880；比值 = 21；結構位元 = log₂21；輸入位元 = log₂17,280
  L2.3  容許矩陣閉式：輕子任一 ≡1 槽 = C(3,2)·2!·6! = 4,320；
        夸克喺 ≡1 欄 = 3!·5! = 720；喺非 ≡1 欄 = 4·3!·5! = 2,880
  L2.4  全 T3 不可滿足（鴿籠：χ=1 粒子 6 > ≡1 槽 4）—— 解析證明，唔用枚舉
  L2.5  γ₁ 以替代式 2 − 2cos(π/44) 重算，與 4sin²(π/88) 一致（dps=60）
  L2.6' 牆之來源：由 data/16_oa3_molien.json 之 h 列（產物，非程式）讀出
        h(2)=h(4)=0 ∧ h(6)≠0 ∧ h(14)=0 ∧ h(15)≠0 ⟹ 偶牆 6、奇牆 15
  L2.7' 模式集之精確重算（零浮點）：以 Fraction 多項式算 ∫T_n P_j（Legendre 正交性
        使 j>n 者恰為 0），act 由上述產物讀入 ⟹ 斷言 M = {1,2,3,4,5,7,9,11,13}、
        |M| = 9、且 M = {n : n < wall_parity(n)}、9 = 7 + 2
  ★ 原 L2.6 為**恆真判據**（`odd = range(1,14)` 手寫 7 個、`len(odd)==7` 必真）⟹ 屬假 PASS 洞，
    本輪替換為上述兩條真檢查；原文判據名與理由記入 docs/07 §二十四（append-only）。
"""
import math
import sys
from fractions import Fraction

from mpmath import mp, mpf, cos, sin, pi

mp.dps = 60

checks = []


def chk(name, cond, detail=""):
    checks.append((name, bool(cond)))
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}" + (f"   {detail}" if detail else ""))


print("=" * 92)
print("M19 l2 — 獨立重算（閉式）")
print("=" * 92)

f6 = math.factorial(6)
rho = 4 * math.factorial(3) * f6
chk("L2.1 ρ_struct = 4·3!·6! = 17,280", rho == 17280, f"{rho:,}")

total = math.factorial(9)
ratio = Fraction(total, rho)
chk("L2.2 9!/ρ = 21 精確", ratio == 21, f"{total:,}/{rho:,} = {ratio}")
chk("L2.2 位元 log₂21 / log₂17280", abs(math.log2(21) - 4.392317422778761) < 1e-12
    and abs(math.log2(17280) - 14.076815597050832) < 1e-12,
    f"{math.log2(21):.9f} + {math.log2(17280):.9f} = {math.log2(362880):.9f}")

lep = math.comb(3, 2) * math.factorial(2) * f6
q1 = math.factorial(3) * math.factorial(5)
q0 = 4 * math.factorial(3) * math.factorial(5)
chk("L2.3 矩陣閉式 4320 / 720 / 2880", (lep, q1, q0) == (4320, 720, 2880),
    f"{lep} / {q1} / {q0}")

chi1 = 3 + 3            # leptons 3 + {u,c,t} 3
slots1 = 4
chk("L2.4 鴿籠：χ=1 粒子 6 > ≡1 槽 4 ⟹ 全 T3 不可滿足", chi1 > slots1, f"{chi1} > {slots1}")

g_alt = 2 - 2 * cos(pi / 44)
g_std = 4 * sin(pi / 88) ** 2
chk("L2.5 γ₁ 兩式一致（<1e−58）", abs(g_alt - g_std) < mpf("1e-58"),
    f"{mp.nstr(g_std, 22)} vs {mp.nstr(g_alt, 22)}")

# —— L2.6' 牆之來源（讀產物，非程式）
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
J16 = json.loads((ROOT / "data" / "16_oa3_molien.json").read_text(encoding="utf-8"))
hc = {j: int(v) for j, v in enumerate(J16["harmonic_coeffs"])}   # j = 0..20（產物之列）
nz = set(int(x) for x in J16["harmonic_nonzero_degrees"])
h = dict(hc)
for j in range(0, 45):
    h.setdefault(j, 1 if j in nz else 0)
walls = {}
for par in (0, 1):
    cand = [j for j in range(2, 45) if h.get(j, 0) != 0 and j % 2 == par]
    walls[par] = min(cand) if cand else None
chk("L2.6' 牆由產物讀出：偶牆 6、奇牆 15（h(2)=h(4)=0 ∧ h(6)≠0 ∧ h(14)=0 ∧ h(15)≠0）",
    walls[0] == 6 and walls[1] == 15
    and h.get(2, 0) == 0 and h.get(4, 0) == 0 and h.get(14, 0) == 0
    and h.get(6, 0) != 0 and h.get(15, 0) != 0,
    f"walls = {walls}")

# —— L2.7' 模式集精確重算（Fraction；零浮點、零 Chebyshev 函式庫）
LMAX = 44
ACT = sorted(j for j in range(2, 21) if h.get(j, 0) != 0)   # 產物只到 j = 20；見判據說明


def cheb(n):
    a, b = [Fraction(1)], [Fraction(0), Fraction(1)]
    if n == 0:
        return a
    for _ in range(2, n + 1):
        c = [Fraction(0)] * (len(b) + 1)
        for i, v in enumerate(b):
            if v:
                c[i + 1] += 2 * v
        for i, v in enumerate(a):
            if v:
                c[i] -= v
        a, b = b, c
    return b


def leg(j):
    a, b = [Fraction(1)], [Fraction(0), Fraction(1)]
    if j == 0:
        return a
    for k in range(1, j):
        c = [Fraction(0)] * (len(b) + 1)
        for i, v in enumerate(b):
            if v:
                c[i + 1] += Fraction(2 * k + 1, k + 1) * v
        for i, v in enumerate(a):
            if v:
                c[i] -= Fraction(k, k + 1) * v
        a, b = b, c
    return b


def inner(j, n):
    tn, pj = cheb(n), leg(j)
    m = [Fraction(0)] * (len(tn) + len(pj) - 1)
    for i, x in enumerate(tn):
        if x:
            for k, y in enumerate(pj):
                m[i + k] += x * y
    return sum(v * Fraction(2, k + 1) for k, v in enumerate(m) if k % 2 == 0)


M = [n for n in range(1, LMAX + 1)
     if all(inner(j, n) == 0 for j in ACT if j <= n)]
pred = [n for n in range(1, LMAX + 1) if walls[n % 2] is None or n < walls[n % 2]]
chk("L2.7' 精確模式集 = {1,2,3,4,5,7,9,11,13} ∧ = 牆律 ∧ 9 = 7 + 2",
    M == [1, 2, 3, 4, 5, 7, 9, 11, 13] and M == pred and len(M) == 9
    and len([n for n in M if n % 2]) == 7 and len([n for n in M if n % 2 == 0]) == 2,
    f"M = {M}｜牆律預測 = {pred}｜奇 7 偶 2")

n_pass = sum(1 for _, c in checks if c)
print(f"\nRESULT {n_pass}/{len(checks)} PASS")
raise SystemExit(0 if n_pass == len(checks) else 1)
