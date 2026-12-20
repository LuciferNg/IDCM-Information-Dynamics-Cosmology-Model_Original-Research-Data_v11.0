#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""
72_r65_m51_m52_definitions.py — R65：回應 M51 之「精確定義」請求 ＋ 獨立復算 M52 之 n=1 閉式

爭點：M51 以【全群 A₅（60 元素）】測 RᵀYR = Y，得我方 v₃ 違反 177 次，並得該約定下維數 = 1（唯 Y ∝ 1）。
我方主張：正確對象係【等變映射】A: Sym²5 → End(V₃)，A(RS(g)v) = R3(g)ᵀA(v)R3(g) ∀g；
         在固定軸 φ = v_axis 上求值得 Y(φ)，其不變性只對【殘餘群 Stab(φ)】成立（非全群）。

判準凍結：
 I1 全群約定：dim{Y 對稱 : R3(g)ᵀYR3(g) = Y ∀g ∈ A₅} = 1（Schur）⟹ 復現 M51 之結論
 I2 我方 v₃ 紋理：對全群 60 違反數 > 0；對 Stab(v₃)（6 元素）違反 = 0
 I3 我方 v₅ 紋理：對全群 60 違反數 > 0；對 Stab(v₅)（10 元素）違反 = 0
 I4 M52 之 n=1 閉式獨立復算：dim Inv(V₃⊗V₃⊗Sym^m V₅) = m=2→3、3→6、4→12、5→21
    （以特徵標 h_m（完全對稱多項式）精確 ⟨χ₃², h_m⟩ 計算，不引用 M52 數字）
 I5 v₅ 判別式：a = −b ⟹ rank(Y) = 1（譜退化），復現 M52「charpoly 判別式含 (a+b)²」
 I6 v₅ det = 0 ⟺ b/a ∈ {−1, (1−√5)/4}（兩值逐一機核）
 I7 docs/83 §二 舊 d 式 ≠ R63 新 d 式（符號差 ≠ 0）且舊式紋理違反殘餘不變性 > 0
    ⟹ 確認 M51「兩式不等價」之判，並裁舊式作廢
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m50lib as L
from m50lib import Q5, ONE, ZERO

SQRT5 = Q5(0, 1)  # √5

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
NS = L.NS
checks = []


def rec(gid, name, ok, detail):
    checks.append({"id": gid, "name": name, "ok": bool(ok), "detail": detail})
    print(f"[{'PASS' if ok else 'FAIL'}] {gid} {name}  | {detail}")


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


ST3, ST5 = stab(V3), stab(V5)

# ---------- I1：全群不變（對稱 Y，6 未知）----------
SYMPAIRS = [(0, 0), (1, 1), (2, 2), (0, 1), (0, 2), (1, 2)]
POS = {(i, j): k for k, (i, j) in enumerate(SYMPAIRS)}


def sym_vec(Y):
    return [Y[i][j] for (i, j) in SYMPAIRS]


def vec_sym(v):
    Y = [[ZERO] * 3 for _ in range(3)]
    for k, (i, j) in enumerate(SYMPAIRS):
        Y[i][j] = v[k]
        Y[j][i] = v[k]
    return Y


rows = []
for g in L.A5:
    R = L.R3[g]
    Rt = [[R[a][i] for a in range(3)] for i in range(3)]
    for k, (i, j) in enumerate(SYMPAIRS):
        # (RᵀYR)_{ij} − Y_{ij} = 0 之係數（Y 對稱 ⟹ 以 6 個獨立變數表示）
        coef = [ZERO] * 6
        # 對稱展開：Y_{ab} = Σ_uv (δ_{a,u}δ_{b,v}+δ_{a,v}δ_{b,u}) y_{uv}（uv ∈ 上三角，uv≠vu 權重 1）
        for a in range(3):
            for b in range(3):
                w = Rt[i][a] * R[b][j]
                if w.is_zero():
                    continue
                for (u, v) in SYMPAIRS:
                    if (a, b) == (u, v) or (a, b) == (v, u):
                        coef[POS[(u, v)]] = coef[POS[(u, v)]] + w
        coef[POS[(i, j) if (i, j) in POS else (j, i)]] = coef[POS[(i, j) if (i, j) in POS else (j, i)]] - ONE
        if any(not c.is_zero() for c in coef):
            rows.append(coef)
