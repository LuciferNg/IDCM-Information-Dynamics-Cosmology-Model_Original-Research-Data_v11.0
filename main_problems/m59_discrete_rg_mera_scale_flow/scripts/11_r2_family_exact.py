#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M59 scripts/11 — R2 族之精確閉式（F1/F2 之端點、整數譜不變量）

凍結依據：docs/05_r2_prereg.md §1（F1–F6）、§2 C4。
本腳本只建立「精確值」與「整數性」，不做判死。
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mpmath as mp
import sympy as sp
from lib_spectrum import DPS, gamma, Chk, save_json

mp.mp.dps = DPS
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
chk = Chk()
out = {}
N = 88
print("== M59/11 R2 族精確閉式 ==")

# ---------- E1: Π_{n=1}^{N−1} γ_n = N² ----------
worst = mp.mpf(0)
rows1 = []
for M in (4, 6, 8, 10, 12, 176):
    P = mp.mpf(1)
    for n in range(1, M):
        P *= gamma(n, M)
    dev = abs(P / (M * M) - 1)
    worst = max(worst, dev)
    rows1.append((M, mp.nstr(P, 12), mp.nstr(dev, 4)))
chk("E1 Π_{1..N−1}γ_n = N²（N=4,6,8,10,12,176）", worst < mp.mpf('1e-45'),
    "N=176: %s｜worst dev %s" % (rows1[-1][1], mp.nstr(worst, 4)))
P88 = mp.mpf(1)
for n in range(1, 88):
    P88 *= gamma(n, 88)
chk("E1b Π_{1..87}γ_n = 88² = 7744", abs(P88 - 7744) < mp.mpf('1e-45'), mp.nstr(P88, 12))

# ---------- E2: Π_{n=1}^{N/2} γ_n = 2N ----------
worst2 = mp.mpf(0)
for M in (4, 6, 8, 10, 12, 88):
    P = mp.mpf(1)
    for n in range(1, M // 2 + 1):
        P *= gamma(n, M)
    worst2 = max(worst2, abs(P / (2 * M) - 1))
chk("E2 Π_{1..N/2}γ_n = 2N（含 N=88 ⟹ 176）", worst2 < mp.mpf('1e-45'),
    "worst dev %s" % mp.nstr(worst2, 4))
out['P_half_88'] = mp.nstr(sum([mp.mpf(0)]) + 176, 6)

# ---------- E3/E4: 部分和 ----------
for M, exp in ((88, 90), (176, 178)):
    S = sum(gamma(n, M) for n in range(1, M // 2 + 1))
    chk("E3 Σ_{1..N/2}γ_n = N+2（N=%d ⟹ %d）" % (M, exp), abs(S - exp) < mp.mpf('1e-45'),
        mp.nstr(S, 12))
Stot = sum(gamma(n, 88) for n in range(1, 88))
chk("E4 Σ_{1..87}γ_n = 2N = 176", abs(Stot - 176) < mp.mpf('1e-45'), mp.nstr(Stot, 12))
S2 = sum(gamma(n, 88) ** 2 for n in range(0, 88))
chk("E5 Σγ_n² = Tr L² = 528（整數）", abs(S2 - 528) < mp.mpf('1e-40'), mp.nstr(S2, 12))

# ---------- E6: char poly A(C_N) = 2(T_N(x/2) − 1) ----------
x = sp.symbols('x')
for M in (4, 6, 8):
    A = sp.zeros(M, M)
    for i in range(M):
        A[i, (i + 1) % M] = 1
        A[i, (i - 1) % M] = 1
    cp = sp.expand(A.charpoly(x).as_expr())
    cand = sp.expand(2 * (sp.chebyshevt(M, x / 2) - 1))
    chk("E6 charpoly A(C_%d) = 2(T_%d(x/2)−1)" % (M, M), sp.simplify(cp - cand) == 0, "")

PA = sp.Poly(sp.expand(2 * (sp.chebyshevt(88, x / 2) - 1)), x)
chk("E6b deg 88、首一", PA.degree() == 88 and PA.LC() == 1, "LC=%s" % PA.LC())

# ---------- 轉到 L = 2I − A：P_L(y) = P_A(2−y) ----------
y = sp.symbols('y')
PL = sp.Poly(sp.expand(PA.as_expr().subs(x, 2 - y)), y)
coeffs = PL.all_coeffs()                      # y^88 … y^0（整數）
chk("E7 P_L 整係數、首一", all(c == int(c) for c in coeffs) and coeffs[0] == 1,
    "deg=%d" % PL.degree())

# e_k = (−1)^k · [y^{88−k}] P_L
e = {}
for k in range(0, 89):
    e[k] = int((-1) ** k * coeffs[k])
chk("E8 e_0 = 1、e_1 = Tr L = 176", e[0] == 1 and e[1] == 176, "e1=%d" % e[1])
chk("E9 e_88 = det L = 0（零模）", e[88] == 0, "e88=%d" % e[88])

# ---------- 冪和 p_k（Newton 恆等式）vs 直接矩陣整數幂 ----------
# Newton：k·e_k = Σ_{i=1..k} (−1)^{i−1} e_{k−i} p_i；i=k 項 = (−1)^{k−1} e_0 p_k
# ⟹ p_k = (−1)^{k−1} · ( k·e_k − Σ_{i<k} (−1)^{i−1} e_{k−i} p_i )
p = {}
for k in range(1, 121):
    sub = 0
    for i in range(1, k):
        j = k - i
        ej = e[j] if j <= 88 else 0
        sub += (-1) ** (i - 1) * ej * p[i]
    ek = e[k] if k <= 88 else 0        # 次數 88 以上 e_k = 0
    p[k] = (-1) ** (k - 1) * (k * ek - sub)
# 驗：p_1..p_12 vs 直接整數矩陣幂
import numpy as np
L = np.zeros((N, N), dtype=np.int64)
for i in range(N):
    L[i, i] = 2
    L[i, (i + 1) % N] -= 1
    L[i, (i - 1) % N] -= 1
Mk = np.eye(N, dtype=np.int64)
okp = True
brute = []
for k in range(1, 13):
    Mk = Mk @ L
    tr = int(np.trace(Mk))
    brute.append(tr)
    if tr != p[k]:
        okp = False
chk("E10 p_k（Newton）≡ Tr L^k（直接整數幂）k=1..12", okp, str(brute))
chk("E10b p_1=176、p_2=528", p[1] == 176 and p[2] == 528, "")
chk("E11 p_k 全為正整數（k=1..120）", all(isinstance(p[k], int) and p[k] > 0 for k in range(1, 121)),
    "p_120 dex=%.3f" % mp.log10(mp.mpf(p[120])))

out['e_head'] = {k: e[k] for k in range(0, 5)}
out['p_head'] = {k: p[k] for k in range(1, 9)}
out['p_120'] = str(p[120])
out['e_44'] = str(e[44])

print()
ok = chk.result()
save_json(os.path.join(ROOT, 'data', '11_r2_family_exact.json'),
          {'result': '%d/%d' % (chk.pass_, chk.n), 'checks': chk.rows, 'values': out})
sys.exit(0 if ok else 1)
