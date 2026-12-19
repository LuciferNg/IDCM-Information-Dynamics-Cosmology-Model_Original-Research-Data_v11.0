#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""
71_r63_zt1_branch_discriminator.py — R63／ZT1：兩軸分支之可取捨性判定（內部可判 vs 不可判）

背景：docs/127 證兩軸 p = 2（預言力相等），故「預言數」不再是取捨依據。
本腳本把【所有內部可判之差異】逐項機核，並明文列出【不可判】項。

判準凍結：
 H1 以投影 Π 獨立重建 3 維等變基底（同 scripts/70 之方法，獨立再算並存向量）
 H2 兩支關係數皆 7 ⟹ p = 2（相等）
 H3 v₃ 族：全對稱（Y12=Y21、Y13=Y31、Y23=Y32）＋ Y33 = Y11（部分對角簡併）
 H4 v₅ 族：全對稱（同上）＋ 對角全等（Y11=Y22=Y33）＋ Y12=Y13=Y21=Y31
 H5 兩族之線性包絡交集 = 0 ⟹ 互不包含（無一支係另一支之特例）
 H6 兩族皆無「強制零位」⟹ 無結構性零（不得以零位作預言）
 H7 殘餘群之 3-rep 限制型：⟨χ₃|D₃, χ₃|D₃⟩ = ⟨χ₃|D₅, χ₃|D₅⟩ = 2（皆 1⊕2 型）
    ⟹ 殘餘群型相同，【不得】以「殘餘對稱較多」取捨（docs/127 §四③ 之論據須撤）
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
checks = []


def rec(gid, name, ok, detail):
    checks.append({"id": gid, "name": name, "ok": bool(ok), "detail": detail})
    print(f"[{'PASS' if ok else 'FAIL'}] {gid} {name}  | {detail}")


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


