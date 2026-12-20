#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M57 R20 — AK1 發還（basis-free 秩）＋ M50 矩陣對照
=====================================================
預註冊 docs/35_r20_prereg.md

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

# ══ T1：與 M50 矩陣對照 ＋ 求表象交纏子 S（Fraction 精確） ══════
M3 = [[Fraction(x) for x in row] for row in
      [[0, 0, 0, 1, -1], [0, 0, 0, 0, -1], [1, 0, 0, 0, -1], [0, 0, 1, 0, -1], [0, 1, 0, 0, -1]]]
M5 = [[Fraction(x) for x in row] for row in
      [[0, 1, 0, 0, 0], [0, 0, 0, 1, 0], [1, 0, 0, 0, 0], [0, 0, 0, 0, 1], [0, 0, 1, 0, 0]]]
P3p, P5p = (4, 1, 0, 3, 2), (3, 2, 4, 1, 0)
k3, k5 = IDX[P3p], IDX[P5p]
log(f"  M50 g₃ ↔ 本 O A5[{k3}]｜g₅ ↔ A5[{k5}]")
R3o = [[Fraction(L.R5[k3][i][j]) for j in range(5)] for i in range(5)]
R5o = [[Fraction(L.R5[k5][i][j]) for j in range(5)] for i in range(5)]


def fmat(A, B):
    n, m, p = len(A), len(B), len(B[0])
    return [[sum(A[i][tt] * B[tt][j] for tt in range(m)) for j in range(p)] for i in range(n)]


# 解 S：S·R = M·S（兩個生成元）⟹ 25 未知數、50 方程
def eqs_for(R, M):
    rows = []
    for i in range(5):
        for j in range(5):
            row = [Fraction(0)] * 25
            for tt in range(5):          # (S R)[i][j] = Σ_t S[i][t] R[t][j]
                row[i * 5 + tt] += R[tt][j]
            for tt in range(5):          # (M S)[i][j] = Σ_t M[i][t] S[t][j]
                row[tt * 5 + j] -= M[i][tt]
            rows.append(row)
    return rows


rows = eqs_for(R3o, M3) + eqs_for(R5o, M5)
r_, piv_, Bs_ = L.nullspace(rows, 25)
log(f"  交纏子方程之零空間維數 = {len(Bs_)}")
gate("T1a 存在非零交纏子（兩表象等價）", len(Bs_) >= 1, f"dim = {len(Bs_)}")
Sv = Bs_[0]
# 歸一化：以首個非零分量為 1
sc = next(x for x in Sv if x != 0)
Sv = [x / sc for x in Sv]
S = [[Sv[i * 5 + j] for j in range(5)] for i in range(5)]
detS = None
# 以 L.rref 求行列式是否非零（用高斯消元之 pivot 數）
A_ = [row[:] for row in S]
rr, pv, _ = L.rref(A_, 5)
gate("T1b S 可逆（rank 5）", rr == 5, f"rank = {rr}")
log(f"  S = ")
for row in S:
    log("    " + " ".join(str(x) for x in row))

# 逐 60 元素核：S ρ(g) S⁻¹ = M(g)（M(g) 由生成元乘出）
n_, _, BS = L.nullspace([[S[i][j] - Fraction(int(i == j)) for j in range(5)] for i in range(5)], 5)
# S⁻¹
G = [S[i][:] + [Fraction(int(i == j)) for j in range(5)] for i in range(5)]
_, _, Gr = L.rref(G, 10)
Sinv = [row[5:] for row in Gr]
# BFS 由 k3,k5 之字（用置換生成樹）
from collections import deque
E = IDX[(0, 1, 2, 3, 4)]
word = {E: []}
dq = deque([E])
while dq:
    g = dq.popleft()
    for gen in (k3, k5):
        gh = IDX[L.compose(A5[gen], A5[g])]
        if gh not in word:
            word[gh] = word[g] + [gen]
            dq.append(gh)
gate("T1c BFS 由 g₃,g₅ 生成全 60", len(word) == 60, f"{len(word)}")


def Mrep(k):
    M = [[Fraction(int(i == j)) for j in range(5)] for i in range(5)]
    for gen in word[k]:
        Mg = M3 if gen == k3 else M5
        M = fmat(Mg, M)
    return M


ok_all = all(fmat(fmat(S, [[Fraction(L.R5[k][i][j]) for j in range(5)] for i in range(5)]), Sinv) == Mrep(k)
             for k in range(60))
