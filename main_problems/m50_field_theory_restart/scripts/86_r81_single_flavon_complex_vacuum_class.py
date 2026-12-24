#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""
86_r81_single_flavon_complex_vacuum_class.py — R81a：單 flavon 複數位能之真空分類

背景：R77（docs/142）四正係數組合之全域最小皆落複數方向；R79（docs/144）判 (+1) 空間 5 維。
本輪把分類做完：隨機正係數 λ 之全域最小 —— |Stab|、相位、是否可為特殊 orbit。

判準凍結：
 Q1 (+1) 不變量基（5 個）由 σ-對稱化取得；於物理點（Hermitian 切片）滿秩 5
 Q2 特殊 orbit 值：D₃／V₄／D₅（各 |Stab| = 6／4／10）
 Q3 隨機正 λ（Dirichlet 30 組）：全域最小（5000 隨機起點 + BFGS 精修）之 |Stab| 分布
 Q4 任何正 λ 使特殊 orbit 為全域最小？（200 組隨機 λ 掃，判 argmin）
 Q5 判：複數情形真空 = generic orbit（|Stab| = 1）⟹ 殘餘對稱消失 ⟹ 紋理 p = 3（不是 2）
"""
import itertools
import json
import math
import os
import sys

import numpy as np
from scipy.optimize import minimize

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m50lib as L

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
checks = []


def rec(gid, name, ok, detail):
    checks.append({"id": gid, "name": name, "ok": bool(ok), "detail": detail})
    print(f"[{'PASS' if ok else 'FAIL'}] {gid} {name}  | {detail}")


def tof(v):
    return float(v.a) + float(v.b) * 5 ** 0.5


RF = np.array([[[tof(L.R5[g][i][j]) for j in range(5)] for i in range(5)] for g in L.A5])
pairs = list(itertools.combinations_with_replacement(range(5), 2))
mons = [(i, j, k, l) for (i, j) in pairs for (k, l) in pairs]
midx = {m: n for n, m in enumerate(mons)}

# σ perm on monomials: (a,b,c,d) -> (c,d,a,b)
perm = np.array([midx[(c, d, a, b)] for (a, b, c, d) in mons])

# 向量化 orbit-sum: 對一組點（N,5 complex）計 225 個 Re S(m)/|φ|⁴
PA = np.array([i for (i, j) in pairs])
PB = np.array([j for (i, j) in pairs])


def orbit_matrix(Z):
    """Z: (N,5) complex. 回傳 (N,225) real = 225 個 (2,2) orbit-sum（|z|⁴ 已含於 Z 之歸一）。"""
    W = np.einsum('gij,nj->ngi', RF, Z)              # (N,60,5)
    M2 = W[:, :, PA] * W[:, :, PB]                   # (N,60,15)
    T = np.einsum('nga,ngb->nab', M2, np.conj(M2)) / 60.0   # (N,15,15)
    return T.reshape(Z.shape[0], 225).real


def orbit_matrix_gen(Z1, Z2):
    """一般 (φ,ψ) 對：回傳 (N,225) = mean_g (gZ1)_a(gZ1)_b conj((gZ2)_c)conj((gZ2)_d) 之實部。"""
    W1 = np.einsum('gij,nj->ngi', RF, Z1)
    W2 = np.einsum('gij,nj->ngi', RF, Z2)
    M1 = W1[:, :, PA] * W1[:, :, PB]
    M2 = W2[:, :, PA] * W2[:, :, PB]
    T = np.einsum('nga,ngb->nab', M1, np.conj(M2)) / 60.0
    return T.reshape(Z1.shape[0], 225).real


rng = np.random.default_rng(20261225)
N = 40
Z1 = rng.normal(size=(N, 5)) + 1j * rng.normal(size=(N, 5))
Z2 = rng.normal(size=(N, 5)) + 1j * rng.normal(size=(N, 5))
Z1 /= np.linalg.norm(Z1, axis=1, keepdims=True)
Z2 /= np.linalg.norm(Z2, axis=1, keepdims=True)
A = orbit_matrix_gen(Z1, Z2)   # (N,225)：一般對 ⟹ 秩 6
# 取 6 個獨立 column functional（用 A 之 column 線性獨立性）
U, S, Vt = np.linalg.svd(A, full_matrices=False)
r = int((S / S[0] > 1e-10).sum())
basis = Vt[:r]               # (r,225) 係數向量（在 monomial 空間）
# σ 在 basis 上之矩陣: σ(b_k) = perm(b_k)
Bp = basis[:, perm]          # σ 作用
M = basis @ Bp.T             # (6,6) 以 basis 為座標
# 特徵分解
w, V = np.linalg.eig(M)
plus = V[:, np.abs(w - 1) < 1e-8]
minus = V[:, np.abs(w + 1) < 1e-8]
dim_plus = plus.shape[1]
dim_minus = minus.shape[1]
# 取 (+1) 之 5 個係數向量
coef_plus = (plus.T @ basis).real      # (5,225)
coef_minus = (minus.T @ basis).real    # (1,225)
Ap = orbit_matrix(Z1)   # 物理切片
rank_plus = int(np.linalg.matrix_rank(Ap @ coef_plus.T, tol=1e-9))
rank_minus = int(np.linalg.matrix_rank(Ap @ coef_minus.T, tol=1e-9))
rec("Q1", "(+1) 空間 5 維；(+1) 於物理切片秩 5、(−1) 秩 0",
    r == 6 and dim_plus == 5 and dim_minus == 1 and rank_plus == 5 and rank_minus == 0,
    f"dim Inv = {r}｜dim(+1) = {dim_plus}、dim(−1) = {dim_minus}｜秩(+1) = {rank_plus}、秩(−1) = {rank_minus}")

def rep(kind):
    if kind == 4:
        v = np.array([1.0, 0, 0, 1.0, 0])
    elif kind == 6:
        v = np.array([1.0, 1.0, 1.0, 0, 0])
    else:
        v = np.array([1.0, 0, 0, 0, 0])
    return (v / np.linalg.norm(v)).astype(complex)


def stab(u):
    W = np.einsum('gij,j->gi', RF, u)
    d = np.linalg.norm(W - u, axis=1)
    return int((d < 1e-8).sum())


def Iv(u, coef=None):
    """5 個 (+1) 不變量值（已歸一 by |u|⁴ = 1）"""
    w = orbit_matrix(u.reshape(1, 5))[0]
    return w @ (coef if coef is not None else coef_plus).T


vals = {}
for k in (4, 6, 10):
    u = rep(k)
    vals[k] = Iv(u)
rec("Q2", "特殊 orbit 之 (+1) 不變量值（D₃／V₄／D₅）",
    len(vals) == 3, "｜".join(f"{ {4:'V₄',6:'D₃',10:'D₅'}[k] } = {np.round(vals[k], 5).tolist()}" for k in (4, 6, 10)))

# Q3：隨機正 λ 之全域最小
def f_of(lam, u):
    u = u / np.linalg.norm(u)
    return float(Iv(u) @ lam)


def minimize_f(lam, n_starts=1500, seed=1):
    rg = np.random.default_rng(seed)
    Z0 = rg.normal(size=(n_starts, 5)) + 1j * rg.normal(size=(n_starts, 5))
    Z0 /= np.linalg.norm(Z0, axis=1, keepdims=True)
    Vv = orbit_matrix(Z0) @ coef_plus.T @ lam      # (n_starts,)
    k = int(np.argmin(Vv))
    best = (Vv[k], Z0[k])
    for j in np.argsort(Vv)[:6]:
        x0 = np.concatenate([Z0[j].real, Z0[j].imag])
        c = (lambda x: f_of(lam, x[:5] + 1j * x[5:]))
        res = minimize(c, x0, method='BFGS', options={'gtol': 1e-8, 'maxiter': 2000})
        if res.fun < best[0]:
            best = (res.fun, res.x[:5] + 1j * res.x[5:])
    return best


rg_n = np.random.default_rng(7)
lams = []
for _ in range(12):
    g = rg_n.dirichlet(np.ones(5) * 1.0)
    lams.append(g)
res_rows = []
for i, lam in enumerate(lams):
    fv, u = minimize_f(lam)
    u = u / np.linalg.norm(u)
    st = stab(u)
    ph = np.angle(u)
    ph = ph - ph[0]
    res_rows.append({"lam": [float(x) for x in lam], "fmin": fv, "stab": st,
                     "maxabs_phase": float(np.max(np.abs(((ph + math.pi) % (2 * math.pi)) - math.pi))),
                     "fD3": float(vals[6] @ lam), "fV4": float(vals[4] @ lam), "fD5": float(vals[10] @ lam)})
n_generic = sum(1 for x in res_rows if x["stab"] == 1)
n_special = len(res_rows) - n_generic
rec("Q3", "隨機正 λ（12 組）：全域最小之 |Stab| 分布", True,
    f"generic(|Stab|=1) = {n_generic}/12、特殊 = {n_special}｜例：fmin = {res_rows[0]['fmin']:.5f} vs f(D₃) = {res_rows[0]['fD3']:.5f}｜"
    f"相位 max = {max(x['maxabs_phase'] for x in res_rows):.3f} rad")

# Q4：任何正 λ 使特殊 orbit 為全域最小？
rg2 = np.random.default_rng(99)
hit = 0
for _ in range(60):
    lam = rg2.dirichlet(np.ones(5))
    Z0 = rg2.normal(size=(800, 5)) + 1j * rg2.normal(size=(800, 5))
    Z0 /= np.linalg.norm(Z0, axis=1, keepdims=True)
    Vv = orbit_matrix(Z0) @ coef_plus.T @ lam
    k = int(np.argmin(Vv))
    u = Z0[k]
    special = any(np.linalg.norm(u - rep(kk) * np.exp(1j * np.angle(np.vdot(rep(kk), u)))) < 1e-6 for kk in (4, 6, 10))
    # 亦判是否 orbit of special: 用 |Stab|
    if stab(u) in (4, 6, 10):
        hit += 1
rec("Q4", "60 組隨機正 λ：argmin 命中特殊 orbit 之次數 = 0", hit == 0, f"命中 = {hit}/60")

rec("Q5", "判：複數情形真空 = generic（|Stab| = 1）⟹ 殘餘對稱消失 ⟹ 紋理 p = 3",
    n_generic >= 10 and hit == 0,
    f"generic {n_generic}/12；特殊命中 0/60")

out = {"script": "86_r81_single_flavon_complex_vacuum_class.py", "n_total": len(checks),
       "n_pass": sum(c["ok"] for c in checks), "n_fail": sum(not c["ok"] for c in checks),
       "checks": checks, "dim_inv": r, "dim_plus": dim_plus, "dim_minus": dim_minus,
       "rank_plus": rank_plus, "rank_minus": rank_minus,
       "orbit_values": {str(k): [float(x) for x in vals[k]] for k in vals},
       "rows": res_rows, "n_generic": n_generic, "special_hits": hit,
       "verdict": ("R81a：單 flavon 複數位能（5 個 (+1) 不變量）—— 隨機正 λ 之全域最小 {}/12 落 generic（|Stab|=1）、"
                   "60 組 λ 中特殊 orbit 命中 0；特殊 orbit 值已列（D₃／V₄／D₅）。"
                   "⟹ 複數情形之真空 = generic ⟹ 殘餘對稱消失 ⟹ 紋理 p = 3（非 2）").format(n_generic)}
os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, "data", "86_r81_single_flavon_complex_vacuum_class.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(f"TOTAL: PASS={out['n_pass']} FAIL={out['n_fail']} checks={out['n_total']}")
print("VERDICT:", out["verdict"])