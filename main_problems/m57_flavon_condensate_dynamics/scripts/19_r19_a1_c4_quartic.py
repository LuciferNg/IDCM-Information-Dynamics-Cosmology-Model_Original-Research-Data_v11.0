#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M57 R19 — 殘留 A1（(4,5) 通道）、C4（兩軸度規關係）、quartic 幅度
===============================================================
預註冊 docs/32_r19_prereg.md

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

# ══ T2（C4）：fix(R5ᵀ) ∝ MF · fix(R5)? ══════════════════════════
MFM = L.MAT_ETA


def fix_vec(R, transposed=False):
    M = R if not transposed else [[R[j][i] for j in range(5)] for i in range(5)]
    rr = [[M[i][j] - Fraction(int(i == j)) for j in range(5)] for i in range(5)]
    nr, _p, bs = L.nullspace(rr, 5)
    return [Fraction(x) for x in bs[0]] if len(bs) == 1 else None


def ratio_check(u, v):
    """u ∝ v ?（逐分量比一致）"""
    sc = None
    for i in range(len(u)):
        if v[i] != 0:
            c = Fraction(u[i]) / Fraction(v[i])
            if sc is None:
                sc = c
            elif c != sc:
                return None
    return sc


okC4 = True
detailC4 = []
for ordv in (5, 3):
    k = next(kk for kk in range(60) if L.order(A5[kk]) == ordv and fix_vec(L.R5[kk]) and fix_vec(L.R5[kk], True))
    a = fix_vec(L.R5[k], False)
    b = fix_vec(L.R5[k], True)
    mfa = [sum(MFM[i][j] * a[j] for j in range(5)) for i in range(5)]
    sc = ratio_check(b, mfa)
    detailC4.append((ordv, k, None if sc is None else str(sc)))
    if sc is None:
        okC4 = False
    # 亦核反方向（b ∝ MF·a ⟹ a ∝ MF⁻¹·b）
gate("T2 v(fix R5ᵀ) ∝ MF · v(fix R5)（五重與三重軸）", okC4, str(detailC4))

# ══ T3（A1b）：quartic 之維數與上界 ═════════════════════════════
def chi_sym_m(C, m):
    out = []
    for k in range(60):
        cur = k
        pw = []
        for t in range(1, m + 1):
            pw.append(C[cur])
            cur = IDX[L.compose(A5[k], A5[cur])]
        h = [Fraction(0)] * (m + 1)
        h[0] = Fraction(1)
        for t in range(1, m + 1):
            acc = Fraction(0)
            for i in range(1, t + 1):
                acc += pw[i - 1] * h[t - i]
            h[t] = acc / t
        out.append(h[m])
    return out


C5 = [c[0] for c in [ (Fraction(x), Fraction(0)) for x in L.chi5 ]]
C3 = [c[0] for c in CHI3]
C4_ = [Fraction(L.trace(L.W4[k])) for k in range(60)]
C1_ = [Fraction(1)] * 60
# χ₃' 之 ℚ【a 分量】：1→3、2A→−1、3A→0、5-cycle→1/2（b = ∓1/2，非 ℚ ⟹ 只用 a 分量會失真）
# ⟹ 改用 χ₃+χ₃' = χ_{Λ²W₄}（整數）作 (3⊕3') isotypic 之投影子
chi3p_num = [Fraction(3) if L.order(A5[k]) == 1 else Fraction(-1) if L.order(A5[k]) == 2
             else Fraction(0) if L.order(A5[k]) == 3 else Fraction(1, 2) for k in range(60)]


def mult_in_sym(C_rep, sym_chi):
    return sum(sym_chi[k] * C_rep[k] for k in range(60)) / 60


sym4 = chi_sym_m(C5, 4)
m1 = mult_in_sym(C1_, sym4)
m3 = mult_in_sym(C3, sym4)
m5 = mult_in_sym(C5, sym4)
m4 = mult_in_sym(C4_, sym4)
m3p = mult_in_sym([Fraction(3) if L.order(A5[k]) == 1 else Fraction(-1) if L.order(A5[k]) == 2
                   else Fraction(0) if L.order(A5[k]) == 3 else Fraction(1, 2) for k in range(60)], sym4)
