#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M59 scripts/16 — R2 L2 獨立重推（不 import lib_spectrum；raw mpmath dps 80）

重點：新恆等式 Π_{n≤N/2}γ_n = 2N 必須以【另一條路】再核（不重複腳本 11 之直接連乘）。
"""
import sys, os, json
import mpmath as mp
import numpy as np

mp.mp.dps = 80
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
n_ok = n_all = 0
fails = []
def chk(tag, ok, detail=""):
    global n_ok, n_all
    n_all += 1; n_ok += 1 if ok else 0
    if not ok: fails.append(tag)
    print(("  PASS " if ok else "  FAIL ") + tag + ("  " + detail if detail else ""))

def g(n, N):
    return 4 * mp.sin(mp.pi * n / N) ** 2

print("== M59/16 R2 L2 獨立重推 (dps=80) ==")
N = 88

# 1) 全譜乘積：數值連乘 vs N²
Pfull = mp.mpf(1)
for n in range(1, N):
    Pfull *= g(n, N)
chk("L2-1 Π_{1..87}γ = 7744（7 位）", abs(Pfull - 7744) < mp.mpf('1e-40'), mp.nstr(Pfull, 12))

# 2) ★ 半譜乘積：代數路（√(全譜)·√γ_44）vs 數值路
Phalf_num = mp.mpf(1)
for n in range(1, 45):
    Phalf_num *= g(n, N)
Phalf_alg = mp.sqrt(Pfull) * mp.sqrt(g(44, N))
chk("L2-2 半譜乘積 代數路 ≡ 數值路（兩獨立路）",
    abs(Phalf_num - Phalf_alg) / Phalf_num < mp.mpf('1e-40') and abs(Phalf_num - 176) < mp.mpf('1e-40'),
    "數值=%s｜代數=%s" % (mp.nstr(Phalf_num, 14), mp.nstr(Phalf_alg, 14)))

# 3) 半譜和：對稱法（Σ_{1..43} + γ_44；全譜 = 2Σ_{1..43} + γ_44 另核 176）
#    ★ 歸型（測試 bug）：原寫「2Σ_{1..43}+γ_44」其實係【全譜】和 = 176，唔係半譜和。
Sfull_chk = 2 * sum(g(n, N) for n in range(1, 44)) + g(44, N)
Ssym = sum(g(n, N) for n in range(1, 44)) + g(44, N)
Sdir = sum(g(n, N) for n in range(1, 45))
chk("L2-3 Σ_{1..44}γ：對稱法 ≡ 直接法 ≡ 90 ≡ N+2",
    abs(Ssym - Sdir) < mp.mpf('1e-40') and abs(Sdir - 90) < mp.mpf('1e-40')
    and abs(Sfull_chk - 176) < mp.mpf('1e-40') and abs(88 + 2 - 90) < 1,
    mp.nstr(Sdir, 14))

# 4) Tr L^k 以【特徵值求和】重算（不用 Newton、不用矩陣幂）
L = np.zeros((N, N))
for i in range(N):
    L[i, i] = 2
    L[i, (i + 1) % N] = -1
    L[i, (i - 1) % N] = -1
ev = np.linalg.eigvalsh(L)
ev_mp = [mp.mpf(float(v)) for v in ev]
M = mp.matrix(N, N)
for i in range(N):
    for j in range(N):
        M[i, j] = mp.mpf(int(L[i, j]))
ev2 = mp.eigsy(M, eigvals_only=True)
p_by_ev = {k: sum(v ** k for v in ev2) for k in (1, 2, 3, 4)}
ref = {1: 176, 2: 528, 3: 1760, 4: 6160}
chk("L2-4 Tr L^k（特徵值和）≡ 176/528/1760/6160",
    all(abs(p_by_ev[k] - ref[k]) < mp.mpf('1e-40') for k in ref),
    " ".join("k%d:%s" % (k, mp.nstr(p_by_ev[k], 12)) for k in ref))

# 5) char poly 之獨立核：數值 det(yI − L) vs 精確 P_L(y)（用三個 y）
import sympy as sp
x, y = sp.symbols('x y')
PA = sp.Poly(sp.expand(2 * (sp.chebyshevt(88, x / 2) - 1)), x)
PL = sp.Poly(sp.expand(PA.as_expr().subs(x, 2 - y)), y)
okdet = True
detrows = []
for y0 in (3, 7, 11):
    exact = mp.mpf(int(PL.eval(y0)))
    num = mp.mpf(float(np.linalg.det(y0 * np.eye(N) - L)))
    rel = abs(num - exact) / max(abs(exact), mp.mpf(1))
    detrows.append((y0, mp.nstr(exact, 10), mp.nstr(rel, 3)))
    if rel > mp.mpf('1e-8'):
        okdet = False
chk("L2-5 det(yI − L) 數值 ≡ P_L(y) 精確（y=3,7,11）", okdet, str(detrows))

# 6) T ∉ ℤ 與 T 之 dex
T = mp.mpf('1.22089012821e19') / mp.mpf('0.027900915')
chk("L2-6 T − ⌊T⌋ = 0.2180025279（T ∉ ℤ）",
    abs((T - mp.floor(T)) - mp.mpf('0.2180025279')) < mp.mpf('1e-9'),
    mp.nstr(T - mp.floor(T), 12))
chk("L2-7 log₁₀T = 20.641058136（20.641 dex）",
    abs(mp.log10(T) - mp.mpf('20.641058136129')) < mp.mpf('1e-10'), mp.nstr(mp.log10(T), 14))

# 7) R2 三支之 result 行
tot = 0
for nm, exp in (('11_r2_family_exact.json', '17/17'), ('12_r2_scan.json', '14/14'),
                ('13_r2_capacity.json', '7/7')):
    r = json.load(open(os.path.join(ROOT, 'data', nm), encoding='utf-8'))['result']
    chk("L2-8 %s = %s" % (nm, exp), r == exp, r)
    tot += int(r.split('/')[0])
chk("L2-9 R2 合計 38", tot == 38, "sum=%d" % tot)

print()
print("RESULT %d/%d PASS" % (n_ok, n_all))
if fails: print("  FAILED:", fails)
sys.exit(0 if n_ok == n_all else 1)
