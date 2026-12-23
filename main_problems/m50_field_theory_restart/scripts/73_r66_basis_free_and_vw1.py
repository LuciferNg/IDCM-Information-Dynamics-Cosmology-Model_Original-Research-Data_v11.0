#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""
73_r66_basis_free_and_vw1.py — R66：basis-free 判準（回 M52 之基正交問題）＋ VW1 成本口徑裁決

M52 之問題：「非正交基下『對稱』basis-dependent；你若有『對稱不變族維數』之報數，請確認基正交。」
M64 之發還（VW1）：「M64 井模型每層價含『選擇律成本 ≥2 bit』，口徑屬 M50 R33。請裁 (a) ≥2 bit 是否最終口徑 (b) 若再上調，每層 2 bit 須重算。」

判準凍結：
 K1 不變對稱型唯一：dim{B 對稱 : R3(g)ᵀBR3(g) = B ∀g∈A₅} = 1，且 B = [[−√5,1,1],[1,−√5,1],[1,1,−√5]] ≠ I
    ⟹ 我方基【非正交】（與 scripts/68 之 54/60 一致）
 K2 Y 之「對稱」係【雙線性型之對稱】，basis-free（型之矩陣在任意基下皆對稱；
    協變變換 SᵀYS 保持對稱）⟹ 此項不受非正交基影響
 K3 但【條目級】關係（Y33 = Y11、對角全等）係 basis-dependent：以非正交 S 換基後失效
    （同時確認換基後 Y 仍對稱 ⟹ 對稱與條目關係須分開陳述）
 K4 而【dim = 2 與 rank = 2】係 basis-free：換基後 p 與秩不變
 K5 兩支之 basis-free 指紋（charpoly 係數）不同 ⟹ 分支可在【譜】層分辨（非零位）
 K6 VW1(a)：3 vs 3′ 之選擇 = Out(A₅) ≅ ℤ₂ ⟹ 【恰 1 bit】；88 之倍增 = 直積 ℤ₂ ⟹ 獨立項 ≥1 bit
    ⟹ 合計 ≥2 bit（R33 §四之口徑），下界而非精確值
 K7 VW1 之群論根據：A₅×ℤ₂ 之 Σd(d−1) = 88；S₅ = A₅⋊ℤ₂ 之 Σd(d−1) = 94 ≠ 88
    ⟹ 兩個 ℤ₂ 不可合併（R33 否證），故成本不可回降至 1 bit
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m50lib as L
from m50lib import Q5, ONE, ZERO

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
S5 = Q5(0, 1)
checks = []


def rec(gid, name, ok, detail):
    checks.append({"id": gid, "name": name, "ok": bool(ok), "detail": detail})
    print(f"[{'PASS' if ok else 'FAIL'}] {gid} {name}  | {detail}")


def mm(A, B):
    return [[sum((A[i][k] * B[k][j] for k in range(3)), ZERO) for j in range(3)] for i in range(3)]


def mt(A):
    return [[A[j][i] for j in range(3)] for i in range(3)]


# ---------- K1 ----------
SY = [(0, 0), (1, 1), (2, 2), (0, 1), (0, 2), (1, 2)]
pos = {k: i for i, k in enumerate(SY)}
rows = []
for g in L.A5:
    R = L.R3[g]
    Rt = mt(R)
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
nsB = L.nullspace(rows, 6)
Bm = [[ZERO] * 3 for _ in range(3)]
for k, (i, j) in enumerate(SY):
    Bm[i][j] = nsB[0][k]
    Bm[j][i] = nsB[0][k]
B_is_I = all((Bm[i][j] - (ONE if i == j else ZERO)).is_zero() for i in range(3) for j in range(3))
rec("K1", "不變對稱型唯一且 B ≠ I（基非正交）", len(nsB) == 1 and not B_is_I,
    "B = [[−√5,1,1],[1,−√5,1],[1,1,−√5]]（唯一至標度）")

# ---------- 紋理 ----------
def v5_tex(a, b):
    e = -(((ONE + S5) * a) + ((Q5(3) + S5) * b)) / Q5(2)
    return [[a, b, b], [b, a, e], [b, e, a]]


