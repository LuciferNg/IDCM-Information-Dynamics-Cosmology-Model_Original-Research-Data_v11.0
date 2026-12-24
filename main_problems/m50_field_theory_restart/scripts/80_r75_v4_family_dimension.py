#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""
80_r75_v4_family_dimension.py — R75：V₄ 型 locus 之維數 = 2（非射線、亦非 3 維）

入向：M57 R23（ZB1 答覆）附帶更正「V₄ 之聯合固定空間係 3 維族非射線（我預言 1 維錯）」。
本輪機核：用固定子空間維數公式 dim Fix(H) = (1/|H|) Σ_{g∈H} tr R5(g)。

判準凍結：
 U1 dim Fix(V₄) = 2（tr = 5,1,1,1 ⟹ (5+1+1+1)/4 = 2）
 U2 dim Fix(D₃) = 1、dim Fix(D₅) = 1（D₃／D₅ 型 locus = 射線方向，V₄ 型 = 2 維族）
 U3 V₄ 族內兩點之求值秩（p）皆 = 3 ⟹ p = 3 對族穩定（非單點巧合）
 U4 判：M57 之【定性】（族、非射線）正確；其【維數 3】錯，正解 = 2（機核）
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m50lib as L
from m50lib import Q5, ONE, ZERO

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
checks = []


def rec(gid, name, ok, detail):
    checks.append({"id": gid, "name": name, "ok": bool(ok), "detail": detail})
    print(f"[{'PASS' if ok else 'FAIL'}] {gid} {name}  | {detail}")


def order(g):
    e = tuple(range(5))
    x = g
    n = 1
    while x != e and n < 25:
        x = tuple(g[x[i]] for i in range(5))
        n += 1
    return n


def trace(g):
    return sum((L.R5[g][i][i] for i in range(5)), ZERO)


def dimfix(H):
    return sum((trace(g) for g in H), ZERO) / Q5(len(H))


def sub_group(gen):
    S = {tuple(range(5))}
    frontier = [tuple(range(5))]
    while frontier:
        x = frontier.pop()
        for g in gen:
            y = tuple(g[x[i]] for i in range(5))
            if y not in S:
                S.add(y)
                frontier.append(y)
    return sorted(S)


inv2 = [g for g in L.A5 if order(g) == 2]
a = inv2[0]
b = None
for cand in inv2:
    if cand != a and tuple(a[cand[i]] for i in range(5)) == tuple(cand[a[i]] for i in range(5)):
        b = cand
        break
V4 = sub_group([a, b])
trV4 = [trace(g) for g in V4]
dV4 = dimfix(V4)
rec("U1", "dim Fix(V₄) = 2（tr = 5,1,1,1；平均 = 2）", len(V4) == 4 and dV4 == Q5(2),
    f"|V₄| = {len(V4)}｜tr = {trV4}｜dim = {dV4!r}")

# D₃（order-6：由 order-2 + order-3 生成）、D₅（order-10）
inv3 = [g for g in L.A5 if order(g) == 3]
c = inv3[0]
inv5 = [g for g in L.A5 if order(g) == 5]
e5 = inv5[0]


def normalizer(x):
    """N(⟨x⟩) = {g : g x g⁻¹ ∈ ⟨x⟩}"""
    cyc = set()
    y = tuple(range(5))
    while y not in cyc:
        cyc.add(y)
        y = tuple(x[y[i]] for i in range(5))
    out = []
    for g in L.A5:
        ginv = [0] * 5
        for i in range(5):
            ginv[g[i]] = i
        conj = tuple(g[x[ginv[i]]] for i in range(5))
        if conj in cyc:
            out.append(g)
    return out


D3 = normalizer(c)
D5 = normalizer(e5)
dD3, dD5 = dimfix(D3), dimfix(D5)
rec("U2", "dim Fix(D₃) = 1、dim Fix(D₅) = 1 ⟹ D₃／D₅ 型 = 射線，V₄ 型 = 2 維族",
    len(D3) == 6 and len(D5) == 10 and dD3 == Q5(1) and dD5 == Q5(1),
    f"|N(⟨C₃⟩)| = {len(D3)} ⟹ dim {dD3!r}｜|N(⟨C₅⟩)| = {len(D5)} ⟹ dim {dD5!r}")

