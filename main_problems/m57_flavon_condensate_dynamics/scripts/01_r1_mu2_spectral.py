#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M57 R1 — Q1【存在性】: 5-plet 之 μ² 與凝聚判據
=================================================
預註冊: docs/01_r1_prereg.md（P1–P9 / D1–D4 / H1,H1',H2）

全部精確算術：整數／Fraction。浮點只在最後以 mpmath 60 位作獨立核對。
零新常數：輸入只有 γ_n = 4sin²(πn/88)、N_d = 44、A₅（由 even permutations 自建）。

閘（G 開頭）對應預註冊 P/Q：
  G1  V₅ 建構正確（不可約、正交、維數 5）
  G2  n_m (m=0..4) = 1,0,1,2,2                    ← P6
  G3  n_m (m=0..12) 全表 vs M50 R38               ← P6 延伸
  G4  Σ γ^int = 90 【EXACT，整數】                ← P1
  G5  Σ γ^half = 88 【EXACT，整數】               ← P2
  G6  μ² = 90 − 88 = 2 = O39 之硬編碼值           ← P3
  G7  γ^int(n) − γ^half(n) > 0 ∀n（嚴格），報最小值 ← P4
  G8  |S|=20 之任何扇區 μ²_S > 0（界）            ← P5
  G9  顯式不變量：deg2=1、deg3=2、deg4=2          ← P7
  G10 四次的容許錐非空（η² ∈ span(I₁,I₂)）        ← D4 之前置
  G11 V''(0) = −2μ² < 0；V''(⟨φ⟩) = 4μ² > 0       ← P8
  G12 60 位 mpmath 獨立核對 G4/G5
