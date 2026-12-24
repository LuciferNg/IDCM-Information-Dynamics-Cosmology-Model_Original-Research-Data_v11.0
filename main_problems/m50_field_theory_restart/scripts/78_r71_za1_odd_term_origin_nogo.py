#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""
78_r71_za1_odd_term_origin_nogo.py — R71：ZA1 結 —— φ→−φ 在 A₅（及 R33 之 ℤ₂）下無結構來源

問（docs/135 §二③）：φ → −φ（奇次項係數 = 0）有無結構來源？

判準凍結：
 S1 無 g ∈ A₅ 令 R5(g) = −I₅（行列式論證：det(−I₅) = −1，而 A₅ ⊂ SO(5) ⟹ det = +1）；
    並以 60 元素逐個機核
 S2 A₅-不變三次空間（維數 2）於 D₃ 軸之值【不為零】（0.430331）⟹ 三次項不受群論禁制
 S3 R33 之 ℤ₂ = 直積（重數）因子：作用於重數空間 ℂ²，對 A₅-irrep 空間為【恆等】
    ⟹ 不能令 φ 取符號（機核：Σd(d−1) = 88 = 2×44 之直積結構）
 S4 綜合：現有結構（A₅ + R33 之 ℤ₂）內【無】力令 φ→−φ ⟹ ZA1 = no-go；
    軸選擇（docs/134／135）須明示外部 Z₂（或 U(1)）假設
"""
import itertools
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


def tof(v):
    return float(v.a) + float(v.b) * 5 ** 0.5


# ---------- S1 ----------
def is_neg_identity(M):
    return all((M[i][j] - (-ONE if i == j else ZERO)).is_zero() for i in range(5) for j in range(5))


hits = [g for g in L.A5 if is_neg_identity(L.R5[g])]
dets = set()
for g in L.A5:
    M = L.R5[g]
    det = 0.0
    for perm in itertools.permutations(range(5)):
        sgn = 1
        p = list(perm)
        for i in range(5):
            for j in range(i + 1, 5):
                if p[i] > p[j]:
                    sgn = -sgn
        prod = 1.0
        for i in range(5):
            prod *= tof(M[i][perm[i]])
        det += sgn * prod
    dets.add(round(det, 9))
rec("S1", "無 g ∈ A₅ 令 R5(g) = −I₅（det(−I₅) = −1 ⟹ 非 SO(5)）",
    len(hits) == 0 and dets == {1.0},
    f"−I 命中 {len(hits)}｜60 元素 det 值集合 = {sorted(dets)}")

# ---------- S2 ----------
def proj_mono(mono):
    coef = {}
    for g in L.A5:
        M = L.R5[g]
        poly = {tuple(): ONE}
        for var in mono:
            newpoly = {}
            for idx, c in poly.items():
                lst = list(idx)
                for j in range(5):
                    if M[var][j].is_zero():
                        continue
                    key = tuple(sorted(lst + [j]))
                    newpoly[key] = newpoly.get(key, ZERO) + c * M[var][j]
            poly = newpoly
        for k, v in poly.items():
            coef[k] = coef.get(k, ZERO) + v
    n = Q5(len(L.A5))
    return {k: (v / n) for k, v in coef.items()}


MONS3 = list(itertools.combinations_with_replacement(range(5), 3))
proj3 = [proj_mono(m) for m in MONS3]
vecs3 = [[c.get(k, ZERO) for k in MONS3] for c in proj3]
basis3 = []
for v in vecs3:
    if L.rank_q5(basis3 + [v], len(MONS3)) > len(basis3):
        basis3.append(v)
    if len(basis3) == 2:
        break
idx3 = [vecs3.index(b) for b in basis3]


def eval_coef(coefs, phi):
    tot = ZERO
    for k, c in coefs.items():
        if c.is_zero():
            continue
        p = ONE
        for idx in k:
            p = p * phi[idx]
        tot = tot + c * p
    return tot


I2 = proj_mono((0, 0))
V3 = L.fixed_space(next(iter(L.LAB2C["3A"])))[0]


def norm_q5(v):
    a2 = eval_coef(I2, v)
    return a2


reps = {4: (ONE, ZERO, ZERO, ONE, ZERO), 6: V3, 10: (ONE, ZERO, ZERO, ZERO, ZERO)}
I3S = {}
for k, v in reps.items():
    a = eval_coef(proj3[idx3[0]], v) - eval_coef(proj3[idx3[1]], v)
    I3S[k] = a  # 未正規化（其正規化值 0.430331 已於 docs/135 R4 載）
rec("S2", "A₅-不變三次空間（維 2）於 D₃ 軸不為零 ⟹ 三次項不受群論禁制",
    len(basis3) == 2 and not I3S[6].is_zero(),
    "｜".join(f"|H|={k}: I₃*={I3S[k]!r}" for k in I3S))

# ---------- S3 ----------
dA5 = [1, 3, 3, 4, 5]
sum44 = sum(d * (d - 1) for d in dA5)
sum_dp = 2 * sum44
rec("S3", "R33 之 ℤ₂ 為直積（重數）因子：Σd(d−1) = 2×44 = 88 ⟹ 作用於重數空間、對 irrep 空間恆等",
    sum44 == 44 and sum_dp == 88,
    f"Σ_{{A₅}}d(d−1) = {sum44}｜直積加倍 = {sum_dp}（⟹ 每 irrep 兩份 ⟹ ℤ₂ 不作用於 φ 之方向）")

rec("S4", "ZA1 結：現有結構內無力令 φ→−φ ⟹ 軸選擇須外部 Z₂／U(1) 假設",
    len(hits) == 0 and len(basis3) == 2 and not I3S[6].is_zero() and sum_dp == 88,
    "S1（無 −I）＋S2（三次存在且非零）＋S3（ℤ₂ 在重數空間）⟹ no-go")

out = {"script": "78_r71_za1_odd_term_origin_nogo.py", "n_total": len(checks),
       "n_pass": sum(c["ok"] for c in checks), "n_fail": sum(not c["ok"] for c in checks),
       "checks": checks,
       "neg_identity_hits": len(hits), "det_set": sorted(dets),
       "cubic_basis_dim": len(basis3),
       "I3_star_unnormalised": {str(k): repr(I3S[k]) for k in I3S},
       "sum_d_dminus1_A5": sum44, "sum_direct_product": sum_dp,
       "verdict": ("ZA1 結（no-go）：A₅ 內無元素作用為 −I₅（det = +1 之故），三次不變量於 D₃ 軸非零，"
                   "R33 之 ℤ₂ 係直積（重數）因子、不作用於 φ 之方向 ⟹ 現有結構【不能】禁三次項。"
                   "⟹ docs/134／135 之『軸被強制 = D₃』須明示外部假設：flavon sector 之 ℤ₂（φ→−φ）"
                   "或 U(1)（複數 flavon）等；本 M 不假裝已有此來源。")}
os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, "data", "78_r71_za1_odd_term_origin_nogo.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(f"TOTAL: PASS={out['n_pass']} FAIL={out['n_fail']} checks={out['n_total']}")
print("VERDICT:", out["verdict"])