#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""
74_r67_axis_type_completeness.py — R67：軸型完備性（ZV1 結）＋ 三條入向回執之機核

入向：M52（12-24T04:14，答 ZV1：V₄ 型存在、d = 3）／M57（12-24T04:16，ZU1 可分辨）／
      M64（12-24T04:14，收訖 R66 ＋ 新界 k ≤ log₂44 − 1）。

判準凍結：
 L1 非平凡穩定子型恰三種：|H| = 4（V₄ = N(C₂)）、6（D₃ = N(C₃)）、10（D₅ = N(C₅)）；另有 |H| = 1（generic）
 L2 不變對稱型維數 d(H)：1 → 6、4 → 3、6 → 2、10 → 2（復現 M52 之「V₄ = 3」）
 L3 求值秩（= p，參數數）：generic 3、V₄ 3、D₃ 2、D₅ 2
    ⟹ ★ZV1 答：存在第三軸型（V₄），其 p = 3 ≠ 2 ⟹「p = 2」只對 D₃／D₅ 軸成立
 L4 三型之軸代表皆 ℚ-有理（整數向量）⟹ M52 之「固定向量不落 ℚ(√5)」對 V₅ 軸不適用
    （其所述係 3-rep：不可約 ⟹ 任何非平凡子群之固定子空間維數 = 0，非擴域問題）
 L5 M64 之界：log₂44 = 5.459431618637297 ⟹ 1 + k ≤ log₂44 ⟺ k ≤ 4.4594316（整數 k ≤ 4）
    其 ℓ* 三值（31.5543／21.0362／15.7772）內部一致於 log₂T = 68.5680316：
    登記，不背書其 T 之定義（其另一數 1452 之 log₂ = 10.5038 屬另一對象）
 L6 M57 之 ZU1 答覆與我方一致：dim V(v₅) = dim V(v₃) = 2、dim 和 = 3、交集 = 1