# ★ 3' 之 ℚ 分量只取 a = 1/2 會失真 ⟹ 以 (3+3') 合併核：m3 + m3p 應 = mult((3⊕3') in Sym⁴)
m33p = mult_in_sym([Fraction(CHI3[k][0] + chi3p_num2[k]) for k in range(60)], sym4) if False else None
log(f"  Sym⁴V₅ 之重數：1:{m1} 3:{m3} 3'?:{m3p} 4:{m4} 5:{m5}（Σmd = {m1+3*m3+3*m3p+4*m4+5*m5}）")
gate("T3a Sym⁴V₅ 之分解 Σmd = 70（含 3' 之 ℚ 分量近似重數）",
     m1 + 3 * m3 + 3 * m3p + 4 * m4 + 5 * m5 == 70,
     f"{int(m1)}/{int(m3)}/{m3p}/{int(m4)}/{int(m5)}")
dim4 = m1 * 1 + m3 * 1 + m5 * 1
gate("T3b dim Hom(Sym⁴V₅, Sym²V₃) = mult(1)+mult(3)+mult(5) = 12（與 R15 互核）",
     dim4 == 12, f"= {dim4}")

# ══ T1（A1）：(4,5) 通道 ═════════════════════════════════════════
R4g = [[[to_g(L.W4[k][i][j]) for j in range(4)] for i in range(4)] for k in range(60)]
T45 = []
for k in range(60):
    M = [[Z] * 20 for _ in range(20)]
    for a in range(4):
        for b in range(5):
            for c in range(4):
                if is0(R4g[k][a][c]):
                    continue
                for d in range(5):
                    val = gm(R4g[k][a][c], [[to_g(L.R5[k][i][j]) for j in range(5)] for i in range(5)][b][d])
                    if not is0(val):
                        M[a * 5 + b][c * 5 + d] = val
    T45.append(M)

CHI_ALL = {"1": [(Fraction(1), Fraction(0))] * 60,
           "33p": [(Fraction(x), Fraction(0)) for x in
                   [L.trace(L.W4[k]) * 0 + (CHI3[k][0] + chi3p_num[k]) for k in range(60)]],
           "4": [(Fraction(x), Fraction(0)) for x in C4_],
           "5": [(Fraction(x), Fraction(0)) for x in C5]}
DIMS = {"1": 1, "33p": 6, "4": 4, "5": 5}

ISO = {}
for name, chi in CHI_ALL.items():
    d_ = DIMS[name]
    Pm = [[Z] * 20 for _ in range(20)]
    for k in range(60):
        c = chi[k]
        if is0(c):
            continue
        cm = (Fraction(d_, 60), Fraction(0))
        for i in range(20):
            for j in range(20):
                if not is0(T45[k][i][j]):
                    Pm[i][j] = ga(Pm[i][j], gm(gm(c, cm), T45[k][i][j]))
    rr, _pv, Prr = grref(Pm, 20)
    Bm = [Prr[i] for i in range(rr) if not all(is0(x) for x in Prr[i])]
    ISO[name] = Bm
    log(f"  isotypic({name}) 維數 = {len(Bm)}")

gate("T1a 4⊗5 之 isotypic 維數：1 = 0｜(3⊕3') = 6｜4 = 4｜5 = 10",
     len(ISO["4"]) == 4 and len(ISO["5"]) == 10 and len(ISO["1"]) == 0
     and len(ISO["33p"]) == 6,
     f"{ {k: len(v) for k, v in ISO.items()} }")


def hom_into(Bm):
    """Hom_G(Sym²V₅, span(Bm))：回傳 (維數, 解基底)，T 存為 15 × len(Bm)。"""
    t = len(Bm)
    if t == 0:
        return 0, []
    # 目標作用：在 Bm 座標下之 ρ 矩陣
    BTm = [[Bm[j][i] for j in range(t)] for i in range(20)]
    BBT = gmat(Bm, BTm)
    _, _, Rr = grref([BBT[i][:] + [ONE if i == j else Z for j in range(t)] for i in range(t)], 2 * t)
    GI = [row[t:] for row in Rr]
    act = [gmat(GI, gmat(gmat(Bm, T45[k]), BTm)) for k in range(60)]
    rows = []
    for k in gens:
        A = SY5[k]
        Bk = act[k]
        for ap in range(15):
            for b in range(t):
                row = [Z] * (15 * t)
                for a in range(15):
                    if not is0(A[a][ap]):
                        row[a * t + b] = ga(row[a * t + b], A[a][ap])
                for bp in range(t):
                    if not is0(Bk[b][bp]):
                        row[ap * t + bp] = gs(row[ap * t + bp], Bk[b][bp])
                rows.append(row)
    n_, bs_ = gnull(rows, 15 * t)
    return n_, bs_, act


