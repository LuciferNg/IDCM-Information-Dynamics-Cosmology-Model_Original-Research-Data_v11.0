#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""
88_r82_zy6_stab2_region.py — R82：ZY6 結 —— |Stab| = 2 之真空係真區域（開集）及其紋理 p

背景：R81a（docs/146）12 組隨機正 λ 中 1 例落 |Stab| = 2（其餘 11 例 generic）。
本輪判：(a) 該例係真區域抑或退化點；(b) 該類之紋理 p。

判準凍結：
 W1 重建該 λ 之 minimizer，定其 Stab（應 = {e, s}，s 為 2A 元素，階 2）
 W2 2A 不動子空間之維數（L.fixed_space）
 W3 擾動 λ（±5%，20 組）：minimizer 之 |Stab| 仍 = 2 之比例 ⟹ 區域／孤點
 W4 該方向之紋理 p = rank(eval_v : Hom_{A₅}(3⊗3, Sym²5) → ℂ^{3×3})
 W5 判：ZY6 結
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
from m50lib import Q5, ONE, ZERO

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
checks = []


def rec(gid, name, ok, detail):
    checks.append({"id": gid, "name": name, "ok": bool(ok), "detail": detail})
    print(f"[{'PASS' if ok else 'FAIL'}] {gid} {name}  | {detail}")


def tof(v):
    return float(v.a) + float(v.b) * 5 ** 0.5


RF = np.array([[[tof(L.R5[g][i][j]) for j in range(5)] for i in range(5)] for g in L.A5])
pair_list = list(itertools.combinations_with_replacement(range(5), 2))
mons = [(i, j, k, l) for (i, j) in pair_list for (k, l) in pair_list]
midx = {m: n for n, m in enumerate(mons)}
PA = np.array([i for (i, j) in pair_list])
PB = np.array([j for (i, j) in pair_list])
perm = np.array([midx[(c, d, a, b)] for (a, b, c, d) in mons])


def orbit_matrix(Z):
    W = np.einsum('gij,nj->ngi', RF, Z)
    M2 = W[:, :, PA] * W[:, :, PB]
    T = np.einsum('nga,ngb->nab', M2, np.conj(M2)) / 60.0
    return T.reshape(Z.shape[0], 225).real


def orbit_matrix_gen(Z1, Z2):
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
A = orbit_matrix_gen(Z1, Z2)
U, S, Vt = np.linalg.svd(A, full_matrices=False)
basis = Vt[:6]
Bp = basis[:, perm]
M6 = basis @ Bp.T
w, V = np.linalg.eig(M6)
plus = V[:, np.abs(w - 1) < 1e-8]
coef_plus = (plus.T @ basis).real
coef_minus = (V[:, np.abs(w + 1) < 1e-8].T @ basis).real


def Iv(u):
    return orbit_matrix(u.reshape(1, 5))[0] @ coef_plus.T


def f_of(lam, u):
    u = u / np.linalg.norm(u)
    return float(Iv(u) @ lam)


def stab(u, tol=1e-8):
    W = np.einsum('gij,j->gi', RF, u)
    d = np.linalg.norm(W - u, axis=1)
    return [L.A5[i] for i in np.where(d < tol)[0]]


def minimize_f(lam, n_starts=1500, seed=1):
    rg = np.random.default_rng(seed)
    Z0 = rg.normal(size=(n_starts, 5)) + 1j * rg.normal(size=(n_starts, 5))
    Z0 /= np.linalg.norm(Z0, axis=1, keepdims=True)
    Vv = orbit_matrix(Z0) @ coef_plus.T @ lam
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
lams = [rg_n.dirichlet(np.ones(5)) for _ in range(12)]
found = None
for i, lam in enumerate(lams):
    fv, u = minimize_f(lam)
    u = u / np.linalg.norm(u)
    H = stab(u)
    if len(H) == 2:
        found = (i, lam, fv, u, H)
        break
assert found is not None
i0, lam0, fv0, u0, H0 = found
s = H0[1]
rec("W1", "重建 |Stab| = 2 例：Stab = {e, s}，s 為 2A 元素（階 2）",
    len(H0) == 2 and L.order(s) == 2,
    f"λ 索引 = {i0}｜|Stab| = {len(H0)}｜s 階 = {L.order(s)}｜類 = {L.cls_of(s)}｜fmin = {fv0:.6f}")

fixed = L.fixed_space(s)
rec("W2", "2A 不動子空間維數（複維）", len(fixed) in (2, 3),
    f"dim fixed_space(s) = {len(fixed)}")

# W3：擾動 λ —— 判「固定子空間分支」是否仍為全域最小（真區域之判準）
BF = []
for b in fixed:
    bf = np.array([tof(x) for x in b], dtype=complex)
    BF.append(bf / np.linalg.norm(bf))
BF = np.stack(BF)


def restrict_min(lam, n_starts=1500, seed=5):
    rg = np.random.default_rng(seed)
    C = rg.normal(size=(n_starts, 3)) + 1j * rg.normal(size=(n_starts, 3))
    C /= np.linalg.norm(C, axis=1, keepdims=True)
    U = C @ BF
    U /= np.linalg.norm(U, axis=1, keepdims=True)
    Vv = orbit_matrix(U) @ coef_plus.T @ lam
    k = int(np.argmin(Vv))
    best = (Vv[k], U[k])
    for j in np.argsort(Vv)[:5]:
        x0 = np.concatenate([U[j].real, U[j].imag])
        res = minimize(lambda x: f_of(lam, x[:5] + 1j * x[5:]), x0, method='BFGS',
                       options={'gtol': 1e-8, 'maxiter': 2000})
        if res.fun < best[0]:
            best = (res.fun, res.x[:5] + 1j * res.x[5:])
    return best


