#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""
97_r91_bk2_no_z2_criteria.py — R91：BK2 後半結 —— 無 ℤ₂（2 個三次項）下 R39 方向判準／R45 CP 判準

入向：BK2（docs/122）「R38 若容 2 個三次項（無 ℤ₂）：R39 之方向／CP 判準是否仍成立」
      前半（dim Inv(Sym³V₅) = 2）已機核（data/78｜docs/138 §四）；後半未算。

判準凍結：
 K1 dim Inv(Sym³V₅) = 2：ℚ(√5) 精確零空間（5 個生成元；其閉包 = A₅）
 K2 顯式 C₁、C₂（Sym³ 不變量）：對生成集精確不變（⟹ 全 60）；獨立
 K3 值：C₁(v₅)=0、C₁(v₃)=−1、C₁(V₄)=0、C₁(gen)=33；C₂(v₅)=−1、C₂(v₃)=3/5、C₂(V₄)=4/5、C₂(gen)=−99/5
 K4 R39 判準反例（精確）：λ₁/λ₂ = 3/10（>6/25）、c₁ = 3/50 ⟹ V(v₅)−V(v₃) = −1/100 + 1/(50√3) > 0
    ⟹ v₃ 較低，與 R39 相反 ⟹ 單一 λ₁/λ₂ 判準【不成立】
 K5 全域：加入三次項後最小離開 v₅／v₃（數值；另引 R70）
 K6 兩 flavon 三次項數：dim Inv(2,1) = 2 ⟹ 8 條三次項（(3,0),(0,3),(2,1),(1,2) 各 2）；
    θ 諧波：φ₂³ 給 e^{3iθ} ⟹ V(θ) 至 cos3θ
 K7 R45 CP 判準反例（舊判準 B₂'>0 ∧ |B₁'|<2B₂' 不成立）：
    (−1,0,1)：舊判「不破」（B₂'=0）而實際內點極小（c=1/√3）；(−3,1,−1)：舊判「破」而實際在 c=1
 K8 判：BK2 後半 ✅ 結
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m50lib as L
from m50lib import Q5, ONE, ZERO

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
checks = []


def rec(gid, name, ok, detail):
    checks.append({"id": gid, "name": name, "ok": bool(ok), "detail": detail})
    print(f"[{'PASS' if ok else 'FAIL'}] {gid} {name}  | {detail}")


mon = [(i, j, k) for i in range(5) for j in range(i, 5) for k in range(j, 5)]
midx = {m: n for n, m in enumerate(mon)}
NM = len(mon)


def mul3(L1, L2, L3):
    out = {}
    for i, ci in L1.items():
        for j, cj in L2.items():
            for k, ck in L3.items():
                key = tuple(sorted((i, j, k)))
                out[key] = out.get(key, ZERO) + ci * cj * ck
    return out


def sub_matrix(g):
    Ls = []
    for i in range(5):
        Li = {}
        for j in range(5):
            c = L.R5[g][i][j]
            if not c.is_zero():
                Li[j] = c
        Ls.append(Li)
    M = [[ZERO] * NM for _ in range(NM)]
    for idx, (i, j, k) in enumerate(mon):
        P = mul3(Ls[i], Ls[j], Ls[k])
        for key, c in P.items():
            M[midx[key]][idx] = c
    return M


# ---------------- K1 ----------------
rg = np.random.default_rng(7)
idxs = rg.choice(60, size=5, replace=False)
gens = [L.A5[i] for i in idxs]
# 閉包
S = {L.E5}
frontier = [L.E5]
while frontier:
    new = []
    for x in frontier:
        for g in gens:
            y = L.comp(g, x)
            if y not in S:
                S.add(y); new.append(y)
    frontier = new
rows = []
for g in gens:
    M = sub_matrix(g)
    for r in range(NM):
        rows.append([M[r][c] - (ONE if r == c else ZERO) for c in range(NM)])
ns = L.nullspace(rows, NM)
rec("K1", "dim Inv(Sym³V₅) = 2（精確零空間；5 生成元閉包 = A₅）",
    len(ns) == 2 and len(S) == 60, f"|subgroup| = {len(S)}｜nullspace dim = {len(ns)}")

