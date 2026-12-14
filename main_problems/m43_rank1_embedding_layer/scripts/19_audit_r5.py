#!/usr/bin/python3
"""M43 scripts/19 — R5 獨立審計（另一算術）＋指標約定診斷＋範圍。

A1 縮放權重法（唔用量綱表，用 x → λx 之權重）
A2 Riemann【由定義自算】⟹ 三配對（唔信引擎之指標次序）
A2b 引擎 Riem 之指標次序診斷（24 個置換中定位）
A3 DoF 兩式之符號恆等（sympy）
A4 範圍掃描

註：A2 取【對角共形度量】Ω(x,y,z)²η —— 分量為多項式，Christoffel 可快速符號算出；
    配對恆等式係代數恆等（唔需要 Weyl ≠ 0），故對角度規不失一般性（陷阱 P1 之對偶）。
"""
import os
import sys
import json
import datetime
import re
from itertools import permutations

import sympy as sp
import numpy as np
import mpmath as mp

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from importlib import import_module
lib = import_module("00_curv_lib")

mp.mp.dps = 40
HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
DATA = os.path.join(BASE, "data")
os.makedirs(DATA, exist_ok=True)

n_pass = n_fail = 0


def check(tag, cond, detail=""):
    global n_pass, n_fail
    ok = bool(cond)
    n_pass += 1 if ok else 0
    n_fail += 0 if ok else 1
    print("[%s] %-5s %s" % ("PASS" if ok else "FAIL", tag, detail))
    return ok


# ---------------------------------------------------------------- A1 縮放權重法
w = {"d4x": 4, "R": -2, "sqg": 0}
w_EH = w["d4x"] + w["sqg"] + w["R"]
coef_w = -w_EH
dim_coef = -coef_w
check("A1", coef_w == -2 and dim_coef == 2,
      "S_EH x-權重 = %+d ⟹ 係數權重 %+d ⟹ 量綱 = %+d（與 G1 整數法獨立）"
      % (w_EH, coef_w, dim_coef))
w_Lam = w["d4x"] + w["sqg"]
check("A1b", -(-w_Lam) == 4, "Λ：係數權重 %+d ⟹ 量綱 = %+d" % (-w_Lam, -(-w_Lam)))

# ---------------------------------------------------------------- A2 Riemann 由定義自算
t, x, y, z = sp.symbols("t x y z", real=True)
co = (t, x, y, z)
Om = 1 + x ** 2 + sp.Rational(1, 2) * y * z
G = sp.diag(-Om ** 2, Om ** 2, Om ** 2, Om ** 2)
Ginv = sp.diag(-1 / Om ** 2, 1 / Om ** 2, 1 / Om ** 2, 1 / Om ** 2)
pt = (sp.Rational(1, 3), sp.Rational(1, 2), sp.Rational(-1, 4), sp.Rational(2, 5))
ptmap = {c: v for c, v in zip(co, pt)}

C = [[[sp.Integer(0) for _ in range(4)] for _ in range(4)] for _ in range(4)]
for lam in range(4):
    for mu in range(4):
        for nu in range(4):
            C[lam][mu][nu] = sp.simplify(sum(
                Ginv[lam, s] * (sp.diff(G[mu, s], co[nu]) + sp.diff(G[nu, s], co[mu])
                                - sp.diff(G[mu, nu], co[s])) for s in range(4)) / 2)

Rdn = np.zeros((4, 4, 4, 4))
for lam in range(4):
    for mu in range(4):
        for nu in range(4):
            for rho in range(4):
                expr = (sp.diff(C[lam][mu][rho], co[nu]) - sp.diff(C[lam][mu][nu], co[rho])
                        + sum(C[lam][nu][s] * C[s][mu][rho] for s in range(4))
                        - sum(C[lam][rho][s] * C[s][mu][nu] for s in range(4)))
                val = mp.mpf(str(sp.N(expr.subs(ptmap), 30)))
                Rdn[lam, mu, nu, rho] = float(val)
# R_{μνρσ} = g_{μλ} R^λ{}_{νρσ}
Rm_def = np.einsum("ml,lnrs->mnrs",
                   np.array([[float(G[i, j].subs(ptmap)) for j in range(4)]
                             for i in range(4)]), Rdn)
