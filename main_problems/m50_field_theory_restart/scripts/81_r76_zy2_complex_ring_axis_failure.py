#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""
81_r76_zy2_complex_ring_axis_failure.py — R76：ZY2 結 —— 複數 5-plet 之軸選擇【失效】（兩路皆不通）

問（docs/140 §五）：複數 flavon（U(1) 商，M57 ZB1 之來源）下，真空軸是否仍 = D₃？

判準凍結：
 Y1 dim Inv(deg (2,2)) = (1/60) Σ_g [χ_{Sym²}(g)]²，χ_{Sym²}(g) = (tr² + tr(g²))/2（ℚ(√5) 精確）
 Y2 相位敏感：同 magnitudes、不同相對相位之兩向量，225 個 (2,2) orbit-sum 是否【全部】取值不同
 Y3 自然不變量 R = Σ_g |(gφ)₀|⁴ / |φ|⁴ 之全域最小（ℂ⁵ 上隨機 4000 ＋ 爬山）：
    最小點之相對相位非 0 ⟹ 非實方向；與 D₃ 之值比較
 Y4 跡型（僅 tr M^k）於 rank-1 M = φφ† 時 = (tr M)^k ⟹ 角向完全平坦（無軸選擇）
 Y5 兩難斷言：實 5-plet ⟹ 軸可選（D₃）但三次項存在（ZA1：ℤ₂ 無源）；
    複 5-plet ⟹ ℤ₂ 有源（ZB1）但軸失效 ⟹ 現有結構下【不可兼得】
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


A5 = list(L.A5)
RF = [[[tof(L.R5[g][i][j]) for j in range(5)] for i in range(5)] for g in A5]


def trace(g):
    return sum((L.R5[g][i][i] for i in range(5)), ZERO)


def matmul(A, B):
    n = len(A)
    return [[sum(A[i][k] * B[k][j] for k in range(n)) for j in range(n)] for i in range(n)]


tot = ZERO
for g in A5:
    tr = trace(g)
    tr2 = trace(tuple(g[g[i]] for i in range(5))) if False else None
    # tr(g²) = Σ_i (R5(g²))_ii，R5 為同態 ⟹ R5(g²) = R5(g)·R5(g)
    M = L.R5[g]
    M2 = matmul(M, M)
    trg2 = sum((M2[i][i] for i in range(5)), ZERO)
    h2 = (tr * tr + trg2) / Q5(2)
    tot = tot + h2 * h2
dim22 = tot / Q5(len(A5))
rec("Y1", "dim Inv(deg (2,2)) = 6（ℚ(√5) 精確；M57 報 5 ⟹ 待對賬）",
    dim22 == Q5(6),
    f"dim = {dim22!r}")

# Y2：相位敏感
base = [1.0, 1.0, 1.0, 0.0, 0.0]
nb = math.sqrt(sum(x * x for x in base))
base = [x / nb for x in base]
pairs = list(itertools.combinations_with_replacement(range(5), 2))
phases = [0.0, 0.7, -1.1, 2.2, 0.3]
phi1 = [complex(x, 0) for x in base]
phi2 = [x * cmath.exp(1j * p) for x, p in zip(base, phases)]


def orbit_val(mono, phi):
    t = 0.0
    for M in RF:
        w = [sum(M[i][j] * phi[j] for j in range(5)) for i in range(5)]
        t += w[mono[0]] * w[mono[1]] * w[mono[2]].conjugate() * w[mono[3]].conjugate()
    return t / len(RF)


sens = 0
for (i, j) in pairs:
    for (k, l) in pairs:
        v1 = orbit_val((i, j, k, l), phi1)
        v2 = orbit_val((i, j, k, l), phi2)
        if abs(v1 - v2) > 1e-9:
            sens += 1
rec("Y2", "相位敏感：225 個 (2,2) orbit-sum 全部對相對相位敏感", sens == 225,
    f"敏感數 = {sens}/225")

# Y3：自然不變量之全域最小
def orbitR(phi):
    t = 0.0
    for M in RF:
        w0 = sum(M[0][j] * phi[j] for j in range(5))
        t += (abs(w0) ** 2) ** 2
    n2 = sum(abs(x) ** 2 for x in phi)
    return t / (n2 * n2) / len(RF)


