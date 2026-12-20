#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M57 R12 — 解析上界 vs 機核之對撞（求值秩(v₅) ≤ 2 之爭）
========================================================
預註冊 docs/23_r12_prereg.md（R12-P1..P4 / D1..D4）

閘：
  T1 解析：dim{Sym²V₃}^{ℤ₅} = 2（pushforward）
  T2 同一上界於雙線性形（對偶）約定 = 2
  T3 重現 R10 系統（dim = 3）並【直接】核每條 T 之等變性
  T4 核 Y = T(φ²) 之不變性（ρYρᵀ = Y，g 固定 v₅）
  T5 重現求值秩(v₅) = 3 ⟹ 與 T1/T4 對撞 ⟹ 定位錯在哪一步
"""

import json
import os
import itertools
import random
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
            Bk = B[k]
            for j in range(p):
                if not is0(Bk[j]):
                    row[j] = ga(row[j], gm(a, Bk[j]))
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
CHI3 = []
for k in range(60):
    o = L.order(A5[k])
    CHI3.append(to_g(3) if o == 1 else to_g(-1) if o == 2 else Z if o == 3
                else (PHI if k in classes[fives[0]] else NPH))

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

# ρ₃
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
S3IDX = {b: k for k, b in enumerate(S3BASIS)}


def sym2_push(R, d):
    basis = list(itertools.combinations_with_replacement(range(d), 2))
    idx = {b: k for k, b in enumerate(basis)}
    n = len(basis)
    M = [[Z] * n for _ in range(n)]
    for ci, (i, j) in enumerate(basis):
        for a in range(d):
            for b in range(d):
                c = gm(to_g(R[a][i]), to_g(R[b][j]))
                if not is0(c):
                    key = idx[(min(a, b), max(a, b))]
                    M[key][ci] = ga(M[key][ci], c)
    return M


SY5 = [sym2_push(L.R5[k], 5) for k in range(60)]


def sym2_push_g(R, d=3):
    """GF 版 Sym² pushforward（R 之元素係 ℚ(√5)）。"""
    basis = list(itertools.combinations_with_replacement(range(d), 2))
    idx = {b: k for k, b in enumerate(basis)}
    n = len(basis)
    M = [[Z] * n for _ in range(n)]
    for ci, (i, j) in enumerate(basis):
        for a in range(d):
            for b in range(d):
                c = gm(R[a][i], R[b][j])
                if not is0(c):
                    key = idx[(min(a, b), max(a, b))]
                    M[key][ci] = ga(M[key][ci], c)
    return M


SY3 = [sym2_push_g(R3[k]) for k in range(60)]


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
log(f"  v₅ = {v5}｜g₅ = {g5}（階 {L.order(A5[g5])}）")
log(f"  v₃ = {v3}｜g₃ = {g3}（階 {L.order(A5[g3])}）")


def invdim(mat, fixed_pts=True):
    """dim{c : mat·c = c}（矩陣之 +1 特徵空間）。"""
    n = len(mat)
    rows = [[gs(mat[i][j], ONE if i == j else Z) for j in range(n)] for i in range(n)]
    k, _ = gnull(rows, n)
    return k


# ── T1/T2：ℤ₅ 之不變維數（推送 vs 對偶） ────────────────────────
h = L.R5[g5]
k5 = L.order(A5[g5])
grp5 = []
gg = IDX[(0, 1, 2, 3, 4)]
for _ in range(k5):
    grp5.append(gg)
    gg = IDX[L.compose(A5[g5], A5[gg])]


def invdim_group(mats):
    n = len(mats[0])
    rows = []
    for M in mats:
        for i in range(n):
            row = [gs(M[i][j], ONE if i == j else Z) for j in range(n)]
            rows.append(row)
    k, _ = gnull(rows, n)
    return k


inv_push = invdim_group([SY3[k] for k in grp5])
# 對偶（雙線性形）約定：Y ↦ ρ^{-ᵀ}Yρ^{-1} ⟹ Sym² 之推送用 D = (ρ^{-1})ᵀ
D3 = []
for k in range(60):
    # ρ^{-1} = ρ(g^{-1})；再轉置
    Rinv = R3[IDX[L.inverse(A5[k])]]
    D3.append([[Rinv[j][i] for j in range(3)] for i in range(3)])
SY3D = [sym2_push_g(D3[k]) for k in range(60)]
inv_dual = invdim_group([SY3D[k] for k in grp5])
gate("T1 dim{Sym²V₃}^{ℤ₅}（pushforward）= 2", inv_push == 2, f"{inv_push}")
gate("T2 dim{Sym²V₃}^{ℤ₅}（雙線性形／對偶）= 2", inv_dual == 2, f"{inv_dual}")

# ── T3：重現 R10 系統 ＋ 直接核等變性 ─────────────────────────
gens = (1, 15)
rows = []
for k in gens:
    A, Bm = SY5[k], SY3[k]
    for ap in range(15):
        for b in range(6):
            row = [Z] * 90
            for a in range(15):
                if not is0(A[a][ap]):
                    row[a * 6 + b] = ga(row[a * 6 + b], A[a][ap])
            for bp in range(6):
                if not is0(Bm[b][bp]):
                    row[ap * 6 + bp] = gs(row[ap * 6 + bp], Bm[b][bp])
            rows.append(row)
log(f"  … R10 系統 rref 開始 t = {time.time() - T0:.1f}s")
dimH, HB = gnull(rows, 90)
log(f"  … 完成 t = {time.time() - T0:.1f}s")
gate("T3a 重現 R10：dim Hom_G(Sym²V₅, Sym²V₃) = 3", dimH == 3, f"{dimH}")


def as_apply(v, x):
    """v: 90 維（T[s][t]）；x: 15 維 ⟹ 6 維。"""
    out = [Z] * 6
    for a in range(15):
        if is0(x[a]):
            continue
        for b in range(6):
            if not is0(v[a * 6 + b]):
                out[b] = ga(out[b], gm(x[a], v[a * 6 + b]))
    return out


rng = random.Random(1212)
ok_eq = True
bad = None
for v in HB:
    for k in (g0_ := gens[0], gens[1]):
        x = [to_g(rng.randint(-3, 3)) for _ in range(15)]
        Ax = [Z] * 15
        for i in range(15):
            for j in range(15):
                if not is0(SY5[k][i][j]) and not is0(x[j]):
                    Ax[i] = ga(Ax[i], gm(SY5[k][i][j], x[j]))
        lhs = as_apply(v, Ax)
        rhs = as_apply(v, x)
        Bx = [Z] * 6
        for i in range(6):
            for j in range(6):
                if not is0(SY3[k][i][j]) and not is0(rhs[j]):
                    Bx[i] = ga(Bx[i], gm(SY3[k][i][j], rhs[j]))
        if lhs != Bx:
            ok_eq = False
            if bad is None:
                bad = (k, [str(z) for z in lhs], [str(z) for z in Bx])
gate("T3b ★ 直接核：每條 T 皆等變（T(ρx) = ρ'T(x)）", ok_eq, "" if ok_eq else str(bad)[:200])

# ── T4：Y = T(φ²) 之不變性 ─────────────────────────────────────
q5 = [to_g(v5[a] * v5[b]) for (a, b) in S5BASIS]
imgs = [as_apply(v, q5) for v in HB]


def to_mat(v6):
    M = [[Z] * 3 for _ in range(3)]
    for k, (i, j) in enumerate(S3BASIS):
        M[i][j] = v6[k]
        M[j][i] = v6[k]
    return M


ok_inv = True
bad2 = None
for v6 in imgs:
    M = to_mat(v6)
    lhs = gmat(gmat(R3[g5], M), [[R3[g5][j][i] for j in range(3)] for i in range(3)])
    if lhs != M:
        ok_inv = False
        if bad2 is None:
            bad2 = str(M)
gate("T4 ★ Y(v₅²) 於 ℤ₅ 下不變（ρYρᵀ = Y）", ok_inv, "" if ok_inv else str(bad2)[:160])

rk, _, _ = grref(imgs, 6)
gate("T5 重現求值秩(v₅) = 3（與 T1/T4 對撞）", rk == 3, f"{rk}")

res = {
    "round": "R12",
    "scope": "解析上界 vs 機核對撞",
    "inv_dim_z5_push": inv_push,
    "inv_dim_z5_dual": inv_dual,
    "dim_hom": dimH,
    "T_equivariant": ok_eq,
    "Y_v5_invariant": ok_inv,
    "eval_rank_v5": rk,
    "gates": [{"name": n, "ok": ok, "detail": d} for (n, ok, d) in GATES],
    "n_pass": sum(1 for _, ok, _ in GATES if ok),
    "n_total": len(GATES),
    "elapsed_s": round(time.time() - T0, 1),
}
with open(os.path.join(DATA, "12_r12_convention.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2)
with open(os.path.join(LOGS, "12_r12_convention.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(LOG) + "\n")
log("")
log("=" * 72)
log(f"R12 gates: {res['n_pass']}/{res['n_total']} PASS   ({res['elapsed_s']}s)")
log("=" * 72)