# U3：V₄ 族內兩點之求值秩
def apply_Tg(A, g):
    B = L.R3[g]
    Aa = L.RS[g]
    Bt = [[B[a_][i] for a_ in range(3)] for i in range(3)]
    out = []
    for s in range(L.NS):
        acc = [ZERO] * 9
        for t in range(L.NS):
            cf = Aa[t][s]
            if cf.is_zero():
                continue
            At = A[t]
            for j in range(9):
                if not At[j].is_zero():
                    acc[j] = acc[j] + cf * At[j]
        M = [[acc[i * 3 + j] for j in range(3)] for i in range(3)]
        Y = L.matmul(L.matmul(Bt, M), B)
        out.append([Y[i][j] for i in range(3) for j in range(3)])
    return out


def project(A):
    acc = [[ZERO] * 9 for _ in range(L.NS)]
    for g in L.A5:
        T = apply_Tg(A, g)
        for s in range(L.NS):
            for j in range(9):
                acc[s][j] = acc[s][j] + T[s][j]
    n = Q5(len(L.A5))
    return [[acc[s][j] / n for j in range(9)] for s in range(L.NS)]


basis = []
for k in range(L.NS * 9):
    e = [[ZERO] * 9 for _ in range(L.NS)]
    e[k // 9][k % 9] = ONE
    P = project(e)
    cand = [[x for row in M for x in row] for M in basis] + [[x for row in P for x in row]]
    if L.rank_q5(cand, L.NS * 9) > len(basis):
        basis.append(P)
    if len(basis) == 3:
        break


def ev_rank(phi):
    sp = [ZERO] * L.NS
    for (i, j) in L.SYM:
        sp[L.SI[(i, j)]] = phi[i] * phi[j]
    vecs = []
    for X in basis:
        Y = [ZERO] * 9
        for s in range(L.NS):
            if sp[s].is_zero():
                continue
            for j in range(9):
                if not X[s][j].is_zero():
                    Y[j] = Y[j] + X[s][j] * sp[s]
        vecs.append(Y)
    return L.rank_q5(vecs, 9)


# 於 Fix(V₄) 取兩個獨立點（解 (R5(g)−I)v = 0 ∀g∈V₄）
rows = []
for g in V4:
    M = L.R5[g]
    for i in range(5):
        rows.append([M[i][j] - (ONE if i == j else ZERO) for j in range(5)])
null = L.nullspace(rows, 5)
p1 = tuple(null[0]) if null else None
p2 = tuple(null[1]) if len(null) > 1 else None
r1 = ev_rank(p1) if p1 else -1
r2 = ev_rank(p2) if p2 else -1
rec("U3", "V₄ 族內兩基點之求值秩（p）皆 = 3 ⟹ p = 3 對族穩定", len(null) == 2 and r1 == 3 and r2 == 3,
    f"dim 零空間 = {len(null)}｜p(點1) = {r1}｜p(點2) = {r2}")

rec("U4", "判：M57 之定性（族、非射線）正確；維數 3 錯，正解 = 2", dV4 == Q5(2) and len(null) == 2,
    "dim Fix(V₄) = 2（機器：跡平均法 ＋ 零空間法，兩路皆 2）")

out = {"script": "80_r75_v4_family_dimension.py", "n_total": len(checks),
       "n_pass": sum(c["ok"] for c in checks), "n_fail": sum(not c["ok"] for c in checks),
       "checks": checks, "dim_fix": {"V4": repr(dV4), "D3": repr(dD3), "D5": repr(dD5)},
       "trace_V4": [repr(x) for x in trV4], "p_at_V4_points": [r1, r2],
       "verdict": ("V₄ 型 locus 之維數 = 2（dim Fix(V₄) 由跡平均 (5+1+1+1)/4 = 2，"
                   "並以零空間法獨立複核）⟹ M57 之『係族、非射線』定性正確，但維數 3 錯（正解 2）。"
                   "D₃／D₅ 型之 dim Fix = 1（射線）。V₄ 族內兩基點之 p 皆 3 ⟹ p = 3 對族穩定。")}
os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, "data", "80_r75_v4_family_dimension.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(f"TOTAL: PASS={out['n_pass']} FAIL={out['n_fail']} checks={out['n_total']}")
print("VERDICT:", out["verdict"])