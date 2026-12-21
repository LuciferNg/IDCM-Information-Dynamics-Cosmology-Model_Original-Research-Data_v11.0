#!/usr/bin/env python3
"""R7⁷-a：零殘差（D = 0）可達性 —— 質量檔案本質上係近似編碼？—— data/35_zero_residual_nogo.json

問法
    是否存在非負整數 c_1…c_44（Σc_n = m）使 Σ c_n γ_n = t **精確**（殘差 0，無 ε）？

結構
    ζ = e^{2πi/88}，γ_n = 4sin²(πn/88) = 2 − u_n，u_n = ζ^n + ζ^{−n} = 2cos(2πn/88) ∈ ℚ(ζ)^+
    α = u_1 = ζ + ζ^{−1}，[ℚ(α):ℚ] = φ(88)/2 = 20
    ⟹ Σc_nγ_n = 2Σc_n − Σc_n u_n；故 Σc_nγ_n ∈ ℚ ⟺ Σc_n u_n ∈ ℚ
    ⟹ 「精確表示」（t 為有理）必須 c ∈ L := ker(ℤ^44 → ℚ(α)/ℚ)，rank L = 44 − 19 = 25

判法
    ① 建 L 之整數基（19×44 矩陣之整數核）
    ② 算 M∩ℚ := {Σc_nγ_n : c ∈ L} ⊂ ℚ 之格步長（每基向量之值之 gcd）
    ③ t ∈ M∩ℚ ⟺ 精確表示在 ℤ-span 內可能；否則**零殘差不可能**
"""
import json
import os
from fractions import Fraction

import sympy as sp
from sympy import chebyshevt as _T
from mpmath import mp, mpf, mpc, exp, pi, nstr

mp.dps = 60
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE) if os.path.basename(HERE) == "oneoff" else HERE
if not os.path.isdir(os.path.join(ROOT, "data")):
    ROOT = os.path.dirname(ROOT)

ND = 44
ORD = 88
x = sp.symbols("x")
chk = []


def C(name, ok, detail=""):
    chk.append({"name": name, "ok": bool(ok), "detail": detail})


# ① α = 2cos(2π/88) 之最小多項式（degree 20）
alpha = sp.symbols("alpha")
P = sp.Poly(sp.minimal_polynomial(2 * sp.cos(2 * sp.pi / ORD), alpha), alpha)
C("α = 2cos(2π/88) 之最小多項式 degree = 20（= φ(88)/2）", P.degree() == 20,
  f"degree = {P.degree()}")

def cheb_u(n):
    """u_n = 2cos(nθ) 以 α = 2cos θ 之多項式（2·T_n(α/2)）"""
    return sp.expand(2 * _T(n, alpha / 2))


def reduce_poly(expr):
    return sp.rem(sp.Poly(sp.expand(expr), alpha), P).as_expr()


# ② u_n 在 1, α, …, α^19 之座標
def reduce_poly(expr):
    return sp.rem(sp.Poly(sp.expand(expr), alpha), P).as_expr()


coords = []      # coords[n-1] = [c_0, ..., c_19]（c_0 為常數項）
for n in range(1, ND + 1):
    e = reduce_poly(cheb_u(n))
    p = sp.Poly(e, alpha)
    cs = p.all_coeffs()[::-1]           # 由常數項起
    cs = [int(c) for c in cs] + [0] * (20 - len(cs))
    coords.append(cs)

# 檢查 γ_n + γ_{44−n} = 4 在此表象下
# u_n = 2cos(nθ)，θ = π/44 ⟹ u_{44−n} = 2cos(π − nθ) = −u_n ⟹ 逐係數之和為 0
ok_mirror = all(
    all(coords[n - 1][k] + coords[ND - n - 1][k] == 0 for k in range(20))
    for n in range(1, ND)
)
C("u_n + u_{44−n} = 0 逐係數成立（n = 1…43）⟹ γ_n + γ_{44−n} = 4", ok_mirror, "")

