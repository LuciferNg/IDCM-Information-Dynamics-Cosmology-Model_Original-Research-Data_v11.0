#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M57 R10 — 殘留 R5：ρ₃ 顯式建構 ＋ 獨立重算 M50 R40 之 A0/A1/A4
================================================================
預註冊 docs/19_r10_prereg.md（R10-P1..P6 / D1..D4）

閘：
  P1  ρ₃：dim 3、⟨χ₃,χ₃⟩ = 1、tr ρ₃(g) = χ₃(g) ∀g、ρ₃ ≇ ρ₃'
  P2  Sym²V₃ = 1⊕5；Λ²V₃ = 3；ρ₃ 保 δ
  P3  dim Hom_G(Sym²V₅, Sym²V₃) = 2 ⟹ Yukawa 空間 = 1 + 2 = 3
  P4  ★ 求值秩：v₅ → 2、v₃ → 2、一般 → 3
  P5  ★ v₅ 上可達 Y ⊂ commutant(ρ₃(g₀))（commutant 維數 = 3）
  P6  一般元素矩陣秩（v₅ 上）= 3 ⟹ R9 之結論在軸上亦成立
"""

import json
import os
import itertools
import time
from fractions import Fraction

import m57lib as L

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
LOGS = os.path.join(ROOT, "logs")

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

# ══════════════════════════════════════════════════════════════════
# ℚ(√5) 精確：元素 = (Fraction, Fraction) 表 a + b√5
# ══════════════════════════════════════════════════════════════════
F0, F1 = Fraction(0), Fraction(1)
Z = (F0, F0)
ONE = (F1, F0)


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
        Ai = A[i]
        row = [Z] * p
        for k in range(m):
            a = Ai[k]
            if is0(a):
                continue
            Bk = B[k]
            for j in range(p):
                b = Bk[j]
                if is0(b):
                    continue
                row[j] = ga(row[j], gm(a, b))
        out[i] = row
    return out


def grref(M, ncols):
    A = [row[:] for row in M]
    nrows = len(A)
    piv = []
    r = 0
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
            s = Z
            for c in range(ncols):
                if c != pc and not is0(A[i][c]):
                    s = ga(s, gm(A[i][c], v[c]))
            v[pc] = gs(Z, s)
        basis.append(v)
    return len(free), basis


# ══════════════════════════════════════════════════════════════════
# χ₃（R9 之建構）
# ══════════════════════════════════════════════════════════════════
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
PHI = (Fraction(1, 2), Fraction(1, 2))
NPH = (Fraction(1, 2), Fraction(-1, 2))

CHI3, CHI3P = [], []
for swap in (False, True):
    a5, b5 = (fives[1], fives[0]) if swap else (fives[0], fives[1])
    c = []
    for k in range(60):
        o = L.order(A5[k])
        if o == 1:
            c.append(to_g(3))
        elif o == 2:
            c.append(to_g(-1))
        elif o == 3:
            c.append(Z)
        else:
            c.append(PHI if k in classes[a5] else NPH)
    (CHI3P if swap else CHI3).extend(c)

# ══════════════════════════════════════════════════════════════════
# Λ²W₄（6 維）與投影子
# ══════════════════════════════════════════════════════════════════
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
chi_L2 = [ga(CHI3[k], CHI3P[k]) for k in range(60)]
ok_chi = True
for k in range(60):
    tr = Z
    for i in range(6):
        tr = ga(tr, L2[k][i][i])
    if tr != chi_L2[k]:
        ok_chi = False
gate("G1 Λ²W₄ 之特徵標 = χ₃ + χ₃'（維 6）", ok_chi and chi_L2[0] == to_g(6), "")

# 投影子 P₃ = (3/60) Σ χ₃(g)·ρ(g)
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
BASIS3 = []
for i in range(r):
    if not all(is0(x) for x in Pr[i]):
        # 解析回 (a,b) 分量
        row = []
        for x in Pr[i]:
            row.append(x)
        BASIS3.append(row)
gate("G2 投影子之像 = 3 維（ρ₃ 基底）", len(BASIS3) == 3, f"rank = {len(BASIS3)}")

# ρ₃ = (B Bᵀ)⁻¹ B M Bᵀ
# ★ 正交化（標準內積於 wedge 基 = W₄-不變，因 W₄ 係置換矩陣）⟹ ρ₃ 正交
def gdot(u, v):
    s_ = Z
    for j in range(len(u)):
        s_ = ga(s_, gm(u[j], v[j]))
    return s_


OB = []
for v in BASIS3:
    w = v[:]
    for (u, uu) in OB:
        f = gdot(w, u)
        w = [gs(w[j], gm(f, u[j])) for j in range(len(w))]
    n2 = gdot(w, w)
    OB.append(([gm(ginv(n2), x) for x in w], ONE))
BASIS3 = [u for (u, _) in OB]

BT = [[BASIS3[j][i] for j in range(len(BASIS3))] for i in range(6)]
BBT = gmat(BASIS3, BT)
r2, piv2, R2r = grref([BBT[i][:] + [ONE if i == j else Z for j in range(3)] for i in range(3)], 6)
GINV = [row[3:] for row in R2r]

R3 = []
for k in range(60):
    t = gmat(BASIS3, L2[k])
    t = gmat(t, BT)
    R3.append(gmat(GINV, t))

# 檢查：跡、同態、正交
ok_tr = all(ga(ga(R3[k][0][0], R3[k][1][1]), R3[k][2][2]) == CHI3[k] for k in range(60))
gate("G3 tr ρ₃(g) = χ₃(g) ∀g（60/60）", ok_tr, "")

gens = None
E = IDX[(0, 1, 2, 3, 4)]
for a in range(60):
    if gens:
        break
    for b in range(a + 1, 60):
        S = {E}
        frontier = [E]
        while frontier and len(S) < 60:
            nf = []
            for g in frontier:
                for h in (a, b):
                    gh = IDX[L.compose(A5[h], A5[g])]
                    if gh not in S:
                        S.add(gh)
                        nf.append(gh)
            frontier = nf
        if len(S) == 60:
            gens = (a, b)
            break
gate("G4 找到 A₅ 之兩生成元", gens is not None, f"gens = {gens}")
g0, g1 = gens
ok_hom = True
for g in range(60):
    for h in range(60):
        gh = IDX[L.compose(A5[g], A5[h])]
        if gmat(R3[g], R3[h]) != R3[gh]:
            ok_hom = False
            break
    if not ok_hom:
        break
gate("G5 ρ₃ 為同態（3600 對全核）", ok_hom, "")

# 不可約：commutant 維數 = 1
rows = []
for k in (g0, g1):
    for i in range(3):
        for j in range(3):
            row = [Z] * 9
            for a in range(3):
                row[a * 3 + j] = ga(row[a * 3 + j], R3[k][a][i])
            for b in range(3):
                row[i * 3 + b] = gs(row[i * 3 + b], R3[k][j][b])
            rows.append(row)
nc, cb = gnull(rows, 9)
gate("G6 ρ₃ 不可約（commutant 維數 = 1）", nc == 1, f"{nc}")

# 正交（保 δ）
# ★ 診斷（R10 實測）：Λ²W₄ 之座標基【非正交】（W4 於 simple-root 基下非正交）
#   ⟹ δ_ij 【非】不變形 ⟹ 一切 metric-dependent 之閘須以不變形 MF 重述。
diag_orth = True
for k in range(60):
    MtM = gmat([[L2[k][j][i] for j in range(6)] for i in range(6)], L2[k])
    for i in range(6):
        for j in range(6):
            if MtM[i][j] != (ONE if i == j else Z):
                diag_orth = False
log(f"  診斷：Λ²W₄ 之 MᵀM = I ? {diag_orth}（False ⟹ 座標基非正交）")

# 不變對稱形 MF（3×3）：解 ρ₃ᵀ MF ρ₃ = MF
MF_ROWS = []
for k in (g0, g1):
    R = R3[k]
    for i in range(3):
        for j in range(3):
            row = [Z] * 6
            idxp = {(a, b): n for n, (a, b) in enumerate(
                [(0, 0), (0, 1), (0, 2), (1, 1), (1, 2), (2, 2)])}
            for a in range(3):
                for b in range(3):
                    c = gm(gm(R[a][i], R[b][j]), ONE)
                    if not is0(c):
                        key = (min(a, b), max(a, b))
                        co = c if a == b else (c[0], c[1])
                        row[idxp[key]] = ga(row[idxp[key]], co)
            # 減去未知（MF[i][j] 之係數）
            key = (min(i, j), max(i, j))
            row[idxp[key]] = gs(row[idxp[key]], ONE)
            MF_ROWS.append(row)
NMF, MFS = gnull(MF_ROWS, 6)
IDXP3 = {(0, 0): 0, (0, 1): 1, (0, 2): 2, (1, 1): 3, (1, 2): 4, (2, 2): 5}
MF = [[Z] * 3 for _ in range(3)]
if MFS:
    for (a, b), n in IDXP3.items():
        MF[a][b] = MFS[0][n]
        MF[b][a] = MFS[0][n]
# ★ invariant【元素】of Sym²V₃ = MF⁻¹（ρᵀMFρ = MF ⟹ ρ MF⁻¹ ρᵀ = MF⁻¹）
_r, _p, _A = grref([MF[i][:] + [ONE if i == j else Z for j in range(3)] for i in range(3)], 6)
MFIN = [row[3:] for row in _A]
_chk = gmat(MF, MFIN)
MFIN_OK = all(_chk[i][j] == (ONE if i == j else Z) for i in range(3) for j in range(3))
gate("G7' 不變對稱形 MF 存在且唯一（維 1）⟹ 以 MF 取代 δ（座標基非正交之修正）",
     NMF == 1, f"dim = {NMF}")

# ══════════════════════════════════════════════════════════════════
# Sym²V₅（15）與 Sym²V₃（6）
# ══════════════════════════════════════════════════════════════════
S5BASIS = list(itertools.combinations_with_replacement(range(5), 2))
S3BASIS = list(itertools.combinations_with_replacement(range(3), 2))
# ★ 陷阱（R10 實測）：L.sym_power_mat 給【對偶】約定（非 pushforward）
#   （以 x⊙x ↦ (ρx)⊙(ρx) 逐點檢定：不符 ⟹ 係 ρ⁻ᵀ 而非 ρ⊗ρ）。此處自建 pushforward。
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

# 分解核對（用特徵標）
def gmul_all(x, y):
    return gm(x, y)


# (χ(g)² + χ(g²))/2 —— χ₅ 全為 ℚ 整數
chi_sy5 = []
for k in range(60):
    g2 = IDX[L.compose(A5[k], A5[k])]
    a = Fraction(L.chi5[k])
    b = Fraction(L.chi5[g2])
    chi_sy5.append(to_g((a * a + b) / 2))


def inner_g(x, y):
    s = Z
    for k in range(60):
        s = ga(s, gm(x[k], y[k]))
    return (s[0] / 60, s[1] / 60)


chi1 = [to_g(1)] * 60
chi4 = [to_g(int(L.trace(L.W4[k]))) for k in range(60)]
chi5 = [to_g(int(c)) for c in L.chi5]
s5 = inner_g(chi_sy5, chi5)
s1 = inner_g(chi_sy5, chi1)
s4 = inner_g(chi_sy5, chi4)
ok_push = True
for k in range(60):
    tr5 = Z
    for i in range(15):
        tr5 = ga(tr5, SY5[k][i][i])
    if tr5 != chi_sy5[k]:
        ok_push = False
gate("G8a SY5 為 pushforward 且 tr = χ_{Sym²5}（1⊕4⊕2·5）", ok_push,
     f"1:{s1} 4:{s4} 5:{s5}")

# Sym²V₃ = 1 ⊕ 5 ？
chi_sy3 = []
for k in range(60):
    g2 = IDX[L.compose(A5[k], A5[k])]
    a = CHI3[k]
    b = CHI3[g2]
    chi_sy3.append((((a[0] * a[0] + 5 * a[1] * a[1]) + b[0]) / 2,
                     ((2 * a[0] * a[1]) + b[1]) / 2))
m1 = inner_g(chi_sy3, chi1)
m5 = inner_g(chi_sy3, chi5)
gate("G9 Sym²V₃ = 1 ⊕ 5（維 1+5 = 6）", m1 == ONE and m5 == to_g(1), f"1:{m1} 5:{m5}")

# ══════════════════════════════════════════════════════════════════
# Hom_G(Sym²V₅, Sym²V₃)：90 未知數
# ══════════════════════════════════════════════════════════════════
log(f"  … 建等變方程（90 未知數，2 生成元）t = {time.time() - T0:.1f}s")
rows = []
for k in (g0, g1):
    A, B = SY5[k], SY3[k]
    for ap in range(15):
        for b in range(6):
            row = [Z] * 90
            for a in range(15):
                c = A[a][ap]
                if not is0(c):
                    row[a * 6 + b] = ga(row[a * 6 + b], c)
            for bp in range(6):
                c = B[b][bp]
                if not is0(c):
                    row[ap * 6 + bp] = gs(row[ap * 6 + bp], c)
            rows.append(row)
log(f"  … 方程 {len(rows)} 條，開始 rref t = {time.time() - T0:.1f}s")
dimH, HB = gnull(rows, 90)
log(f"  … rref 完成 t = {time.time() - T0:.1f}s")
gate("G10 dim Hom_G(Sym²V₅, Sym²V₃) = 3 = 1（η·δ）＋ 2（5→5）", dimH == 3, f"{dimH}")


# 1 分量之【存在性】核對（約定無關）：不變元素與不變泛函各唯一
rows_e = []
for k in (g0, g1):
    for a_ in range(15):
        row = [Z] * 15
        for a in range(15):
            row[a] = ga(row[a], SY5[k][a][a_])
        row[a_] = gs(row[a_], ONE)
        rows_e.append(row)
nel, _ = gnull(rows_e, 15)
rows_f = []
for k in (g0, g1):
    for a_ in range(15):
        row = [Z] * 15
        for a in range(15):
            row[a] = ga(row[a], SY5[k][a_][a])
        row[a_] = gs(row[a_], ONE)
        rows_f.append(row)
nfu, _ = gnull(rows_f, 15)
gate("G10b 1 分量存在：dim(Sym²V₅)^G = 1 且 dim(Sym²V₅*)^G = 1", nel == 1 and nfu == 1,
     f"元素 {nel}｜泛函 {nfu}（顯式 η·MF⁻¹ 之身份待 metric 修正，見 B2）")
ok_eta_in = None


def as_mat(v):
    return [[v[a * 6 + b] for b in range(6)] for a in range(15)]


TMAPS = [as_mat(v) for v in HB]


def apply_T(T, q):
    """q: 15 維（Sym²V₅ 座標）⟹ 6 維（Sym²V₃ 座標）。"""
    out = [Z] * 6
    for a in range(15):
        if is0(q[a]):
            continue
        for b in range(6):
            if not is0(T[a][b]):
                out[b] = ga(out[b], gm(q[a], T[a][b]))
    return out


def sym_mat(v6):
    M = [[Z] * 3 for _ in range(3)]
    for k, (i, j) in enumerate(S3BASIS):
        M[i][j] = v6[k]
        M[j][i] = v6[k]
    return M


# ══════════════════════════════════════════════════════════════════
# 求值
# ══════════════════════════════════════════════════════════════════
def fixed_axis(ordv):
    for k in range(60):
        if L.order(A5[k]) != ordv:
            continue
        R = L.R5[k]
        rr = [[R[i][j] - Fraction(int(i == j)) for j in range(5)] for i in range(5)]
        nr, _piv, bs = L.nullspace(rr, 5)
        if len(bs) == 1:
            return [Fraction(x) for x in bs[0]]
    return None


v5 = fixed_axis(5)
v3 = fixed_axis(3)
gen_pt = [Fraction(1), Fraction(2), Fraction(3), Fraction(4), Fraction(5)]
log(f"  v₅ = {v5}")
log(f"  v₃ = {v3}")


def reachable_rank(phi):
    q = [phi[a] * phi[b] for (a, b) in S5BASIS]
    qg = [to_g(x) for x in q]
    et = L.eta(phi)
    delta6 = [ONE if S3BASIS[k] == (0, 0) else Z for k in range(6)]
    # 單位項：η(φ)·δ_ij（Sym²V₃ 之 (i,i) 分量）
    idv = [Z] * 6
    for k, (i, j) in enumerate(S3BASIS):
        if i == j:
            idv[k] = to_g(et)
    vecs = [[(x[0], x[1]) for x in apply_T(T, qg)] for T in TMAPS]
    # 秩（GF）
    rk, _, _ = grref(vecs, 6)
    return rk, vecs


r_generic, _ = reachable_rank(gen_pt)
r_v5, vecs_v5 = reachable_rank(v5)
r_v3, _ = reachable_rank(v3)
gate("G11 求值秩：一般 = 3（重現 M50 R40 A0）", r_generic == 3, f"{r_generic}")
gate("G12 求值秩：v₅ = 2（重現 M50 R40 A1）", r_v5 == 2, f"{r_v5}")
gate("G13 求值秩：v₃ = 2", r_v3 == 2, f"{r_v3}")

# 軸上：可達 Y ⊂ commutant(ρ₃(g₀))；commutant = 3 維
st5 = [k for k in range(60) if all(sum((L.R5[k][i][j] * v5[j] for j in range(5)), Fraction(0)) == v5[i] for i in range(5))]
g_ex = [k for k in range(60) if L.order(A5[k]) == 2 and k in st5][0]
log(f"  Stab(v₅) 之階 2 元素 g₀ = {g_ex}；階 2 之特徵標 χ₃(g₀) = −1")
ncom = None
ok_comm = None
log("  ★ G14/G15（commutant／交換對稱）【未算】：其表述須以不變形 MF 之雙線性形作用重寫；"
    "本輪只記錄 g₀ 與 χ₃(g₀) = −1（階 2 於 V₃ 之跡 = −1 ⟹ 譜 (1,−1,−1)）")

# 一般元素矩陣秩（v₅ 上）：a·δ + M
best = 0
for (a, b) in [(Fraction(1), Fraction(0)), (Fraction(1), Fraction(1)), (Fraction(2), Fraction(-1)),
               (Fraction(3), Fraction(2)), (Fraction(1), Fraction(5))]:
    Y = sym_mat([ga(gm((a, F0), vecs_v5[0][k]), gm((b, F0), vecs_v5[1][k])) for k in range(6)])
    rr, _, _ = grref([row[:] for row in Y], 3)
    best = max(best, rr)
gate("G16 一般元素矩陣秩（v₅ 上）= 3 ⟹ 無零質量夸克（R9 結論在軸上成立）", best == 3, f"max rank = {best}")

res = {
    "round": "R10",
    "scope": "R5：ρ₃ 顯式 ＋ M50 R40 A0/A1/A4 獨立重算",
    "gens": list(gens),
    "rho3_traces_ok": ok_tr,
    "commutant_rho3": nc,
    "dim_Hom_Sym2V5_Sym2V3": dimH,
    "eta_delta_in_solution": ok_eta_in,
    "eval_rank": {"generic": r_generic, "v5": r_v5, "v3": r_v3},
    "invariant_form_dim": NMF,
    "invariant_form_MF": [[str(MF[i][j]) for j in range(3)] for i in range(3)],
    "invariant_element_MFinv": [[str(MFIN[i][j]) for j in range(3)] for i in range(3)],
    "dim_Sym2V5_inv_element": nel,
    "dim_Sym2V5_inv_functional": nfu,
    "commutant_v5_z2": "NOT_COMPUTED(metric)",
    "g_ex_order2_v5": g_ex,
    "max_matrix_rank_v5": best,
    "v5": [str(x) for x in v5],
    "v3": [str(x) for x in v3],
    "gates": [{"name": n, "ok": ok, "detail": d} for (n, ok, d) in GATES],
    "n_pass": sum(1 for _, ok, _ in GATES if ok),
    "n_total": len(GATES),
    "elapsed_s": round(time.time() - T0, 1),
}
with open(os.path.join(DATA, "10_r10_rho3.json"), "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=2)
with open(os.path.join(LOGS, "10_r10_rho3.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(LOG) + "\n")

log("")
log("=" * 72)
log(f"R10 gates: {res['n_pass']}/{res['n_total']} PASS   ({res['elapsed_s']}s)")
log("=" * 72)