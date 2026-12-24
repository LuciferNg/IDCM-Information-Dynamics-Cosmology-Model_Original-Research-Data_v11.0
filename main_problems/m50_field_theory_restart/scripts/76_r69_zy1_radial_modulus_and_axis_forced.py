#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""
76_r69_zy1_radial_modulus_and_axis_forced.py — R69：ZY1 結 —— 半徑係 modulus，但【軸】可由 2+4 次勢能強制

問（docs/133 §五）：三 orbit 之半徑（及排序）可否由公設集固定？若可，二次項即可選軸。
本輪結果分兩層：
 (A) 半徑：縮放恆等 ⟹ 半徑係 modulus（不可由結構固定）
 (B) 軸（角向）：在 φ → −φ 對稱且截斷至 4 次之勢能下，真空軸【被強制】= D₃（p = 2）
     因唯一之 basis-free 角向函數為 I₄/I₂²，其三 orbit 值 = 15/8、5/3、3 ⟹ D₃ 最小（b > 0）

判準凍結：
 P1 精確比值 I₄/I₂²：V₄ → 15/8、D₃ → 5/3、D₅ → 3（ℚ(√5) 精確）
 P2 不變二次型 B₅ 正定（eigenvalues > 0）
 P3 多起點數值全域最小：min f = 5/3（= D₃ 之值），minimiser 之穩定子階 = 6
 P4 排序 D₃ < V₄ < D₅ ⟹ V = aI₂ + bI₄（b > 0）之真空 = D₃（與 a、b 具體值無關）
 P5 縮放恆等：V(tφ; a_k → a_k t^{2−k}) = t² V(φ; a) ⟹ 半徑 modulus（數值多點核）
 P6 條件邊界：三次不變量於三 orbit 之值不同（−2/15、1/10、−1/6）⟹ 加三次項可改排序 ⟹ 結論限於偶次且截斷 4 次