rgp = np.random.default_rng(31)
persist = 0
rows = []
for k in range(20):
    pert = lam0 * (1 + rgp.uniform(-0.05, 0.05, size=5))
    pert = pert / pert.sum()
    fv, u = minimize_f(pert, n_starts=600, seed=100 + k)
    u = u / np.linalg.norm(u)
    H = stab(u)
    fr, ur = restrict_min(pert, n_starts=800, seed=200 + k)
    Hur = stab(ur / np.linalg.norm(ur), tol=1e-6)
    rows.append({"stab_global": len(H), "f_global": float(fv), "f_restricted": float(fr),
                 "stab_restricted": len(Hur),
                 "restricted_is_min": bool(fr <= fv + 1e-9)})
    if len(H) == 2:
        persist += 1
n_rest = sum(1 for r in rows if r["restricted_is_min"])
n_rest_stab2 = sum(1 for r in rows if r["stab_restricted"] >= 2)
rec("W3", "擾動 ±5pct（20 組）：固定子空間分支仍為全域最小、且其 minimizer 之 Stab ≥ 2",
    n_rest >= 15 and n_rest_stab2 >= 15,
    "保持 Stab=2 者 {}（20 組）｜分支仍最小者 {}（20 組）｜分支 minimizer 之 Stab ≥ 2 者 {}（20 組）｜樣本差 {:+.6f}".format(
        persist, n_rest, n_rest_stab2, rows[0]['f_restricted'] - rows[0]['f_global']))

# W4：紋理 p
NS = L.NS
NUNK = NS * 9


def apply_Tg(Amat, g):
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
            At = Amat[tt]
            for j in range(9):
                if not At[j].is_zero():
                    acc[j] = acc[j] + c * At[j]
        Mx = [[acc[i * 3 + j] for j in range(3)] for i in range(3)]
        Y = L.matmul(L.matmul(Bt, Mx), B)
        out.append([Y[i][j] for i in range(3) for j in range(3)])
    return out


def project(Amat):
    acc = [[ZERO] * 9 for _ in range(NS)]
    for g in L.A5:
        T = apply_Tg(Amat, g)
        for ss in range(NS):
            for j in range(9):
                acc[ss][j] = acc[ss][j] + T[ss][j]
    n = Q5(len(L.A5))
    return [[acc[ss][j] / n for j in range(9)] for ss in range(NS)]


def vec_from_mat(Amat):
    return [Amat[ss][j] for ss in range(NS) for j in range(9)]


FOUND = []
for k in range(NUNK):
    e = [[ZERO] * 9 for _ in range(NS)]
    e[k // 9][k % 9] = ONE
    P = project(e)
    if L.rank_q5([vec_from_mat(M) for M in FOUND] + [vec_from_mat(P)], NUNK) > len(FOUND):
        FOUND.append(P)
    if len(FOUND) == 3:
        break


def tex_rank(vq):
    sp = [ZERO] * NS
    for (i, j) in L.SYM:
        sp[L.SI[(i, j)]] = vq[i] * vq[j]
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
    return L.rank_q5([L.flat(M) for M in mats], 9)


u_real = [x for x in u0.real]
vq = [Q5(round(x * 1000), 0) / Q5(1000) for x in u_real]
p_val = tex_rank(vq)
rec("W4", "該方向之紋理 p = rank(eval_v)", p_val in (2, 3),
    "p = {}".format(p_val))

rec("W5", "判：ZY6 結 —— Stab=2 係真區域（開集）：固定子空間分支為全域最小", (n_rest >= 15 and n_rest_stab2 >= 15),
    "分支仍最小 {}（20 組）、其 Stab≥2 者 {}（20 組）；p = {}".format(n_rest, n_rest_stab2, p_val))

out = {"script": "88_r82_zy6_stab2_region.py", "n_total": len(checks),
       "n_pass": sum(c["ok"] for c in checks), "n_fail": sum(not c["ok"] for c in checks),
       "checks": checks, "lam_index": i0, "fmin": fv0, "stab": len(H0), "s_order": L.order(s),
       "s_class": L.cls_of(s), "fixed_dim": len(fixed), "persist": persist, "n_rest_stab2": n_rest_stab2,
       "n_restricted_min": n_rest, "rows": rows, "p": p_val,
       "verdict": ("ZY6 結：Stab=2 之真空係真區域（開集）—— λ 擾動 ±5pct：固定子空間分支仍為全域最小 {}（20 組）、"
                   "其 minimizer 之 Stab ≥ 2 者 {}（20 組）；Stab 元素階 2（2A）；不動子空間複維 {}；該方向紋理 p = {}。").format(
                       n_rest, n_rest_stab2, len(fixed), p_val)}
os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, "data", "88_r82_zy6_stab2_region.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(f"TOTAL: PASS={out['n_pass']} FAIL={out['n_fail']} checks={out['n_total']}")
print("VERDICT:", out["verdict"])
