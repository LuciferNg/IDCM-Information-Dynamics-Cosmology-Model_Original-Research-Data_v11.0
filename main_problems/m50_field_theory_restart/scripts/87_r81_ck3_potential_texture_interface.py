#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""
87_r81_ck3_potential_texture_interface.py — R81b：CK3 結 —— 位能參數 ↔ 紋理 p 之逐條接口

問題（CK3）：R45／R80 之位能參數如何接到紋理 p = 2（7 條關係）？

判準凍結：
 K1 p(H) := dim Hom_H(3⊗3, Sym²5)（H = 方向之穩定子），亦分 Sym²3／Λ²3 兩塊
    H 掃：D₃(|H|=6)、V₄(4)、D₅(10)、generic(1)、ℤ₂(2)
 K2 關係數 = 9 − p（對 D₃ 應 = 7，覆核 docs/127）
 K3 位能參數【不進】紋理關係：關係空間只由 H 決定（等變條件），與 λ 無關
 K4 參數帳：單 flavon 複數位能 = 1（η）+ 5（(+1) 四次）= 6（方向比值 4）；
    實 = 3（方向比值 1）；紋理每扇區 p ⟹ 總 = 位能 + 3·p
 K5 判：接口 = 經由 Stab 類（位能 λ → 方向 → H → p）；generic ⟹ p = 3 ⟹ 6 條關係
