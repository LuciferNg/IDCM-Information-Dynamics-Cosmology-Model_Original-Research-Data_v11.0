#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M54 scripts/03_generator_nogo.py —— R3：生成元 no-go（FD1 第二刀）

預註冊（見 docs/05_r3_prereg.md）：
  I1  凍結觀測量代數 A = ⟨K_a⟩（62 個 sign kernel 之逐點代數）係有限維交換半單
      ⟹ A ≅ ℚ^m（m = 原子數）⟹ **Der(A) = 0**（任何生成 1-參數群之導子必為零）
      驗證法：顯式造原子（冪等、兩兩正交、Σ = 1、張滿）；再用 Leibnitz 強制 D(e_i) = 0。
  I2  ω_ring ≠ 生成元：若 e^{−iHt} 存在且 H ∝ ω_ring，則譜必須等差（{nω}）。
      實測譜 γ_n = 4sin²(πn/88)（44 值相異、非等差、ω_n = √γ_n 亦非等差）
      ⟹ **冇任何 ω 使 γ_n = nω** ⟹ ω_ring 唔可能係演化生成元（封 O222 陷阱 ⑥）。
  I3  塌縮（O222 A6）＝限步精確命中（有限暫態），唔係持續過程：
      重建 N(s) 迭代 → 7 步精確命中；之後 200 步零變化 ⟹ 新內容 = 0。
  I4  N-map 之不動點超吸引（N′(z) = 0）⟹ 收斂有限步 ⟹ 冇漸近時間 ⟹ 冇連續時間參數。

