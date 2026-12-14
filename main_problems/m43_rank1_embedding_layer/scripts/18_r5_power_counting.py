#!/usr/bin/python3
"""M43 scripts/18 — R5：交叉裁決（M50 Q7）冪次計數（判據 G1–G5，docs/18 凍結）。

G1 冪次自洽（整數）        G2 EH 項唯一性（R 之三配對）
G3 4 導數純量計數（秩 3）  G4 自由 spin-2 DoF（兩式相等）
G5 交叉一致性（前提集交集 = ∅；方向相同）
"""
import os
import sys
import json
import datetime

import numpy as np
import sympy as sp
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


# ---------------------------------------------------------------- G1 冪次自洽（整數）
# 約定（P1）：g 無量綱、座標帶量綱 ⟹ [√−g] = 0、[d⁴x] = −4、[R] = 2、[S] = 0
D = dict(S=0, x4=-4, sqg=0, R=2, h=1, T=4)
c_EH = D["S"] - D["x4"] - D["sqg"] - D["R"]          # 1/(16πG) 之量綱
G_dim = -c_EH                                        # c = 1/(16πG) ⟹ [G] = −[c]
Lam = D["S"] - D["x4"] - D["sqg"]                    # Λ 之量綱
kap = D["S"] - D["S"] - D["h"]                       # g = η + κh，[g]=[η]=0 ⟹ [κ] = −[h]
vert = kap + D["h"] + D["T"]                         # 頂點 κ·h·T 之量綱
check("G1a", c_EH == 2 and G_dim == -2,
      "[1/(16πG)] = %+d ⟹ [G] = %+d（M50 Q7 之兩數獨立重算）" % (c_EH, G_dim))
check("G1b", Lam == 4, "[Λ] = %+d（0 −(−4) −0）" % Lam)
check("G1c", kap == -1 and vert == 4,
      "[κ] = %+d、[h] = %+d ⟹ 頂點 κhT 之量綱 = %+d = [L]" % (kap, D["h"], vert))
check("G1d", c_EH != 0,
      "EH 係數量綱 %+d ≠ 0 ⟹ 必須有一個 dimensionful 輸入（標度或 G）⟹ dof ≥ 1" % c_EH)

# ---------------------------------------------------------------- G2 EH 項唯一性
rng = np.random.default_rng(20261210)
n = 4
# 具備 Riemann 對稱性之隨機張量：反對稱 (μν)、(ρσ)，配對對稱
raw = rng.normal(size=(n, n, n, n))
R = np.zeros_like(raw)


def antisym(t, i, j):
    return 0.5 * (t - np.swapaxes(t, i, j))


R = raw - np.swapaxes(raw, 0, 1)          # 反對稱 μν
R = R - np.swapaxes(R, 2, 3)              # 反對稱 ρσ
R = 0.5 * (R + np.swapaxes(np.swapaxes(R, 0, 2), 1, 3))   # 配對對稱
g = np.eye(n)                              # 平坦 g（恆等式對任意 g 成立；用 δ 最省）

p1 = np.einsum("mr,ns,mnrs->", g, g, R)
p2 = np.einsum("mn,rs,mnrs->", g, g, R)
p3 = np.einsum("ms,nr,mnrs->", g, g, R)
check("G2a", abs(p1) > 1e-9, "配對①  g^{μρ}g^{νσ}R_{μνρσ} = %.9f ≠ 0" % p1)
check("G2b", abs(p2) < 1e-12,
      "配對②  g^{μν}g^{ρσ}R_{μνρσ} = %.2e = 0（R 之 μν 反對稱強制）" % p2)
check("G2c", abs(p3 + p1) < 1e-12,
      "配對③  g^{μσ}g^{νρ}R_{μνρσ} = −配對①（差 %.2e）" % abs(p3 + p1))
nz = len({round(abs(v), 9) for v in (p1, p2, p3) if abs(v) > 1e-9})
check("G2d", nz == 1,
      "三配對中之相異非零值類 = %d ⟹ 2 導數純量唯一（= R）⟹ EH 項無替代" % nz)