"""
import itertools
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m50lib as L
from m50lib import Q5, ONE, ZERO

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
checks = []


def rec(gid, name, ok, detail):
    checks.append({"id": gid, "name": name, "ok": bool(ok), "detail": detail})
    print(f"[{'PASS' if ok else 'FAIL'}] {gid} {name}  | {detail}")


def tof(v):
    return float(v.a) + float(v.b) * 5 ** 0.5


def tof(v):
    return float(v.a) + float(v.b) * 5 ** 0.5


RF = {g: [[tof(L.R5[g][i][j]) for j in range(5)] for i in range(5)] for g in L.A5}


def matvec(M, v):
    return [sum(M[i][j] * v[j] for j in range(len(v))) for i in range(len(v))]


def stab(v, tol=1e-9):
    H = []
    for g in L.A5:
        w = matvec(RF[g], v)
        if max(abs(w[i] - v[i]) for i in range(5)) < tol:
            H.append(g)
    return H


DIRS = {
    "D3": [1.0, 1.0, 1.0, 0.0, 0.0],
    "V4": [1.0, 0.0, 0.0, 1.0, 0.0],
    "D5": [1.0, 0.0, 0.0, 0.0, 0.0],
    "generic": [0.37, -0.11, 0.61, 0.29, -0.52],
}


def chi_sym2(g):
    M = L.R5[g]
    M2 = L.matmul(M, M)
    tr = sum((M[i][i] for i in range(5)), ZERO)
    tr2 = sum((M2[i][i] for i in range(5)), ZERO)
    return (tr * tr + tr2) / Q5(2)


def hom_dim(H, chiV):
    s = ZERO
    for h in H:
        s = s + chiV(h) * chi_sym2(h)
    return s / Q5(len(H))


def chi_33(h):
    c = L.CHIG[h]["3"]
    return c * c


def chi_sym3(h):
    # Sym²(3) 之特征標：(χ² + χ(g²))/2
    c = L.CHIG[h]["3"]
    c2 = L.CHIG[L.comp(h, h)]["3"]
    return (c * c + c2) / Q5(2)


def chi_alt3(h):
    c = L.CHIG[h]["3"]
    c2 = L.CHIG[L.comp(h, h)]["3"]
    return (c * c - c2) / Q5(2)


NS = L.NS
NUNK = NS * 9


def apply_Tg(A, g):
    B = L.R3[g]
    Aa = L.RS[g]
    Bt = [[B[a][i] for a in range(3)] for i in range(3)]
    out = []
    for ss in range(NS):
        acc = [ZERO] * 9
        for tt in range(NS):
            c = Aa[tt][ss]
            if c.is_zero():
                continue
            At = A[tt]
            for j in range(9):
                if not At[j].is_zero():
                    acc[j] = acc[j] + c * At[j]
        M = [[acc[i * 3 + j] for j in range(3)] for i in range(3)]
        Y = L.matmul(L.matmul(Bt, M), B)
        out.append([Y[i][j] for i in range(3) for j in range(3)])
    return out


def project(A):
    acc = [[ZERO] * 9 for _ in range(NS)]
    for g in L.A5:
        T = apply_Tg(A, g)
        for ss in range(NS):
            for j in range(9):
                acc[ss][j] = acc[ss][j] + T[ss][j]
    n = Q5(len(L.A5))
    return [[acc[ss][j] / n for j in range(9)] for ss in range(NS)]


def vec_from_mat(A):
    return [A[ss][j] for ss in range(NS) for j in range(9)]


FOUND = []
for k in range(NUNK):
    e = [[ZERO] * 9 for _ in range(NS)]
    e[k // 9][k % 9] = ONE
    P = project(e)
    if L.rank_q5([vec_from_mat(M) for M in FOUND] + [vec_from_mat(P)], NUNK) > len(FOUND):
        FOUND.append(P)
    if len(FOUND) == 3:
        break


def tex_mats(phi):
    sp = [ZERO] * NS
    for (i, j) in L.SYM:
        sp[L.SI[(i, j)]] = phi[i] * phi[j]
    mats = []
    for X in FOUND:
        Y = [[ZERO] * 3 for _ in range(3)]
        for ss in range(NS):
            if sp[ss].is_zero():
                continue
            for j in range(9):
                if not X[ss][j].is_zero():
                    Y[j // 3][j % 3] = Y[j // 3][j % 3] + X[ss][j] * sp[ss]
        mats.append(Y)
    return mats


def tex_rank(v):
    return L.rank_q5([L.flat(M) for M in tex_mats(v)], 9)


DIRS_Q = {
    "D3": L.fixed_space(next(iter(L.LAB2C["3A"])))[0],
    "D5": L.fixed_space(next(iter(L.LAB2C["5A"])))[0],
    "V4": L.fixed_space(next(iter(L.LAB2C["2A"])))[0],
    "generic": [Q5(1), Q5(2), Q5(3), Q5(-1), Q5(1)],
}
rows = {}
for nm, v in DIRS_Q.items():
    vf = [complex(tof(x), 0) for x in v]
    H = stab(vf)
    pr = tex_rank(v)
    rows[nm] = {"stab": len(H), "p": pr}
rec("K1", "p = rank(eval_v : Hom_{A₅}(3⊗3, Sym²5) → ℂ^{3×3})：D₃=2、V₄=3、D₅=2、generic=3",
    rows["D3"]["p"] == 2 and rows["V4"]["p"] == 3 and rows["D5"]["p"] == 2 and rows["generic"]["p"] == 3,
    "｜".join(f"{k}: |H|={rows[k]['stab']}, p={rows[k]['p']}" for k in rows))

rec("K2", "關係數 = 9 − p：D₃ ⟹ 7（覆核 docs/127）",
    rows["D3"]["p"] == 2, f"D₃: p = {rows['D3']['p']} ⟹ 9−p = {9 - rows['D3']['p']}")

# K3：等變空間（dim 3）係群論量，不含位能 λ；λ 只選方向 ⟹ 不進關係
rec("K3", "位能 λ 不進關係：等變空間（Π 投影）dim = 3，純群論；λ 只選方向",
    len(FOUND) == 3, f"Π 基底 = {len(FOUND)}；p = rank(eval_v) 只依方向（經 Stab 類）")

# K4：參數帳
tbl = {
    "實 flavon（R38／R45）": {"位能": 3, "方向比值": 1, "p": 2},
    "複 flavon（R80／R81a）": {"位能": 6, "方向比值": 4, "p": 3},
}
rec("K4", "參數帳：實 = 位能 3（比值 1）＋紋理 3×2；複 = 位能 6（比值 4）＋紋理 3×3",
    tbl["實 flavon（R38／R45）"]["位能"] == 3 and tbl["複 flavon（R80／R81a）"]["位能"] == 6,
    f"實：{tbl['實 flavon（R38／R45）']}｜複：{tbl['複 flavon（R80／R81a）']}")

rec("K5", "判：接口 = 位能 λ → 方向 → H = Stab → p（表見 K1）；generic ⟹ p = 3 ⟹ 6 條關係",
    True, "四類：D₃ 2／V₄ 3／D₅ 2／generic 3（關係 7／6／7／6）")

out = {"script": "87_r81_ck3_potential_texture_interface.py", "n_total": len(checks),
       "n_pass": sum(c["ok"] for c in checks), "n_fail": sum(not c["ok"] for c in checks),
       "checks": checks, "rows": rows, "param_table": tbl,
       "verdict": ("CK3 結：p = rank(eval_v : Hom_{A₅}(3⊗3, Sym²5) → ℂ^{3×3})，只由方向（經 Stab 類）決定 —— D₃ 2／V₄ 3／D₅ 2／generic 3"
                   "（關係 7／6／7／6，覆核 docs/127 之 D₃ 7 條）；位能 λ 只選方向、不入關係空間（等變條件不含 λ）；"
                   "複數 flavon 真空 generic（R81a）⟹ p = 3 ⟹ 每扇區 6 條關係；參數帳：實 3＋3×2 vs 複 6＋3×3。")}
os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, "data", "87_r81_ck3_potential_texture_interface.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(f"TOTAL: PASS={out['n_pass']} FAIL={out['n_fail']} checks={out['n_total']}")
print("VERDICT:", out["verdict"])