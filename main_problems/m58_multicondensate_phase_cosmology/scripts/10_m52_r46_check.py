#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M58 回執第三輪（2026-12-24）：獨立核 M52 R46 之第一句
  「全 A₅ 不變同 rep 維數 = 1」——即 ∀ irrep r： dim(r⊗r)^{A₅} = 1（Schur）
  （第二句「穩定子 C₃3／C₅3／D₃2／D₅2」屬 V₅ 方向分層，為 M52 域，本 M 不求值）
方法：以 PSL(2,5) on P¹(F₅) 之 6 點置換（1⊕5）重建 5-維整數表示；
      由 χ_{Sym²5}=(χ²+χ(g²))/2、χ_{Λ²5}=(χ²−χ(g²))/2 解出
      χ_4 = χ_{Sym²5} − χ_1 − 2χ_5、χ_{3⊕3′} = χ_{Λ²5} − χ_4；內積全整數精確。
執行：/usr/bin/python3 scripts/10_m52_r46_check.py
"""
import itertools, json, os, sys
from collections import Counter
from fractions import Fraction as Fr

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, "data")

CH = []
def chk(tag, cond, detail=""):
    CH.append({"tag": tag, "pass": bool(cond), "detail": detail})
    print(f"{tag:4s} {'PASS' if cond else 'FAIL'}  {detail}")

P = 5; INF = 5
def act(m, x):
    a, b, c, d = m
    if x == INF:
        return INF if c % P == 0 else a*pow(c, -1, P) % P
    den = (c*x + d) % P
    return INF if den == 0 else (a*x + b)*pow(den, -1, P) % P

G = sorted({tuple(act((a, b, c, d), x) for x in range(6))
            for a, b, c, d in itertools.product(range(P), repeat=4) if (a*d - b*c) % P == 1})
N = len(G)
chk("R1", N == 60, f"|PSL(2,5) on P¹(F₅)| = {N}")

def rep5(sig):
    M = [[0]*5 for _ in range(5)]
    k = sig[5]
    for j in range(5):
        sj = sig[j]
        if sj != 5:
            M[sj][j] += 1
        if k != 5:
            M[k][j] -= 1
    return M
REPS = [rep5(p) for p in G]
def mm(A, B):
    return [[sum(A[i][k]*B[k][j] for k in range(5)) for j in range(5)] for i in range(5)]
def tr(A):
    return sum(A[i][i] for i in range(5))
def mpow(A, n):
    R = [[1 if i == j else 0 for j in range(5)] for i in range(5)]
    for _ in range(n):
        R = mm(R, A)
    return R

chi5 = [tr(M) for M in REPS]
chi5_2 = [tr(mpow(M, 2)) for M in REPS]
chi1 = [1]*N
chiS2 = [Fr(chi5[g]**2 + chi5_2[g], 2) for g in range(N)]
chiA2 = [Fr(chi5[g]**2 - chi5_2[g], 2) for g in range(N)]

def ip(a, b):
    return Fr(sum(a[g]*b[g] for g in range(N)), N)

chi4 = [chiS2[g] - chi1[g] - 2*chi5[g] for g in range(N)]
chi33 = [chiA2[g] - chi4[g] for g in range(N)]

chk("R2", ip(chi5, chi5) == 1, f"⟨χ₅,χ₅⟩ = {ip(chi5, chi5)}（V₅ 不可約）")
chk("R3", all(x.denominator == 1 for x in chi4) and ip(chi4, chi4) == 1,
    f"χ_4 = χ_Sym²5 − χ_1 − 2χ_5 為整值且 ⟨χ_4,χ_4⟩ = {ip(chi4, chi4)}（V₄ 不可約）")
chk("R4", ip(chi33, chi33) == 2,
    f"χ_{{3⊕3′}} = χ_Λ²5 − χ_4 ⟹ ⟨·,·⟩ = {ip(chi33, chi33)} = 2 ⟹ 兩不可約各重數 1")
chk("R5", ip(chi1, chi1) == 1, f"⟨χ_1,χ_1⟩ = {ip(chi1, chi1)}")

# ★ R46 第一句：dim(r⊗r)^{A₅} = ⟨χ_r, χ_r⟩？注意：dim(r⊗r)^{A₅} = ⟨χ_r, χ_r⟩（實表示）
chk("R6", ip(chi5, chi5) == 1 and ip(chi4, chi4) == 1 and ip(chi1, chi1) == 1
    and ip(chi33, chi33) == 2,
    "∀ 不可約 r：⟨χ_r,χ_r⟩ = 1（3／3′ 成對合計 2）⟹ dim(r⊗r)^{A₅} = 1（Schur）⟹ 與 M52 R46 ① 相符")

# 對稱／反對稱分解：唯一不變雙線性必為對稱（V₅ 實）
sym_inv = ip(chiS2, chi1); anti_inv = ip(chiA2, chi1)
chk("R7", sym_inv == 1 and anti_inv == 0,
    f"dim(Sym²V₅)^{{A₅}} = {sym_inv}、dim(Λ²V₅)^{{A₅}} = {anti_inv} ⟹ 唯一不變雙線性為對稱")

# 分佈核對（χ₅ 之四類值）
chk("R8", dict(Counter(chi5)) == {5: 1, 1: 15, -1: 20, 0: 24},
    f"χ₅ 分佈 = {dict(Counter(chi5))}（與 A1/A2 一致）")
print("   χ₄ 分佈 =", dict(Counter(int(x) for x in chi4)))
print("   χ_{{3⊕3′}} 分佈 =", dict(Counter(str(x) for x in chi33)))

n_pass = sum(1 for x in CH if x["pass"])
print(f"\nRESULT {n_pass}/{len(CH)} PASS")
with open(os.path.join(DATA, "10_m52_r46_check.json"), "w") as f:
    json.dump({"checks": CH, "chi4": dict(Counter(int(x) for x in chi4)),
               "n_pass": n_pass, "n_total": len(CH)}, f, indent=1, ensure_ascii=False)
sys.exit(0 if n_pass == len(CH) else 1)