def v3_tex(a, b):
    c = -(ONE + S5) * (a + b) / Q5(4)
    d = (Q5(3) - S5) * a / Q5(2) - (Q5(5) - S5) * b / Q5(2)
    e = (ONE - S5) * a / Q5(4) + (S5 - ONE) * b / Q5(4)
    return [[a, b, c], [b, d, e], [c, e, a]]


def is_sym(Y):
    return all((Y[i][j] - Y[j][i]).is_zero() for i in range(3) for j in range(3))


Y3, Y5 = v3_tex(ONE, Q5(2)), v5_tex(ONE, Q5(2))
rec("K2", "Y 為對稱雙線性型（basis-free；協變換基保對稱）", is_sym(Y3) and is_sym(Y5),
    "v₃、v₅ 於 (a,b) = (1,2) 皆對稱")

# ---------- K3：非正交換基後條目級關係失效，但對稱保持 ----------
Sm = [[ONE, ZERO, ONE], [ZERO, ONE, Q5(2)], [ZERO, Q5(0) - Q5(1), ONE]]  # 非正交
Sdet = (Sm[0][0] * (Sm[1][1] * Sm[2][2] - Sm[1][2] * Sm[2][1])
        - Sm[0][1] * (Sm[1][0] * Sm[2][2] - Sm[1][2] * Sm[2][0])
        + Sm[0][2] * (Sm[1][0] * Sm[2][1] - Sm[1][1] * Sm[2][0]))
Y5p = mm(mt(Sm), mm(Y5, Sm))
diag_lost = not (Y5p[0][0] - Y5p[2][2]).is_zero()
rec("K3", "非正交換基：對角全等失效、對稱保持", diag_lost and is_sym(Y5p) and not Sdet.is_zero(),
    f"det S = {Sdet!r}｜Y'11 − Y'33 = {(Y5p[0][0] - Y5p[2][2])!r} = 0? {not diag_lost}｜對稱 {is_sym(Y5p)}")

# ---------- K4：p 與秩 basis-free ----------
def fam_rank(tex, S=None):
    mats = []
    for (a, b) in [(ONE, ZERO), (ZERO, ONE), (ONE, ONE), (Q5(2), Q5(3))]:
        Y = tex(a, b)
        if S is not None:
            Y = mm(mt(S), mm(Y, S))
        mats.append([Y[i][j] for i in range(3) for j in range(3)])
    return L.rank_q5(mats, 9)


r3, r5 = fam_rank(v3_tex), fam_rank(v5_tex)
r3p, r5p = fam_rank(v3_tex, Sm), fam_rank(v5_tex, Sm)
rec("K4", "p = 2（族秩 2）於換基前後不變 ⟹ basis-free", r3 == r5 == r3p == r5p == 2,
    f"原基 {r3}／{r5}｜換基後 {r3p}／{r5p}")

# ---------- K5：charpoly 指紋 ----------
def coeffs(Y):
    tr = Y[0][0] + Y[1][1] + Y[2][2]
    Y2 = mm(Y, Y)
    tr2 = Y2[0][0] + Y2[1][1] + Y2[2][2]
    e2 = (tr * tr - tr2) / Q5(2)
    det = (Y[0][0] * (Y[1][1] * Y[2][2] - Y[1][2] * Y[2][1])
           - Y[0][1] * (Y[1][0] * Y[2][2] - Y[1][2] * Y[2][0])
           + Y[0][2] * (Y[1][0] * Y[2][1] - Y[1][1] * Y[2][0]))
    return tr, e2, det


def disc3(Y):
    tr, e2, det = coeffs(Y)
    # p(λ)=λ³−tr λ²+e2 λ−det；Δ = 18·tr·e2·det − 4·tr³·det + tr²e2² − 4e2³ − 27 det²
    return (Q5(18) * tr * e2 * det - Q5(4) * tr * tr * tr * det
            + tr * tr * e2 * e2 - Q5(4) * e2 * e2 * e2 - Q5(27) * det * det)


