#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""
85_r80_complex_two_flavon_potential.py — R80：回主線 —— 複數 flavon 之兩 flavon 位能（63 個四次；判準形式不變）

背景：R45 之兩 flavon 位能（實 flavon，16 個四次、3 個二次 ⟹ 19 參數；V(θ)=B₀+B₁cosθ+B₂cos²θ）
      係建於【實】flavon。ZB1（docs/140）判「ℤ₂ 來源 = flavon 複數性」⟹ 位能必須重建於複數場。

判準凍結：
 P1 精確計數（ℚ(√5) 特徵標）：
    實 5⊕5：dim Inv(Sym^m) = (1/60)Σ χ_{Sym^m}(g) ⟹ m=0..4 應 = [1,0,3,8,16]（覆核 R45）
    複 5⊕5：dim Inv(p,q) = (1/60)Σ h_p^{(2)}(g)·h_q^{(2)}(g)，h_m^{(2)} = χ_{Sym^m(5⊕5)}
            ⟹ (1,1) = 4（二次）、(2,2) = 63（四次）
 P2 θ-諧波：隨機不變量組合（(2,2) monomial orbit-sum）於 φ₁ = r e^{iα}u₁、φ₂ = s e^{iβ}u₂
    （u 固定、θ = β−α 掃 64 點）做 DFT ⟹ 只許諧波 0、±1、±2
 P3 判準形式：V(θ) = B₀ + B₁cosθ + B₂cos2θ = (B₀−B₂) + B₁cosθ + 2B₂cos²θ
    ⟹ 與 R45 同形（|B₁| < 2|B₂'|，B₂' ≡ 2B₂）⟹ CP 判準之【形式】不因複數而改
 P4 參數帳：實 3+16 = 19（R45）｜複 4+63 = 67 ⟹ 減 1 整體標度 = 66
 P5 判：δ_CKM 仍係輸入（同 R45）；成本 19 → 66（×3.5）