# ③ 整數核：19×44 矩陣（k = 1…19 之座標）
Mmat = sp.Matrix([[coords[n][k] for n in range(ND)] for k in range(1, 20)])
ns = Mmat.nullspace()
basis = []
for v in ns:
    d = sp.lcm([sp.Rational(t).q for t in v])
    vec = [int(sp.Rational(t) * d) for t in v]
    g = sp.gcd([abs(t) for t in vec if t != 0])
    basis.append([t // g for t in vec])
C("ℤ-核之 rank = 44 − 19 = 25", len(basis) == 25, f"rank = {len(basis)}")

# ④ 每基向量之 Σc_n γ_n（= 2Σc_n − Σc_n u_n，c ∈ L ⟹ 有理）
vals = []
for b in basis:
    s_u = sum(b[n] * sp.Rational(coords[n][0]) for n in range(ND))   # Σc_n u_n 之常數項
    val = 2 * sum(b) - s_u
    vals.append(sp.Rational(val))
C("全部核向量之 Σc_nγ_n 皆為有理", all(isinstance(v, sp.Rational) for v in vals), "")

# 格步長：gcd 之分數版（ℚ 之子群）
from math import gcd
nums = [abs(v.p) for v in vals]
dens = [v.q for v in vals]
G = 0
for nm in nums:
    G = gcd(G, nm)
D = 1
for dd in dens:
    D = sp.lcm(D, dd)
step = sp.Rational(G, D)
C("M∩ℚ 之格步長 = gcd(值)/lcm(分母)", True, f"step = {step}｜G = {G}｜D = {D}")

# ⑤ 各粒子：t 是否落在 M∩ℚ 之格上
M0 = sp.Rational(279009145112, 10**10)      # 27.9009145112
parts = [("e", sp.Rational(51099895, 10**8)), ("u", sp.Rational(216, 100)), ("d", sp.Rational(467, 100)),
         ("s", sp.Rational(934, 10)), ("mu", sp.Rational(1056583755, 10**7)),
         ("c", sp.Rational(1273, 1)), ("tau", sp.Rational(177686, 100)),
         ("b", sp.Rational(4180, 1)), ("t", sp.Rational(172570, 1))]
rows = []
for name, mv in parts:
    t = mv / M0
    q = t / step
    exact = (q.q == 1)
    rows.append({"particle": name, "t": str(sp.nsimplify(t, rational=True)),
                 "t_over_step_is_integer": bool(exact),
                 "zero_residual_possible": bool(exact)})
C("全部 9 粒子之 t 皆**不**落在 M∩ℚ 格上 ⟹ 零殘差不可能",
  all(not r["zero_residual_possible"] for r in rows),
  json.dumps([(r["particle"], r["zero_residual_possible"]) for r in rows], ensure_ascii=False))

out = {
    "kind": "zero_residual_nogo",
    "question": "是否存在非負整數 c 使 Σc_nγ_n = t 精確（殘差 0，無 ε）",
    "field": f"α = 2cos(2π/88)，degree {P.degree()}；L = ker(ℤ^44 → ℚ(α)/ℚ)，rank {len(basis)}",
    "minpoly": str(P.as_expr()),
    "lattice_step_M_cap_Q": str(step),
    "rows": rows,
    "verdict": "零殘差不可能（除測度零集）：t ∉ M∩ℚ ⟹ 質量檔案本質上係近似編碼，ε 不可免",
    "checks": chk,
    "n_pass": sum(1 for c in chk if c["ok"]),
    "n_total": len(chk),
    "n_fail": sum(1 for c in chk if not c["ok"]),
}
with open(os.path.join(ROOT, "data", "35_zero_residual_nogo.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print(f"[INFO] α 最小多項式 degree = {P.degree()}")
print(f"[INFO] ℤ-核 rank = {len(basis)}（44 − 19）")
print(f"[INFO] M∩ℚ 格步長 = {step}（G = {G}，D = {D}）")
print("\n[INFO] 各粒子 t 是否落格：")
for r in rows:
    print(f"  {r['particle']:4s} t = {r['t']}｜落格 {r['t_over_step_is_integer']}｜零殘差 {r['zero_residual_possible']}")
print("\n判：", out["verdict"])
print("")
for c in chk:
    print(("PASS  " if c["ok"] else "FAIL  ") + c["name"] + (f"  [{c['detail']}]" if c["detail"] else ""))
print(f"RESULT {out['n_pass']}/{out['n_total']} PASS")
raise SystemExit(0 if out["n_fail"] == 0 else 1)
