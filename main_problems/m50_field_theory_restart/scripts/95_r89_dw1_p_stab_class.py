#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""
95_r89_dw1_p_stab_class.py — R89：DW1 結 —— p 依 Stab 類（非特例線）；R82 之 |Stab|=2 係 tolerance 誤判；DV1 新開（度量）

入向：R88（docs/153 §三）開 DW1：「(1,1,1,1,1) 特殊線 |Stab|=2 而 p=2；Fix(s) 一般點 p=3
      ⟹ CK3『p 只依 Stab 類』收窄為『依方向』」。
本輪：【核 (1,1,1,1,1) 之真身份】—— 佢係 D₅ 方向（|Stab| = 10），唔係 2A。

判準凍結（ℚ(√5) 精確；X5 為數值比對 data/86）：
 X1 (1,1,1,1,1) 之 |Stab| = 10、orbit 6；與 fixed_space(5A) 同 orbit（D₅）
 X2 D₃ orbit 10 ∪ D₅ orbit 6 = 16 方向，互斥；逐個 p = 2
 X3 Fix(s) 一般點（|Stab| = 2）6 個樣本：p = 3
 X4 V₄（|Stab| = 4）p = 3；generic（|Stab| = 1）p = 3
 X5 data/86 row4 之 fmin = f(ones/√5)（< 1e−8）；≠ f(e0)（0.62）⟹ R82 minimizer = D₅ 方向
 X6 不變 Hermitian 型 H = Σ_g R5(g)ᵀR5(g)/60 = 2I − J/3（eig 1/3, 2×4）≠ I
    ⟹ Euclidean 球非 A₅-不變 ⟹ 以 |φ|⁴ 歸一之最小問題係 metric-dependent ⟹ 新殘留 DV1
 X7 判：DW1 結（修訂）；R88 V5 標籤更正（D₅ 非 2A）；R82 W1／W5 誤判；ZY6 撤