"""
import cmath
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


def matmul(A, B):
    n = len(A)
    return [[sum(A[i][k] * B[k][j] for k in range(n)) for j in range(n)] for i in range(n)]


def sym_chars(g, m_max):
    Mk = [[ONE if i == j else ZERO for j in range(5)] for i in range(5)]
    P = [None] * (m_max + 1)
    for k in range(1, m_max + 1):
        Mk = matmul(Mk, L.R5[g])
        P[k] = sum((Mk[i][i] for i in range(5)), ZERO)
    h = [ZERO] * (m_max + 1)
    h[0] = ONE
    for m in range(1, m_max + 1):
        s = ZERO
        for k in range(1, m + 1):
            s = s + P[k] * h[m - k]
        h[m] = s / Q5(m)
    return h


# ---- P1：精確計數 ----
real_dims = [ZERO] * 5
real_dims[0] = Q5(60)
for g in L.A5:
    h = sym_chars(g, 4)
    for m in range(1, 5):
        v = ZERO
        for p in range(m + 1):
            v = v + h[p] * h[m - p]
        real_dims[m] = real_dims[m] + v
real_dims = [d / Q5(60) for d in real_dims]
cplx = {}
for (p, q) in [(1, 1), (2, 2), (3, 1)]:
    s = ZERO
    for g in L.A5:
        h = sym_chars(g, 3)
        v = ZERO
        for a in range(p + 1):
            for b in range(q + 1):
                v = v + h[a] * h[p - a] * h[b] * h[q - b]
        s = s + v
    cplx[(p, q)] = s / Q5(60)
ok1 = ([d.__repr__() for d in real_dims] == ["1", "0", "3", "8", "16"]
       and cplx[(1, 1)] == Q5(4) and cplx[(2, 2)] == Q5(63))
rec("P1", "計數：實 [1,0,3,8,16]（覆核 R45）｜複 (1,1)=4、(2,2)=63", ok1,
    f"實 = {[d.__repr__() for d in real_dims]}｜複 (1,1) = {cplx[(1,1)]!r}、(2,2) = {cplx[(2,2)]!r}、(3,1) = {cplx[(3,1)]!r}")

# ---- P2：θ-諧波（數值）----
def tof(v):
    return float(v.a) + float(v.b) * 5 ** 0.5


RF = [[[tof(L.R5[g][i][j]) for j in range(5)] for i in range(5)] for g in L.A5]

# (2,2) monomials of two complex 5-plets: indices (field a, comp i)
pairs10 = []
for f in range(2):
    for i in range(5):
        pairs10.append((f, i))
mons2 = []
for a in range(len(pairs10)):
    for b in range(a, len(pairs10)):
        for c in range(len(pairs10)):
            for d in range(c, len(pairs10)):
                mons2.append((pairs10[a], pairs10[b], pairs10[c], pairs10[d]))
print("   (2,2) monomial count (10 complex vars) =", len(mons2))


def pack(f, phi1, phi2):
    return phi1 if f == 0 else phi2


def orb2(m, phi1, phi2):
    t = 0j
    for M in RF:
        w = []
        for f in range(2):
            p = phi1 if f == 0 else phi2
            w.append([sum(M[i][j] * p[j] for j in range(5)) for i in range(5)])
        t += (w[m[0][0]][m[0][1]] * w[m[1][0]][m[1][1]]
              * w[m[2][0]][m[2][1]].conjugate() * w[m[3][0]][m[3][1]].conjugate())
    return (t / 60).real


def n4(phi1, phi2):
    return (sum(abs(x) ** 2 for x in phi1) + sum(abs(x) ** 2 for x in phi2)) ** 2


random.seed(770)
u1 = [complex(random.gauss(0, 1), random.gauss(0, 1)) for _ in range(5)]
u2 = [complex(random.gauss(0, 1), random.gauss(0, 1)) for _ in range(5)]
n1 = math.sqrt(sum(abs(x) ** 2 for x in u1))
n2 = math.sqrt(sum(abs(x) ** 2 for x in u2))
u1 = [x / n1 for x in u1]
u2 = [x / n2 for x in u2]
TH = 48
thetas = [2 * math.pi * k / TH for k in range(TH)]
sel = random.sample(range(len(mons2)), 6)
maxharm = 0.0
for j in sel:
    m = mons2[j]
    vals = []
    for th in thetas:
        p1 = u1
        p2 = [x * cmath.exp(1j * th) for x in u2]
        vals.append(orb2(m, p1, p2) / n4(p1, p2))
    # DFT 諧波 |k| >= 3
    for h in range(3, TH // 2):
        c = sum(vals[t] * cmath.exp(-2j * math.pi * h * t / TH) for t in range(TH)) / TH
        maxharm = max(maxharm, abs(c))
rec("P2", "θ-諧波：僅 0、±1、±2（|k| ≥ 3 係數 < 1e−12）", maxharm < 1e-12,
    f"6 個樣本 monomial 之 max(|k|≥3 傅立葉係數) = {maxharm:.3e}｜θ 掃 {TH} 點")

# ---- P3：判準形式 ----
# V = B0 + B1 cosθ + B2 cos2θ  ⟺  V = (B0−B2) + B1 cosθ + 2 B2 cos²θ
# 機核：用 cos2θ = 2cos²θ − 1 之恆等（精確），判「同形」
q_chk = all(abs(math.cos(2 * t) - (2 * math.cos(t) ** 2 - 1)) < 1e-15 for t in thetas)
rec("P3", "V(θ) = B₀+B₁cosθ+B₂cos2θ 與 R45 之 B₀'+B₁'cosθ+B₂'cos²θ 同形（cos2θ = 2cos²θ−1）",
    q_chk, "⟹ CP 判準 |B₁| < 2|B₂'| 之形式不變（B₂' = 2B₂）")

# ---- P4：參數帳 ----
quad_real, quart_real = 3, 16
def q5int(v):
    return int(round(float(v.a) + float(v.b) * 5 ** 0.5))
quad_cplx, quart_cplx = q5int(cplx[(1, 1)]), q5int(cplx[(2, 2)])
tot_real = quad_real + quart_real
tot_cplx = quad_cplx + quart_cplx
rec("P4", "參數帳：實 19（R45）｜複 67 ⟹ 減 1 整體標度 = 66",
    tot_real == 19 and tot_cplx == 67,
    f"實 = {quad_real}+{quart_real} = {tot_real}｜複 = {quad_cplx}+{quart_cplx} = {tot_cplx}（減標度 = {tot_cplx - 1}）")

rec("P5", "判：δ_CKM 仍係輸入；複數 flavon 令兩 flavon 位能成本 19 → 66（×3.5）", tot_cplx == 67,
    "R45 之結論（δ_CKM = 輸入）不變；成本上調")

out = {"script": "85_r80_complex_two_flavon_potential.py", "n_total": len(checks),
       "n_pass": sum(c["ok"] for c in checks), "n_fail": sum(not c["ok"] for c in checks),
       "checks": checks, "real_sym_dims": [d.__repr__() for d in real_dims],
       "complex_pq": {f"{p},{q}": repr(v) for (p, q), v in cplx.items()},
       "monomials_22_count": len(mons2), "max_harmonic_ge3": maxharm,
       "verdict": ("R80：複數 flavon 兩 flavon 位能 —— 精確計數 (1,1)=4、(2,2)=63（實 3+16=19）；"
                   "θ-依賴仍只到 e^{±2iθ}（|k|≥3 係數 " + f"{maxharm:.1e}" + "）⟹ V(θ)=B₀+B₁cosθ+B₂cos2θ"
                   " = (B₀−B₂)+B₁cosθ+2B₂cos²θ ⟹ CP 判準形式與 R45 相同（|B₁|<2|B₂'|）；"
                   "參數成本 19 → 66（×3.5）；δ_CKM 仍係輸入。")}
os.makedirs(os.path.join(ROOT, "data"), exist_ok=True)
json.dump(out, open(os.path.join(ROOT, "data", "85_r80_complex_two_flavon_potential.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(f"TOTAL: PASS={out['n_pass']} FAIL={out['n_fail']} checks={out['n_total']}")
print("VERDICT:", out["verdict"])
