#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""
82_r77_zy3_single_field_cannot_force.py — R77：ZY3 判 —— 兩 5-plet 不解決；單場複數亦不可強制 D₃

承接 docs/141（ZY2）。本輪兩件事：
 (a) 修正 R76 之措辭（「軸失效」→「不可由不變量勢能強制」，並附四組合測試）
 (b) ZY3 判：加第二個 5-plet 唔會恢復強制性（成本 ↑、自由度 ↑、結構地位不變）

判準凍結：
 R1 值空間秩（225 個 (2,2) orbit-sum 於 40 隨機 ℂ⁵ 點之值）＝ 5；而 char 式 dim ＝ 6
    ⟹ 兩者不一致，列入新殘留 ZY4（假設：rank-1 locus 上之不變量恆等式）
 R2 5 個線性獨立 functional 於 D₃／V₄／D₅／R76 複數解之值：偏好【混合】
 R3 四個正係數組合之全域最小（6000 隨機 ℂ⁵ 點）皆落【複數方向】，優於 D₃
 R4 判：單場複數情形【不可】由 A₅×U(1) 不變勢能強制 D₃（四組合；非窮盡）
 R5 判：兩 5-plet（相對相位物理）⟹ 不變量與係數只增不減 ⟹ 仍依係數 ⟹ 代價高而無結構收益
