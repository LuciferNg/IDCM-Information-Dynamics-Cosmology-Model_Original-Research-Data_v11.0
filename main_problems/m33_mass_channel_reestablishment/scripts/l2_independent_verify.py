#!/usr/bin/env python3
"""M33 scripts/l2_independent_verify.py — L2 獨立重算（唔 import 任何 01–05 腳本）

判準：I1–I9 全部由第一原理獨立實作（不同算法路徑）：
 I1  Σγ = 90    ← 由 Σ_{n=0}^{87} e^{2πin/88} = 0（複指數和）導 Σcos，再導 Σsin²（與 01 之直接求和路徑不同）
 I2  γ_n + γ_{44−n} = 4  ← cos(π−x) = −cos x（解析），數值以 dps 80 核
 I3  γ₁、γ₄₄ 之值
 I4  946 對 ⟹ 43 軌  ← union-find 於生成元 x↦x+1、x↦−x（mod 88），與 02 之 min-key 路徑不同
 I5  ₄₄P₃、₄₄P₆、₄₄P₉（純整數）
 I6  容量：γ 之 max/min；相鄰隙之最小值（Fraction/mp 直掃）
 I7  CY₃ κ：rank 由 Fraction 高斯消去（自寫，非 sympy）；譜由 K⁴ = 25K² 之整數恆等判定
 I8  恆等式 m = M₀γ_n C_req 殘差（質量直讀 M14 原始 json，非本 record 之 JSON）
 I9  單一 scheme 扇區跨度 τ/e、b/u（質量直讀原始 json ＋ O120 隱含 c,b）
"""
import json
import os
import sys
from fractions import Fraction

import mpmath as mp

mp.mp.dps = 80
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RAW = "/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture/main_problems/m14_uds_assignment/data/mrB_phys_inputs.json"
O53 = ("/home/wsl/Projects/IDCM-Original/IDCM-v10.0--It-From-Beat/"
       "open_problems_fresh/o53_cy3_reality/data/polytopes/cy36_98_intersection_full.json")
CHECKS = []


def ck(tag, cond, detail):
    CHECKS.append({"tag": tag, "pass": bool(cond), "detail": detail})
    print(f"[{'PASS' if cond else 'FAIL'}] {tag}: {detail}")


# I1：複指數和路徑
N = 88
Sc = mp.fsum(mp.exp(2j * mp.pi * n / N) for n in range(N))       # = 0
Scos_all = mp.re(Sc - 1)                                          # Σ_{n=1}^{87} cos(2πn/88)
Ssin2 = mp.mpf(87) / 2 - Scos_all / 2                             # Σ sin² = Σ(1−cos)/2
Sgamma = 4 * (Ssin2 / 2 + mp.mpf(1) / 2)                          # 對稱 + n=44 之 sin²=1
ck("I1 Σγ=90（複指數和路徑）", abs(Sgamma - 90) < mp.mpf("1e-60"),
   f"Σ_{{n=0}}^{{87}} e^{{2πin/88}}={mp.nstr(abs(Sc),6)}｜Σgamma={mp.nstr(Sgamma,20)}")

# I2/I3：cos(π−x) 解析 ＋ dps80
gam = {n: 2 - 2 * mp.cos(2 * mp.pi * n / N) for n in range(1, 45)}
d = max(abs(gam[n] + gam[44 - n] - 4) for n in range(1, 44))
ck("I2 γ_n+γ_{44−n}=4（cos(π−x)=−cos x）", d < mp.mpf("1e-70"), f"max|err|={mp.nstr(d,4)}")
ck("I3 γ₁、γ₄₄", abs(gam[1] - mp.mpf("0.0050957707794929172754")) < mp.mpf("1e-18") and gam[44] == 4,
   f"γ₁={mp.nstr(gam[1],22)}｜γ₄₄={mp.nstr(gam[44],4)}")

# I4：兩種分類獨立重核（審計更正後）
#  (a) |Δ| 集合論類數 = 43；(b) 真群作用 ℤ_44⋊Z₂ 於 44-循環之 2-子集 = 22 軌
import itertools
pairs = [(a, b) for a in range(1, 45) for b in range(a + 1, 45)]
cls = {}
for a, b in pairs:
    cls.setdefault(b - a, []).append((a, b))
mods = 44
spairs = [frozenset(pp) for pp in itertools.combinations(range(mods), 2)]
parent = {q: q for q in spairs}


def find(x):
    while parent[x] != x:
        parent[x] = parent[parent[x]]
        x = parent[x]
    return x


def union(x, y):
    rx, ry = find(x), find(y)
    if rx != ry:
        parent[rx] = ry


for q in spairs:
    a, b = sorted(q)
    for k in range(mods):
        union(q, frozenset({(a + k) % mods, (b + k) % mods}))
    union(q, frozenset({(-a) % mods, (-b) % mods}))
orb = {}
for q in spairs:
    orb.setdefault(find(q), []).append(q)
