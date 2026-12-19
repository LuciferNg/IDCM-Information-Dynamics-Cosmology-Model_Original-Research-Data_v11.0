#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""
70_r63_ak7_correct_basis.py — R63／AK7：以【投影算子】重建正確等變基底（不靠生成元方程）

為何改用投影：R3 非正交 ⟹ g ↦ (Y ↦ BᵀYB) 非線性表示，生成元方程不足；
但 T_g(A)(v) := B_gᵀ·A(RS(g)v)·B_g 滿足 T_g T_h = T_{gh}（同態）⟹ Π = (1/60)Σ T_g 係投影算子。
維數核對：(1/60)Σ_g tr(RS(g))·χ₃(g)² = dim Hom_A₅(Sym²5, End V₃) = 3。

判準凍結：
 G1 由 Π 取得 3 個獨立向量（= 特徵標預測之 3）
 G2 每個基底向量皆為不動點（T_g A = A ∀g，違反 0）
 G3 新 v₅ 紋理滿足 R3ᵀYR3 = Y（違反 0）
 G4 新 v₃ 紋理滿足 R3ᵀYR3 = Y（違反 0）——舊基底為 12 次
 G5 rank(v₃) = rank(v₅) = 2（= 固定子上限）
 G6 關係數 v₃ = v₅ = 7 ⟹ p = 2 相等（R42 §三 之「v₅ 多 1」不成立）
 G7 「尖銳關係 Y33 = Y11」在正確基底下【存活】（若成立 ⟹ 該關係非約定產物）
 G8 齊次性 Y(λφ) = λ²Y(φ)（λ = 3）⟹ CP 定理不受影響
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m50lib as L
from m50lib import Q5, ONE, ZERO

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
NS = L.NS
NUNK = NS * 9
checks = []


def rec(gid, name, ok, detail):
    checks.append({"id": gid, "name": name, "ok": bool(ok), "detail": detail})
    print(f"[{'PASS' if ok else 'FAIL'}] {gid} {name}  | {detail}")


def mat_from_vec(vec):
    return [[vec[s * 9 + j] for j in range(9)] for s in range(NS)]


def vec_from_mat(A):
    return [A[s][j] for s in range(NS) for j in range(9)]


def apply_Tg(A, g):
    B = L.R3[g]
    Aa = L.RS[g]
    Bt = [[B[a][i] for a in range(3)] for i in range(3)]
    out = []
    for s in range(NS):
        acc = [ZERO] * 9
        for t in range(NS):
            c = Aa[t][s]
            if c.is_zero():
                continue
            At = A[t]
            for j in range(9):
                if not At[j].is_zero():
                    acc[j] = acc[j] + c * At[j]
        M = [[acc[i * 3 + j] for j in range(3)] for i in range(3)]
        Y = L.matmul(L.matmul(Bt, M), B)
        out.append([Y[i][j] for i in range(3) for j in range(3)])
    return out


def project(A):
    acc = [[ZERO] * 9 for _ in range(NS)]
    for g in L.A5:
        T = apply_Tg(A, g)
        for s in range(NS):
            for j in range(9):
                acc[s][j] = acc[s][j] + T[s][j]
    n = Q5(len(L.A5))
    return [[acc[s][j] / n for j in range(9)] for s in range(NS)]


