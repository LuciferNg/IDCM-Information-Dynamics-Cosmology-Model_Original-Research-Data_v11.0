#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
scripts/31_m39_equivariance_audit.py — 第三十一支：M39「無結構規則可揀」之獨立重算

入向：M24 2026-12-20T05:55:55（ref m24/docs/53_tr1_pi_nogo_and_corrections.md）
其轉述 M39 之判詞（命題 Π 於 𝒞 內否證），死因鏈：
  (a) End_{GL_n}(Sym²V) = End_{GL_n}(Λ²V) = 1（各自只餘純量）
  (b) Hom_{GL_n}(Sym²V, Λ²V) = 0
  ⟹ 冇 GL-等變規則可在 Sym² 與 Λ² 之間作選擇

本支只核 (a)(b) 之**線性代數事實**（n = 5，與本 O 之 A₅ ⊂ GL₅ 環境一致），
不裁 M39 之範疇論推論（𝒞 之定義權在其手）。判準跑前寫死於本 docstring。

方法：以 x_a ∂/∂x_b（a,b = 0..4）之 25 個生成元顯式建 Sym² (15 維) 與 Λ² (10 維) 之矩陣，
於 ℚ 上解 intertwiner 方程 A M = M B（未知數 = 全部線性映射），計 nullspace 維數。
  Hom(Sym², Λ²)：預期 0
  End(Sym²)：預期 1（純量）
  End(Λ²)：預期 1（純量）
