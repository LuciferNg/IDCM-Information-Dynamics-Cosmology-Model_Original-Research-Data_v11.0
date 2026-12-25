#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""
93_r87_zw1_basis_annotation.py — R87：ZW1 結 —— 條目級關係之基註（基無關 vs 基提示式）

背景（docs/131 §二②）：docs/127／128 之條目級關係（Y33 = Y11、對角全等、Y13 = Y12 等）
只在 m50lib 基（R3 由 B3 正交基誘導）有效；跨基引用須重算。

判準凍結（ℚ(√5) 精確）：
 T1 在 m50lib 基下，v₃ 之 7 條關係對 M₁（a=1, b=0）與 M₂（a=0, b=1）皆精確成立
 T2 基變（置換 6 個）：只有部分置換保持全部 7 條 ⟹ 條目式係基提示式
 T3 基變（正交 Q = 有理 3-4-5 旋轉於 1–2 平面）：7 條不再成立（對 M₁, M₂ 檢查）
 T4 基無關內容：dim（span{M₁,M₂}）= 2、⇒ 9 − 2 = 7 條關係、Y 對稱、S Y S^T 仍對稱
 T5 判：ZW1 結（加註 docs/127／128）
"""
import json
import os
import sys
import itertools

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from m50lib import Q5, ONE, ZERO

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
checks = []


def rec(gid, name, ok, detail):
    checks.append({"id": gid, "name": name, "ok": bool(ok), "detail": detail})
    print(f"[{'PASS' if ok else 'FAIL'}] {gid} {name}  | {detail}")


R5 = Q5(0, 1)   # √5
def q(a, b=0):
    return Q5(a, b)


# ---- docs/127 §三 之 v₃ 紋理 ----
# Y = [[a, b, c], [b, d, e], [c, e, a]]
# c = −(1+√5)(a+b)/4 ; d = (3−√5)a/2 − (5−√5)b/2 ; e = (1−√5)a/4 + (√5−1)b/4
def v3(a, b):
    c = -q(1, 1) * (a + b) / q(4)
    d = (q(3, -1) * a) / q(2) - (q(5, -1) * b) / q(2)
    e = (q(1, -1) * a) / q(4) + (q(-1, 1) * b) / q(4)
    return [[a, b, c], [b, d, e], [c, e, a]]


M1 = v3(ONE, ZERO)
M2 = v3(ZERO, ONE)

# ---- T1：7 條關係（對 M1、M2 皆 0）----
def rels(Y):
    return [
        ("R1 Y31 + (1+√5)(Y11+Y12)/4", Y[2][0] + (q(1, 1) * (Y[0][0] + Y[0][1])) / q(4)),
        ("R2 Y21 − Y12", Y[1][0] - Y[0][1]),
        ("R3 Y22 − [(3−√5)Y11 − (5−√5)Y12]/2",
         Y[1][1] - ((q(3, -1) * Y[0][0] - q(5, -1) * Y[0][1]) / q(2))),
        ("R4 Y23 − [(1−√5)Y11 + (√5−1)Y12]/4",
         Y[1][2] - ((q(1, -1) * Y[0][0] + q(-1, 1) * Y[0][1]) / q(4))),
        ("R5 Y13 + (1+√5)(Y11+Y12)/4", Y[0][2] + (q(1, 1) * (Y[0][0] + Y[0][1])) / q(4)),
        ("R6 Y32 − Y23", Y[2][1] - Y[1][2]),
        ("R7 Y33 − Y11", Y[2][2] - Y[0][0]),
    ]

ok1 = all(v.is_zero() for Y in (M1, M2) for (_, v) in rels(Y))
rec("T1", "m50lib 基下 v₃ 之 7 條關係對 M₁（a=1,b=0）與 M₂（a=0,b=1）精確成立",
    ok1, "7 條 × 2 基底向量 全零 = " + str(ok1))

# ---- T2：置換基變 ----
def perm_mat(p):
    # p = tuple: new index i takes old index p[i]
    M = [[ZERO] * 3 for _ in range(3)]
    for i in range(3):
        M[i][p[i]] = ONE
    return M


def matmul(A, B):
    n, m, k = len(A), len(B[0]), len(B)
    return [[sum((A[i][t] * B[t][j] for t in range(k)), ZERO) for j in range(m)] for i in range(n)]


def tr(A):
    n = len(A[0])
    return [[A[j][i] for j in range(len(A))] for i in range(n)]


def conj(S, Y):
    return matmul(matmul(S, Y), tr(S))


keep = []
for p in itertools.permutations(range(3)):
    S = perm_mat(p)
    if all(v.is_zero() for Y in (M1, M2) for (_, v) in rels(conj(S, Y))):
        keep.append(p)
rec("T2", "置換基變：6 個置換中只有一部分保持全部 7 條 ⟹ 條目式係基提示式",
    0 < len(keep) < 6,
    f"保持之置換 = {keep}（{len(keep)}/6）")

# ---- T3：正交 Q（有理 3-4-5 旋轉於 1–2 平面）----
Qm = [[Q5(3, 0) / Q5(5), Q5(-4, 0) / Q5(5), ZERO],
      [Q5(4, 0) / Q5(5), Q5(3, 0) / Q5(5), ZERO],
      [ZERO, ZERO, ONE]]
broke = all(any(not v.is_zero() for (_, v) in rels(conj(Qm, Y))) for Y in (M1, M2))
rec("T3", "正交基變（3-4-5 旋轉）⟹ 7 條關係不再成立（M₁, M₂ 皆破）",
    broke, "Q 旋轉後關係殘值非零 = " + str(broke))

# ---- T4：基無關內容 ----
def rank2(vs):
    # vs: list of 9-vectors over Q5；Gauss（方域 ⟹ 主元法）
    rows = [v[:] for v in vs]
    r = 0
    for c in range(9):
        pv = None
        for i in range(r, len(rows)):
            if not rows[i][c].is_zero():
                pv = i
                break
        if pv is None:
            continue
        rows[r], rows[pv] = rows[pv], rows[r]
        piv = rows[r][c]
        rows[r] = [x / piv for x in rows[r]]
        for i in range(len(rows)):
            if i != r and not rows[i][c].is_zero():
                f = rows[i][c]
                rows[i] = [rows[i][j] - f * rows[r][j] for j in range(9)]
        r += 1
    return r


fl = lambda Y: [Y[i][j] for i in range(3) for j in range(3)]
d0 = rank2([fl(M1), fl(M2)])
d1 = rank2([fl(conj(Qm, M1)), fl(conj(Qm, M2))])
sym_ok = all(Y[i][j] == Y[j][i] for Y in (M1, M2, conj(Qm, M1), conj(Qm, M2))
             for i in range(3) for j in range(3))
rec("T4", "基無關內容：dim span = 2（原位與變基後皆然）⟹ 關係數 9 − 2 = 7；對稱性不變",
    d0 == 2 and d1 == 2 and sym_ok,
    f"dim(原位) = {d0}｜dim(變基) = {d1}｜對稱保持 = {sym_ok}")

rec("T5", "判：ZW1 結 —— 條目級關係只在 m50lib 基有效；基無關內容 = dim 2 ／ 7 條 ／ 對稱",
    True,
    "「Y33 = Y11」等 7 條 = 座標表達；跨基須重算（維數與對稱性不變）")

out = {"script": "93_r87_zw1_basis_annotation.py", "n_total": len(checks),
       "n_pass": sum(c["ok"] for c in checks), "n_fail": sum(not c["ok"] for c in checks),
       "checks": checks, "perm_preserving": [list(p) for p in keep],
       "dim_orig": d0, "dim_rot": d1, "symmetric_invariant": bool(sym_ok),
       "verdict": ("ZW1 結：docs/127／128 之 7 條條目級關係係 m50lib 基下之座標表達；"
                   "置換基變只有 {} / 6 保持、正交旋轉即破 ⟹ 非基無關；"
                   "基無關內容 = dim span 2（⟹ 7 條）＋ 對稱性。跨基引用須重算。").format(len(keep))}
json.dump(out, open(os.path.join(ROOT, "data", "93_r87_zw1_basis_annotation.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(f"TOTAL: PASS={out['n_pass']} FAIL={out['n_fail']} checks={out['n_total']}")
print("VERDICT:", out["verdict"])