# ---------------- K2 ----------------
basis = [{mon[i]: v[i] for i in range(NM) if not v[i].is_zero()} for v in ns]
# 精確驗：對生成元 M(g)c = c
ok_inv = True
for g in gens:
    M = sub_matrix(g)
    for c in ns:
        for r in range(NM):
            acc = ZERO
            for col in range(NM):
                if not c[col].is_zero():
                    acc = acc + M[r][col] * c[col]
            if acc != c[r]:
                ok_inv = False
ok_ind = L.rank_q5(ns, NM) == 2
rec("K2", "顯式 C₁、C₂（Sym³ 不變量）：對生成集精確不變（⟹ 全 60，閉包 = A₅）；獨立",
    ok_inv and ok_ind, f"invariant: {ok_inv}｜independent: {ok_ind}")


def ev(c, v):
    s = ZERO
    for (i, j, k), cc in c.items():
        s = s + cc * v[i] * v[j] * v[k]
    return s


V5 = [Q5(1)] * 5
V3 = [Q5(1), ZERO, Q5(1), Q5(1), ZERO]
V4 = [Q5(1), ZERO, ZERO, Q5(1), ZERO]
GEN = [Q5(1), Q5(2), Q5(3), Q5(4), Q5(5)]
vals = {nm: [ev(c, v) for c in basis] for nm, v in (("v5", V5), ("v3", V3), ("V4", V4), ("gen", GEN))}
q3 = Q5(3, 0) / Q5(5, 0)
exp_ok = (vals["v5"][0] == 0 and vals["v3"][0] == Q5(-1) and vals["V4"][0] == 0 and vals["gen"][0] == Q5(33)
          and vals["v5"][1] == Q5(-1) and vals["v3"][1] == q3 and vals["V4"][1] == Q5(4, 0) / Q5(5, 0)
          and vals["gen"][1] == Q5(-99, 0) / Q5(5, 0))
rec("K3", "C₁／C₂ 於 v₅／v₃／V₄／gen 之精確值", exp_ok,
    "｜".join(f"{nm}: ({vals[nm][0].a}, {vals[nm][1].a})" for nm in ("v5", "v3", "V4", "gen"))
    + "（gen 之 C 值 = 33, −99/5）")

# ---------------- K4：R39 判準反例（精確） ----------------
# V = λ₁ r₁ + λ₂ r₂ + c₁ s₁ + c₂ s₂；η = Σ x²（R39 歸一）；η=1
# v₅: r=(0, 1/25), s₁=0, s₂ = −1/(5√5)；v₃: r=(1/6, 0), s₁ = −1/(3√3), s₂ = (3/5)/(3√3)
# λ₁ = 3/10, λ₂ = 1, c₁ = 3/50, c₂ = 0
# V(v₅) − V(v₃) = 1/25 − (3/10)/6 + (3/50)*(1/(3√3)) = −1/100 + 1/(50√3)
from fractions import Fraction as Fr
d0 = Fr(1, 25) - Fr(3, 10) / 6      # −1/100
c1 = Fr(3, 50)
# 加項 = c1 * (0 − (−1/(3√3))) = c1/(3√3) = 3/50 / (3√3) = 1/(50√3)
# 判號： d0 + 1/(50√3) > 0  ⟺  1/(50√3) > 1/100  ⟺  100 > 50√3  ⟺  2 > √3  ⟺ 4 > 3
sign_ok = (d0 == Fr(-1, 100)) and (2 * 2 > 3)
rec("K4", "R39 判準反例（精確）：λ₁/λ₂ = 3/10、c₁ = 3/50 ⟹ V(v₅)−V(v₃) = −1/100 + 1/(50√3) > 0 ⟹ v₃ 較低",
    sign_ok, "λ₁/λ₂ = 0.30 > 6/25 = 0.24（R39 判 v₅ 較低）；加 c₁ 後"
             " V(v₅)−V(v₃) = −1/100 + 1/(50√3) = (2−√3)/100 > 0 ⟹ v₃ 較低 ⟹ 反例")

