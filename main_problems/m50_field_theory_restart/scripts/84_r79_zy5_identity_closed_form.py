#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""
84_r79_zy5_identity_closed_form.py — R79：ZY5 結 —— 6→5 之唯一關係 = ψ↔φ 交換反對稱 1 維（Hermitian 切片迫其為 0）

背景：docs/143（ZY4）判「多項式層 6、物理值層 5」；其零向量取 SVD 之任一向量（非典範）。
本輪：把關係寫成典範封閉式並證其【唯一】。

判準凍結：
 G1 交換 involutive σ：(φ,ψ)↦(ψ,φ) 作用於 6 維不變量空間；以
    dim(+1) − dim(−1) = (1/60)Σ_g tr(S(g)²)（S(g)=Sym²ρ₅(g)，15×15，ℚ(√5) 精確）
    ⟹ 判 (+1)/(−1) 維數
 G2 秩：一般 (φ,ψ) 獨立對 ⟹ 6；Hermitian 切片 ψ = φ̄ ⟹ 5（SVD）
 G3 顯式 σ-反對稱泛函 R（4 項，係數 ±1/2 於 6-基）：
    R := ½[ S(0,0,1,1) − S(0,0,1,2) − S(0,0,3,3) + S(0,0,3,4) ]
    驗：R(ψ,φ) = −R(φ,ψ)（一般點）；R(φ,φ̄) = 0（Hermitian 切片，機器精度）
 G4 R 張成 (−1)-eigenspace（因 dim(−1) = 1）⟹ 唯一；且 Hermitian 切片必令其 0（見 §三 之為何）
 G5 判：6 → 5 之來源 = σ 反對稱 1 維；basis-free 陳述（與座標系無關者）= 兩個 eigenspace 維數