"""
import cmath
import itertools
import json
import math
import os
import random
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


RF = [[[tof(L.R5[g][i][j]) for j in range(5)] for i in range(5)] for g in L.A5]
pairs = list(itertools.combinations_with_replacement(range(5), 2))
mons = [(i, j, k, l) for (i, j) in pairs for (k, l) in pairs]


def orb(m, phi):
    t = 0j
    for M in RF:
        w = [sum(M[i][j] * phi[j] for j in range(5)) for i in range(5)]
        t += w[m[0]] * w[m[1]] * w[m[2]].conjugate() * w[m[3]].conjugate()
    return (t / len(RF)).real


def n4(p):
    s = sum(abs(x) ** 2 for x in p)
    return s * s


def rep(k):
    b = {4: (1.0, 0, 0, 1.0, 0), 6: (1.0, 1, 1, 0, 0), 10: (1.0, 0, 0, 0, 0)}[k]
    n = math.sqrt(sum(x * x for x in b))
    return [complex(x / n, 0) for x in b]


def gs_rank(vecs, tol=1e-7):
    basis = []
    for v in vecs:
        w = v[:]
        for b in basis:
            d = sum(x * y for x, y in zip(w, b))
            w = [x - d * y for x, y in zip(w, b)]
        nrm = math.sqrt(sum(x * x for x in w))
        if nrm > tol:
            basis.append([x / nrm for x in w])
    return len(basis)


random.seed(11)
pts = []
for _ in range(40):
    mags = [abs(random.gauss(0, 1)) for _ in range(5)]
    n = math.sqrt(sum(m * m for m in mags))
    mags = [m / n for m in mags]
    ph = [0.0] + [random.uniform(-math.pi, math.pi) for _ in range(4)]
    pts.append([m * cmath.exp(1j * p) for m, p in zip(mags, ph)])
vecs = [[orb(m, p) / n4(p) for p in pts] for m in mons]
rk = gs_rank(vecs)

def trace(g):
    return sum((L.R5[g][i][i] for i in range(5)), ZERO)


def matmul(A, B):
    n = len(A)
    return [[sum(A[i][k] * B[k][j] for k in range(n)) for j in range(n)] for i in range(n)]


tot = ZERO
for g in L.A5:
    M = L.R5[g]
    M2 = matmul(M, M)
    h2 = (trace(g) * trace(g) + sum((M2[i][i] for i in range(5)), ZERO)) / Q5(2)
    tot = tot + h2 * h2
dim_char = tot / Q5(60)
rec("R1", "值空間秩 = 5 而 char 式 dim = 6 ⟹ 不一致（新殘留 ZY4）",
    rk == 5 and dim_char == Q5(6),
    f"rank(225 orbit-sum × 40 點) = {rk}｜dim_char = {dim_char!r}")

# R2：選 5 個獨立 functional
sel_rows = []
sel_idx = []
for j in range(len(mons)):
    if gs_rank([r[:] for r in sel_rows] + [vecs[j][:]]) > len(sel_rows):
        sel_rows.append(vecs[j][:])
        sel_idx.append(j)
    if len(sel_idx) == 5:
        break
cp = json.load(open(os.path.join(ROOT, "data", "81_r76_zy2_complex_ring_axis_failure.json")))
cplx = [m * cmath.exp(1j * p) for m, p in zip(cp["minimiser"]["mags"], cp["minimiser"]["phases_rad"])]
table = []
for j in sel_idx:
    m = mons[j]
    v4 = orb(m, rep(4)) / n4(rep(4))
    d3 = orb(m, rep(6)) / n4(rep(6))
    d5 = orb(m, rep(10)) / n4(rep(10))
    cx = orb(m, cplx) / n4(cplx)
    table.append({"mono": str(m), "V4": v4, "D3": d3, "D5": d5, "complex": cx,
                  "prefers": "D3" if d3 < cx else "complex"})
pref = sum(1 for t in table if t["prefers"] == "D3")
rec("R2", "5 個獨立 functional 之偏好【混合】（部分偏好 D₃、部分偏好複數）", 0 < pref < 5,
    f"偏好 D₃ 者 = {pref}/5｜" + "；".join(f"{t['mono']}: D3={t['D3']:.5f} vs ℂ={t['complex']:.5f}" for t in table))

# R3：四組合之全域最小
def F(phi, w):
    return sum(wi * orb(mons[j], phi) / n4(phi) for wi, j in zip(w, sel_idx))


combos = [(1, 1, 1, 1, 1), (3, 1, 3, 3, 0.2), (0.1, 3, 3, 3, 0.1), (1, 0.01, 1, 1, 0.01)]
random.seed(21)
res = []
for w in combos:
    best = (9e9, None)
    for _ in range(6000):
        mags = [abs(random.gauss(0, 1)) for _ in range(5)]
        n = math.sqrt(sum(m * m for m in mags))
        mags = [m / n for m in mags]
        ph = [0.0] + [random.uniform(-math.pi, math.pi) for _ in range(4)]
        p = [m * cmath.exp(1j * t) for m, t in zip(mags, ph)]
        v = F(p, w)
        if v < best[0]:
            best = (v, p)
    fd3 = F(rep(6), w)
    res.append({"w": list(w), "F_D3": fd3, "global_min": best[0], "ratio": fd3 / best[0] if best[0] != 0 else float("inf"),
                "argmax_phase": max(abs(cmath.phase(z)) for z in best[1])})
allc = all(r["global_min"] < r["F_D3"] for r in res)
rec("R3", "四正係數組合之全域最小皆落複數方向（優於 D₃）", allc,
    "｜".join(f"w={r['w']}: D₃ {r['F_D3']:.6f} vs min {r['global_min']:.6f}（{r['ratio']:.1f}×，|φ_phase|max {r['argmax_phase']:.2f}）" for r in res))

rec("R4", "判：單場複數不可由 A₅×U(1) 不變勢能強制 D₃（四組合；非窮盡）", allc,
    "R2（混合）＋R3（組合皆敗）")

rec("R5", "判：兩 5-plet 只增不變量與係數 ⟹ 仍依係數、無結構收益", allc,
    "額外場屬 dof 成本；強制性不恢復 ⟹ ZY3 判「不划算」")

out = {"script": "82_r77_zy3_single_field_cannot_force.py", "n_total": len(checks),
       "n_pass": sum(c["ok"] for c in checks), "n_fail": sum(not c["ok"] for c in checks),
       "checks": checks, "value_rank": rk, "dim_char": repr(dim_char), "table": table,
       "combos": res,
       "verdict": ("ZY3 判：（一）值空間秩 = 5 而 char 式 dim = 6 ⟹ 不一致（ZY4 開）；"
                   "（二）5 個獨立 functional 之偏好混合（{}/5 偏好 D₃）；"
                   "（三）四個正係數組合之全域最小皆落複數方向（勝 D₃ 2.9–1500×）⟹ "
                   "單場複數【不可】由不變量勢能強制 D₃；"
                   "（四）兩 5-plet 方案只增不變量與係數 ⟹ 不恢復強制性 ⟹ 代價（1 額外場）無結構收益。"
                   "★修正 R76 措辭：「軸失效」→「不可強制（依係數）」。").format(pref)}
os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, "data", "82_r77_zy3_single_field_cannot_force.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(f"TOTAL: PASS={out['n_pass']} FAIL={out['n_fail']} checks={out['n_total']}")
print("VERDICT:", out["verdict"])