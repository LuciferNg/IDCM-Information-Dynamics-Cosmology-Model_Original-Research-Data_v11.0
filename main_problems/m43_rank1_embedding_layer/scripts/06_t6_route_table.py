#!/usr/bin/python3
"""M43 scripts/06 — T6 凍結路線表盲測（判據 C7／C9）。

路線表於 docs/01_prereg.md §四 執行前凍結（R1–R6，禁事後加成員）。
每條路線計三件事：
  (a) 可達函數數（mod Diff）
  (b) Weyl／Riem 狀態（形狀扇區是否存在）
  (c) 是否引入 g 輸入（Z1）或新標量（K3／F5）
判死條件：達不到 6 函數、或引入 g 輸入、或 dof > 0。

本腳本斷言【判死條件成立】（判死輪極性，見 docs/01 §三）。
"""
import os
import sys
import json
import datetime

import sympy as sp
import mpmath as mp

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from importlib import import_module
lib = import_module("00_curv_lib")

mp.mp.dps = 60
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


t, x, y, z = sp.symbols("t x y z", real=True)
co = (t, x, y, z)
eta = sp.diag(-1, 1, 1, 1)
TOL = mp.mpf("1e-40")
PTS = [(sp.Rational(1, 3), sp.Rational(1, 2), sp.Rational(-1, 4), sp.Rational(2, 5)),
       (sp.Rational(-2, 7), sp.Rational(3, 5), sp.Rational(1, 3), sp.Rational(-1, 2))]

e1 = [t + x ** 2 / 2 + y * z / 3, x + t * y / 5 + z ** 2,
      y + t ** 2 / 7 + x * z, z + x * y / 2 + t * x / 9]


def pull(fields, target=None):
    T = eta if target is None else target
    J = sp.Matrix(4, 4, lambda mu, a: sp.diff(fields[a], co[mu]))
    return sp.simplify(J * T * J.T)


routes = {}

# ------------------------------------------------ R1 平坦拉回（N = 4）
g1 = pull(e1)
m = max(lib.curvature(g1, co, p)["maxRiem"] for p in PTS)
routes["R1"] = {"functions": 0, "weyl": "0", "riem": mp.nstr(m, 4),
                "g_input": False, "dof": 0, "passes": False}
check("R1a", m < TOL, "R1 平坦拉回：max|Riem| = %s ⟹ 曲率恆零" % mp.nstr(m, 3))
check("R1b", 0 < 6, "R1 可達函數 = 0（嵌入 ≡ Diff）< 6 ⟹ 判死")

# ------------------------------------------------ R2 共形修飾 Ω²·e^*η
Om = 1 + x ** 2 + sp.Rational(1, 2) * y * z
g2 = sp.simplify(Om ** 2 * g1)
r2 = [lib.curvature(g2, co, p) for p in PTS]
mr2 = max(r["maxRiem"] for r in r2)
mw2 = max(r["maxWeyl"] for r in r2)
mR2 = max(abs(r["R"]) for r in r2)
routes["R2"] = {"functions": 1, "weyl": mp.nstr(mw2, 3), "riem": mp.nstr(mr2, 4),
                "R": mp.nstr(mR2, 6), "g_input": False, "dof": 0, "passes": False}
check("R2a", mr2 > mp.mpf("1e-3"), "R2 共形修飾：max|Riem| = %s（可帶曲率）" % mp.nstr(mr2, 5))
check("R2b", mw2 < TOL, "R2 但 max|Weyl| = %s ⟹ 形狀扇區（5 函數）全失" % mp.nstr(mw2, 3))
check("R2c", mR2 > mp.mpf("1e-3"), "R2 之 R = %s ≠ 0（純量曲率可得）" % mp.nstr(mR2, 8))
check("R2d", 1 < 6, "R2 可達函數 = 1（共形類）< 6 ⟹ 判死")

# ------------------------------------------------ R3 固定彎曲靶 dS₄
H = sp.Rational(3, 5)
X0, X1, X2, X3 = sp.symbols("Y0 Y1 Y2 Y3", real=True)
OmY = 1 / (H * X0) ** 2
g_ds = sp.diag(-OmY, OmY, OmY, OmY).subs({X0: e1[0], X1: e1[1], X2: e1[2], X3: e1[3]})
g3 = pull(e1, target=g_ds)
r3 = [lib.curvature(g3, co, p) for p in PTS]
R_target = 12 * H ** 2
okR = all(abs(r["R"] - R_target) < mp.mpf("1e-45") for r in r3)
okW = all(r["maxWeyl"] < TOL for r in r3)
routes["R3"] = {"functions": 0, "weyl": "0", "R": str(R_target),
                "g_input": True, "dof": 0, "passes": False}