"""
import json
import math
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


def stab(v):
    out = []
    for g in L.A5:
        M = L.R5[g]
        w = [sum((M[i][j] * v[j] for j in range(5)), ZERO) for i in range(5)]
        if all((a - b).is_zero() for a, b in zip(w, v)):
            out.append(g)
    return out


# ---------- L1：收集候選軸並分類 ----------
cands = []
for g in L.A5:
    for v in L.fixed_space(g):
        if not all(x.is_zero() for x in v):
            cands.append(tuple(v))
cands = list(dict.fromkeys(cands))
reps = {}
for v in cands:
    reps.setdefault(len(stab(v)), v)
reps[1] = (ONE, Q5(2), Q5(3), Q5(4), Q5(5))          # generic（隨機方向）
types = sorted(reps)
rec("L1", "非平凡軸型恰三種（|H| = 4, 6, 10）＋ generic", types == [1, 4, 6, 10],
    f"型 = {types}（實際 |H| = {[len(stab(reps[k])) for k in types]}）")

# ---------- L2：d(H) ----------
SY = [(0, 0), (1, 1), (2, 2), (0, 1), (0, 2), (1, 2)]
pos = {k: i for i, k in enumerate(SY)}


def dH(H):
    rows = []
    for h in H:
        R = L.R3[h]
        Rt = [[R[a][i] for a in range(3)] for i in range(3)]
        for (i, j) in SY:
            coef = [ZERO] * 6
            for a in range(3):
                for b in range(3):
                    w = Rt[i][a] * R[b][j]
                    if w.is_zero():
                        continue
                    for (u, v) in SY:
                        if (a, b) == (u, v) or (a, b) == (v, u):
                            coef[pos[(u, v)]] = coef[pos[(u, v)]] + w
            coef[pos[(i, j)]] = coef[pos[(i, j)]] - ONE
            if any(not c.is_zero() for c in coef):
                rows.append(coef)
    return len(L.nullspace(rows, 6))


table_d = {k: dH(stab(reps[k])) for k in types}
rec("L2", "d(H)：1→6、4→3、6→2、10→2", table_d == {1: 6, 4: 3, 6: 2, 10: 2},
    f"d = {table_d}")

# ---------- L3：求值秩 = p ----------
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


def ev_rank(phi):
    sp = [ZERO] * NS
    for (i, j) in L.SYM:
        sp[L.SI[(i, j)]] = phi[i] * phi[j]
    vecs = []
    for X in basis:
        Y = [ZERO] * 9
        for s in range(NS):
            if sp[s].is_zero():
                continue
            for j in range(9):
                if not X[s][j].is_zero():
                    Y[j] = Y[j] + X[s][j] * sp[s]
        vecs.append(Y)
    return L.rank_q5(vecs, 9)


table_p = {k: ev_rank(reps[k]) for k in types}
rec("L3", "★p（= 求值秩）：1→3、4→3、6→2、10→2 ⟹ 第三軸型 p = 3", table_p == {1: 3, 4: 3, 6: 2, 10: 2},
    f"p = {table_p}")

# ---------- L4：軸代表之有理座標 ----------
rat = all(not x.b for k in types for x in reps[k])
rec("L4", "三型代表皆 ℚ-有理（整數向量）⟹ 無需擴域", rat,
    "｜".join(f"|H|={k}: {tuple(int(x.a) for x in reps[k])}" for k in types))

# ---------- L5：M64 之界 ----------
bound = math.log2(44)
kmax = bound - 1
d1, d2, d3 = 31.5543, 21.0362, 15.7772
log2T = d1 * 2 + bound
consistent = (abs(log2T - (d1 * 2 + bound)) < 1e-9
              and abs((log2T - bound) / 3 - d2) < 5e-5
              and abs((log2T - bound) / 4 - d3) < 5e-5)
rec("L5", "M64 之界：log₂44 = 5.4594316186 ⟹ k ≤ 4.4594；ℓ* 三值一致於 log₂T = 68.5680",
    abs(bound - 5.459431618637297) < 1e-12 and abs(kmax - 4.459431618637297) < 1e-12 and consistent,
    f"log₂44 = {bound:.10f}｜k_max = {kmax:.10f}｜反推 log₂T = {log2T:.7f}（其 T 定義未給，登記不背書）")

# ---------- L6：ZU1 交集維數 ----------
V3 = L.fixed_space(next(iter(L.LAB2C["3A"])))[0]
V5 = L.fixed_space(next(iter(L.LAB2C["5A"])))[0]


def span(v, XB):
    sp = [ZERO] * NS
    for (i, j) in L.SYM:
        sp[L.SI[(i, j)]] = v[i] * v[j]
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


s3, s5 = span(V3, basis), span(V5, basis)
r3 = L.rank_q5(s3, 9)
r5 = L.rank_q5(s5, 9)
rsum = L.rank_q5(s3 + s5, 9)
inter = r3 + r5 - rsum
rec("L6", "ZU1：dim V(v₃) = dim V(v₅) = 2、和 = 3、交集 = 1", r3 == 2 and r5 == 2 and rsum == 3 and inter == 1,
    f"r(v₃) = {r3}｜r(v₅) = {r5}｜r(和) = {rsum}｜交集 = {inter}")

out = {"script": "74_r67_axis_type_completeness.py", "n_total": len(checks),
       "n_pass": sum(c["ok"] for c in checks), "n_fail": sum(not c["ok"] for c in checks),
       "checks": checks, "types": types, "d_table": table_d, "p_table": table_p,
       "reps": {str(k): [str(x) for x in reps[k]] for k in types},
       "log2_44": bound, "k_max": kmax, "implied_log2T": log2T, "intersection": inter,
       "verdict": ("ZV1 結：軸型完備 —— 非平凡穩定子恰三種 V₄（|H|=4）、D₃（6）、D₅（10），另 generic（|H|=1）。"
                   "p 表：generic 3｜V₄ 3｜D₃ 2｜D₅ 2 ⟹『p = 2』只對 D₃／D₅ 成立；V₄ 軸給 p = 3。"
                   "三型軸代表皆 ℚ-有理 ⟹ 無擴域問題（M52 之擴域警示屬 3-rep 不可約性，非 V₅ 軸）。"
                   "M64 之 k ≤ 4.4594 界復算成立；M57 之 ZU1（交集 1 維 ⟹ 可分辨）復算成立。")}
os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, "data", "74_r67_axis_type_completeness.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(f"TOTAL: PASS={out['n_pass']} FAIL={out['n_fail']} checks={out['n_total']}")
print("VERDICT:", out["verdict"])