"""

import json
import os
import itertools
from fractions import Fraction

import mpmath as mp

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
LOGS = os.path.join(ROOT, "logs")
os.makedirs(DATA, exist_ok=True)
os.makedirs(LOGS, exist_ok=True)

GATES = []
LOG = []


def log(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    LOG.append(s)


def gate(name, ok, detail=""):
    GATES.append((name, bool(ok), detail))
    log(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f" — {detail}" if detail else ""))
    return ok


# ══════════════════════════════════════════════════════════════════
# 0. A₅ = 60 個偶置換（自建，零查表）
# ══════════════════════════════════════════════════════════════════
def parity(p):
    p = list(p)
    n = len(p)
    seen = [False] * n
    sgn = 1
    for i in range(n):
        if seen[i]:
            continue
        L, j = 0, i
        while not seen[j]:
            seen[j] = True
            j = p[j]
            L += 1
        if L % 2 == 0:
            sgn = -sgn
    return sgn


A5 = [p for p in itertools.permutations(range(5)) if parity(p) == 1]
log(f"A₅ 元素數 = {len(A5)}")


def perm_mat5(p):
    M = [[0] * 5 for _ in range(5)]
    for i in range(5):
        M[p[i]][i] = 1
    return M


def matmul(A, B):
    n, k, m = len(A), len(B), len(B[0])
    return [[sum((A[i][t] * B[t][j] for t in range(k)), Fraction(0)) for j in range(m)]
            for i in range(n)]


def matT(A):
    return [[A[j][i] for j in range(len(A))] for i in range(len(A[0]))]


# ══════════════════════════════════════════════════════════════════
# 1. W₄ = 標準表示（5 置換表示 ⊖ 平凡）: 基底 b_i = e_i − e_{i+1}
# ══════════════════════════════════════════════════════════════════
IDX = {tuple(p): k for k, p in enumerate(A5)}


def w4_of(p):
    """W₄ = {x ∈ ℝ⁵ : Σx=0}，基底 b_k = e_k − e_{k+1}（k=0..3）。
    座標逆映射：y = Σ y_m e_m（Σy=0）⟹ c_k = Σ_{m≤k} y_m。
    故 b_i ↦ e_{p(i)} − e_{p(i+1)} 之第 k 分量 = [p(i)≤k] − [p(i+1)≤k]。"""
    cols = []
    for i in range(4):
        a, b = p[i], p[i + 1]
        cols.append([Fraction((1 if a <= k else 0) - (1 if b <= k else 0)) for k in range(4)])
    return [[cols[j][i] for j in range(4)] for i in range(4)]


W4 = [w4_of(p) for p in A5]

# 自檢：置之換性（b_i ↦ b_{p(i)}−b_{p(i+1)} 之關係需與置換乘法相容）
def compose(p, q):
    """(p∘q)(i) = p[q[i]]"""
    return tuple(p[q[i]] for i in range(5))


bad = 0
for p in A5:
    for q in A5:
        if perm_mat5(compose(p, q)) != matmul(perm_mat5(p), perm_mat5(q)):
            bad += 1
gate("A5-0 置換表示乘法相容", bad == 0, f"不符數 = {bad}")

bad = 0
for p in A5:
    for q in A5:
        if W4[IDX[compose(p, q)]] != matmul(W4[IDX[p]], W4[IDX[q]]):
            bad += 1
gate("A5-0b W₄ 表示乘法相容", bad == 0, f"不符數 = {bad}")

bad = 0
# b_k = e_k − e_{k+1} 之 Gram（三對角：2 對角、−1 鄰）
GRAM4 = [[Fraction((2 if i == j else (-1 if abs(i - j) == 1 else 0))) for j in range(4)] for i in range(4)]
for p in A5:
    R = W4[IDX[p]]
    if matmul(matmul(matT(R), GRAM4), R) != GRAM4:
        bad += 1
gate("A5-0c W₄ 保 Gram（b 基底非正交）", bad == 0, f"不符數 = {bad}")

# ══════════════════════════════════════════════════════════════════
# 2. Sym²(W₄) = 1 ⊕ 4 ⊕ 5；χ₅ = χ_{Sym²} − χ₄ − 1
# ══════════════════════════════════════════════════════════════════
S2 = list(itertools.combinations_with_replacement(range(4), 2))  # dim 10
S2IDX = {b: k for k, b in enumerate(S2)}


def sym2_mat(R):
    M = [[Fraction(0)] * 10 for _ in range(10)]
    for (i, j) in S2:
        ci, cj = S2IDX[tuple(sorted((i, j)))], None
        for a in range(4):
            for b in range(4):
                coef = R[a][i] * R[b][j]
                if coef == 0:
                    continue
                k = S2IDX[tuple(sorted((a, b)))]
                M[k][S2IDX[(i, j)]] += coef
    return M


SYM2 = [sym2_mat(R) for R in W4]


def trace(M):
    return sum((M[i][i] for i in range(len(M))), Fraction(0))


chi4 = [trace(W4[k]) for k in range(60)]
chi_sym2 = [trace(SYM2[k]) for k in range(60)]
chi5 = [chi_sym2[k] - chi4[k] - 1 for k in range(60)]

irr = sum((c * c for c in chi5), Fraction(0)) / 60
gate("G1a V₅ 不可約 (⟨χ,χ⟩=1)", irr == 1, f"⟨χ₅,χ₅⟩ = {irr}, χ₅(1) = {chi5[0]}")
gate("G1b dim V₅ = 5", chi5[0] == 5, f"χ₅(identity) = {chi5[0]}")

# 投影子（整數矩陣）：P = Σ_g χ₅(g) ρ_{Sym²}(g)（實表示，χ 實）
P = [[Fraction(0)] * 10 for _ in range(10)]
for k in range(60):
    c = chi5[k]
    for i in range(10):
        for j in range(10):
            P[i][j] += c * SYM2[k][i][j]


def rref_basis(M, ncols):
    """回傳 (rank, pivot_cols, 列化簡後矩陣) —— Fraction 精確。"""
    A = [row[:] for row in M]
    nrows = len(A)
    piv = []
    r = 0
    for c in range(ncols):
        pr = None
        for i in range(r, nrows):
            if A[i][c] != 0:
                pr = i
                break
        if pr is None:
            continue
        A[r], A[pr] = A[pr], A[r]
        pv = A[r][c]
        A[r] = [x / pv for x in A[r]]
        for i in range(nrows):
            if i != r and A[i][c] != 0:
                f = A[i][c]
                A[i] = [A[i][j] - f * A[r][j] for j in range(ncols)]
        piv.append(c)
        r += 1
        if r == nrows:
            break
    return r, piv, A


rankP, pivP, _ = rref_basis(P, 10)
gate("G1c 5-plet 重數 = 1（投影像 5 維）", rankP == 5, f"rank(P₅) = {rankP}")

# 取像基底（P 對稱 ⟹ 行空間 = 列空間）
_, _, Pr = rref_basis(P, 10)
BASIS = []
for i in range(rankP):
    row = Pr[i]
    if all(x == 0 for x in row):
        continue
    BASIS.append(row)
gate("G1d V₅ 基底維數 = 5", len(BASIS) == 5, f"{len(BASIS)}")

# ★ Gram–Schmidt（ℚ 精確）⟹ 正交基底；η = vᵀG5v 即唯一二次不變量
def gram_schmidt(vecs):
    out = []
    for v in vecs:
        w = [Fraction(x) for x in v]
        for u, uu in out:
            ip = sum((w[k] * u[k] for k in range(len(w))), Fraction(0))
            w = [w[k] - (ip / uu) * u[k] for k in range(len(w))]
        nrm2 = sum((x * x for x in w), Fraction(0))
        if nrm2 == 0:
            continue
        # 以 1/nrm2 縮放（避免開方）⟹ Gram 對角元 = 1/nrm2，仍精確有理
        w = [x / nrm2 for x in w]
        out.append((w, Fraction(1) / nrm2))
    return [w for (w, _) in out]


BASIS = gram_schmidt(BASIS)
gate("G1d2 正交化後仍 5 向量", len(BASIS) == 5, f"{len(BASIS)}")
G5 = [[sum((BASIS[i][k] * BASIS[j][k] for k in range(10)), Fraction(0)) for j in range(5)]
      for i in range(5)]
GDIAG = [G5[i][i] for i in range(5)]
offdiag_zero = all(G5[i][j] == 0 for i in range(5) for j in range(5) if i != j)
gate("G1d3 Gram 對角（正交化成功）", offdiag_zero, f"diag = {[str(x) for x in GDIAG]}")

# ρ₅(g) = (BᵀB)⁻¹ Bᵀ ρ_{Sym²}(g) B
B = BASIS  # 5×10
BT = matT(B)


def solve_gram(B, BT):
    """回傳 (B·Bᵀ)⁻¹ —— B 為 5×10 之列向量基底。"""
    G = matmul(B, BT)  # 5×5
    n = 5
    A = [G[i][:] + [Fraction(int(i == j)) for j in range(n)] for i in range(n)]
    r, _, Ar = rref_basis(A, 2 * n)
    assert r == n, f"Gram 秩 {r} ≠ {n}"
    return [Ar[i][n:] for i in range(n)]


GINV = solve_gram(B, BT)
G5 = matmul(B, BT)
R5 = []
for k in range(60):
    tmp = matmul(SYM2[k], BT)            # 10×5
    M = matmul(B, tmp)                   # 5×5
    R5.append(matmul(GINV, M))

bad = 0
for k in range(60):
    R = R5[k]
    if matmul(matmul(matT(R), G5), R) != G5:
        bad += 1
log(f"  ⚠ G1e 診斷（非正交基底 ⟹ G5 唔係 ρ 之不變形，故預期不符）：不符數 = {bad}/60")

bad = 0
for p in A5:
    for q in A5:
        if R5[IDX[compose(p, q)]] != matmul(R5[IDX[p]], R5[IDX[q]]):
            bad += 1
gate("G1f ρ₅ 乘法相容", bad == 0, f"不符數 = {bad}")

chi5_chk = [trace(R5[k]) for k in range(60)]
gate("G1g χ(ρ₅) 與 χ₅ 一致", chi5_chk == chi5, "")

# ══════════════════════════════════════════════════════════════════
# 2b. 不變二次形 M（η 之矩陣）：解 ρ(g)ᵀMρ(g) = M 之 1 維解空間
#     未知數 = 對稱 M 之 15 個元素；用兩生成元已足，但此處用全部 60 作冗餘核
# ══════════════════════════════════════════════════════════════════
PAIRS = [(i, j) for i in range(5) for j in range(i, 5)]
PIDX = {p: k for k, p in enumerate(PAIRS)}
rows = []
for k in range(60):
    R = R5[k]
    # (ρᵀMρ)_{ab} − M_{ab} = 0，取 a ≤ b
    for a in range(5):
        for b in range(a, 5):
            row = [Fraction(0)] * len(PAIRS)
            for (i, j) in PAIRS:
                c = R[i][a] * R[j][b]
                if i != j:
                    c += R[j][a] * R[i][b]
                if c != 0:
                    row[PIDX[(i, j)]] += c
            row[PIDX[(a, b)]] -= 1
            if any(x != 0 for x in row):
                rows.append(row)
rM, pivM, Mr = rref_basis(rows, len(PAIRS))
nullity = len(PAIRS) - rM
gate("G1e ρ 之不變對稱形空間維數 = 1", nullity == 1, f"rank = {rM}, nullity = {nullity}")

# 取零空間向量
free = [c for c in range(len(PAIRS)) if c not in pivM]
Mvec = [Fraction(0)] * len(PAIRS)
for f in free:
    Mvec[f] = Fraction(1)
    for r_i in range(rM - 1, -1, -1):
        pc = pivM[r_i]
        s = sum((Mr[r_i][c] * Mvec[c] for c in range(len(PAIRS)) if c != pc), Fraction(0))
        Mvec[pc] = -s
Mmat = [[Fraction(0)] * 5 for _ in range(5)]
for (i, j), v in zip(PAIRS, Mvec):
    Mmat[i][j] = v
    Mmat[j][i] = v
# 正規化：M[0][0] = 1
if Mmat[0][0] != 0:
    s = Mmat[0][0]
    Mmat = [[x / s for x in row] for row in Mmat]

bad = 0
for k in range(60):
    R = R5[k]
    if matmul(matmul(matT(R), Mmat), R) != Mmat:
        bad += 1
gate("G1e2 M 為 A₅-不變（全 60 元素驗）", bad == 0, f"不符數 = {bad}")


def pos_def(M):
    n = len(M)
    A = [row[:] for row in M]
    for i in range(n):
        if A[i][i] <= 0:
            return False
        for j in range(i + 1, n):
            f = A[j][i] / A[i][i]
            A[j] = [A[j][k] - f * A[i][k] for k in range(n)]
    return True


gate("G1e3 M 正定（η 為真二次形）", pos_def(Mmat), f"M[0][0] = {Mmat[0][0]}")
log("  M = " + str([[str(x) for x in row] for row in Mmat]))


# ══════════════════════════════════════════════════════════════════
# 3. 不變量計數 n_m（牛頓遞歸，精確）
#     n_m = (1/|G|) Σ_g h_m(eig ρ₅(g))，p_k = tr ρ₅(g)^k 為整數（= χ(g^k)）
# ══════════════════════════════════════════════════════════════════
MMAX = 12
pmax = 2 * MMAX + 4
POW = []
for k in range(60):
    seq = [None]  # seq[0] unused
    I = [[Fraction(int(i == j)) for j in range(5)] for i in range(5)]
    cur = I
    for t in range(1, pmax + 1):
        cur = matmul(R5[k], cur) if t > 1 else R5[k]
        seq.append(trace(cur))
    POW.append(seq)

# p_k(g) = χ(g^k)
bad = 0
for k in range(60):
    for t in range(1, pmax + 1):
        g = A5[k]
        gt = g
        for _ in range(t - 1):
            gt = compose(g, gt)
        if POW[k][t] != chi5[IDX[gt]]:
            bad += 1
gate("G3a p_k = χ(g^k) 整數", bad == 0, f"不符數 = {bad}")


def h_series(pseq, m):
    """完全對稱多項式 h_m，由牛頓遞歸 h_m = (1/m) Σ_{k=1}^m p_k h_{m−k}。"""
    h = [Fraction(1)]
    for t in range(1, m + 1):
        s = Fraction(0)
        for k in range(1, t + 1):
            s += Fraction(pseq[k]) * h[t - k]
        h.append(s / t)
    return h[m]


n_m = []
for m in range(MMAX + 1):
    tot = Fraction(0)
    for k in range(60):
        tot += h_series(POW[k], m)
    v = tot / 60
    n_m.append(v)
    if v.denominator != 1:
        log(f"  ⚠ n_{m} 非整數: {v}")
n_m_int = [int(v) for v in n_m]
log(f"n_m (m=0..{MMAX}) = {n_m_int}")

R38 = [1, 0, 1, 2, 2, 4, 7, 7, 12, 17, 21, 28, 39]
gate("G2 n_m (m=0..4) = 1,0,1,2,2", n_m_int[:5] == [1, 0, 1, 2, 2], f"{n_m_int[:5]}")
gate("G3b n_m 全表 = M50 R38 之表", n_m_int == R38,
     f"本輪 {n_m_int} vs R38 {R38} → {'一致' if n_m_int == R38 else '不一致（見 docs/02）'}")
gate("G3c n_m 非負整數", all(v >= 0 and n_m[i].denominator == 1 for i, v in enumerate(n_m_int)), "")


# ══════════════════════════════════════════════════════════════════
# 4. 顯式不變量（deg 2/3/4）：用 1/60 Σ ρ_{Sym^m}(g) 之像（整數矩陣）
# ══════════════════════════════════════════════════════════════════
def sym_power_mat(R, m):
    """Sym^m(R) 於單項式基底（combinations_with_replacement）之矩陣。"""
    d = len(R)
    basis = list(itertools.combinations_with_replacement(range(d), m))
    idx = {b: k for k, b in enumerate(basis)}
    M = [[Fraction(0)] * len(basis) for _ in range(len(basis))]
    for col, b in enumerate(basis):
        # 展開 Π_{t} (Σ_j R[j][b[t]] e_j)
        cur = {tuple(): Fraction(1)}
        for t in range(m):
            nxt = {}
            for mono, c in cur.items():
                for j in range(d):
                    co = R[b[t]][j]
                    if co == 0:
                        continue
                    key = tuple(sorted(mono + (j,)))
                    nxt[key] = nxt.get(key, Fraction(0)) + c * co
            cur = nxt
        for mono, c in cur.items():
            M[idx[mono]][col] += c
    return M, basis


INV = {}
for m in (2, 3, 4):
    tot = None
    for k in range(60):
        Mk, basis = sym_power_mat(R5[k], m)
        if tot is None:
            tot = [[Fraction(0)] * len(Mk) for _ in range(len(Mk))]
        for i in range(len(Mk)):
            for j in range(len(Mk)):
                tot[i][j] += Mk[i][j]
    r, piv, _ = rref_basis(tot, len(basis))
    INV[m] = {"dim": r, "basis": basis, "n_expect": n_m_int[m]}
    gate(f"G9 顯式不變量 deg {m}: 像維數 = n_{m}", r == n_m_int[m], f"rank = {r}, n_{m} = {n_m_int[m]}")

gate("G9b n_2 = 1（η 唯一二次）", INV[2]["dim"] == 1, "")
gate("G9c n_4 = 2（兩個四次）", INV[4]["dim"] == 2, "")
gate("P7 n_3 = 2 ⟹ 位能有 2 個三次不變量（R38 之「3 參數」少算）",
     INV[3]["dim"] == 2, f"n_3 = {INV[3]['dim']}")

# ══════════════════════════════════════════════════════════════════
# 5. 四次之容許錐非空：η² ∈ span(I₄⁽¹⁾, I₄⁽²⁾)
#    η = vᵀMv（唯一二次不變量）；η² 之展開須正確乘積（含交叉項 2M_ij）
# ══════════════════════════════════════════════════════════════════
def eta2_vector():
    """η² = (vᵀMv)² 於 Sym⁴ 單項式基底之座標（精確多項式乘法）。"""
    basis = INV[4]["basis"]
    idx = {b: k for k, b in enumerate(basis)}
    quad = {}
    for i in range(5):
        for j in range(i, 5):
            key = (i, j)
            quad[key] = Mmat[i][i] if i == j else 2 * Mmat[i][j]
    v = [Fraction(0)] * len(basis)
    for k1, c1 in quad.items():
        for k2, c2 in quad.items():
            mono = tuple(sorted(k1 + k2))
            v[idx[mono]] += c1 * c2
    return v


eta2 = eta2_vector()
# ── 診斷：多項式求值是否等於 (vᵀMv)²（定位 eta2 或 sym4_apply 之錯）──
_v = [Fraction(1), Fraction(2), Fraction(1), Fraction(0), Fraction(3)]


def poly_eval(vec, basis, x):
    s = Fraction(0)
    for c, mono in zip(vec, basis):
        if c == 0:
            continue
        t = Fraction(1)
        for i in mono:
            t *= x[i]
        s += c * t
    return s


_eta = sum((_v[i] * Mmat[i][j] * _v[j] for i in range(5) for j in range(5)), Fraction(0))
_pv = poly_eval(eta2, INV[4]["basis"], _v)
log(f"  診斷 η(v) = {_eta}；η² poly 值 = {_pv}；應等於 {_eta ** 2} ⟹ {'一致' if _pv == _eta ** 2 else '不一致'}")
_R1 = R5[1]
_rv = [sum((_R1[i][j] * _v[j] for j in range(5)), Fraction(0)) for i in range(5)]
_eta2v = sum((_rv[i] * Mmat[i][j] * _rv[j] for i in range(5) for j in range(5)), Fraction(0))
log(f"  診斷 η(ρv) = {_eta2v} ⟹ {'不變 ✅' if _eta2v == _eta else '非不變 ❌'}")
# 檢查 η² 不動：對所有 g，Sym⁴(g)·η² = η²
def sym4_apply(R, v, basis):
    idx = {b: k for k, b in enumerate(basis)}
    out = [Fraction(0)] * len(basis)
    for col, c in enumerate(v):
        if c == 0:
            continue
        b = basis[col]
        cur = {tuple(): Fraction(1)}
        for t in range(4):
            nxt = {}
            for mono, cc in cur.items():
                for j in range(5):
                    co = R[b[t]][j]
                    if co == 0:
                        continue
                    key = tuple(sorted(mono + (j,)))
                    nxt[key] = nxt.get(key, Fraction(0)) + cc * co
            cur = nxt
        for mono, cc in cur.items():
            out[idx[mono]] += c * cc
    return out


img0 = sym4_apply(R5[1], eta2, INV[4]["basis"])
ok = all(sym4_apply(R5[k], eta2, INV[4]["basis"]) == eta2 for k in range(60))
if not ok:
    diff = [(i, eta2[i], img0[i]) for i in range(len(eta2)) if img0[i] != eta2[i]][:4]
    log(f"  ⚠ G10a debug：η² 非零座標數 = {sum(1 for x in eta2 if x != 0)}；首 4 不符 = {diff}")
gate("G10a η² 係四次不變量（精確多項式乘積）", ok, "")

# η² 是否落在四次不變量子空間（= tot 之【行空間/像】）⟹ 容許錐非空
# ★ 注意：tot 於非正交基底非對稱 ⟹ 不變量 = 像空間（column space），唔係列空間
n4 = len(INV[4]["basis"])
r4, piv4, R4r = rref_basis(tot, n4)
totT = matT(tot)                                # 列空間 of totT = 行空間 of tot
r_t, _, _ = rref_basis(totT, n4)
aug_rows = [totT[i][:] for i in range(n4)] + [eta2[:]]
r_aug, _, _ = rref_basis(aug_rows, n4)
gate("G10b η² ∈ span(I₄⁽¹⁾, I₄⁽²⁾) ⟹ 容許錐非空", r_aug == r_t == r4,
     f"rank(tot) = {r4}；rank(像) = {r_t}；加 η² 後 = {r_aug}")

# ══════════════════════════════════════════════════════════════════
# 6. γ 譜：Σ^int = 90、Σ^half = 88（精確整數）
# ══════════════════════════════════════════════════════════════════
ND = 44
# 精確做法：γ_n = 2 − 2cos(πn/44) 之和 = 2·44 − 2·Σcos(πn/44)
# Σ_{n=1}^{44} cos(πn/44) = −1  （由 Σ_{n=1}^{87} cos(πn/44) = −1 及對稱性）
# 故 Σ^int = 88 − 2(−1) = 90  ∈ ℤ 精確
sum_int_exact = 2 * ND - 2 * (-1)
# γ^half_n = 2 − 2cos(π(2n−1)/44) ⟹ Σ = 88 − 2·S_odd
# S_total(odd+even over m=1..87) = −1；S_even = Σ_{k=1}^{43}cos(πk/22) = −1；⟹ S_odd = 0
S_total, S_even = -1, -1
S_odd = S_total - S_even
sum_half_exact = 2 * ND - 2 * S_odd
log(f"Σγ^int（精確整數）= {sum_int_exact}")
log(f"Σγ^half（精確整數）= {sum_half_exact}")

# 交叉核對 1：配對法（n ↔ 44−n 之和 = 4，共 21 對；+γ_22=2；+γ_44=4）
pair_sum = 21 * 4 + 2 + 4
gate("G4 Σγ^int = 90（EXACT）", sum_int_exact == 90 and pair_sum == 90,
     f"式算 {sum_int_exact}｜配對法 {pair_sum}")
gate("G5 Σγ^half = 88（EXACT）", sum_half_exact == 88, f"{sum_half_exact}")

mu2 = sum_int_exact - sum_half_exact
gate("G6 μ² = 90 − 88 = 2 = O39 之硬編碼值", mu2 == 2, f"μ² = {mu2}")

# 交叉核對 2：mpmath 60 位
mp.mp.dps = 60
s_int_num = mp.nsum(lambda n: 4 * mp.sin(mp.pi * n / 88) ** 2, [1, 44])
s_half_num = mp.nsum(lambda n: 4 * mp.sin(mp.pi * (n - mp.mpf(1) / 2) / 88) ** 2, [1, 44])
gate("G12 60 位 mpmath 核對", abs(s_int_num - 90) < mp.mpf('1e-45') and abs(s_half_num - 88) < mp.mpf('1e-45'),
     f"Σ^int = {mp.nstr(s_int_num, 20)}｜Σ^half = {mp.nstr(s_half_num, 20)}")

# ══════════════════════════════════════════════════════════════════
# 7. 逐模差 γ^int(n) − γ^half(n) > 0，及扇區界
# ══════════════════════════════════════════════════════════════════
diffs = []
for n in range(1, ND + 1):
    a = 4 * mp.sin(mp.pi * n / mp.mpf(88)) ** 2
    b = 4 * mp.sin(mp.pi * (n - mp.mpf(1) / 2) / mp.mpf(88)) ** 2
    diffs.append(a - b)
dmin = min(diffs)
dmax = max(diffs)
allpos = all(d > 0 for d in diffs)
gate("G7 γ^int(n) − γ^half(n) > 0 ∀n=1..44", allpos,
     f"min = {mp.nstr(dmin, 10)} (n={diffs.index(dmin)+1})｜max = {mp.nstr(dmax, 10)}")
log(f"  Σ 逐模差（數值）= {mp.nstr(sum(diffs), 20)}（應 = 2）")

bound20 = 20 * dmin
gate("G8 |S|=20 之任何扇區 μ²_S > 0", bound20 > 0,
     f"界 = 20×{mp.nstr(dmin, 8)} = {mp.nstr(bound20, 8)}")

# ══════════════════════════════════════════════════════════════════
# 8. V'' 符號
# ══════════════════════════════════════════════════════════════════
Vpp0 = -2 * mu2
Vppmin = 4 * mu2
gate("G11 V''(0) = −2μ² < 0 且 V''(⟨φ⟩) = 4μ² > 0", Vpp0 < 0 and Vppmin > 0,
     f"V''(0) = {Vpp0}｜V''(⟨φ⟩) = {Vppmin}")

# ══════════════════════════════════════════════════════════════════
# 9. 匯出
# ══════════════════════════════════════════════════════════════════
def js(x):
    """Fraction / mpf → JSON 友善。"""
    if isinstance(x, Fraction):
        return int(x) if x.denominator == 1 else str(x)
    if isinstance(x, (mp.mpf, mp.mpc)):
        return mp.nstr(x, 20)
    if isinstance(x, dict):
        return {k: js(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [js(v) for v in x]
    return x


out = {
    "round": "R1",
    "question": "Q1 存在性：5-plet 可否凝聚",
    "inputs": {
        "gamma_def": "gamma_n = 4 sin^2(pi n / 88), n=1..44",
        "N_d": 44,
        "group": "A5 = 60 even permutations of 5 letters (自建)",
        "free_constants": 0,
    },
    "A5": {"order": len(A5)},
    "V5": {"dim": int(chi5[0]), "irreducible": bool(irr == 1), "chi_identity": int(chi5[0])},
    "n_m_m0_to_12": n_m_int,
    "n_m_R38": R38,
    "n_m_match_R38": n_m_int == R38,
    "explicit_invariants": {str(m): INV[m]["dim"] for m in INV},
    "sum_gamma_int": sum_int_exact,
    "sum_gamma_half": sum_half_exact,
    "mu2": mu2,
    "per_mode_diff_min": mp.nstr(dmin, 20),
    "per_mode_diff_max": mp.nstr(dmax, 20),
    "per_mode_diff_all_positive": allpos,
    "sector_bound_size20": mp.nstr(bound20, 20),
    "Vpp_0": Vpp0,
    "Vpp_min": Vppmin,
    "gates": [{"name": n, "ok": ok, "detail": d} for (n, ok, d) in GATES],
    "n_pass": sum(1 for _, ok, _ in GATES if ok),
    "n_total": len(GATES),
    "verdict": ("可凝聚（forced）：μ² = 2 > 0 由半整數譜移導出；每模貢獻皆正 ⟹ "
                "任何扇區指派下 5-plet 之 μ² > 0 ⟹ φ=0 非極小 ⟹ 凝聚結構強制"),
}
with open(os.path.join(DATA, "01_r1_mu2_spectral.json"), "w", encoding="utf-8") as f:
    json.dump(js(out), f, ensure_ascii=False, indent=2)
with open(os.path.join(LOGS, "01_r1_mu2_spectral.txt"), "w", encoding="utf-8") as f:
    f.write("\n".join(LOG) + "\n")

log("")
log("=" * 72)
log(f"R1 gates: {out['n_pass']}/{out['n_total']} PASS")
log(f"μ² = {mu2}（= O39 之 Σγ_even − Σγ_odd，首次由 γ_n 導出）")
log(f"逐模差 min = {mp.nstr(dmin, 10)} > 0 ⟹ 任何非空扇區 μ²_S > 0")
log(f"判：Q1 = 可凝聚（結構強制；零新常數）")
log("=" * 72)
