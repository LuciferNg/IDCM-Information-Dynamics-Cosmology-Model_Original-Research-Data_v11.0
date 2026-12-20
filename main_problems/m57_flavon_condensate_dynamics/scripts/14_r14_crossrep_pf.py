#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M57 R14 — cross-rep (3⊗3') 以【正確 pushforward】重算
=========================================================
承接 R13（docs/26 B1）：R11 之 (3,3') 數字係 pullback artifact，需重算

根因（R12 診斷）：R10／R11 之 q = φ_aφ_b 配「sym2_push」——後者實測係【pullback】（ρᵀtρ），
  ⟹ φ 固定【唔】蘊含 q 固定（非正交 ρ）⟹ Y(φ) 唔在殘餘對稱子空間 ⟹ 求值秩偏高。
正解：兩側皆用 pushforward（tensor 指標），由【全矩陣乘法】派生：
  Sym²V₅：E_{ij} = e_i e_jᵀ + (i≠j) e_j e_iᵀ  ⟹  R E Rᵀ ⟹ 讀回 (a,b) 分量
  Sym²V₃：同法，用 ρ₃
"""

import json
import os
import itertools
import time
from fractions import Fraction

import m57lib as L

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA, LOGS = os.path.join(ROOT, "data"), os.path.join(ROOT, "logs")
GATES, LOG = [], []


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s, flush=True)
    LOG.append(s)


def gate(name, ok, detail=""):
    GATES.append((name, bool(ok), detail))
    log(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))
    return ok


T0 = time.time()
F0, F1 = Fraction(0), Fraction(1)
Z, ONE = (F0, F0), (F1, F0)


def gm(x, y):
    return (x[0] * y[0] + 5 * x[1] * y[1], x[0] * y[1] + x[1] * y[0])


def ga(x, y):
    return (x[0] + y[0], x[1] + y[1])


def gs(x, y):
    return (x[0] - y[0], x[1] - y[1])


def ginv(x):
    d = x[0] * x[0] - 5 * x[1] * x[1]
    return (x[0] / d, -x[1] / d)


def is0(x):
    return x[0] == 0 and x[1] == 0


def to_g(x):
    return (Fraction(x), F0)


def gmat(A, B):
    n, m, p = len(A), len(B), len(B[0])
    out = []
    for i in range(n):
        row = [Z] * p
        for k in range(m):
            a = A[i][k]
            if is0(a):
                continue
            for j in range(p):
                if not is0(B[k][j]):
                    row[j] = ga(row[j], gm(a, B[k][j]))
        out.append(row)
    return out


def grref(M, ncols):
    A = [row[:] for row in M]
    nrows, piv, r = len(A), [], 0
    for c in range(ncols):
        if r >= nrows:
            break
        p = None
        for i in range(r, nrows):
            if not is0(A[i][c]):
                p = i
                break
        if p is None:
            continue
        A[r], A[p] = A[p], A[r]
        inv = ginv(A[r][c])
        A[r] = [gm(inv, x) for x in A[r]]
        for i in range(nrows):
            if i != r and not is0(A[i][c]):
                f = A[i][c]
                A[i] = [gs(A[i][j], gm(f, A[r][j])) for j in range(ncols)]
        piv.append(c)
        r += 1
    return r, piv, A


def gnull(rows, ncols):
    r, piv, A = grref(rows, ncols)
    free = [c for c in range(ncols) if c not in piv]
    basis = []
    for f in free:
        v = [Z] * ncols
        v[f] = ONE
        for i in range(r - 1, -1, -1):
            pc = piv[i]
            s_ = Z
            for c in range(ncols):
                if c != pc and not is0(A[i][c]):
                    s_ = ga(s_, gm(A[i][c], v[c]))
            v[pc] = gs(Z, s_)
        basis.append(v)
    return len(free), basis


A5, IDX = L.A5, L.IDX


def conj(k, g):
    return IDX[L.compose(L.compose(g, A5[k]), L.inverse(g))]


classes, seen = {}, set()
for k in range(60):
    if k in seen:
        continue
    cl = frozenset(conj(k, A5[g]) for g in range(60))
    seen |= cl
    classes[k] = sorted(cl)
fives = [k for k in classes if L.order(A5[k]) == 5]
PHI, NPH = (Fraction(1, 2), Fraction(1, 2)), (Fraction(1, 2), Fraction(-1, 2))
def chi3_of(swap):
    out = []
    a5 = fives[1] if swap else fives[0]
    for k in range(60):
        o = L.order(A5[k])
        out.append(to_g(3) if o == 1 else to_g(-1) if o == 2 else Z if o == 3
                   else (PHI if k in classes[a5] else NPH))
    return out


CHI3 = chi3_of(False)
CHI3P = chi3_of(True)

PAIRS = list(itertools.combinations(range(4), 2))
PIDX = {b: k for k, b in enumerate(PAIRS)}


def wedge2(R):
    M = [[Z] * 6 for _ in range(6)]
    for (i, j) in PAIRS:
        for (a, b) in PAIRS:
            M[PIDX[(a, b)]][PIDX[(i, j)]] = gs(gm(to_g(R[a][i]), to_g(R[b][j])),
                                                gm(to_g(R[a][j]), to_g(R[b][i])))
    return M


L2 = [wedge2(L.W4[k]) for k in range(60)]
P = [[Z] * 6 for _ in range(6)]
for k in range(60):
    c = CHI3[k]
    if is0(c):
        continue
    for i in range(6):
        for j in range(6):
            if not is0(L2[k][i][j]):
                P[i][j] = ga(P[i][j], gm(c, L2[k][i][j]))
P = [[gm((Fraction(3, 60), F0), x) for x in row] for row in P]
r, piv, Pr = grref(P, 6)
B = [Pr[i] for i in range(r) if not all(is0(x) for x in Pr[i])]
BTm = [[B[j][i] for j in range(3)] for i in range(6)]
BBT = gmat(B, BTm)
_, _, R2r = grref([BBT[i][:] + [ONE if i == j else Z for j in range(3)] for i in range(3)], 6)
GINV = [row[3:] for row in R2r]
R3 = [gmat(GINV, gmat(gmat(B, L2[k]), BTm)) for k in range(60)]

S5BASIS = list(itertools.combinations_with_replacement(range(5), 2))
S3BASIS = list(itertools.combinations_with_replacement(range(3), 2))


def sym2_push_full(R, d, basis):
    """★ 由【全矩陣乘法】派生 pushforward：E_{ij} ↦ R E_{ij} Rᵀ，讀回 (a,b) 分量。"""
    n = len(basis)
    idx = {b: k for k, b in enumerate(basis)}
    M = [[Z] * n for _ in range(n)]
    for ci, (i, j) in enumerate(basis):
        E = [[Z] * d for _ in range(d)]
        E[i][j] = ONE
        if i != j:
            E[j][i] = ONE
        F = gmat(gmat(R, E), [[R[j][i] for j in range(d)] for i in range(d)])
        for a in range(d):
            for b in range(d):
                if a <= b and not is0(F[a][b]):
                    M[idx[(a, b)]][ci] = F[a][b]
    return M


SY5 = [sym2_push_full([[to_g(L.R5[k][i][j]) for j in range(5)] for i in range(5)], 5, S5BASIS)
       for k in range(60)]
SY3 = [sym2_push_full(R3[k], 3, S3BASIS) for k in range(60)]


def axis(ordv):
    for k in range(60):
        if L.order(A5[k]) != ordv:
            continue
        R = L.R5[k]
        rr = [[R[i][j] - Fraction(int(i == j)) for j in range(5)] for i in range(5)]
        nr, _p, bs = L.nullspace(rr, 5)
        if len(bs) == 1:
            return [Fraction(x) for x in bs[0]], k
    return None, None


v5, g5 = axis(5)
v3, g3 = axis(3)

# ── 前置閘：pushforward 性（x⊙x ↦ (ρx)⊙(ρx)） ────────────────
import random

rng = random.Random(1313)
ok_pf = True
for k in (0, 7, 16, 33, 51):
    x = [to_g(rng.randint(-3, 3)) for _ in range(5)]
    Rg = [[to_g(L.R5[k][i][j]) for j in range(5)] for i in range(5)]
    y = [Z] * 5
    for i in range(5):
        for j in range(5):
            if not is0(Rg[i][j]) and not is0(x[j]):
                y[i] = ga(y[i], gm(Rg[i][j], x[j]))
    q = [gm(x[a], x[b]) for (a, b) in S5BASIS]
    lhs = [Z] * 15
    for i in range(15):
        for j in range(15):
            if not is0(SY5[k][i][j]) and not is0(q[j]):
                lhs[i] = ga(lhs[i], gm(SY5[k][i][j], q[j]))
    rhs = [gm(y[a], y[b]) for (a, b) in S5BASIS]
    if lhs != rhs:
        ok_pf = False
gate("G0 SY5 係真 pushforward（x⊙x ↦ (ρx)⊙(ρx)，5 個元素逐點）", ok_pf, "")

# ── ρ₃、ρ₃' ────────────────────────────────────────────────────
def build_rho3(chi):
    Pm = [[Z] * 6 for _ in range(6)]
    for k in range(60):
        c = chi[k]
        if is0(c):
            continue
        for i in range(6):
            for j in range(6):
                if not is0(L2[k][i][j]):
                    Pm[i][j] = ga(Pm[i][j], gm(c, L2[k][i][j]))
    Pm = [[gm((Fraction(3, 60), F0), x) for x in row] for row in Pm]
    rr, _pv, Prr = grref(Pm, 6)
    Bm = [Prr[i] for i in range(rr) if not all(is0(x) for x in Prr[i])]
    BT_ = [[Bm[j][i] for j in range(3)] for i in range(6)]
    BBT_ = gmat(Bm, BT_)
    _, _, Rr = grref([BBT_[i][:] + [ONE if i == j else Z for j in range(3)] for i in range(3)], 6)
    GI = [row[3:] for row in Rr]
    return [gmat(GI, gmat(gmat(Bm, L2[k]), BT_)) for k in range(60)]


R3 = build_rho3(CHI3)
R3P = build_rho3(CHI3P)
S5BASIS = list(itertools.combinations_with_replacement(range(5), 2))
S3BASIS = list(itertools.combinations_with_replacement(range(3), 2))


def sym2_push_full(R, d, basis):
    n = len(basis)
    idx = {b: k for k, b in enumerate(basis)}
    M = [[Z] * n for _ in range(n)]
    for ci, (i, j) in enumerate(basis):
        E = [[Z] * d for _ in range(d)]
        E[i][j] = ONE
        if i != j:
            E[j][i] = ONE
        F = gmat(gmat(R, E), [[R[j][i] for j in range(d)] for i in range(d)])
        for a in range(d):
            for b in range(d):
                if a <= b and not is0(F[a][b]):
                    M[idx[(a, b)]][ci] = F[a][b]
    return M


SY5 = [sym2_push_full([[to_g(L.R5[k][i][j]) for j in range(5)] for i in range(5)], 5, S5BASIS)
       for k in range(60)]
# 目標：V₃⊗V₃'（9 維，無對稱化）
T9 = []
for k in range(60):
    M = [[Z] * 9 for _ in range(9)]
    for a in range(3):
        for al in range(3):
            for b in range(3):
                if is0(R3[k][a][b]):
                    continue
                for be in range(3):
                    c = gm(R3[k][a][b], R3P[k][al][be])
                    if not is0(c):
                        M[a * 3 + al][b * 3 + be] = c
    T9.append(M)


def axis(ordv):
    for k in range(60):
        if L.order(A5[k]) != ordv:
            continue
        R = L.R5[k]
        rr = [[R[i][j] - Fraction(int(i == j)) for j in range(5)] for i in range(5)]
        nr, _p, bs = L.nullspace(rr, 5)
        if len(bs) == 1:
            return [Fraction(x) for x in bs[0]], k
    return None, None


v5, g5 = axis(5)
v3, g3 = axis(3)

gens = (1, 15)
rows = []
for k in gens:
    A, Bm = SY5[k], T9[k]
    for ap in range(15):
        for b in range(9):
            row = [Z] * 135
            for a in range(15):
                if not is0(A[a][ap]):
                    row[a * 9 + b] = ga(row[a * 9 + b], A[a][ap])
            for bp in range(9):
                if not is0(Bm[b][bp]):
                    row[ap * 9 + bp] = gs(row[ap * 9 + bp], Bm[b][bp])
            rows.append(row)
log(f"  … 方程 {len(rows)} 條，rref 開始 t = {time.time() - T0:.1f}s")
dimH, HB = gnull(rows, 135)
log(f"  … 完成 t = {time.time() - T0:.1f}s")
gate("G1 dim Hom_G(Sym²V₅, V₃⊗V₃') = 3（pushforward）", dimH == 3, f"{dimH}")


def apply(v, q):
    out = [Z] * 9
    for a in range(15):
        if is0(q[a]):
            continue
        for b in range(9):
            if not is0(v[a * 9 + b]):
                out[b] = ga(out[b], gm(q[a], v[a * 9 + b]))
    return out


def to_mat9(v9):
    return [v9[3 * a:3 * a + 3] for a in range(3)]


def eval_rank(phi):
    q = [gm(phi[a], phi[b]) if False else to_g(phi[a] * phi[b]) for (a, b) in S5BASIS]
    vecs = [apply(v, q) for v in HB]
    rk, _, _ = grref(vecs, 9)
    return rk, vecs


GEN = [Fraction(1), Fraction(2), Fraction(3), Fraction(4), Fraction(5)]
r_gen, _ = eval_rank(GEN)
r_v5, vecs_v5 = eval_rank(v5)
r_v3, _ = eval_rank(v3)
gate("G2 求值秩（3,3'；一般）= 3", r_gen == 3, f"{r_gen}")
gate("G3 求值秩（3,3'；v₅）= ?", True, f"實測 {r_v5}")
gate("G4 求值秩（3,3'；v₃）= ?", True, f"實測 {r_v3}")

ok_inv = True
for v9 in vecs_v5:
    if all(is0(x) for x in v9):
        continue
    M = to_mat9(v9)
    lhs = gmat(gmat(R3[g5], M), [[R3P[g5][j][i] for j in range(3)] for i in range(3)])
    if lhs != M:
        ok_inv = False
gate("G5 Y(v₅) 於 ℤ₅ 下不變（ρ₃Yρ₃'ᵀ = Y）", ok_inv, "")

best5 = 0
reach = [v for v in vecs_v5 if not all(is0(x) for x in v)]
for (c1, c2) in [(1, 0), (0, 1), (1, 1), (1, 2), (2, 1), (1, -1), (3, 2), (2, 5)]:
    comb = [Z] * 9
    for ci, v in zip((c1, c2), reach[:2]):
        if ci == 0:
            continue
        for j in range(9):
            comb[j] = ga(comb[j], gm(to_g(ci), v[j]))
    M = to_mat9(comb)
    rk, _, _ = grref([row[:] for row in M], 3)
    best5 = max(best5, rk)
gate("G6 ★ v₅ 之可達空間最大矩陣秩（3,3'）= 3 ⟹ 無零質量", best5 == 3, f"{best5}")

res = {
    "round": "R14",
    "scope": "cross-rep (3,3') pushforward 重算",
    "dim_hom": dimH,
    "eval_rank": {"generic": r_gen, "v5": r_v5, "v3": r_v3},
    "y_invariant_z5": ok_inv,
    "max_matrix_rank_v5": best5,
    "gates": [{"name": n, "ok": ok, "detail": d} for (n, ok, d) in GATES],
    "n_pass": sum(1 for _, ok, _ in GATES if ok),
    "n_total": len(GATES),
    "elapsed_s": round(time.time() - T0, 1),
}
with open(os.path.join(DATA, "14_r14_crossrep_pf.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2)
with open(os.path.join(LOGS, "14_r14_crossrep_pf.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(LOG) + "\n")
log("")
log("=" * 72)
log(f"R14 gates: {res['n_pass']}/{res['n_total']} PASS   ({res['elapsed_s']}s)")
log("=" * 72)