check("A2a0", np.abs(Rm_def + np.swapaxes(Rm_def, 0, 1)).max() < 1e-9
      and np.abs(Rm_def + np.swapaxes(Rm_def, 2, 3)).max() < 1e-9,
      "由定義之 R_{μνρσ}：反對稱 (μν)、(ρσ) 皆成立（max 殘差 %.1e）"
      % max(np.abs(Rm_def + np.swapaxes(Rm_def, 0, 1)).max(),
            np.abs(Rm_def + np.swapaxes(Rm_def, 2, 3)).max()))

# 引擎次序診斷
rc = lib.curvature(G, co, pt)
Rm_eng = np.array([[float(rc["Riem"][i][j][k][l]) for l in range(4)]
                   for k in range(4) for j in range(4) for i in range(4)]).reshape(4, 4, 4, 4)
best = None
for perm in permutations(range(4)):
    err = np.abs(Rm_eng.transpose(perm) - Rm_def).max()
    if best is None or err < best[1]:
        best = (perm, err)
check("A2a1", best[1] < 1e-8,
      "引擎 Riem = 定義版之置換 %s（殘差 %.1e）⟹ 引擎貯存次序非全下標，配對須自算"
      % (str(best[0]), best[1]))

Rs = float(rc["R"])
gi = np.array([[float(rc["ginv"][i][j]) for j in range(4)] for i in range(4)])
p1 = np.einsum("mr,ns,mnrs->", gi, gi, Rm_def)
p2 = np.einsum("mn,rs,mnrs->", gi, gi, Rm_def)
p3 = np.einsum("ms,nr,mnrs->", gi, gi, Rm_def)
sc = max(1.0, abs(Rs))
check("A2a", abs(p1 - Rs) < 1e-9 * sc,
      "配對① = %.10f vs 引擎 R = %.10f（差 %.1e）" % (p1, Rs, abs(p1 - Rs)))
check("A2b", abs(p2) < 1e-9 * sc, "配對② = %.2e = 0（反對稱強制）" % p2)
check("A2c", abs(p3 + p1) < 1e-9 * sc, "配對③ = −配對①（差 %.1e）" % abs(p3 + p1))

# ---------------------------------------------------------------- A3 DoF 兩式恆等
Dd = sp.Symbol("D")
f1 = Dd * (Dd - 3) / 2
f2 = (Dd - 2) * (Dd - 1) / 2 - 1
check("A3", sp.simplify(sp.expand(f1 - f2)) == 0,
      "D(D−3)/2 − [(D−2)(D−1)/2 − 1] = 0 ⟹ 恆等；D=4 ⟹ %d" % int(f1.subs(Dd, 4)))

# ---------------------------------------------------------------- A4 範圍
pat = re.compile("IDCM" + "-v" + "10|m4" + "[0-2]_|m" + "44_")
bad = []
for fn in sorted(os.listdir(HERE)):
    if not fn.endswith(".py") or fn == os.path.basename(__file__):
        continue
    if not (fn.startswith("18") or fn.startswith("19")):
        continue
    if pat.search(open(os.path.join(HERE, fn), encoding="utf-8").read()):
        bad.append(fn)
check("A4", len(bad) == 0, "R5 scripts 之界外路徑字面：%s" % (bad or "0"))

out = {
    "as_of": datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
    "scaling_weight_S_EH": w_EH, "coef_dim_scaling": dim_coef,
    "engine_riem_permutation": list(best[0]), "engine_riem_residual": best[1],
    "pairings_def": {"p1": float(p1), "p2": float(p2), "p3": float(p3), "R": Rs},
    "dof_identity": "0",
    "pass": n_pass, "fail": n_fail,
}
with open(os.path.join(DATA, "19_audit_r5.json"), "w") as fh:
    json.dump(out, fh, indent=2, ensure_ascii=False)

print("")
print("R5 審計：縮放權重法／定義自算 Riemann（引擎次序 = 置換 %s）／DoF 恆等／範圍。"
      % str(best[0]))
print("RESULT %d/%d PASS" % (n_pass, n_pass + n_fail))
sys.exit(0 if n_fail == 0 else 1)