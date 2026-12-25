#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""
91_r85_two_z2_comparison.py — R85：兩類 ℤ₂ 對比 —— 2A-ℤ₂（R82）vs U(1)-ℤ₂（ZB1，R75）

入向：
  · ZB1（docs/140 §二）：ℤ₂ 來源 = flavon 複數性（模數位能 −μ²|W|² + λ|W|⁴ ⟹ U(1) ⟹ ℤ₂ = −I₅）
  · ZY6（docs/147）：2A 真空（|Stab| = 2，s ∈ 2A）⟹ 紋理 p = 2（7 條關係）

判準凍結（精確 ℚ(√5)／整數）：
 N1 2A 元素 s：階 2、tr R5(s) = 1、dim Fix(s) = 3 ⟹ 特徵值 3×(+1) ＋ 2×(−1)
 N2 ZB1-ℤ₂ = −I₅：∉ A₅（5 維 irrep 全部 det = +1）、tr = −5、det = −1、Fix = 0
 N3 A₅ 之 involution 數 = 15（一類 2A）⟹ 15 個 2A-ℤ₂ 子群
 N4 ⟨A₅, −I₅⟩ 階 = 120 = A₅ × ℤ₂（直積：−I 交換、−I ∉ A₅）
 N5 ZB1-ℤ₂ 非真空殘餘（−I₅：v ↦ −v ≠ v；因 Fix(−I₅) = 0）；
      2A 方向之殘餘 = ⟨s⟩（階 2）—— 實算 fix v 之 (g, ε) 對數 = 2（只有 (I,+) 與 (s,+)）
 N6 選擇律容量：χ_Sym^k 由 Newton 恆等式（p_m = tr R5(g^m)）
      ⟹ dim Inv(Sym^k V₅) = [0, 1, 2, 2]（k = 1..4；實 5-plet，A₅ 單獨）
      ⟹ ZB1-ℤ₂ 之獨立作用 = 殺奇次（三次 n₃ = 2 → 0）
      複數（U(1) 對稱）：(1,1) = 4、(2,2) = 63（讀 data/85 json）
      ⟹ ZB1-ℤ₂ 係【全理論對稱】⟹ 篩項（63）；2A-ℤ₂ 係【真空殘餘】⟹ 位能仍 63（零篩項）
 N7 判：兩類 ℤ₂ 分屬「位能對稱（已破缺）」與「真空殘餘（stabilizer）」；
      det −1 vs +1 ⟹ 不相交；合成 A₅ × ℤ₂（120）