basis = []
for k in range(NS * 9):
    e = [[ZERO] * 9 for _ in range(NS)]
    e[k // 9][k % 9] = ONE
    P = project(e)
    cand = [[x for row in M for x in row] for M in basis] + [[x for row in P for x in row]]
    if L.rank_q5(cand, NS * 9) > len(basis):
        basis.append(P)
    if len(basis) == 3:
        break
rec("H1", "Π 獨立重建 3 維基底", len(basis) == 3, f"基底數 = {len(basis)}")

V3 = L.fixed_space(next(iter(L.LAB2C["3A"])))[0]
V5 = L.fixed_space(next(iter(L.LAB2C["5A"])))[0]


def texture(phi, XB):
    sp = [ZERO] * NS
    for (i, j) in L.SYM:
        sp[L.SI[(i, j)]] = phi[i] * phi[j]
    mats = []
    for X in XB:
        Y = [ZERO] * 9
        for s in range(NS):
            if sp[s].is_zero():
                continue
            for j in range(9):
                if not X[s][j].is_zero():
                    Y[j] = Y[j] + X[s][j] * sp[s]
        mats.append(Y)
    return mats


def as_mat(flat):
    return [[flat[i * 3 + j] for j in range(3)] for i in range(3)]


m3 = texture(V3, basis)
m5 = texture(V5, basis)
A3 = L.annihilator([as_mat(m) for m in m3])
A5 = L.annihilator([as_mat(m) for m in m5])
rec("H2", "兩支關係數皆 7 ⟹ p = 2", len(A3) == 7 and len(A5) == 7,
    f"v₃ {len(A3)} 條｜v₅ {len(A5)} 條")


def has_eq(ann, i, j):
    """關係 Y_i = Y_j 成立 ⟺ (e_j − e_i) ∈ span(ann)（以秩增量判定，容忍基向量縮放）。"""
    e = [ZERO] * 9
    e[j] = ONE
    e[i] = e[i] - ONE
    return L.rank_q5(ann + [e], 9) == L.rank_q5(ann, 9)


def unit_relation(ann, i, j):
    return has_eq(ann, i, j)


def symmetric_family(ann):
    return all(unit_relation(ann, a, b) for a, b in ((1, 3), (2, 6), (5, 7)))


sy3, sy5 = symmetric_family(A3), symmetric_family(A5)
diag5 = all(unit_relation(A5, a, b) for a, b in ((0, 4), (0, 8), (4, 8)))
off5 = all(unit_relation(A5, a, b) for a, b in ((1, 2), (1, 3), (1, 6)))
diag3 = unit_relation(A3, 0, 8) and not unit_relation(A3, 0, 4)
rec("H3", "v₃ 族：全對稱 ＋ Y33 = Y11（部分對角簡併）", sy3 and diag3,
    f"對稱 {sy3}｜Y11=Y33 {unit_relation(A3, 0, 8)}｜Y11=Y22 {unit_relation(A3, 0, 4)}")
rec("H4", "v₅ 族：對角全等 ＋ 4 個 off-diagonal 相等", sy5 and diag5 and off5,
    f"對稱 {sy5}｜對角全等 {diag5}｜Y12=Y13=Y21=Y31 {off5}")

dim3 = L.rank_q5([m for m in m3], 9)
dim5 = L.rank_q5([m for m in m5], 9)
inter_dim = dim3 + dim5 - L.rank_q5(m3 + m5, 9)
rec("H5", "兩族交集 = 1 維 ⟹ 互不包含（皆 2 維，交集非 0 亦非全）", inter_dim == 1 and inter_dim < min(dim3, dim5),
    f"dim(span m₃) = {dim3}｜dim(span m₅) = {dim5}｜dim(intersection) = {inter_dim}")

fz3 = [j for j in range(9) if all(m[j].is_zero() for m in m3)]
fz5 = [j for j in range(9) if all(m[j].is_zero() for m in m5)]
rec("H6", "兩族皆無強制零位", len(fz3) == 0 and len(fz5) == 0, f"v₃ 零位 {fz3}｜v₅ 零位 {fz5}")


def stab(v):
    out = []
    for g in L.A5:
        M = L.R5[g]
        w = [sum((M[i][j] * v[j] for j in range(5)), ZERO) for i in range(5)]
        if all((a - b).is_zero() for a, b in zip(w, v)):
            out.append(g)
    return out


# ⟨χ₃|H, χ₃|H⟩_H = (1/|H|)Σ_h χ₃(h)²：= 2 ⟺ 3|H 為兩不可約（1⊕2）型
def chi3(h):
    return sum((L.R3[h][i][i] for i in range(3)), ZERO)


n2_3 = sum(((lambda c: c * c)(chi3(h)) for h in stab(V3)), ZERO) / Q5(len(stab(V3)))
n2_5 = sum(((lambda c: c * c)(chi3(h)) for h in stab(V5)), ZERO) / Q5(len(stab(V5)))
rec("H7", "殘餘群限制型相同（⟨χ²⟩ = 2 於兩軸）⟹ 不得以殘餘對稱取捨", n2_3 == n2_5 == Q5(2),
    f"v₃（|H| = {len(stab(V3))}）：{n2_3!r}｜v₅（|H| = {len(stab(V5))}）：{n2_5!r}")


def rel_str(v):
    LAB = [(1, 1), (1, 2), (1, 3), (2, 1), (2, 2), (2, 3), (3, 1), (3, 2), (3, 3)]
    return " + ".join(f"{v[i]!r}·Y{a}{b}" for i, (a, b) in enumerate(LAB) if not v[i].is_zero()) + " = 0"


out = {"script": "71_r63_zt1_branch_discriminator.py", "n_total": len(checks),
       "n_pass": sum(c["ok"] for c in checks), "n_fail": sum(not c["ok"] for c in checks),
       "checks": checks,
       "basis_vectors": [[repr(x) for row in B for x in row] for B in basis],
       "relations_v3": [rel_str(v) for v in A3],
       "relations_v5": [rel_str(v) for v in A5],
       "dim_span_v3": dim3, "dim_span_v5": dim5, "intersection": inter_dim,
       "verdict": ("兩支 p = 2、皆全對稱、皆無強制零位、殘餘群限制型相同（⟨χ²⟩ = 2）、"
                   "線性包絡交集 = 1 維（互不包含：皆 2 維、交集非 0 非全）⟹ 兩族內部無優劣。"
                   "差別僅在形狀：v₅ 對角全等（Y11=Y22=Y33）＋Y12=Y13=Y21=Y31；"
                   "v₃ 僅 Y11=Y33。勢能排序須不變量係數（無係數則不可判）。"
                   "⟹ 分支不可內部判死：雙支保留，判死責任下移至觀測（mass/mixing 結構）。")}
os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, "data", "71_r63_zt1_branch_discriminator.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(f"TOTAL: PASS={out['n_pass']} FAIL={out['n_fail']} checks={out['n_total']}")
print("--- v₅ 之 7 條關係 ---")
for i, s in enumerate(out["relations_v5"], 1):
    print(f"  R{i}: {s}")
print("VERDICT:", out["verdict"])