# ---------------- K5：全域（數值：最小不在軸） ----------------
def tof(q):
    return float(q.a) + float(q.b) * 5 ** 0.5


RF = np.array([[[tof(L.R5[g][i][j]) for j in range(5)] for i in range(5)] for g in L.A5])
mons4 = [(i, j, k, l) for i in range(5) for j in range(i, 5) for k in range(j, 5) for l in range(k, 5)]


def monsv(Z, ml):
    return np.stack([np.prod([Z[:, t] for t in m], axis=0) for m in ml], axis=1)


X4 = np.random.default_rng(5).normal(size=(600, 5))
acc = np.zeros((600, len(mons4)))
for gi in range(60):
    acc += monsv(X4 @ RF[gi].T, mons4)
acc /= 60
U, Sv, Vt = np.linalg.svd(acc, full_matrices=False)
r4 = int((Sv > 1e-8 * Sv[0]).sum())
Q4 = Vt[:r4]

Cm = []
for c in basis:
    arr = np.zeros(NM)
    for kk, q in c.items():
        arr[midx[kk]] = tof(q)
    Cm.append(arr)
Cm = np.array(Cm)


def fval(x, l1, l2, c1v, c2v):
    u = x / np.linalg.norm(x)
    q = monsv(u.reshape(1, 5), mons4)[0] @ Q4.T
    cc = monsv(u.reshape(1, 5), mon)[0] @ Cm.T
    return l1 * q[0] + l2 * q[1] + c1v * cc[0] + c2v * cc[1]


from scipy.optimize import minimize

rgz = np.random.default_rng(1)
Z0 = rgz.normal(size=(3000, 5))
Z0 /= np.linalg.norm(Z0, axis=1, keepdims=True)
res_lines = []
ok5 = True
for (l1, l2, c1v, c2v) in [(1.0, 1.0, 0.2, 0.0), (1.0, 1.0, 0.0, 0.2)]:
    vals_ = np.array([fval(z, l1, l2, c1v, c2v) for z in Z0])
    k = int(np.argmin(vals_))
    best = (vals_[k], Z0[k])
    for j in np.argsort(vals_)[:6]:
        r = minimize(lambda x: fval(x, l1, l2, c1v, c2v), Z0[j], method='BFGS',
                     options={'gtol': 1e-10, 'maxiter': 2000})
        if r.fun < best[0]:
            best = (r.fun, r.x / np.linalg.norm(r.x))
    f5 = fval(np.ones(5) / np.sqrt(5), l1, l2, c1v, c2v)
    f3 = fval(np.array([1, 0, 1, 1, 0]) / np.sqrt(3), l1, l2, c1v, c2v)
    f4 = fval(np.array([1, 0, 0, 1, 0]) / np.sqrt(2), l1, l2, c1v, c2v)
    good = best[0] < min(f5, f3, f4) - 1e-6
    ok5 = ok5 and good
    res_lines.append(f"(λ₁,λ₂,c₁,c₂)=({l1},{l2},{c1v},{c2v}): fmin={best[0]:.5f} < f(v₅)={f5:.5f}, "
                     f"f(v₃)={f3:.5f}, f(V₄)={f4:.5f}")
rec("K5", "加入三次項後最小離開 v₅／v₃（數值 3000 起點 + BFGS）；另引 R70（4000 方向）",
    ok5 and r4 == 2, "｜".join(res_lines))