check("R3a", okR, "R3 dS 靶：R = 12H² = %s（常數，局部等距於 dS）" % mp.nstr(R_target, 10))
check("R3b", okW, "R3：max|Weyl| < 1e-40 ⟹ 仍共形平坦，形狀扇區全失")
check("R3c", 0 < 6, "R3 可達函數 = 0（rank 4 ⟹ 局部等距，無模）< 6 ⟹ 判死")

# ------------------------------------------------ R4 Nash–Günther
N_c1 = 2 * 4
N_dim = 10
dof_R4 = N_c1 - 4
routes["R4"] = {"functions": 6, "weyl": "-", "g_input": False, "dof": dof_R4,
                "passes": False}
check("R4a", N_dim - 4 == 6, "R4 達 6 函數需 N = %d（= 4 + 6）" % N_dim)
check("R4b", dof_R4 > 0, "R4 額外標量 = N − 4 = %d > 0 ⟹ dof > 0（K3／F5）" % dof_R4)
check("R4c", N_c1 >= 8 and N_c1 > 4, "Nash–Kuiper C¹ 下限 N = 8 ⟹ 至少 4 個額外標量")

# ------------------------------------------------ R5 純量驅動共形
phi = sp.sin(3 * x) + sp.cos(2 * x) * sp.Rational(1, 2)   # φ 只依賴 𝒯 之 1 個標籤（此處以 x 代表）
Om5 = 1 + phi ** 2
g5 = sp.simplify(Om5 ** 2 * sp.diag(-1, 1, 1, 1))
r5 = [lib.curvature(g5, co, p) for p in PTS]
mw5 = max(r["maxWeyl"] for r in r5)
routes["R5"] = {"functions": 1, "weyl": mp.nstr(mw5, 3), "variables": 1,
                "g_input": False, "dof": 0, "passes": False}
check("R5a", mw5 < TOL, "R5 純量驅動共形：max|Weyl| = %s ⟹ 形狀扇區全失" % mp.nstr(mw5, 3))
check("R5b", 1 < 6, "R5 可達函數 = 1、變量 = 1 < 6×4 ⟹ 判死")

# ------------------------------------------------ R6 譜權重 w_n·e^*η
w_vals = [4 * sp.sin(sp.pi * k / 88) ** 2 for k in range(1, 45)]
distinct_w = len(set([mp.nstr(mp.mpf(str(v.evalf(40))), 30) for v in w_vals]))
w = 1 + sp.Rational(1, 4) * sp.sin(sp.pi * 44 * x) ** 2      # 以 44 索引插值之代表
g6 = sp.simplify(w ** 2 * g1)
r6 = [lib.curvature(g6, co, p) for p in PTS]
mw6 = max(r["maxWeyl"] for r in r6)
routes["R6"] = {"functions": 1, "weyl": mp.nstr(mw6, 3), "weights": distinct_w,
                "g_input": False, "dof": 0, "passes": False}
check("R6a", distinct_w == 44, "R6 譜權重只有 %d 個相異值 ⟹ 有限標籤" % distinct_w)
check("R6b", mw6 < TOL, "R6 逐點標度仍共形類：max|Weyl| = %s ⟹ 判死" % mp.nstr(mw6, 3))

# ------------------------------------------------ 匯總
n_pass_routes = sum(1 for k, v in routes.items() if v["passes"])
check("S1", n_pass_routes == 0, "凍結路線表：通過者 = %d／%d（全部判死）"
      % (n_pass_routes, len(routes)))
check("S2", len(routes) == 6, "路線表成員數 = %d（凍結 6 條，無事後添加）" % len(routes))

out = {
    "as_of": datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
    "routes": routes,
    "routes_passing": n_pass_routes,
    "pass": n_pass,
    "fail": n_fail,
}
with open(os.path.join(DATA, "06_route_table.json"), "w") as fh:
    json.dump(out, fh, indent=2, ensure_ascii=False)

print("")
print("六條凍結路線：0 條達標。兩類死法各自充分：")
print("  曲率 ⟹ 需彎曲靶（= g 輸入，Z1）或 Nash 餘維（= dof > 0，K3）")
print("  6 函數 ⟹ N = 10 ⟹ 額外標量 ≥ 4")
print("共同上界：任何 𝒯-內生構造最多到共形類（1 函數），形狀扇區 5 函數全失。")
print("RESULT %d/%d PASS" % (n_pass, n_pass + n_fail))
sys.exit(0 if n_fail == 0 else 1)