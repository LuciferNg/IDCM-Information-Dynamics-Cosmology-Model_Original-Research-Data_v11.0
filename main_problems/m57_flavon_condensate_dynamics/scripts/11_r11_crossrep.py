#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M57 R11 — 殘留 R5 餘：cross-rep 通道（3⊗3'；4⊗5 只算維數）
============================================================
預註冊 docs/21_r11_prereg.md（R11-P1..P5 / D1..D3）

閘：
  P1  ρ₃'：tr = χ₃' 60/60、同態、不可約、⟨χ₃,χ₃'⟩ = 0
  P2  dim (3⊗3'⊗Sym²V₅)^G = 3（特徵標 ＋ 顯式等變方程互核）
  P3  dim (4⊗5⊗Sym²V₅)^G = 3（特徵標）
  P4  ★ 求值秩（3,3' 通道）：v₅／v₃／一般 = 3（預言）
  P5  cross-rep 之紋理非對稱（預言）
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
    out = [[Z] * p for _ in range(n)]
    for i in range(n):
        Ai, row = A[i], [Z] * p
        for k in range(m):
            a = Ai[k]
            if is0(a):
                continue
            Bk = B[k]
            for j in range(p):
                b = Bk[j]
                if not is0(b):
                    row[j] = ga(row[j], gm(a, b))
        out[i] = row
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


# ── A₅、χ₃、χ₃' ─────────────────────────────────────────────────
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
CHI3, CHI3P = [], []
for swap in (False, True):
    a5, b5 = (fives[1], fives[0]) if swap else (fives[0], fives[1])
    c = []
    for k in range(60):
        o = L.order(A5[k])
        c.append(to_g(3) if o == 1 else to_g(-1) if o == 2 else Z if o == 3
                 else (PHI if k in classes[a5] else NPH))
    (CHI3P if swap else CHI3).extend(c)


def inner_g(x, y):
    s_ = Z
    for k in range(60):
        s_ = ga(s_, gm(x[k], y[k]))
    return (s_[0] / 60, s_[1] / 60)


# ── Λ²W₄、ρ₃、ρ₃' ───────────────────────────────────────────────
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


def build_rho3(chi):
    P = [[Z] * 6 for _ in range(6)]
    for k in range(60):
        c = chi[k]
        if is0(c):
            continue
        for i in range(6):
            for j in range(6):
                if not is0(L2[k][i][j]):
                    P[i][j] = ga(P[i][j], gm(c, L2[k][i][j]))
    P = [[gm((Fraction(3, 60), F0), x) for x in row] for row in P]
    r, piv, Pr = grref(P, 6)
    B = [Pr[i] for i in range(r) if not all(is0(x) for x in Pr[i])]
    if len(B) != 3:
        return None, None
    BTm = [[B[j][i] for j in range(3)] for i in range(6)]
    BBT = gmat(B, BTm)
    _, _, R2r = grref([BBT[i][:] + [ONE if i == j else Z for j in range(3)] for i in range(3)], 6)
    GINV = [row[3:] for row in R2r]
    mats = [gmat(GINV, gmat(gmat(B, L2[k]), BTm)) for k in range(60)]
    return mats, B


R3, B3 = build_rho3(CHI3)
R3P, B3P = build_rho3(CHI3P)


def trace_ok(mats, chi):
    return all(ga(ga(mats[k][0][0], mats[k][1][1]), mats[k][2][2]) == chi[k] for k in range(60))


def hom_ok(mats):
    for g in range(60):
        for h in range(60):
            if gmat(mats[g], mats[h]) != mats[IDX[L.compose(A5[g], A5[h])]]:
                return False
    return True


def commutant_dim(mats, d):
    gens = (1, 15)
    rows = []
    for k in gens:
        for i in range(d):
            for j in range(d):
                row = [Z] * (d * d)
                for a in range(d):
                    row[a * d + j] = ga(row[a * d + j], mats[k][a][i])
                for b in range(d):
                    row[i * d + b] = gs(row[i * d + b], mats[k][j][b])
                rows.append(row)
    n, _ = gnull(rows, d * d)
    return n


gate("P1a ρ₃、ρ₃' 建成（各 3 維）", R3 is not None and R3P is not None, "")
gate("P1b tr ρ₃ = χ₃（60/60）", trace_ok(R3, CHI3), "")
gate("P1c tr ρ₃' = χ₃'（60/60）", trace_ok(R3P, CHI3P), "")
gate("P1d 兩者皆同態", hom_ok(R3) and hom_ok(R3P), "")
gate("P1e 兩者皆不可約（commutant = 1）",
     commutant_dim(R3, 3) == 1 and commutant_dim(R3P, 3) == 1, "")
gate("P1f ⟨χ₃,χ₃'⟩ = 0（互不相同之 irrep）", inner_g(CHI3, CHI3P) == Z,
     str(inner_g(CHI3, CHI3P)))

# ── Sym²V₅（pushforward）與特徵標 ────────────────────────────────
S5BASIS = list(itertools.combinations_with_replacement(range(5), 2))
S5IDX = {b: k for k, b in enumerate(S5BASIS)}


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
                    M[idx[(min(a, b), max(a, b))]][ci] = ga(M[idx[(min(a, b), max(a, b))]][ci], c)
    return M


SY5 = [sym2_push(L.R5[k], 5) for k in range(60)]
chi5 = [to_g(int(c)) for c in L.chi5]
chi4g = [to_g(int(L.trace(L.W4[k]))) for k in range(60)]
chi1 = [to_g(1)] * 60


def chi_sym2(chi):
    out = []
    for k in range(60):
        g2 = IDX[L.compose(A5[k], A5[k])]
        a, b = chi[k], chi[g2]
        # χ(g)² + χ(g²) 之 ℚ(√5) 計算，除 2
        sq = gm(a, a)
        s_ = ga(sq, b)
        out.append((s_[0] / 2, s_[1] / 2))
    return out


SY5CH = chi_sym2(chi5)

# ── 通道 (3,3')：顯式等變方程（135 未知數） ────────────────────
# 目標模 V₃⊗V₃'（9 維，索引 (a, α) = a*3+α）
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

# 特徵標預報 dim = mult(1)
chi_T9 = []
for k in range(60):
    s_ = Z
    for i in range(9):
        s_ = ga(s_, T9[k][i][i])
    chi_T9.append(s_)
chi_1v5 = [ga(ga(gm(chi4g[k], chi5[k]), Z), Z) for k in range(60)]  # placeholder
# 直接：dim (V₃⊗V₃'⊗Sym²V₅)^G = (1/60)Σ χ_T9(g)·χ_{Sym²5}(g)
s_ = Z
for k in range(60):
    s_ = ga(s_, gm(chi_T9[k], SY5CH[k]))
dim_pred_33p = (s_[0] / 60, s_[1] / 60)
gate("P2a dim (3⊗3'⊗Sym²V₅)^G = 3（特徵標）", dim_pred_33p == to_g(3), str(dim_pred_33p))

# 4⊗5 之維數（只特徵標）
chi_T45 = [gm(chi4g[k], chi5[k]) for k in range(60)]
s_ = Z
for k in range(60):
    s_ = ga(s_, gm(chi_T45[k], SY5CH[k]))
dim_pred_45 = (s_[0] / 60, s_[1] / 60)
gate("P3 dim (4⊗5⊗Sym²V₅)^G = 3（特徵標）", dim_pred_45 == to_g(3), str(dim_pred_45))

log(f"  … 建 (3,3') 等變方程（135 未知數）t = {time.time() - T0:.1f}s")
gens = (1, 15)
rows = []
for k in gens:
    A, B9 = SY5[k], T9[k]
    for ap in range(15):
        for b in range(9):
            row = [Z] * 135
            for a in range(15):
                c = A[a][ap]
                if not is0(c):
                    row[a * 9 + b] = ga(row[a * 9 + b], c)
            for bp in range(9):
                c = B9[b][bp]
                if not is0(c):
                    row[ap * 9 + bp] = gs(row[ap * 9 + bp], c)
            rows.append(row)
log(f"  … 方程 {len(rows)} 條，rref 開始 t = {time.time() - T0:.1f}s")
dimH, HB = gnull(rows, 135)
log(f"  … rref 完成 t = {time.time() - T0:.1f}s")
gate("P2b 顯式等變方程之解維數 = 3（與特徵標互核）", dimH == 3, f"{dimH}")


def apply_T(v, q):
    out = [Z] * 9
    for a in range(15):
        if is0(q[a]):
            continue
        for b in range(9):
            c = v[a * 9 + b]
            if not is0(c):
                out[b] = ga(out[b], gm(q[a], c))
    return out


def axis(ordv):
    for k in range(60):
        if L.order(A5[k]) != ordv:
            continue
        R = L.R5[k]
        rr = [[R[i][j] - Fraction(int(i == j)) for j in range(5)] for i in range(5)]
        nr, _p, bs = L.nullspace(rr, 5)
        if len(bs) == 1:
            return [Fraction(x) for x in bs[0]]
    return None


v5, v3 = axis(5), axis(3)
GENERIC = [Fraction(1), Fraction(2), Fraction(3), Fraction(4), Fraction(5)]


def eval_rank(phi):
    q = [to_g(phi[a] * phi[b]) for (a, b) in S5BASIS]
    vecs = [apply_T(v, q) for v in HB]
    rk, _, _ = grref(vecs, 9)
    return rk, vecs


def mat_rank(vec9):
    M = [vec9[3 * a:3 * a + 3] for a in range(3)]
    rk, _, _ = grref([row[:] for row in M], 3)
    return rk


r_gen, _ = eval_rank(GENERIC)
r_v5, vecs_v5 = eval_rank(v5)
r_v3, _ = eval_rank(v3)
gate("P4a 求值秩（3,3'；一般）= 3", r_gen == 3, f"{r_gen}")
gate("P4b ★ 求值秩（3,3'；v₅）= 3（預言：若為 2 則 M50 R40 A1 即此通道）", r_v5 == 3, f"{r_v5}")
gate("P4c 求值秩（3,3'；v₃）= 3", r_v3 == 3, f"{r_v3}")

# P5：cross-rep 之紋理是否對稱
sym_ok = True
for v in HB:
    M = [v[3 * a:3 * a + 3] for a in range(3)]
    if any(M[i][j] != M[j][i] for i in range(3) for j in range(3)):
        sym_ok = False
gate("P5 cross-rep 之紋理【非】對稱（Y 係一般 3×3）", not sym_ok, f"全對稱={sym_ok}")

best = 0
for (c1, c2, c3) in [(1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 1, 0), (1, 0, 1), (1, 1, 1), (2, 3, 5)]:
    comb = [Z] * 9
    for ci, v in zip((c1, c2, c3), HB):
        if ci == 0:
            continue
        for j in range(9):
            comb[j] = ga(comb[j], gm(to_g(ci), v[j]))
    best = max(best, mat_rank(comb))
gate("P4d 一般元素矩陣秩（3,3'）= 3（→ 無零質量夸克）", best == 3, f"max = {best}")

res = {
    "round": "R11",
    "scope": "R5 餘：cross-rep (3⊗3') 顯式；(4⊗5) 只維數",
    "dim_33p_char": str(dim_pred_33p),
    "dim_33p_explicit": dimH,
    "dim_45_char": str(dim_pred_45),
    "eval_rank_33p": {"generic": r_gen, "v5": r_v5, "v3": r_v3},
    "cross_rep_symmetric": sym_ok,
    "max_matrix_rank_33p": best,
    "gates": [{"name": n, "ok": ok, "detail": d} for (n, ok, d) in GATES],
    "n_pass": sum(1 for _, ok, _ in GATES if ok),
    "n_total": len(GATES),
    "elapsed_s": round(time.time() - T0, 1),
}
with open(os.path.join(DATA, "11_r11_crossrep.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2)
with open(os.path.join(LOGS, "11_r11_crossrep.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(LOG) + "\n")
log("")
log("=" * 72)
log(f"R11 gates: {res['n_pass']}/{res['n_total']} PASS   ({res['elapsed_s']}s)")
log("=" * 72)