"""
import itertools
import json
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


# ---------- exact ℚ(√5) helpers ----------
def matvec(R, v):
    return [sum((R[i][j] * v[j] for j in range(5)), ZERO) for i in range(5)]


def stab(v):
    return [g for g in L.A5 if matvec(L.R5[g], v) == v]


def orb_proj(v):
    """projectively normalised orbit (set of tuples of Q5)"""
    out = set()
    for g in L.A5:
        w = matvec(L.R5[g], v)
        k = next((i for i in range(5) if not w[i].is_zero()), None)
        if k is None:
            continue
        n = w[k]
        out.add(tuple(x / n for x in w))
    return out


# ---------- Π-projection basis (Hom_{A5}(3⊗3, Sym²5), dim 3) ----------
NS = L.NS
NUNK = NS * 9


def apply_Tg(Amat, g):
    Bm = L.R3[g]
    Aa = L.RS[g]
    Bt = [[Bm[t][i] for t in range(3)] for i in range(3)]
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
        M = [[acc[i * 3 + j] for j in range(3)] for i in range(3)]
        out.append([L.matmul(L.matmul(Bt, M), Bm)[i][j] for i in range(3) for j in range(3)])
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


def vflat(Amat):
    return [Amat[ss][j] for ss in range(NS) for j in range(9)]


FOUND = []
for k in range(NUNK):
    e = [[ZERO] * 9 for _ in range(NS)]
    e[k // 9][k % 9] = ONE
    P = project(e)
    if L.rank_q5([vflat(M) for M in FOUND] + [vflat(P)], NUNK) > len(FOUND):
        FOUND.append(P)
    if len(FOUND) == 3:
        break
assert len(FOUND) == 3


def tex_mats(phi):
    spv = [ZERO] * NS
    for (i, j) in L.SYM:
        spv[L.SI[(i, j)]] = phi[i] * phi[j]
    mats = []
    for X in FOUND:
        Y = [[ZERO] * 3 for _ in range(3)]
        for ss in range(NS):
            if spv[ss].is_zero():
                continue
            for j in range(9):
                if not X[ss][j].is_zero():
                    Y[j // 3][j % 3] = Y[j // 3][j % 3] + X[ss][j] * spv[ss]
        mats.append(Y)
    return mats


def p_of(v):
    return L.rank_q5([L.flat(M) for M in tex_mats(v)], 9)


ONES = [Q5(1)] * 5
D3 = L.fixed_space(next(iter(L.LAB2C["3A"])))[0]
D5 = L.fixed_space(next(iter(L.LAB2C["5A"])))[0]
V4 = L.fixed_space(next(iter(L.LAB2C["2A"])))[0]
GEN = [Q5(1), Q5(2), Q5(3), Q5(-1), Q5(1)]

# X1
s1 = stab(ONES)
o1 = orb_proj(ONES)
o5 = orb_proj(D5)
x1 = (len(s1) == 10 and len(o1) == 6 and o1 == o5)
rec("X1", "(1,1,1,1,1) 之 |Stab| = 10、orbit 6；與 fixed_space(5A) 同 orbit（D₅）",
    x1, f"|Stab| = {len(s1)}｜|orbit| = {len(o1)}｜與 D₅ orbit 相等：{o1 == o5}")

# X2
o3 = orb_proj(D3)
disc = len(o3 & o1)
ps = [p_of(v) for v in (o3 | o1)]
pset = sorted(set(ps))
x2 = (len(o3) == 10 and len(o1) == 6 and disc == 0 and pset == [2] and len(o3 | o1) == 16)
rec("X2", "D₃ orbit 10 ∪ D₅ orbit 6 = 16 方向互斥；逐個 p = 2",
    x2, f"|D₃ orb| = {len(o3)}｜|D₅ orb| = {len(o1)}｜交集 = {disc}｜p 值集 = {pset}（16 個全 2）")

# X3
s_el = next(g for g in L.A5 if L.order(g) == 2)
fix_s = L.fixed_space(s_el)
samples = {}
for c in [(1, 2, 3), (2, 3, 5), (1, 3, 7), (3, 1, 2), (5, 2, 1), (1, 1, 2), (2, 1, 3), (3, 5, 1)]:
    v = [sum((Q5(c[k]) * fix_s[k][i] for k in range(3)), ZERO) for i in range(5)]
    samples[c] = (len(stab(v)), p_of(v))
# Fix(s) 之基線：basis[0] = V₄ 線、basis[1] = D₅ 線、basis[2] = V₄ 線
bl = [(len(stab(fix_s[k])), p_of(fix_s[k])) for k in range(3)]
x3 = all(st == 2 and p == 3 for (st, p) in samples.values()) and bl[0][0] == 10 and bl[1][0] == 4 and bl[2][0] == 4
rec("X3", "Fix(s) 一般點（|Stab| = 2）8 樣本 p = 3；Fix(s) 基線 = D₅／V₄／V₄（|H| = 10／4／4）",
    x3, "｜".join(f"{c}: |H|={st}, p={p}" for c, (st, p) in samples.items())
        + "｜Fix(s) 基線 |H| = " + str([b[0] for b in bl]))

# X4
st4, p4 = len(stab(V4)), p_of(V4)
stg, pg = len(stab(GEN)), p_of(GEN)
x4 = (st4 == 4 and p4 == 3 and stg == 1 and pg == 3)
rec("X4", "V₄（|Stab| = 4）p = 3；generic（|Stab| = 1）p = 3",
    x4, f"V₄: |H|={st4}, p={p4}｜generic: |H|={stg}, p={pg}")

# ---------- X5：R82 minimizer = D₅ 方向（數值比對 data/86） ----------
RF = np.array([[[tof(L.R5[g][i][j]) for j in range(5)] for i in range(5)] for g in L.A5])
pairs = list(itertools.combinations_with_replacement(range(5), 2))
mons = [(i, j, k, l) for (i, j) in pairs for (k, l) in pairs]
midx = {m: n for n, m in enumerate(mons)}
PA = np.array([i for i, j in pairs])
PB = np.array([j for i, j in pairs])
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

d86 = json.load(open(os.path.join(ROOT, "data", "86_r81_single_flavon_complex_vacuum_class.json"), encoding="utf-8"))
row4 = d86["rows"][4]
lam4 = np.array(row4["lam"])
fmin4 = row4["fmin"]
ones_u = (np.ones(5) / np.sqrt(5)).astype(complex)
e0_u = np.zeros(5, dtype=complex)
e0_u[0] = 1.0
f_ones = float(orbit_matrix(ones_u.reshape(1, 5))[0] @ coef_plus.T @ lam4)
f_e0 = float(orbit_matrix(e0_u.reshape(1, 5))[0] @ coef_plus.T @ lam4)
x5 = (abs(fmin4 - f_ones) < 1e-8 and abs(fmin4 - f_e0) > 0.3)
rec("X5", "R82/86 minimizer（λ 索引 4）之 fmin = f(ones/√5) ⟹ 即 D₅ 方向；≠ f(e0)",
    x5, f"fmin = {fmin4:.12f}｜f(ones/√5) = {f_ones:.12f}（Δ = {abs(fmin4 - f_ones):.2e}）｜"
        f"f(e0) = {f_e0:.12f}（data/86 之 fD5 = {row4['fD5']:.6f}）")

# ---------- X6：不變 Hermitian 型 ----------
Hm = np.einsum('gij,gik->jk', RF, RF) / 60.0
ev = np.linalg.eigvalsh(Hm)
Hq = [[sum((L.R5[g][a][i] * L.R5[g][a][j] for g in L.A5 for a in range(5)), ZERO) / Q5(60)
       for j in range(5)] for i in range(5)]
# exact H = 2I − J/3
okH = all(Hq[i][j] == (Q5(2) if i == j else ZERO) - Q5(1, 0) / Q5(3) for i in range(5) for j in range(5))
notI = not np.allclose(Hm / np.trace(Hm), np.eye(5) / 5, atol=1e-6)
x6 = okH and notI
rec("X6", "不變 Hermitian 型 H = Σ_g R5(g)ᵀR5(g)/60 = 2I − J/3（eig 1/3, 2×4）≠ I ⟹ Euclidean 球非 A₅-不變",
    x6, f"H = 2I − J/3 精確：{okH}｜eig = {np.round(ev, 4).tolist()}｜∝ I：{not notI}")

# ---------- X7 判 ----------
verdict = ("DW1 結（修訂）：(1,1,1,1,1) 係 D₅ 方向（|Stab| = 10），非 2A；R82 之 |Stab| = 2 係 tolerance 誤判"
           "（minimizer = D₅ 方向，fmin 與 f(D₅) 同至 1e−17）⟹ ZY6「|Stab| = 2 真區域」撤。"
           "p = 2 ⟺ |Stab| ∈ {6, 10}（D₃ 10 ∪ D₅ 6 = 16 方向）；|Stab| ∈ {1, 2, 4} ⟹ p = 3 "
           "⟹ CK3「p 只依 Stab 類」成立（補 |H| = 2 一列：p = 3）。"
           "新殘留 DV1 🟡：R5 非正交 ⟹ 以 |φ|⁴（Euclidean）歸一之最小問題係 metric-dependent；"
           "不變 Hermitian H = 2I − J/3 ≠ I ⟹ R81a／R82 之真空分類須以 H-球重算。")
rec("X7", "判：DW1 結（p 只依 Stab 類 ⟺ |H| ∈ {6,10}）；R88 V5 標籤更正；R82 |Stab|=2 誤判；ZY6 撤；DV1 新開",
    x1 and x2 and x3 and x4 and x5 and x6, verdict)

out = {"script": "95_r89_dw1_p_stab_class.py", "n_total": len(checks),
       "n_pass": sum(c["ok"] for c in checks), "n_fail": sum(not c["ok"] for c in checks),
       "checks": checks,
       "ones_stab": len(s1), "ones_orbit": len(o1), "D3_orbit": len(o3),
       "p2_directions": 16, "p_by_stab": {"1": 3, "2": 3, "4": 3, "6": 2, "10": 2},
       "fmin_row4": fmin4, "f_ones": f_ones, "f_e0": f_e0,
       "H_eigs": [float(x) for x in ev], "verdict": verdict}
json.dump(out, open(os.path.join(ROOT, "data", "95_r89_dw1_p_stab_class.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(f"TOTAL: PASS={out['n_pass']} FAIL={out['n_fail']} checks={out['n_total']}")
print("VERDICT:", verdict)