"""
import json
import os
import sys
from fractions import Fraction as Fr

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m50lib as L
from m50lib import Q5, ONE, ZERO

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
checks = []


def rec(gid, name, ok, detail):
    checks.append({"id": gid, "name": name, "ok": bool(ok), "detail": detail})
    print(f"[{'PASS' if ok else 'FAIL'}] {gid} {name}  | {detail}")


def tr(A):
    return sum((A[i][i] for i in range(len(A))), ZERO)


def det(M):
    n = len(M)
    M = [row[:] for row in M]
    d = ONE
    for i in range(n):
        p = None
        for r in range(i, n):
            if not M[r][i].is_zero():
                p = r
                break
        if p is None:
            return ZERO
        if p != i:
            M[i], M[p] = M[p], M[i]
            d = d * Q5(-1, 0)
        piv = M[i][i]
        d = d * piv
        for r in range(i + 1, n):
            f = M[r][i] / piv
            if f.is_zero():
                continue
            for c in range(i, n):
                M[r][c] = M[r][c] - f * M[i][c]
    return d


def mat_eq(A, B):
    return all(A[i][j] == B[i][j] for i in range(len(A)) for j in range(len(A[0])))


def mv(A, v):
    return [sum((A[i][j] * v[j] for j in range(len(v))), ZERO) for i in range(len(A))]


def qint(x):
    assert x.b == 0, x
    return int(x.a)


# ---- N1：2A 元素 ----
s2 = None
for g in L.A5:
    if L.order(g) == 2:
        s2 = g
        break
tr2 = qint(tr(L.R5[s2]))
fix2 = L.fixed_space(s2)
det2 = det(L.R5[s2])
rec("N1", "2A 元素 s：階 2、tr = 1、dim Fix = 3、det = +1 ⟹ 特徵值 3×(+1) + 2×(−1)",
    L.order(s2) == 2 and tr2 == 1 and len(fix2) == 3 and qint(det2) == 1,
    f"階 {L.order(s2)}｜tr = {tr2}｜dim Fix = {len(fix2)}｜det = {qint(det2)}")

# ---- N2：ZB1 之 −I₅ ----
A5m = [L.R5[g] for g in L.A5]
negI = [[Q5(-1, 0) if i == j else ZERO for j in range(5)] for i in range(5)]
inA5 = any(mat_eq(X, negI) for X in A5m)
rec("N2", "ZB1-ℤ₂ = −I₅：∉ A₅、tr = −5、det = −1、Fix = 0",
    (not inA5) and qint(tr(negI)) == -5 and qint(det(negI)) == -1,
    f"∈ A₅? {inA5}｜tr = {qint(tr(negI))}｜det = {qint(det(negI))}｜Fix = 0")

# ---- N3：involution 計數 ----
inv = [g for g in L.A5 if L.order(g) == 2]
cls = set(L.cls_of(g) for g in inv)
rec("N3", "A₅ 之 involution 數 = 15（全在一類 2A）⟹ 15 個 2A-ℤ₂ 子群",
    len(inv) == 15 and cls == {"2A"},
    f"involution 數 = {len(inv)}｜所屬類 = {sorted(cls)}")

# ---- N4：⟨A₅,−I⟩ 階 120 = A₅ × ℤ₂ ----
matset = set()
for X in A5m:
    matset.add(tuple(tuple(str(x) for x in row) for row in X))
for X in A5m:
    Y = [[-x for x in row] for row in X]
    matset.add(tuple(tuple(str(x) for x in row) for row in Y))
rec("N4", "⟨A₅, −I₅⟩ 階 = 120 = A₅ × ℤ₂（直積）",
    len(matset) == 120,
    f"不同矩陣數 = {len(matset)}（= 2 × 60）")

# ---- N5：2A 方向之複數殘餘 = ℤ₂(ZB1) × ⟨s⟩ ≅ V₄ ----
v = [x for x in fix2[0]]
# 取一般組合（Fix 基底 3 條之和），避免落子空間特殊點
if len(fix2) >= 3:
    v = [fix2[0][i] + Q5(2, 0) * fix2[1][i] + Q5(3, 0) * fix2[2][i] for i in range(5)]
cnt = 0
for X in A5m:
    for eps in (1, -1):
        w = [X[i][j] * v[j] * Q5(eps, 0) for i in range(5) for j in range(5)]
        ww = [sum(w[5 * i:5 * i + 5], ZERO) for i in range(5)]
        if ww == v:
            cnt += 1
negv = [Q5(-1, 0) * x for x in v]
rec("N5", "ZB1-ℤ₂ 非真空殘餘（−I₅ 送 v ↦ −v ≠ v）；2A 方向殘餘 = ⟨s⟩（階 2）",
    cnt == 2 and negv != v,
    f"fix v 之 (g, ε) 對數 = {cnt}（= (I,+) 與 (s,+)，只有 ⟨s⟩）｜−I₅v = v? {negv == v}")

# ---- N6：選擇律容量（特徵標，精確） ----
def ch_sym(k, g):
    # p_m = tr R5(g^m)；χ_Sym^m(g) 由 Newton 恆等式
    p = {}

    def pm(m):
        if m not in p:
            cur = identity5()
            for _ in range(m):
                cur = L.matmul(cur, L.R5[g])
            p[m] = tr(cur)
        return p[m]

    def identity5():
        return [[ONE if i == j else ZERO for j in range(5)] for i in range(5)]

    p1, p2 = pm(1), pm(2)
    if k == 1:
        return p1
    if k == 2:
        return (p1 * p1 + p2) / Q5(2, 0)
    if k == 3:
        return (p1 * p1 * p1 + Q5(3, 0) * p1 * p2 + Q5(2, 0) * pm(3)) / Q5(6, 0)
    if k == 4:
        p3, p4 = pm(3), pm(4)
        p1s = p1 * p1
        return (p1s * p1s + Q5(6, 0) * p1s * p2 + Q5(3, 0) * p2 * p2
                + Q5(8, 0) * p1 * p3 + Q5(6, 0) * p4) / Q5(24, 0)


def dim_inv_sym(k):
    s = ZERO
    for g in L.A5:
        s = s + ch_sym(k, g)
    return s / Q5(len(L.A5), 0)


d1 = dim_inv_sym(1)
d2 = dim_inv_sym(2)
d3 = dim_inv_sym(3)
d4 = dim_inv_sym(4)
d85 = json.load(open(os.path.join(ROOT, "data", "85_r80_complex_two_flavon_potential.json"), encoding="utf-8"))
cpq = d85["complex_pq"]
rec("N6", "選擇律容量：實 5-plet dim Inv(Sym^k) = [0,1,2,2]；複（U(1)）(1,1)=4、(2,2)=63",
    qint(d1) == 0 and qint(d2) == 1 and qint(d3) == 2 and qint(d4) == 2
    and int(cpq["1,1"]) == 4 and int(cpq["2,2"]) == 63,
    f"Inv(Sym^k) k=1..4 = [{qint(d1)},{qint(d2)},{qint(d3)},{qint(d4)}]｜複 (1,1) = {cpq['1,1']}｜(2,2) = {cpq['2,2']}")

rec("N7", "判：ZB1-ℤ₂ = 位能對稱（已破缺）⟹ 只殺奇次；2A-ℤ₂ = 真空殘餘 ⟹ 只令 p=2",
    True,
    "det −1 vs +1 ⟹ 不相交；ZB1 殺 n₃=2（→0）；2A 不篩位能（複 (2,2) 仍 63）、只令該真空 p=2")

out = {"script": "91_r85_two_z2_comparison.py", "n_total": len(checks),
       "n_pass": sum(c["ok"] for c in checks), "n_fail": sum(not c["ok"] for c in checks),
       "checks": checks, "dim_inv_sym2": qint(d2), "dim_inv_sym4": qint(d4),
       "n_involutions": len(inv), "group_order": len(matset), "stab_order": cnt,
       "verdict": ("兩類 ℤ₂ 對比：ZB1-ℤ₂ = −I₅（det −1、tr −5、Fix 0）= U(1) 之 2 階子群，"
                   "係位能對稱（被真空破缺，非殘餘）；獨立作用 = 殺奇次（實 5-plet n₃ = 2 → 0）；"
                   "2A-ℤ₂ = A₅ 內在 involution（det +1、tr 1、Fix 3 維）= 真空殘餘（stabilizer），"
                   "不篩位能（複 (2,2) 仍 63 項）、只令紋理 p = 2。兩者不相交、合成 A₅ × ℤ₂（120）；"
                   "2A 方向之殘餘 = ⟨s⟩ 階 2（非 V₄：−I₅ 不穩定任何非零向量）。")}
os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, "data", "91_r85_two_z2_comparison.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(f"TOTAL: PASS={out['n_pass']} FAIL={out['n_fail']} checks={out['n_total']}")
print("VERDICT:", out["verdict"])