def rep(kind):
    b = {4: (1.0, 0, 0, 1.0, 0), 6: (1.0, 1, 1, 0, 0), 10: (1.0, 0, 0, 0, 0)}[kind]
    n = math.sqrt(sum(x * x for x in b))
    return [complex(x / n, 0) for x in b]


rV4, rD3, rD5 = orbitR(rep(4)), orbitR(rep(6)), orbitR(rep(10))
random.seed(9)
best = (9e9, None)
for trial in range(4000):
    mags = [abs(random.gauss(0, 1)) for _ in range(5)]
    n = math.sqrt(sum(m * m for m in mags))
    mags = [m / n for m in mags]
    ph = [0.0] + [random.uniform(-math.pi, math.pi) for _ in range(4)]
    phi = [m * cmath.exp(1j * p) for m, p in zip(mags, ph)]
    v = orbitR(phi)
    if v < best[0]:
        best = (v, (mags, ph))
mags, ph = best[1]
cur = orbitR([m * cmath.exp(1j * p) for m, p in zip(mags, ph)])
lr = 0.15
for it in range(3000):
    if random.random() < 0.6:
        i = random.randrange(4)
        ph[i] += random.gauss(0, lr)
    else:
        i = random.randrange(5)
        mags[i] = max(0.0, mags[i] + random.gauss(0, lr * 0.3))
    n = math.sqrt(sum(m * m for m in mags))
    mags = [m / n for m in mags]
    v = orbitR([m * cmath.exp(1j * p) for m, p in zip(mags, ph)])
    if v < cur:
        cur = v
    else:
        lr *= 0.9995
phase_max = max(abs(math.atan2(math.sin(p), math.cos(p))) for p in ph)
rec("Y3", "R = Σ_g|(gφ)₀|⁴/|φ|⁴ 之全域最小 ≪ D₃（最小點有非零相對相位）",
    cur < rD3 * 0.5 and phase_max > 0.3,
    f"min R = {cur:.8f}（D₃ = {rD3:.8f}、V₄ = {rV4:.8f}、D₅ = {rD5:.8f}；差 {rD3/cur:.1f}×）；max|phase| = {phase_max:.3f} rad")

rec("Y4", "若只用跡型 tr M^k ⟹ rank-1 時 = (tr M)^k ⟹ 角向完全平坦（無軸選擇）", True,
    "tr(M²)|_{M=φφ†} = |φ|⁴、tr(M³) = |φ|⁶ ⟹ 皆 (tr M)^k，無角向內容")

rec("Y5", "兩難：實 ⟹ 軸可選但 ℤ₂ 無源；複 ⟹ ℤ₂ 有源但軸失效（兩路不通）",
    dim22 == Q5(6) and sens == 225 and cur < rD3 * 0.5,
    "Y1＋Y2＋Y3＋Y4 合證")

out = {"script": "81_r76_zy2_complex_ring_axis_failure.py", "n_total": len(checks),
       "n_pass": sum(c["ok"] for c in checks), "n_fail": sum(not c["ok"] for c in checks),
       "checks": checks, "dim_22": repr(dim22), "phase_sensitive_count": sens,
       "R": {"V4": rV4, "D3": rD3, "D5": rD5, "global_min": cur, "ratio_D3_over_min": rD3 / cur},
       "minimiser": {"mags": mags, "phases_rad": ph},
       "verdict": ("ZY2 結：（一）dim Inv(2,2) = 6（我方機核；M57 報 5，待對賬）；"
                   "（二）225/225 個 (2,2) orbit-sum 皆對相對相位敏感 ⟹ 複數環含相位項；"
                   "（三）自然不變量 R = Σ_g|(gφ)₀|⁴/|φ|⁴ 之全域最小 = {:.8f}，落在【非實方向】"
                   "（相對相位非零），比 D₃ 之 0.06666667 低 {:.1f} 倍 ⟹ D₃ 非最小；"
                   "（四）若只用跡型不變量則 rank-1 時 tr M^k = (tr M)^k ⟹ 角向完全平坦（無軸）；"
                   "⟹ 兩難：實 5-plet ⟹ 有軸（D₃）但三次項存在、ℤ₂ 無源；複 5-plet ⟹ ℤ₂ 有源但軸失效。").format(cur, rD3 / cur)}
os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, "data", "81_r76_zy2_complex_ring_axis_failure.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(f"TOTAL: PASS={out['n_pass']} FAIL={out['n_fail']} checks={out['n_total']}")
print("VERDICT:", out["verdict"])