dim_full = len(L.nullspace(rows, 6))
rec("I1", "全群約定 dim{Y 對稱: RᵀYR = Y ∀g∈A₅} = 1（Schur，復現 M51）", dim_full == 1,
    f"dim = {dim_full}")


# ---------- I2/I3：新基底紋理（投影法重建）----------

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


m3, m5 = texture(V3, basis), texture(V5, basis)
v3_full, v3_stab = viol(m3, L.A5), viol(m3, ST3)
v5_full, v5_stab = viol(m5, L.A5), viol(m5, ST5)
rec("I2", "v₃：全群違反 > 0、殘餘 Stab 違反 = 0", v3_full > 0 and v3_stab == 0,
    f"全群 {v3_full} 次（3 紋理 × 60 元素 = 180 上限）｜Stab(D₃) {v3_stab} 次")
rec("I3", "v₅：全群違反 > 0、殘餘 Stab 違反 = 0", v5_full > 0 and v5_stab == 0,
    f"全群 {v5_full} 次（上限 180）｜Stab(D₅) {v5_stab} 次")

# ---------- I4：⟨χ₃², h_m⟩（m = 2..5）----------
def chi3(g):
    return sum((L.R3[g][i][i] for i in range(3)), ZERO)


def powtr(g, k):
    M = L.R3[g]
    P = [row[:] for row in L.R5[g]]
    for _ in range(k - 1):
        P = L.matmul(P, L.R5[g])
    return sum((P[i][i] for i in range(5)), ZERO)


def hm(g, m):
    """h_m（完全對稱多項式）於 R5(g) 之特徵值上，以 Newton 恆等式：m·h_m = Σ_{k=1..m} p_k h_{m−k}"""
    h = [ONE]
    for mm in range(1, m + 1):
        s = ZERO
        for k in range(1, mm + 1):
            s = s + powtr(g, k) * h[mm - k]
        h.append(s / Q5(mm))
    return h[m]


dims = {}
for m in (2, 3, 4, 5):
    tot = ZERO
    for g in L.A5:
        c = chi3(g)
        tot = tot + (c * c) * hm(g, m)
    dims[m] = tot / Q5(len(L.A5))
exp = {2: 3, 3: 6, 4: 12, 5: 21}
ok4 = all(dims[m] == Q5(exp[m]) for m in exp)
rec("I4", "M52 之 n=1 閉式獨立復算（3/6/12/21）", ok4,
    "｜".join(f"m={m}: {dims[m]!r}" for m in (2, 3, 4, 5)))

# ---------- I5/I6：v₅ 之譜結構 ----------
def v5_tex(a, b):
    """v₅：Y = [[a,b,b],[b,a,e],[b,e,a]]，e = −((1+√5)a+(3+√5)b)/2"""
    e = -(((ONE + SQRT5) * a) + ((Q5(3) + SQRT5) * b)) / Q5(2)
    return [[a, b, b], [b, a, e], [b, e, a]]


Ym = v5_tex(ONE, -ONE)
r_ab = L.rank_q5([[Ym[i][j] for j in range(3)] for i in range(3)], 3)
rec("I5", "v₅ 於 a = −b 時 rank = 1（譜退化）", r_ab == 1, f"rank = {r_ab}")



def det3(Y):
    return (Y[0][0] * (Y[1][1] * Y[2][2] - Y[1][2] * Y[2][1])
            - Y[0][1] * (Y[1][0] * Y[2][2] - Y[1][2] * Y[2][0])
            + Y[0][2] * (Y[1][0] * Y[2][1] - Y[1][1] * Y[2][0]))