# ---- G1：以標準基逐個投影，取 3 個獨立 ----
found = []
for k in range(NUNK):
    e = [[ZERO] * 9 for _ in range(NS)]
    e[k // 9][k % 9] = ONE
    P = project(e)
    vecs = [vec_from_mat(M) for M in found] + [vec_from_mat(P)]
    if L.rank_q5(vecs, NUNK) > len(found):
        found.append(P)
    if len(found) == 3:
        break
rec("G1", "Π 取得 3 個獨立基底向量", len(found) == 3, f"取得 {len(found)} 個")

# ---- G2：不動點 ----
bad = 0
for A in found:
    for g in L.A5:
        T = apply_Tg(A, g)
        if any(not (T[s][j] - A[s][j]).is_zero() for s in range(NS) for j in range(9)):
            bad += 1
rec("G2", "基底向量皆為 T_g 之不動點", bad == 0, f"違反 {bad} 次")


def texture(phi, XB):
    sp = [ZERO] * NS
    for (i, j) in L.SYM:
        sp[L.SI[(i, j)]] = phi[i] * phi[j]
    mats = []
    for X in XB:
        Y = [[ZERO] * 3 for _ in range(3)]
        for s in range(NS):
            if sp[s].is_zero():
                continue
            for j in range(9):
                if not X[s][j].is_zero():
                    Y[j // 3][j % 3] = Y[j // 3][j % 3] + X[s][j] * sp[s]
        mats.append(Y)
    return mats


V3 = L.fixed_space(next(iter(L.LAB2C["3A"])))[0]
V5 = L.fixed_space(next(iter(L.LAB2C["5A"])))[0]


def stab(v):
    out = []
    for g in L.A5:
        M = L.R5[g]
        w = [sum((M[i][j] * v[j] for j in range(5)), ZERO) for i in range(5)]
        if all((a - b).is_zero() for a, b in zip(w, v)):
            out.append(g)
    return out


def viol(mats, els):
    bad = 0
    for h in els:
        R = L.R3[h]
        Rt = [[R[a][i] for a in range(3)] for i in range(3)]
        for Y in mats:
            Yn = L.matmul(L.matmul(Rt, Y), R)
            if any(not (Yn[i][j] - Y[i][j]).is_zero() for i in range(3) for j in range(3)):
                bad += 1
    return bad


m3 = texture(V3, found)
m5 = texture(V5, found)
v5b = viol(m5, stab(V5))
v3b = viol(m3, stab(V3))
rec("G3", "新 v₅ 紋理滿足 R3ᵀYR3 = Y", v5b == 0, f"違反 {v5b} 次")
rec("G4", "★新 v₃ 紋理滿足 R3ᵀYR3 = Y", v3b == 0, f"違反 {v3b} 次（舊基底 12）")

r3 = L.rank_q5([L.flat(m) for m in m3], 9)
r5 = L.rank_q5([L.flat(m) for m in m5], 9)
rec("G5", "rank(v₃) = rank(v₅) = 2", r3 == 2 and r5 == 2, f"rank(v₃) = {r3}｜rank(v₅) = {r5}")

ann3 = L.annihilator(m3)
ann5 = L.annihilator(m5)
rec("G6", "關係數 v₃ = v₅ = 7 ⟹ p 相等", len(ann3) == 7 and len(ann5) == 7,
    f"v₃：{len(ann3)} 條（p = {9 - len(ann3)}）｜v₅：{len(ann5)} 條（p = {9 - len(ann5)}）")

sharp = any(v[0] == -ONE and all(v[i].is_zero() for i in range(1, 8)) and v[8] == ONE for v in ann3)
rec("G7", "★尖銳關係 Y33 = Y11 在正確基底下【存活】", sharp, f"含 −Y11+Y33：{sharp}（故該關係非約定產物）")

lam = Q5(3)
ms = texture([lam * x for x in V3], found)
hom = all(ms[k][i][j] == (lam * lam) * m3[k][i][j] for k in range(3) for i in range(3) for j in range(3))
rec("G8", "齊次性 Y(λφ) = λ²Y(φ)", hom, "λ = 3")


def rel_str(v):
    LAB = [(1, 1), (1, 2), (1, 3), (2, 1), (2, 2), (2, 3), (3, 1), (3, 2), (3, 3)]
    return " + ".join(f"{v[i]!r}·Y{a}{b}" for i, (a, b) in enumerate(LAB) if not v[i].is_zero()) + " = 0"


out = {"script": "70_r63_ak7_correct_basis.py", "n_total": len(checks),
       "n_pass": sum(c["ok"] for c in checks), "n_fail": sum(not c["ok"] for c in checks),
       "checks": checks, "n_basis": len(found),
       "rank3": r3, "rank5": r5, "ann3": len(ann3), "ann5": len(ann5),
       "viol3": v3b, "viol5": v5b, "sharp_present": sharp,
       "relations_v3": [rel_str(v) for v in ann3]}
os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, "data", "70_r63_ak7_correct_basis.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(f"TOTAL: PASS={out['n_pass']} FAIL={out['n_fail']} checks={out['n_total']}")
print("--- v₃ 之 7 條關係（新基底）---")
for i, s in enumerate(out["relations_v3"], 1):
    print(f"  R{i}: {s}")