"""
import itertools
import json
import os
import sys

import numpy as np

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


def proj_mono(mono):
    """A₅-平均化 monomial（ℚ(√5) 精確 dict）"""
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


I2 = proj_mono((0, 0))          # 唯一二次不變量（至標度）
I4 = proj_mono((0, 0, 0, 0))    # 一個四次不變量


def tof(v):
    return float(v.a) + float(v.b) * 5 ** 0.5


def evq(coefs, phi):
    tot = ZERO
    for k, c in coefs.items():
        if c.is_zero():
            continue
        p = ONE
        for idx in k:
            p = p * phi[idx]
        tot = tot + c * p
    return tot


reps = {4: (ONE, ZERO, ZERO, ONE, ZERO), 6: (ONE, ONE, ONE, ZERO, ZERO), 10: (ONE, ZERO, ZERO, ZERO, ZERO)}
ratios = {}
for k, v in reps.items():
    a2, a4 = evq(I2, v), evq(I4, v)
    ratios[k] = a4 / (a2 * a2)
rec("P1", "精確比值 I₄/I₂²：V₄ = 15/8、D₃ = 5/3、D₅ = 3",
    ratios[4] == Q5(15) / Q5(8) and ratios[6] == Q5(5) / Q5(3) and ratios[10] == Q5(3),
    "｜".join(f"|H|={k}: {ratios[k]!r}" for k in ratios))

# ---------- P2：B₅ 正定 ----------
B = np.zeros((5, 5))
for k, c in I2.items():
    B[k[0], k[1]] += tof(c)
eig = np.linalg.eigvalsh((B + B.T) / 2)
rec("P2", "不變二次型 B₅ 正定", float(eig.min()) > 0,
    f"eigenvalues = {np.round(eig, 6).tolist()}")

# ---------- 數值目標 ----------
def q2(phi):
    return float(phi @ B @ phi)


def q4(phi):
    tot = 0.0
    for k, c in I4.items():
        if len(k) == 4:
            tot += tof(c) * phi[k[0]] * phi[k[1]] * phi[k[2]] * phi[k[3]]
    return tot


def fval(phi):
    return q4(phi) / q2(phi) ** 2


def grad(phi, h=1e-7):
    g = np.zeros(5)
    for i in range(5):
        p = phi.copy(); p[i] += h
        m = phi.copy(); m[i] -= h
        g[i] = (fval(p) - fval(m)) / (2 * h)
    return g


def normalize(phi):
    return phi / np.sqrt(q2(phi))


rng = np.random.default_rng(20261224)
best = (1e9, None)
for trial in range(24):
    v = normalize(rng.normal(size=5))
    lr = 0.05
    for it in range(600):
        v = normalize(v - lr * grad(v))
        if it == 399:
            lr *= 0.2
    val = fval(v)
    if val < best[0]:
        best = (val, v)
val, vbest = best
rec("P3", "多起點數值全域最小 = 5/3（D₃）", abs(val - 5.0 / 3.0) < 2e-6,
    f"min f = {val:.10f}（5/3 = {5.0/3.0:.10f}）；起點 24、步 600")


def stab_float(v, tol=1e-5):
    H = []
    for g in L.A5:
        M = np.array([[tof(M_ij) for M_ij in row] for row in L.R5[g]])
        w = M @ v
        if np.max(np.abs(w - v)) < tol:
            H.append(g)
    return H


H = stab_float(vbest)
rec("P3b", "minimiser 之穩定子階 = 6（D₃）", len(H) == 6, f"|Stab| = {len(H)}")

rf = {k: tof(ratios[k]) for k in ratios}
rec("P4", "排序 D₃ < V₄ < D₅ ⟹ aI₂ + bI₄（b > 0）之真空 = D₃",
    rf[6] < rf[4] < rf[10],
    f"5/3 < 15/8 < 3 ⟹ {rf[6]:.4f} < {rf[4]:.4f} < {rf[10]:.4f}")

# ---------- P5：縮放恆等（數值核）----------
phi = np.array([1.0, 0.7, -1.3, 0.4, 2.1])
coeffs = [(2, 0.9), (4, -1.7)]
def V(x, a2, a4):
    return a2 * q2(x) + a4 * q4(x)
ok5 = True
for t in (0.5, 2.0, 3.0):
    a2, a4 = coeffs[0][1], coeffs[1][1]
    lhs = V(t * phi, a2 / t ** 0, a4 / t ** 2)
    rhs = t ** 2 * V(phi, a2, a4)
    if abs(lhs - rhs) > 1e-9:
        ok5 = False
rec("P5", "縮放恆等 V(tφ; a_k t^{2−k}) = t²V(φ; a) ⟹ 半徑 modulus", ok5,
    "t = 0.5／2／3 逐點核；一致性 < 1e-9")

# ---------- P6：三次不變量空間（2 維）於三 orbit 之值 ----------
MONS3 = list(itertools.combinations_with_replacement(range(5), 3))
proj3 = [proj_mono(m) for m in MONS3]
vecs3 = [[c.get(k, ZERO) for k in MONS3] for c in proj3]
basis3 = []
for v in vecs3:
    if L.rank_q5(basis3 + [v], len(MONS3)) > len(basis3):
        basis3.append(v)
    if len(basis3) == 2:
        break


def ev_from_vec(vec, phi):
    tot = ZERO
    for k, c in zip(MONS3, vec):
        if c.is_zero():
            continue
        p = ONE
        for idx in k:
            p = p * phi[idx]
        tot = tot + c * p
    return tot


val3 = {k: tuple(ev_from_vec(bv, v) for bv in basis3) for k, v in reps.items()}
distinct = len({val3[k] for k in val3}) == 3
rec("P6", "三次不變量（2 維）於三 orbit 之值對兩兩不同 ⟹ 加三次項可改排序", distinct and len(basis3) == 2,
    "｜".join(f"|H|={k}: {val3[k]!r}" for k in sorted(val3)))

out = {"script": "76_r69_zy1_radial_modulus_and_axis_forced.py", "n_total": len(checks),
       "n_pass": sum(c["ok"] for c in checks), "n_fail": sum(not c["ok"] for c in checks),
       "checks": checks,
       "ratios": {str(k): repr(ratios[k]) for k in ratios},
       "B5_eigen": np.round(eig, 8).tolist(),
       "min_f": val, "five_thirds": 5.0 / 3.0, "stab_of_minimiser": len(H),
       "cubic_values": {str(k): repr(val3[k]) for k in val3},
       "verdict": ("ZY1 結：(A) 半徑係 modulus（縮放恆等）⟹ 半徑比不可由結構固定；"
                   "(B) ★軸可被強制 —— 在 φ→−φ 對稱且截斷 4 次之勢能 V = aI₂ + bI₄（b > 0）下，"
                   "角向函數 I₄/I₂² 於三 orbit 取 5/3（D₃）< 15/8（V₄）< 3（D₅）⟹ 真空軸 = D₃，與係數值無關；"
                   "即 p = 2 之軸被結構選出，軸選擇成本 = 0 係數（限此假設）；"
                   "P6 示三次項或 6 次以上項可改排序 ⟹ 陳述為條件式（須聲明勢能截斷與 φ→−φ）。")}
os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, "data", "76_r69_zy1_radial_modulus_and_axis_forced.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(f"TOTAL: PASS={out['n_pass']} FAIL={out['n_fail']} checks={out['n_total']}")
print("VERDICT:", out["verdict"])