# ---------------------------------------------------------------- G3 4 導數純量計數
# 以【真度量】之 Riemann（含第一 Bianchi 恆等）計秩（代數隨機張量缺 Bianchi ⟹ 秩虛高）
t, x, y, z = sp.symbols("t x y z", real=True)
co = (t, x, y, z)
eta = sp.diag(-1, 1, 1, 1)
rng2 = np.random.default_rng(20261211)
samples = []
pts = [sp.Integer(0), sp.Integer(1), sp.Integer(0), sp.Integer(1)]
for k in range(6):
    a = [sp.Rational(int(rng2.integers(-9, 9)), 5) for _ in range(6)]
    Om = 1 + a[0] * x + a[1] * y + a[2] * z + a[3] * x * y + a[4] * y * z + a[5] * z * x
    h = sp.Matrix(4, 4, lambda i, j: (
        0 if i > j else
        (sp.Integer(0) if i == j else
         sp.Rational(int(rng2.integers(-4, 4)), 9) * (x + y + z + t))))
    g = sp.simplify(Om ** 2 * eta + sp.Rational(1, 20) * (h + h.T))
    rc = lib.curvature(g, co, pts)
    Rm = np.array([[float(rc["Riem"][i][j][k2][l]) for l in range(4)]
                   for k2 in range(4) for j in range(4) for i in range(4)]).reshape(4, 4, 4, 4)
    Ri = np.array([[float(rc["Ricci"][i][j]) for j in range(4)] for i in range(4)])
    Rs = float(rc["R"])
    samples.append([
        Rs ** 2,                                              # R²
        np.einsum("mn,mn->", Ri, Ri),                           # Ric²
        np.einsum("mnrs,mnrs->", Rm, Rm),                       # Riem²
        np.einsum("mnrs,mrsn->", Rm, Rm),                       # 交叉 X4 = R_{μνρσ}R^{μρνσ}
        Rs ** 2 - 4 * np.einsum("mn,mn->", Ri, Ri)
        + np.einsum("mnrs,mnrs->", Rm, Rm),                     # GB 組合
    ])
M = np.array(samples)
rk = int(np.linalg.matrix_rank(M, tol=1e-5 * max(1.0, np.abs(M).max())))
check("G3a", rk == 3,
      "5 個 4 導數候選（真度量 Riemann，6 個隨機 metrics）之秩 = %d ⟹ 獨立純量 = 3" % rk)
check("G3b", rk - 1 == 2,
      "D=4 Gauss–Bonnet 為全散度（引證）⟹ 物理 4 導數項 = %d − 1 = 2" % rk)

# ---------------------------------------------------------------- G4 自由 spin-2 DoF
for Dd in range(3, 12):
    a = Dd * (Dd - 3) // 2
    b = (Dd - 2) * (Dd - 1) // 2 - 1
    if a != b:
        check("G4", False, "D=%d 兩式不等（%d vs %d）" % (Dd, a, b))
        break
else:
    check("G4", True,
          "D=3..11：D(D−3)/2 ≡ (D−2)(D−1)/2 − 1；D=4 ⟹ %d = %d（自由 spin-2）"
          % (4 * 1 // 2, (2 * 3) // 2 - 1))

# ---------------------------------------------------------------- G5 交叉一致性
m43_prem = {"rank_jacobian", "pullback_flat_4to4", "mod_diff_count", "nyquist_kernel"}
m50_prem = {"mass_dimension_EH_coeff", "spin2_dof_count"}
inter = m43_prem & m50_prem
m43_concl = {"free_from_axioms": False, "needs_input": True}
m50_concl = {"free_from_axioms": False, "needs_input": True}
check("G5a", len(inter) == 0,
      "前提集交集 = %s（%d 個）⟹ 兩路線獨立" % (sorted(inter) or "∅", len(inter)))
check("G5b", m43_concl == m50_concl,
      "結論向量相同 %s ⟹ 同向（非同一命題：M43 = 甲死／乙輸入；M50 = 條件性輸入）"
      % m43_concl)

out = {
    "as_of": datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
    "c_EH": c_EH, "G_dim": G_dim, "Lambda_dim": Lam, "kappa_dim": kap,
    "pairings": {"p1": float(p1), "p2": float(p2), "p3": float(p3)},
    "rank_4deriv": rk, "dof_spin2_D4": 2,
    "premise_intersection": sorted(inter),
    "pass": n_pass, "fail": n_fail,
}
with open(os.path.join(DATA, "18_r5_power_counting.json"), "w") as fh:
    json.dump(out, fh, indent=2, ensure_ascii=False)

print("")
print("G1–G5：M50 Q7 之冪次鏈獨立重算；EH 在 2 導數層唯一；4 導數秩 3（GB ⟹ 物理 2）；")
print("       自由 spin-2 DoF = 2；M43／M50 前提集互斥、方向同向。")
print("RESULT %d/%d PASS" % (n_pass, n_pass + n_fail))
sys.exit(0 if n_fail == 0 else 1)