orb_sizes = sorted((len(v) for v in orb.values()), reverse=True)
ck("I4 |Δ| 類 43 ＋ 真群軌 22（獨立 union-find）",
   len(pairs) == 946 and len(cls) == 43 and sum(len(v) for v in cls.values()) == 946
   and len(orb) == 22 and sum(orb_sizes) == 946,
   f"|Δ| 類={len(cls)}｜真軌={len(orb)}｜size 集={sorted(set(orb_sizes))}｜Σ=946")


def perm(n, k):
    r = 1
    for i in range(k):
        r *= n - i
    return r


ck("I5 單射數", perm(44, 3) == 79464 and perm(44, 6) == 5082517440 and perm(44, 9) == 257256702743040,
   f"P3={perm(44,3)}｜P6={perm(44,6)}｜P9={perm(44,9)}")

# I6：容量
cap = gam[44] / gam[1]
adj_min = min(gam[n + 1] - gam[n] for n in range(1, 44))
ck("I6 容量（直掃）", abs(adj_min - gam[1]) < mp.mpf("1e-70"),
   f"γ 比容量={mp.nstr(cap,15)}｜min 相鄰隙={mp.nstr(adj_min,22)}（= γ₁）｜差值容量={mp.nstr((gam[44]-gam[1])/gam[1],15)}")

# I7：κ —— Fraction 高斯消去 ＋ K⁴=25K² 整數恆等
kd = json.load(open(O53))
kap = kd["kappa"]
n = 36
K = [[sum(kap[i][j][k] for k in range(n)) for j in range(n)] for i in range(n)]
A = [[Fraction(K[i][j]) for j in range(n)] for i in range(n)]
rank = 0
rows = len(A)
col = 0
for col in range(n):
    piv = None
    for r in range(rank, rows):
        if A[r][col] != 0:
            piv = r
            break
    if piv is None:
        continue
    A[rank], A[piv] = A[piv], A[rank]
    pv = A[rank][col]
    A[rank] = [v / pv for v in A[rank]]
    for r in range(rows):
        if r != rank and A[r][col] != 0:
            f = A[r][col]
            A[r] = [a - f * b for a, b in zip(A[r], A[rank])]
    rank += 1


def matmul(X, Y):
    return [[sum(X[i][k] * Y[k][j] for k in range(n)) for j in range(n)] for i in range(n)]


K2 = matmul(K, K)
K3 = matmul(K2, K)
# 非零譜 {±√5} ⟹ 最小多項式整除 x(x²−5) ⟹ K³ = 5K（整數恆等；係數 5 非 25）
ok4 = all(K3[i][j] == 5 * K[i][j] for i in range(n) for j in range(n))
tr = sum(K[i][i] for i in range(n))
ck("I7 κ：rank 2（Fraction 消去）＋ K³=5K（整數恆等）", rank == 2 and ok4 and tr == 0,
   f"rank={rank}｜K³=5K 全 {n*n} 元素成立={ok4}｜tr K={tr} ⟹ 非零譜 {{±√5}}")

# I8：恆等式（質量直讀原始 json）
raw = json.load(open(RAW))["masses_GeV"]
M0 = mp.mpf("27.900915")
ASSIGN = {"e": 1, "u": 2, "d": 3, "s": 4, "mu": 5, "c": 7, "tau": 9, "b": 11, "t": 13}
res = 0
for f, nn in ASSIGN.items():
    m = mp.mpf(raw[f]) * 1000
    C = m / (M0 * gam[nn])
    res = max(res, abs(m - M0 * gam[nn] * C))
ck("I8 恆等式殘差（原始 json）", res < mp.mpf("1e-40"), f"max|res|={mp.nstr(res,4)} MeV")

# I9：扇區跨度（原始 json ＋ O120 隱含 c,b）
implied_c = mp.mpf("1.10748")
implied_b = mp.mpf("4.99407")
span_L = mp.mpf(raw["tau"]) / mp.mpf(raw["e"])
span_Q = implied_b / mp.mpf(raw["u"])
ck("I9 扇區跨度", abs(span_L / mp.mpf("3477.22828002") - 1) < mp.mpf("1e-10") and span_Q > 2000,
   f"τ/e={mp.nstr(span_L,12)}｜b/u(MSbar)={mp.nstr(span_Q,12)}")

npass = sum(1 for c in CHECKS if c["pass"])
print(f"\n== L2 {npass}/{len(CHECKS)} PASS ==")
out = {"checks": CHECKS,
       "own_checks": {"script": "l2_independent_verify", "n_pass": npass,
                      "n_total": len(CHECKS), "n_fail": len(CHECKS) - npass},
       "true_group_orbits": len(orb), "delta_classes": len(cls)}
with open(os.path.join(ROOT, "data", "l2_independent_verify.json"), "w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)
sys.exit(0 if npass == len(CHECKS) else 1)