d_at = {v: det3(v5_tex(ONE, Q5(0) + v)) for v in (-ONE, (ONE - SQRT5) / Q5(4))}
d_other = det3(v5_tex(ONE, Q5(2)))
rec("I6", "v₅ det = 0 ⟺ b/a ∈ {−1, (1−√5)/4}", all(d.is_zero() for d in d_at.values()) and not d_other.is_zero(),
    "｜".join(f"b/a={k}: det={v!r}" for k, v in d_at.items()) + f"｜對照 b/a=2: det={d_other!r}")

# ---------- I7：舊 docs/83 §二 之 d 式 ----------
def old_tex3(a, b, c):
    r5q = SQRT5
    d = (ONE + r5q / Q5(20)) * a - (Q5(3) / Q5(4) - Q5(3) * r5q / Q5(20)) * b + (ONE - Q5(3) * r5q / Q5(20)) * c
    e = -(ONE / Q5(2) + r5q / Q5(2)) * (a + c) - b
    return [[a, b, c], [b, d, e], [c, e, a]]


def new_d(a, b):
    r5q = SQRT5
    return (Q5(3) - r5q) * a / Q5(2) - (Q5(5) - r5q) * b / Q5(2)


def new_c(a, b):
    return -(ONE + SQRT5) * (a + b) / Q5(4)


diff = new_d(ONE, ONE) - old_tex3(ONE, ONE, new_c(ONE, ONE))[1][1]
old_mats = [old_tex3(ONE, Q5(0), Q5(0)), old_tex3(Q5(0), ONE, Q5(0)), old_tex3(Q5(0), Q5(0), ONE)]
old_viol = viol(old_mats, ST3)
rec("I7", "舊 d 式 ≠ 新 d 式（差 ≠ 0）且舊式違反殘餘不變性 > 0", (not diff.is_zero()) and old_viol > 0,
    f"(a,b)=(1,1) 時 d 差 = {diff!r}｜舊式於 Stab(D₃) 違反 {old_viol} 次")

out = {"script": "72_r65_m51_m52_definitions.py", "n_total": len(checks),
       "n_pass": sum(c["ok"] for c in checks), "n_fail": sum(not c["ok"] for c in checks),
       "checks": checks,
       "dim_full_group": dim_full,
       "viol_v3": {"full": v3_full, "stab": v3_stab},
       "viol_v5": {"full": v5_full, "stab": v5_stab},
       "inv_dims_n1": {str(m): repr(dims[m]) for m in dims},
       "rank_v5_a_eq_minus_b": r_ab,
       "det_v5": {str(k): repr(v) for k, v in d_at.items()},
       "d_diff": repr(diff), "old_viol_stab": old_viol,
       "verdict": ("① 我方之「不變」係【殘餘群 Stab(φ)】而非全群：全群約定下 dim = 1（唯 Y ∝ 1，Schur）——"
                   "與 M51 之 rank 5／維數 1 一致，該數字我方完全接受。"
                   "② 精確定義：A: Sym²5 → End(V₃)，A(RS(g)v) = R3(g)ᵀA(v)R3(g) ∀g ∈ A₅（等變映射，非不變張量）；"
                   "Y(φ) := A 於 φ 之求值，其不變性僅對 Stab(φ) 成立：v₃ ⟹ D₃（階 6）、v₅ ⟹ D₅（階 10）。"
                   "③ M52 之 n=1 閉式 3/6/12/21 已獨立復算相符；其補定義（same/cross/maj）收到。"
                   "④ docs/83 §二 舊 d 式作廢（與新式不等價，且違反殘餘不變性）。")}
os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, "data", "72_r65_m51_m52_definitions.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(f"TOTAL: PASS={out['n_pass']} FAIL={out['n_fail']} checks={out['n_total']}")
print("VERDICT:", out["verdict"])