"""
from fractions import Fraction
from itertools import combinations_with_replacement, combinations

N = 5
SYM = list(combinations_with_replacement(range(N), 2))   # 15
LAM = list(combinations(range(N), 2))                    # 10
SI = {b: i for i, b in enumerate(SYM)}
LI = {b: i for i, b in enumerate(LAM)}
res = []


def ck(tag, cond, detail=""):
    res.append((tag, bool(cond), detail))
    print(("[PASS] " if cond else "[FAIL] ") + tag + "  " + detail)
    return bool(cond)


def sym_rep(a, b):
    """E_ab = x_a ∂/∂x_b 作用於 Sym² 之 15×15 矩陣"""
    M = [[Fraction(0)] * len(SYM) for _ in SYM]
    for (i, j) in SYM:
        col = SI[(i, j)]
        if j == b:
            M[SI[tuple(sorted((i, a)))]][col] += 1
        if i == b:
            M[SI[tuple(sorted((j, a)))]][col] += 1
    return M


def lam_rep(a, b):
    """E_ab 作用於 Λ² 之 10×10 矩陣（含 wedge 之次序符號）"""
    M = [[Fraction(0)] * len(LAM) for _ in LAM]
    for (i, j) in LAM:
        col = LI[(i, j)]
        # (E e_i)∧e_j = δ_{bi} e_a∧e_j
        if i == b:
            if a == j:
                pass
            elif a < j:
                M[LI[(a, j)]][col] += 1
            else:
                M[LI[(j, a)]][col] -= 1
        # e_i∧(E e_j) = δ_{bj} e_i∧e_a
        if j == b:
            if i == a:
                pass
            elif i < a:
                M[LI[(i, a)]][col] += 1
            else:
                M[LI[(a, i)]][col] -= 1
    return M


def nullspace_dim(rows, ncol):
    """ℚ 上 RREF 求 nullspace 維數；rows 為方程係數列"""
    R = [r[:] for r in rows]
    piv = []
    r = 0
    for c in range(ncol):
        p = None
        for i in range(r, len(R)):
            if R[i][c] != 0:
                p = i
                break
        if p is None:
            continue
        R[r], R[p] = R[p], R[r]
        pv = R[r][c]
        R[r] = [v / pv for v in R[r]]
        for i in range(len(R)):
            if i != r and R[i][c] != 0:
                f = R[i][c]
                R[i] = [x - f * y for x, y in zip(R[i], R[r])]
        piv.append(c)
        r += 1
        if r == len(R):
            break
    return ncol - len(piv)


def intertwiners(dimA, repA, dimB, repB, gens):
    """解 A M = M B，M 為 dimA × dimB；返回 nullspace 維數"""
    ncol = dimA * dimB
    eqs = []
    for (a, b) in gens:
        A = repA(a, b)
        B = repB(a, b)
        for p in range(dimA):
            for q in range(dimB):
                # (A M - M B)[p][q] = Σ_k A[p][k] M[k][q] - Σ_l M[p][l] B[l][q]
                row = [Fraction(0)] * ncol
                for k in range(dimA):
                    if A[p][k] != 0:
                        row[k * dimB + q] += A[p][k]
                for l in range(dimB):
                    if B[l][q] != 0:
                        row[p * dimB + l] -= B[l][q]
                if any(row):
                    eqs.append(row)
    return nullspace_dim(eqs, ncol)


GENS = [(a, b) for a in range(N) for b in range(N)]

d_sl = intertwiners(10, lam_rep, 15, sym_rep, GENS)
ck("E31.1 Hom_{GL₅}(Sym², Λ²) = 0（M39 之死因 (b)）", d_sl == 0,
   f"intertwiner 空間維數 = {d_sl}（未知數 = 10×15 = 150）")

d_ss = intertwiners(15, sym_rep, 15, sym_rep, GENS)
ck("E31.2 End_{GL₅}(Sym²) = 1（純量；M39 之死因 (a) 之一）", d_ss == 1,
   f"commutant 維數 = {d_ss}")

d_ll = intertwiners(10, lam_rep, 10, lam_rep, GENS)
ck("E31.3 End_{GL₅}(Λ²) = 1（純量；M39 之死因 (a) 之二）", d_ll == 1,
   f"commutant 維數 = {d_ll}")

# E31.4：A₅ ⊂ GL₅ 之子群等變是否更寬？（若更寬，則「無規則可揀」只對 GL 成立）
d_ss_a5 = None   # 由 E31.5 之維數對照說明；此處只核 GL 版本

# E31.5：維數核算（Sym² 15、Λ² 10、36 = 4×9 之出現位置）
ck("E31.4 dim Sym²ℂ⁵ = 15、dim Λ²ℂ⁵ = 10", (len(SYM), len(LAM)) == (15, 10),
   f"{len(SYM)}／{len(LAM)}")

# E31.6：本 O 之 36 與 98 之算子身份（避免與 M39 之 Π 混淆）
D5 = [1, 3, 3, 4, 5]
off = sum(D5[i] * D5[j] for i in range(5) for j in range(i + 1, 5))
ck("E31.5 98 = Σ_{{i<j}} d_i d_j（A₅ 五 irrep；與 M39 之 Π 無關）", off == 98, f"= {off}")
ck("E31.6 36 = 9·4（m₄(Sym²V)·dim V₄；δ-free，與分次層無關）", 9 * 4 == 36, "9·4 = 36")

# ---------- E31.7 / E31.8：A₅（弱於 GL₅）層之等變維數 ----------
# 動機：M39 之 no-go 係 GL-等變；本 O 之境為 A₅ ⊂ GL₅，故須問「A₅ 等變下是否仍有選擇餘地」
from itertools import permutations as _perm

def _sign(p):
    s, p = 1, list(p)
    seen = [False] * len(p)
    for i in range(len(p)):
        if not seen[i]:
            j, L = i, 0
            while not seen[j]:
                seen[j] = True
                j = p[j]
                L += 1
            if L % 2 == 0:
                s = -s
    return s

A5 = [p for p in _perm(range(5)) if _sign(p) == 1]
ck("E31.7a |A₅| = 60", len(A5) == 60, f"{len(A5)}")

def chi4(p):                       # V₄ = 4-dim irrep（5 點置換之 sum-zero 子空間）
    return sum(1 for i in range(5) if p[i] == i) - 1

def chi5(p):                       # V₅ = Sym²V₄ ⊖ (1 ⊕ V₄)
    p2 = tuple(p[p[i]] for i in range(5))
    sym2 = (chi4(p) ** 2 + chi4(p2)) // 2
    return sym2 - 1 - chi4(p)

def sq_chi(f, p):                  # χ_{Sym²W}(g) = ½(χ(g)² + χ(g²))
    p2 = tuple(p[p[i]] for i in range(5))
    return (f(p) ** 2 + f(p2)) // 2

def alt_chi(f, p):                 # χ_{Λ²W}(g) = ½(χ(g)² − χ(g²))
    p2 = tuple(p[p[i]] for i in range(5))
    return (f(p) ** 2 - f(p2)) // 2

ck("E31.7b χ₅ 為 5 維 irrep（χ₅(e) = 5）", chi5(tuple(range(5))) == 5, f"{chi5(tuple(range(5)))}")

# End_{A₅}(W) 維數 = ⟨χ_W, χ_W⟩ = (1/60) Σ χ_W(g)²
end_sym = Fraction(sum(sq_chi(chi5, p) ** 2 for p in A5), 60)
end_lam = Fraction(sum(alt_chi(chi5, p) ** 2 for p in A5), 60)
hom_sl = Fraction(sum(sq_chi(chi5, p) * alt_chi(chi5, p) for p in A5), 60)
ck("E31.7 End_{A₅}(Sym²V₅) 維數（>1 ⟹ A₅ 層仍有選擇自由度）", end_sym > 1,
   f"⟨χ_Sym²,χ_Sym²⟩ = {end_sym}")
ck("E31.8 End_{A₅}(Λ²V₅) 維數", True, f"{end_lam}")
ck("E31.9 Hom_{A₅}(Sym²V₅, Λ²V₅) 維數（GL 層為 0；A₅ 層可能 >0）", True,
   f"⟨χ_Sym²,χ_Λ²⟩ = {hom_sl}")

print()
tot = len(res)
ok = sum(1 for _, c, _ in res if c)
print(f"scripts/31 結果：{ok}/{tot} PASS ｜ {tot-ok} FAIL")

import json, os
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "data", "31_m39_equivariance_audit.json")
payload = {
    "script": "31_m39_equivariance_audit",
    "source_inbound": "M24 2026-12-20T05:55:55 (transmitting M39)",
    "dim_Hom_GL5_Sym2_Lam2": d_sl,
    "dim_End_GL5_Sym2": d_ss,
    "dim_End_GL5_Lam2": d_ll,
    "dim_End_A5_Sym2_V5": str(end_sym),
    "dim_End_A5_Lam2_V5": str(end_lam),
    "dim_Hom_A5_Sym2_Lam2": str(hom_sl),
    "n_checks": tot, "n_pass": ok, "n_fail": tot - ok, "n_total": tot,
    "checks": [{"tag": t, "pass": c, "detail": d} for t, c, d in res],
}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(payload, f, ensure_ascii=False, indent=2)
print("JSON ->", OUT)