gate("T1d ★ S ρ₅(g) S⁻¹ = M50 之 R5(g)（全 60 元素逐 entry）", ok_all, "")

# 軸之對照
def fixv(Rm):
    rr_ = [[Rm[i][j] - Fraction(int(i == j)) for j in range(5)] for i in range(5)]
    n2, _p2, bs2 = L.nullspace(rr_, 5)
    return bs2[0] if len(bs2) == 1 else None


vf_mine = fixv(R3o)
vf_M50 = [Fraction(1), Fraction(0), Fraction(1), Fraction(1), Fraction(0)]
Svf = [sum(S[i][j] * vf_mine[j] for j in range(5)) for i in range(5)]


def prop(u, v):
    sc_ = None
    for i in range(5):
        if v[i] != 0:
            c = u[i] / v[i]
            if sc_ is None:
                sc_ = c
            elif c != sc_:
                return None
    return sc_


log(f"  本 O 之 fix 向量 = {[str(x) for x in vf_mine]}")
log(f"  S·(本 O fix)     = {[str(x) for x in Svf]}")
log(f"  M50 之 v_r       = {[str(x) for x in vf_M50]}")
sc_axis = prop(Svf, vf_M50)
gate("T1e ★ S 把本 O 之 fix 向量送到 M50 之 v_r（成比例）", sc_axis is not None,
     f"比例 = {sc_axis}")

# ══ T2：basis-free —— 在 M50 之基下重算同一秩 ════════════════
R5m = [Mrep(k) for k in range(60)]
SY5m = [sym2_push_full([[to_g(R5m[k][i][j]) for j in range(5)] for i in range(5)], 5, S5BASIS)
        for k in range(60)]
SY3o = [sym2_push_full(R3[k], 3, S3BASIS) for k in range(60)]
gens = (k3, k5)   # 由 T1c 證實可生成全 60
rows = []
for k in gens:
    A, Bm = SY5m[k], SY3o[k]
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
log(f"  … M50 基系統 rref 開始 t = {time.time() - T0:.1f}s")
dimHm, HBm = gnull(rows, 90)
log(f"  … 完成 t = {time.time() - T0:.1f}s")
gate("T2a dim Hom 於 M50 基下仍 = 3", dimHm == 3, f"{dimHm}")


def eval_rank_in(HBx, phi):
    q = [to_g(phi[a] * phi[b]) for (a, b) in S5BASIS]
    vecs = []
    for v in HBx:
        out = [Z] * 6
        for a in range(15):
            if is0(q[a]):
                continue
            for b in range(6):
                c = v[a * 6 + b]
                if not is0(c):
                    out[b] = ga(out[b], gm(q[a], c))
        vecs.append(out)
    rk, _, _ = grref(vecs, 6)
    return rk


r_M50basis = eval_rank_in(HBm, vf_M50)
r_M50basis_dual = eval_rank_in(HBm, [sum(L.MAT_ETA[i][j] * vf_M50[j] for j in range(5)) for i in range(5)])
log(f"  M50 基、v_r 之秩 = {r_M50basis}｜MF·v_r 之秩 = {r_M50basis_dual}")
gate("T2b ★ basis-free：M50 基下、其 v_r 之秩 = 2（與本 O 基一致）", r_M50basis == 2,
     f"{r_M50basis}")
gate("T2c 同基下 MF 對偶射線之秩 = 3", r_M50basis_dual == 3, f"{r_M50basis_dual}")

res = {"round": "R20", "scope": "AK1 basis-free 秩 ＋ M50 矩陣對照（交纏子 S）",
       "S": [[str(x) for x in row] for row in S],
       "case": "c（不同基；由 S 連接）",
       "S_maps_fix_to_vr": str(sc_axis),
       "rank_M50basis_vr": r_M50basis, "rank_M50basis_dual": r_M50basis_dual,
       "dim_hom_M50basis": dimHm,
       "gates": [{"name": n, "ok": ok, "detail": d} for (n, ok, d) in GATES],
       "n_pass": sum(1 for _, ok, _ in GATES if ok), "n_total": len(GATES),
       "elapsed_s": round(time.time() - T0, 1)}
with open(os.path.join(DATA, "20_r20_ak1_basis_free.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2)
with open(os.path.join(LOGS, "20_r20_ak1_basis_free.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(LOG) + "\n")
print()
print("=" * 72)
print(f"R20 gates: {res['n_pass']}/{res['n_total']} PASS   ({res['elapsed_s']}s)")
print("=" * 72)