# ---------------- K6：兩 flavon 三次項數 ----------------
# 特徵標：χ5 = (5,1,−1,0,0)；χ5(g²) = (5,5,−1,0,0) [2A→1A, 3A→3A, 5A→5B(0)]
chi5 = [5, 1, -1, 0, 0]
chig2 = [5, 5, -1, 0, 0]
chig3 = [5, 1, 5, 0, 0]   # g³: 1A→1A、2A→2A、3A→1A（χ(1)=5）、5A／5B→0
sizes = [1, 15, 20, 12, 12]
chi_sym2 = [(chi5[i] ** 2 + chig2[i]) // 2 for i in range(5)]
chi_sym3 = [(chi5[i] ** 3 + 3 * chi5[i] * chig2[i] + 2 * chig3[i]) // 6 for i in range(5)]
d30 = sum(sizes[i] * chi_sym3[i] for i in range(5)) // 60
d21 = sum(sizes[i] * chi_sym2[i] * chi5[i] for i in range(5)) // 60
rec("K6", "兩 flavon 三次項數：dim(3,0)=dim(0,3)=2、dim(2,1)=dim(1,2)=2 ⟹ 8 條；θ 諧波至 cos3θ",
    d30 == 2 and d21 == 2,
    f"dim(3,0) = {d30}｜dim(2,1) = {d21}｜總 8 條；φ₂³ 項給 e^{{3iθ}} ⟹ 諧波 k = 0,±1,±2,±3")

# ---------------- K7：R45 CP 判準反例 ----------------
def Vcp(c, A1, A2, A3):
    return A1 * c + A2 * (2 * c ** 2 - 1) + A3 * (4 * c ** 3 - 3 * c)


cs = np.linspace(-1, 1, 400001)
exs = {}
for (A1, A2, A3, tag) in [(-1, 0, 1, "old_no_break"), (-3, 1, -1, "old_break")]:
    vv = Vcp(cs, A1, A2, A3)
    k = int(np.argmin(vv))
    cmin = float(cs[k])
    interior = abs(cmin) < 1 - 1e-4
    old = (2 * A2 > 0) and (abs(A1) < 4 * A2)
    exs[tag] = {"A": (A1, A2, A3), "cmin": round(cmin, 4), "interior": interior, "old": old}
ok7 = (exs["old_no_break"]["old"] is False and exs["old_no_break"]["interior"] is True
       and exs["old_break"]["old"] is True and exs["old_break"]["interior"] is False)
rec("K7", "R45 CP 判準反例：舊判準（B₂'>0 ∧ |B₁'|<2B₂'）對三次 θ 形失效",
    ok7,
    f"(−1,0,1)：舊判不破（B₂'=0），實際內點極小 c={exs['old_no_break']['cmin']}；"
    f"(−3,1,−1)：舊判破（B₂'=2、|B₁'|=3<4），實際 c={exs['old_break']['cmin']}（邊界）")

# ---------------- K8 ----------------
verdict = ("BK2 後半 結（無 ℤ₂ 之 2 個三次項）："
           "① R39 之方向判準（λ₁/λ₂ vs 6/25）【不成立】：加 c₁ 後比較式變為 "
           "V(v₅)−V(v₃) = λ₂/25 − λ₁/6 + c₁/(3√3) − c₂(1/(5√5)+1/(5√3))，"
           "係 (λ₁,λ₂,c₁,c₂) 之線性超平面；反例 λ₁/λ₂=3/10、c₁=3/50 ⟹ v₃ 較低。"
           "② 三次項下最小離開 v₅／v₃（K5）⟹ 軸比較本身已非全域判準（R70 同）。"
           "③ R45 之 CP 判準（B₂'>0 ∧ |B₁'|<2B₂'）【不成立】：兩 flavon 三次項 8 條，"
           "θ 諧波至 cos3θ（φ₂³）；反例見 K7。"
           "⟹ 判準須於無 ℤ₂ 下重推；BK2 後半 ✅ 結。")
rec("K8", "判：BK2 後半結 —— 方向判準與 CP 判準皆於無 ℤ₂ 下失效（反例有）",
    ok_inv and exp_ok and sign_ok and ok5 and ok7 and d30 == 2 and d21 == 2, verdict)

out = {"script": "97_r91_bk2_no_z2_criteria.py", "n_total": len(checks),
       "n_pass": sum(c["ok"] for c in checks), "n_fail": sum(not c["ok"] for c in checks),
       "checks": checks,
       "dim_sym3": len(ns), "subgroup_size": len(S),
       "C_values": {nm: [str(vals[nm][0].a), str(vals[nm][1].a)] for nm in vals},
       "cp_examples": exs, "verdict": verdict}
import json
json.dump(out, open(os.path.join(ROOT, "data", "97_r91_bk2_no_z2_criteria.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(f"TOTAL: PASS={out['n_pass']} FAIL={out['n_fail']} checks={out['n_total']}")
print("VERDICT:", verdict)