"""
import cmath
import itertools
import json
import math
import os
import random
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


RF = [[[tof(L.R5[g][i][j]) for j in range(5)] for i in range(5)] for g in L.A5]
pairs = list(itertools.combinations_with_replacement(range(5), 2))
mons = [(i, j, k, l) for (i, j) in pairs for (k, l) in pairs]

# ---------- G1：σ 之 eigenspace 維數（ℚ(√5) 精確）----------
def sym2_mat(g):
    M = L.R5[g]
    S = [[ZERO] * 15 for _ in range(15)]
    for a, (i, j) in enumerate(pairs):
        for b, (k, l) in enumerate(pairs):
            if k == l:
                v = M[i][k] * M[j][k]
            else:
                v = M[i][k] * M[j][l] + M[i][l] * M[j][k]
            S[a][b] = v
    return S


tot = ZERO
for g in L.A5:
    S = sym2_mat(g)
    # tr(S²)
    for a in range(15):
        for b in range(15):
            tot = tot + S[a][b] * S[b][a]
tr_sigma = tot / Q5(60)
dim_p = (Q5(6) + tr_sigma) / Q5(2)
dim_m = (Q5(6) - tr_sigma) / Q5(2)
rec("G1", "σ 之 eigenspace：dim(+1)=5、dim(−1)=1（tr σ|_Inv = 4）",
    dim_p == Q5(5) and dim_m == Q5(1),
    f"tr = {tr_sigma!r}｜dim(+1) = {dim_p!r}｜dim(−1) = {dim_m!r}")

# ---------- G2 / G3 ----------
def Sc(a, b, c, d, phi, psi):
    t = 0j
    for M in RF:
        w = [sum(M[i][j] * phi[j] for j in range(5)) for i in range(5)]
        wb = [sum(M[i][j] * psi[j] for j in range(5)) for i in range(5)]
        t += w[a] * w[b] * wb[c] * wb[d]
    return t / 60


def n4p(p, q):
    return sum(abs(x) ** 2 for x in p) * sum(abs(x) ** 2 for x in q)


random.seed(404)
GEN = []
for _ in range(8):
    a = [complex(random.gauss(0, 1), random.gauss(0, 1)) for _ in range(5)]
    b = [complex(random.gauss(0, 1), random.gauss(0, 1)) for _ in range(5)]
    na = math.sqrt(sum(abs(x) ** 2 for x in a))
    nb = math.sqrt(sum(abs(x) ** 2 for x in b))
    GEN.append(([x / na for x in a], [x / nb for x in b]))
PHY = []
for _ in range(8):
    a = [complex(random.gauss(0, 1), random.gauss(0, 1)) for _ in range(5)]
    na = math.sqrt(sum(abs(x) ** 2 for x in a))
    a = [x / na for x in a]
    PHY.append((a, [x.conjugate() for x in a]))


def R_fun(phi, psi):
    return (Sc(0, 0, 1, 1, phi, psi) - Sc(0, 0, 1, 2, phi, psi)
            - Sc(0, 0, 3, 3, phi, psi) + Sc(0, 0, 3, 4, phi, psi)).real / n4p(phi, psi)


anti_ok = all(abs(R_fun(p, q) + R_fun(q, p)) < 1e-12 for p, q in GEN)
nz = max(abs(R_fun(p, q)) for p, q in GEN)
phy0 = max(abs(R_fun(p, q)) for p, q in PHY)
rec("G3", "R 為 σ-反對稱（R(ψ,φ) = −R(φ,ψ)）且於 Hermitian 切片恆 0",
    anti_ok and nz > 1e-3 and phy0 < 1e-14,
    f"一般點 max|R+R_sw| = {max(abs(R_fun(p,q)+R_fun(q,p)) for p,q in GEN):.2e}｜max|R| = {nz:.4f}｜切片 max|R| = {phy0:.2e}")

# G2：秩（一般 6、切片 5）
def orb2(m, phi, psi):
    return Sc(m[0], m[1], m[2], m[3], phi, psi).real


def vals(pts):
    A = np.zeros((len(mons), len(pts)))
    for j, m in enumerate(mons):
        for k, (p, q) in enumerate(pts):
            A[j, k] = orb2(m, p, q) / n4p(p, q)
    return A


Ag = vals(GEN)
Ap = vals(PHY)
sg = np.linalg.svd(Ag, compute_uv=False)
sp = np.linalg.svd(Ap, compute_uv=False)
rg = int((sg / sg[0] > 1e-10).sum())
rp = int((sp / sp[0] > 1e-10).sum())
rec("G2", "秩：一般 (φ,ψ) 對 = 6；Hermitian 切片 = 5", rg == 6 and rp == 5,
    f"一般 = {rg}（前 7 相對奇異值 {[round(float(x), 6) for x in (sg/sg[0])[:7]]}）｜切片 = {rp}")

# G4：R 與切片零空間一致（6-基：取 mons 之 6 個獨立者）
sel = []
cur = 0
for j in range(len(mons)):
    r = int(np.linalg.matrix_rank(Ag[sel + [j], :], tol=1e-9))
    if r > cur:
        sel.append(j)
        cur = r
    if cur == 6:
        break
U6, S6m, V6 = np.linalg.svd(Ap[sel, :], full_matrices=True)
nullv = U6[:, 5]
qvals = np.array([R_fun(p, q) for p, q in GEN])
alpha = np.linalg.lstsq(Ag[sel, :].T, qvals, rcond=None)[0]
cosang = abs(float(np.dot(nullv, alpha / np.linalg.norm(alpha))))
rec("G4", "R 之 6-基係數 α ∥ 切片零空間向量（|cos| = 1）⟹ R 即唯一關係",
    abs(cosang - 1) < 1e-6, f"|cos| = {cosang:.12f}｜α = {[round(float(x), 4) for x in alpha]}｜sel = {[mons[j] for j in sel]}")

rec("G5", "判：6 → 5 之來源 = σ-反對稱 1 維；Hermitian 切片（ψ=φ̄）迫其為 0",
    abs(cosang - 1) < 1e-6 and dim_m == Q5(1),
    "basis-free 陳述：dim Inv(+1) = 5／dim Inv(−1) = 1")

out = {"script": "84_r79_zy5_identity_closed_form.py", "n_total": len(checks),
       "n_pass": sum(c["ok"] for c in checks), "n_fail": sum(not c["ok"] for c in checks),
       "checks": checks, "tr_sigma": repr(tr_sigma), "dim_plus": repr(dim_p), "dim_minus": repr(dim_m),
       "rank_general": rg, "rank_physical": rp, "cos": cosang,
       "alpha": [float(x) for x in alpha], "sel_monomials": [list(mons[j]) for j in sel],
       "R_definition": "R = Re[ S(0,0,1,1) − S(0,0,1,2) − S(0,0,3,3) + S(0,0,3,4) ]，S(a,b,c,d)=(1/60)Σ_g (gφ)_a(gφ)_b conj((gφ)_c) conj((gφ)_d)",
       "verdict": ("ZY5 結：σ (φ,ψ)↔(ψ,φ) 之 eigenspace 維數 = (+1) 5、(−1) 1（tr = 4 精確）；"
                   "一般點秩 6、Hermitian 切片秩 5；顯式 σ-反對稱泛函 R（4 項）於一般點非零、切片恆 0，"
                   "且 α ∥ 零空間向量（|cos| = {:.12f}）⟹ R 即唯一關係。"
                   "★basis-free：6→5 之唯一來源 = 反對稱 1 維在 ψ=φ̄ 上被殺。").format(cosang)}
os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, "data", "84_r79_zy5_identity_closed_form.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(f"TOTAL: PASS={out['n_pass']} FAIL={out['n_fail']} checks={out['n_total']}")
print("VERDICT:", out["verdict"])