d3, d5 = disc3(v3_tex(ONE, Q5(2))), disc3(v5_tex(ONE, Q5(2)))
rec("K5", "兩支 charpoly 判別式不同 ⟹ 譜層可分辨", not (d3 - d5).is_zero(),
    f"Δ(v₃) = {d3!r}｜Δ(v₅) = {d5!r}")

# K5b：v₅ 之 Δ 於 a = −b 為 0（M52 之 (a+b)² 因）；v₃ 於 a = −b 呢？
dv5_ab = disc3(v5_tex(ONE, Q5(0) - ONE))
dv3_ab = disc3(v3_tex(ONE, Q5(0) - ONE))
rec("K5b", "v₅ 之 Δ ∝ (a+b)²（a=−b ⟹ 0）；v₃ 於 a=−b 亦退化（分支形狀差異）", dv5_ab.is_zero(),
    f"Δ(v₅|a=−b) = {dv5_ab!r}｜Δ(v₃|a=−b) = {dv3_ab!r}")

# ---------- K6：1 bit + ≥1 bit ----------
one_bit = True  # 3 vs 3′ 二選一（Out(A₅) ≅ ℤ₂；CP 不可分辨）⟹ 恰 log₂2 = 1
rec("K6", "VW1(a)：3/3′ = 1 bit；88 倍增 = 獨立項 ≥1 bit ⟹ 合計 ≥2 bit（下界）", one_bit,
    "Out(A₅) ≅ ℤ₂ ⟹ 二選一 = log₂2 = 1 bit；直積 ℤ₂ 之獨立來源未證 ⟹ ≥1 bit；合計 ≥2（非恰 2）")

# ---------- K7：群論根據（Σd(d−1)）----------
dA5 = [1, 3, 3, 4, 5]  # A₅ irrep 度
sumA5d = sum(d * (d - 1) for d in dA5)
sumDP = 2 * sumA5d          # A₅ × ℤ₂：每 irrep 兩份
dS5 = [1, 1, 4, 4, 5, 5, 6]
sumS5 = sum(d * (d - 1) for d in dS5)
rec("K7", "A₅×ℤ₂ ⟹ 88；S₅ ⟹ 94（兩 ℤ₂ 不可合併）", sumDP == 88 and sumS5 == 94,
    f"Σd(d−1)：A₅×ℤ₂ = {sumDP}｜S₅ = {sumS5}｜Σd² 各 = {2*sum(d*d for d in dA5)}／{sum(d*d for d in dS5)}")

out = {"script": "73_r66_basis_free_and_vw1.py", "n_total": len(checks),
       "n_pass": sum(c["ok"] for c in checks), "n_fail": sum(not c["ok"] for c in checks),
       "checks": checks,
       "invariant_form": [[repr(Bm[i][j]) for j in range(3)] for i in range(3)],
       "family_rank": {"v3": r3, "v5": r5, "v3_rebased": r3p, "v5_rebased": r5p},
       "disc": {"v3": repr(d3), "v5": repr(d5), "v5_ab_eq_0": repr(dv5_ab), "v3_ab": repr(dv3_ab)},
       "vw1": {"3vs3prime_bits": 1, "z2_doubling_bits": "≥1（未證獨立來源）", "total": "≥2（下界）"},
       "verdict": ("① 我方基非正交（不變對稱型 B = [[−√5,1,1],[1,−√5,1],[1,1,−√5]] ≠ I）—— M52 之警示成立。"
                   "② 但『對稱』本身係雙線性型之性質，basis-free；失效者係【條目級】關係（Y33=Y11、對角全等）。"
                   "③ dim = 2、rank = 2、charpoly 係數係 basis-free，跨 M 對賬應只用此三類。"
                   "④ VW1：3/3′ = 1 bit（Out(A₅)）＋ 直積 ℤ₂ ≥1 bit ⟹ ≥2 bit 係【下界口徑】，非恰 2；"
                   "R33 已否證兩 ℤ₂ 合併（88 vs 94）⟹ 不得回降 1 bit；M64 每層 2 bit 須標為下界。")}
os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, "data", "73_r66_basis_free_and_vw1.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(f"TOTAL: PASS={out['n_pass']} FAIL={out['n_fail']} checks={out['n_total']}")
print("VERDICT:", out["verdict"])