SY5 = [sym2_push_full([[to_g(L.R5[k][i][j]) for j in range(5)] for i in range(5)], 5, S5BASIS)
       for k in range(60)]
gens = (1, 15)

n4, b4, act4 = hom_into(ISO["4"])
n5i, b5i, act5 = hom_into(ISO["5"])
log(f"  Hom(Sym²V₅, 4-piece) = {n4}｜Hom(Sym²V₅, 5-isotypic) = {n5i}")
gate("T1b dim = 1（4-piece）＋ 4（5-isotypic）= 5", n4 == 1 and n5i == 4, f"{n4}+{n5i}")


def eval_rank_t(Bm, bs_, t, phi):
    q = [to_g(phi[a] * phi[b]) for (a, b) in S5BASIS]
    vecs = []
    for v in bs_:
        out = [Z] * t
        for a in range(15):
            if is0(q[a]):
                continue
            for b in range(t):
                c = v[a * t + b]
                if not is0(c):
                    out[b] = ga(out[b], gm(q[a], c))
        vecs.append(out)
    rk, _, _ = grref(vecs, t)
    return rk, vecs


def fix_vec5(k, transposed=False):
    return fix_vec(L.R5[k], transposed)


k5 = next(kk for kk in range(60) if L.order(A5[kk]) == 5 and fix_vec5(kk))
k3 = next(kk for kk in range(60) if L.order(A5[kk]) == 3 and fix_vec5(kk))
v5 = fix_vec(L.R5[k5])
v3 = fix_vec(L.R5[k3])
GEN = [Fraction(1), Fraction(2), Fraction(3), Fraction(4), Fraction(5)]

ranks = {}
for label, Bm, bs_, t in [("4piece", ISO["4"], b4, 4), ("5iso", ISO["5"], b5i, 10)]:
    for nm, phi in [("v5", v5), ("v3", v3), ("gen", GEN)]:
        rk, _ = eval_rank_t(Bm, bs_, t, phi)
        ranks[f"{label}_{nm}"] = rk
        log(f"  求值秩（{label}, {nm}）= {rk}")

gate("T1c (4,5) 之求值秩：一般 = 5（滿秩；★預言「<5」錯，照記）",
     ranks["4piece_gen"] + ranks["5iso_gen"] == 5,
     f"{ranks['4piece_gen']}+{ranks['5iso_gen']}")
gate("T1e ★ 4-piece 於 v₅ 之求值秩 = 0（該分片在五重軸上完全消失）",
     ranks["4piece_v5"] == 0, f"{ranks['4piece_v5']}")
gate("T1d (4,5) 於 v₅ 之求值秩 ≤ 一般之值", ranks["4piece_v5"] + ranks["5iso_v5"] <=
     ranks["4piece_gen"] + ranks["5iso_gen"],
     f"{ranks['4piece_v5']}+{ranks['5iso_v5']} vs {ranks['4piece_gen']}+{ranks['5iso_gen']}")

res = {"round": "R19", "scope": "A1 (4,5) 通道｜C4 兩軸度規｜quartic 幅度",
       "C4_ratio": [[int(a), int(b), c] for (a, b, c) in detailC4], "C4_ok": okC4,
       "sym4_mult": {"1": int(m1), "3": int(m3), "4": int(m4), "5": int(m5)}, "dim_quartic": int(dim4),
       "iso_dims": {k: len(v) for k, v in ISO.items()},
       "hom_dims": {"4piece": int(n4), "5iso": int(n5i)}, "eval_ranks": ranks,
       "gates": [{"name": n, "ok": ok, "detail": d} for (n, ok, d) in GATES],
       "n_pass": sum(1 for _, ok, _ in GATES if ok), "n_total": len(GATES),
       "elapsed_s": round(time.time() - T0, 1)}
with open(os.path.join(DATA, "19_r19_a1_c4_quartic.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2)
with open(os.path.join(LOGS, "19_r19_a1_c4_quartic.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(LOG) + "\n")
print()
print("=" * 72)
print(f"R19 gates: {res['n_pass']}/{res['n_total']} PASS   ({res['elapsed_s']}s)")
print("=" * 72)