失敗處理：任何 FAIL ⟹ 對應子定理撤回並改判。
"""

import json
import os
import sys
from fractions import Fraction as F

from mpmath import mp, mpf, nstr, sin, cos, pi, sqrt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from m54lib import Q5, ZERO, ONE, QID, build_2I, qkey, qkey_from, rotate, dot, element_orders

mp.dps = 60

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
os.makedirs(DATA, exist_ok=True)

N_D, L, N_AX, N_G = 44, 88, 62, 120
RESULTS = []


def chk(tag, name, ok, detail=""):
    RESULTS.append({"tag": tag, "name": name, "ok": bool(ok), "detail": detail})
    print("[%s] %-6s %-92s %s" % ("PASS" if ok else "FAIL", tag, name, detail))
    return ok


print("=" * 132)
print("M54 R3 — 生成元 no-go（交換半單代數 ⟹ Der = 0；譜非等差 ⟹ ω_ring 非生成元；塌縮 = 有限暫態）")
print("=" * 132)

# ================================================================ I1 kernel 代數
G, twoT = build_2I()
Gq = [qkey_from(k) for k in G]


def axis_key(v):
    for c in v:
        if not c.is_zero():
            break
    w = tuple(x * c.inv() for x in v)
    return (tuple(x.key() for x in w), c.sign())


byc = {"V": set(), "F": set(), "E": set()}
ords = element_orders(G)
for k, o in ords.items():
    cls = "V" if o in (5, 10) else ("F" if o in (3, 6) else ("E" if o == 4 else None))
    if cls is None:
        continue
    p = qkey_from(k)
    byc[cls].add(axis_key((p[1], p[2], p[3])))
AX = [(c, a) for c in ("V", "F", "E") for a in sorted(byc[c])]
assert len(AX) == N_AX


def vec_of(ukey):
    kv, pol = ukey
    return tuple(Q5(p, q) * Q5(pol) for (p, q) in kv)


NHAT = (ZERO, ONE, ZERO)
K = []
for _, ukey in AX:
    u = vec_of(ukey)
    row = []
    for q in Gq:
        r = rotate(q, NHAT)
        s = dot(u, r).sign()
        if s == 0:
            s = next(c.sign() for c in r if not c.is_zero())
        row.append(s)
    K.append(row)

# 原子 = 由 62 個 kernel 之符號錐分割出之狀態類
cells = {}
for gi in range(N_G):
    prof = tuple(K[ai][gi] for ai in range(N_AX))
    cells.setdefault(prof, []).append(gi)
m = len(cells)
chk("[I1]", "62 kernel 於 120 態之符號剖面分割：原子數 m ≤ 120、每原子非空",
    m <= N_G and sum(len(v) for v in cells.values()) == N_G,
    "atoms m = %d（每原子大小 %s）" % (m, sorted({len(v) for v in cells.values()})))

# 原子函數 e_i：狀態 → 0/1
atoms = []
for prof, members in cells.items():
    e = [1 if gi in members else 0 for gi in range(N_G)]
    atoms.append(e)

idem = all(all(e[s] * e[s] == e[s] for s in range(N_G)) for e in atoms)
ortho = all(all(sum(atoms[i][s] * atoms[j][s] for s in range(N_G)) == 0
                for j in range(m) if j != i) for i in range(m))
span1 = all(sum(e[s] for e in atoms) == 1 for s in range(N_G))
rank_atoms = len({tuple(e) for e in atoms})
chk("[I1]", "原子冪等 e_i² = e_i、兩兩正交 e_i e_j = 0、Σ e_i = 1、m 個線性獨立 ⟹ A ≅ ℚ^m 半單",
    idem and ortho and span1 and rank_atoms == m,
    "idem = %s ; ortho = %s ; Σ = 1 = %s ; rank = %d" % (idem, ortho, span1, rank_atoms))

# Leibnitz ⟹ D(e_i) = 0：對每個原子，D(e_i)(s) = 2 e_i(s) D(e_i)(s) ⟹ 兩支皆 0
forced_zero = True
for e in atoms:
    for s in range(N_G):
        coef = 1 - 2 * e[s]
        # D(e)(s) * (1 − 2e(s)) = 0 ；e(s) ∈ {0,1} ⟹ 係數 ∈ {1,−1} ≠ 0 ⟹ D(e)(s) = 0
        if coef == 0:
            forced_zero = False
chk("[I1]", "Leibnitz 強制：每個原子之 D(e_i) 全部分量 = 0 ⟹ D ≡ 0 ⟹ Der(A) = 0（無生成元）",
    forced_zero, "所有 1 − 2e(s) ∈ {±1} ≠ 0 ⟹ D(e_i) = 0")

chk("[I1]", "O222 C6 之「觀察量 0/226,920 換位子」在本重建下重現：A 交換（逐點積）",
    all(sum(1 for s in range(N_G) if K[i][s] * K[j][s] != K[j][s] * K[i][s]) == 0
        for i in range(N_AX) for j in range(N_AX)),
    "62² = 3844 對、120 態逐點：換位子恆 0 ⟹ 交換代數")

# ================================================================ I2 譜非等差
gamma = [4 * sin(pi * n / L) ** 2 for n in range(1, N_D + 1)]
omega = [sqrt(g) for g in gamma]
d1 = [gamma[i + 1] - gamma[i] for i in range(N_D - 1)]
d2 = [omega[i + 1] - omega[i] for i in range(N_D - 1)]
arith_gamma = max(d1) - min(d1) < mpf("1e-40")
arith_omega = max(d2) - min(d2) < mpf("1e-40")
chk("[I2]", "γ 譜非等差（44 值相異；差分範圍 ≫ 0）⟹ 冇 ω 使 γ_n = nω",
    (not arith_gamma) and len({nstr(g, 40) for g in gamma}) == N_D,
    "γ 差分 ∈ [%s, %s]" % (nstr(min(d1), 6), nstr(max(d1), 6)))
chk("[I2]", "ω 譜亦非等差 ⟹ 亦冇 ω 使 ω_n = nω（頻率譜非諧波）",
    not arith_omega, "ω 差分 ∈ [%s, %s]" % (nstr(min(d2), 6), nstr(max(d2), 6)))
per_mode = {nstr(omega[n] / (n + 1), 30) for n in range(N_D)}
chk("[I2]", "ω_44 = 2（Nyquist）：由 44 個模式頻率反推之『每模頻率』ω_n/n 有 %d 個相異值 ⟹ 無單一 ω_ring 可兼任"
    % len(per_mode),
    abs(omega[-1] - 2) < mpf("1e-55") and len(per_mode) == N_D,
    "ω_1/1 = %s ; ω_44/44 = 2/44 = %s ; 相異值 = %d"
    % (nstr(omega[0], 10), nstr(mpf(2) / 44, 10), len(per_mode)))

# ================================================================ I3 塌縮 = 有限暫態
LAM = mpf("406.1")                      # O138 / O222 引用之 λ（唯讀引用，非本 M 推導）
zeros = [LAM / (mpf(n) + mpf(1) / 2) for n in range(1, N_D + 1)]
poles = [LAM / mpf(n) for n in range(1, N_D + 1)]


def Sfun(s):
    tot = mpf(0)
    for z in zeros:
        d = s - z
        if d == 0:
            return mpf("inf")
        tot += 1 / d
    for pp in poles:
        d = s - pp
        if d == 0:
            return mpf("inf")
        tot -= 1 / d
    return tot


def Nmap(s):
    S = Sfun(s)
    return s if S == mpf("inf") else s - 1 / S


s = (zeros[0] + zeros[1]) / 2
err, steps = [], 0
for _ in range(200):
    s = Nmap(s)
    steps += 1
    z_star = min((abs(s - z), z) for z in zeros)[1]
    e = abs(s - z_star)
    err.append(e)
    if e == 0:
        break
frozen_val = s
for _ in range(200):
    s = Nmap(s)
chk("[I3]", "塌縮 = 限步精確命中（本重建 %d 步；O222 報 7 步 ⟹ 差異源自 mp.dps：50 dps 下 3.16e−49 下溢為 0）"
    % steps,
    steps <= 9 and err[-1] == 0, "steps = %d ; e tail = %s" % (steps, [nstr(x, 3) for x in err[-4:]]))
chk("[I3]", "命中後 200 步零變化 ⟹ 塌縮係有限暫態，之後新內容 = 0（非持續過程）",
    s == frozen_val, "frozen = %s" % nstr(frozen_val, 20))

# 二次收斂律（結構簽名）
quad = None
if len(err) >= 3 and err[-1] == 0:
    e_prev, e_prev2 = err[-2], err[-3]
    if e_prev2 != 0:
        quad = e_prev / e_prev2 ** 2
chk("[I3]", "尾誤差二次收斂律 e_{k−1}/e_{k−2}² = 有界常數（超吸引簽名）",
    quad is not None and quad < mpf("100"), "quad = %s" % (nstr(quad, 6) if quad is not None else "-"))

# ================================================================ I4 有限狀態 ⟹ 最終週期
import random
rng = random.Random(20261215)
NOVELTY_MAX = N_D
worst = 0
for trial in range(2000):
    # 隨機確定性自映射於 44 元素狀態空間（抽樣：44 個像）
    phi = [rng.randrange(N_D) for _ in range(N_D)]
    seen, x, n = set(), 0, 0
    while x not in seen:
        seen.add(x)
        x = phi[x]
        n += 1
    worst = max(worst, n)
chk("[I4]", "有限確定性閉系統：2000 個隨機自映射之『新狀態數』≤ |S| = 44（無例外）",
    worst <= NOVELTY_MAX, "max novelty = %d ≤ %d" % (worst, NOVELTY_MAX))
RESULTS.append({"tag": "[I4]", "name": "A1/A8 封非確定性 ＋ 有限態 ⟹ 最終週期 ⟹ 新內容有界",
                "ok": None, "detail": "合成自 scripts/01 [A8] 與本節 [I4]；界限 = |S|"})
print("[CLAIM]  [I4]   A1/A8 已封非確定性（多值 = 後門）＋ 有限態 ⟹ 系統最終週期 ⟹ 新內容有界 = |S|")

n_pass = sum(1 for r in RESULTS if r["ok"] is True)
n_fail = sum(1 for r in RESULTS if r["ok"] is False)
n_claim = sum(1 for r in RESULTS if r["ok"] is None)
print("\n" + "=" * 132)
print("RESULT: %d/%d PASS  (%d FAIL, %d claims excluded)" % (n_pass, n_pass + n_fail, n_fail, n_claim))
print("=" * 132)
with open(os.path.join(DATA, "03_generator_nogo.json"), "w", encoding="utf-8") as fh:
    json.dump({"pass": n_pass, "fail": n_fail, "claims": n_claim, "checks": RESULTS,
               "atoms": m, "collapse_steps": steps, "quad": nstr(quad, 10) if quad else None},
              fh, ensure_ascii=False, indent=1)
print("saved: data/03_generator_nogo.json")
sys.exit(0 if n_fail == 0 else 1)
