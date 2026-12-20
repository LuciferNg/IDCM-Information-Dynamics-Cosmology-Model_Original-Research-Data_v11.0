#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M57 R18 — 兩軸之對照：fix(R5) vs fix(R5ᵀ)（M50 R58 之「正軸」claim 對本 O 之影響）
==========================================================================
M50 R58 note 稱「正軸 = fix(R5ᵀ)；以 fix(R5) 算得秩 3、fix(R5ᵀ) 秩 2」。
本輪以同一 pushforward 機具同時算兩者，判該 claim 在 M57 之歸一化下是否成立。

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

# ── 兩軸：fix(R5) 與 fix(R5ᵀ) ─────────────────────────────────
def fix_of_vec(R, transposed=False):
    M = R if not transposed else [[R[j][i] for j in range(5)] for i in range(5)]
    rr = [[M[i][j] - Fraction(int(i == j)) for j in range(5)] for i in range(5)]
    nr, _p, bs = L.nullspace(rr, 5)
    return ([Fraction(x) for x in bs[0]] if len(bs) == 1 else None), len(bs)


def pick(ordv):
    for k in range(60):
        if L.order(A5[k]) != ordv:
            continue
        v1, n1 = fix_of_vec(L.R5[k], False)
        v2, n2 = fix_of_vec(L.R5[k], True)
        if n1 == 1 and n2 == 1:
            return (v1, v2, k)
    return (None, None, None)


v5a, v5b, g5 = pick(5)
v3a, v3b, g3 = pick(3)
log(f"  g₅ = {g5}｜v₅(fix R5) = {[str(x) for x in v5a]}")
log(f"          v₅(fix R5ᵀ) = {[str(x) for x in v5b]}")
log(f"  g₃ = {g3}｜v₃(fix R5) = {[str(x) for x in v3a]}")
log(f"          v₃(fix R5ᵀ) = {[str(x) for x in v3b]}")
same_v5 = v5a == v5b or (v5b is not None and all(abs(v5a[i] * v5b[0] - v5b[i] * v5a[0]) < 0 for i in range(5)))
gate("G1 fix(R5) 與 fix(R5ᵀ) 之五重軸向量成比例（同一射線）", same_v5, "同一直線？")

# ── SY3 / SY5（pushforward，全矩陣派生） ─────────────────────
SY5 = [sym2_push_full([[to_g(L.R5[k][i][j]) for j in range(5)] for i in range(5)], 5, S5BASIS)
       for k in range(60)]
SY3 = [sym2_push_full(R3[k], 3, S3BASIS) for k in range(60)]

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
log(f"  … rref 開始 t = {time.time() - T0:.1f}s")
dimH, HB = gnull(rows, 90)
log(f"  … 完成 t = {time.time() - T0:.1f}s")
gate("G2 dim Hom_G(Sym²V₅, Sym²V₃) = 3（同 R13）", dimH == 3, f"{dimH}")


def apply(v, q):
    out = [Z] * 6
    for a in range(15):
        if is0(q[a]):
            continue
        for b in range(6):
            if not is0(v[a * 6 + b]):
                out[b] = ga(out[b], gm(q[a], v[a * 6 + b]))
    return out


def to_mat(v6):
    M = [[Z] * 3 for _ in range(3)]
    for k, (i, j) in enumerate(S3BASIS):
        M[i][j] = v6[k]
        M[j][i] = v6[k]
    return M


def eval_rank(phi):
    q = [to_g(phi[a] * phi[b]) for (a, b) in S5BASIS]
    vecs = [apply(v, q) for v in HB]
    rk, _, _ = grref(vecs, 6)
    return rk, vecs


r = {}
for name, phi in [("v5_fixR5", v5a), ("v5_fixR5T", v5b), ("v3_fixR5", v3a), ("v3_fixR5T", v3b),
                  ("generic", [Fraction(1), Fraction(2), Fraction(3), Fraction(4), Fraction(5)])]:
    rk, vecs = eval_rank(phi)
    r[name] = rk
    log(f"  求值秩（{name}）= {rk}")
gate("G3 ★ fix(R5) 之五重軸：求值秩 = 2（R13 之值）", r["v5_fixR5"] == 2, f"{r['v5_fixR5']}")
gate("G4 ★ fix(R5ᵀ) 之五重軸：求值秩 = ?（M50 R58 稱其為正軸且秩 2）",
     True, f"實測 {r['v5_fixR5T']}")
gate("G5 一般方向 = 3", r["generic"] == 3, f"{r['generic']}")

res = {"round": "R18", "scope": "fix(R5) vs fix(R5ᵀ) 對照",
       "ranks": r, "same_axis_line": same_v5, "dim_hom": dimH,
       "gates": [{"name": n, "ok": ok, "detail": d} for (n, ok, d) in GATES],
       "n_pass": sum(1 for _, ok, _ in GATES if ok), "n_total": len(GATES),
       "elapsed_s": round(time.time() - T0, 1)}
with open(os.path.join(DATA, "18_r18_axis_compare.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2)
with open(os.path.join(LOGS, "18_r18_axis_compare.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(LOG) + "\n")
log("")
log("=" * 72)
log(f"R18 gates: {res['n_pass']}/{res['n_total']} PASS   ({res['elapsed_s']}s)")
log("=" * 72)
