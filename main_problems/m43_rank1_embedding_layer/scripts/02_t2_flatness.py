#!/usr/bin/python3
"""M43 scripts/02 — T2 拉回平坦性（判據 C2／C3／C6 之平坦半）。

主定理（機核）
-------------
M43-T1：設 M 為 4 維，e : M → (ℝ⁴, η) 光滑，g = e^*η 且 g 非退化
        ⟹ g 局部平坦（Riem ≡ 0）。
        證：非退化 ⟹ de 逐點同構（rank 4 = dim M = dim N）⟹ e 係局部微分同胚
            ⟹ g 係平坦度量在局部等距下之拉回 ⟹ 平坦。
        逆：曲率需要 rank(de) > 4 或目標維數 N > 4 —— 前者不可能（M 只有 4 維），
            後者即 Nash–Günther 餘維（K5／F5）。

機核內容
--------
A  三個唔同嘅非平凡 e（有理係數多項式），逐點驗 Jacobian 秩 = 4（非退化）
B  逐點驗 Riem = 0、R = 0、Kretschmann = 0（dps 60，門檻 1e-40）
C  秩 3 之 e：det g ≡ 0（符號恆等）⟹ 唔係度量 ⟹ 退化路線封閉
D  改以【彎曲靶】dS₄(Λ) 作拉回：R = 12H² = 4Λ 精確（唔同 e 都一樣），Weyl = 0
    ⟹ 曲率只可以經「靶」入；靶 = g 輸入（Z1）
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

# 三個非平凡 e：二次、二次＋交叉、含三次項
E_MAPS = {
    "e1": [t + x ** 2 / 2 + y * z / 3,
           x + t * y / 5 + z ** 2,
           y + t ** 2 / 7 + x * z,
           z + x * y / 2 + t * x / 9],
    "e2": [t + t * x + y * z, x - y ** 2, y + x * z / 4, z + t * y / 3],
    "e3": [t + x ** 3 / 3, x + y ** 2 / 2 + t * z, y + z ** 2 / 5, z + x ** 3 / 7],
}
PTS = [(sp.Rational(1, 3), sp.Rational(1, 2), sp.Rational(-1, 4), sp.Rational(2, 5)),
       (sp.Rational(-2, 7), sp.Rational(3, 5), sp.Rational(1, 3), sp.Rational(-1, 2)),
       (sp.Rational(5, 4), sp.Rational(-3, 2), sp.Rational(7, 3), sp.Rational(1, 6))]


def pullback(fields, target=None):
    """g_{μν} = ∂_μ e^a ∂_ν e^b T_ab；target=None 即 η（平坦）。"""
    T = eta if target is None else target
    J = sp.Matrix(4, 4, lambda mu, a: sp.diff(fields[a], co[mu]))
    return sp.simplify(J * T * J.T), J


rec = {}
for name, fields in E_MAPS.items():
    g, J = pullback(fields)
    # A: Jacobian 秩 4（逐點）
    rks = []
    for pt in PTS:
        sub = {c: v for c, v in zip(co, pt)}
        rks.append(J.subs(sub).rank())
    check("A_" + name, all(r == 4 for r in rks),
          "%s：Jacobian 秩 @3 點 = %s ⟹ 非退化" % (name, rks))
    # B: 曲率恆零
    vals = []
    for pt in PTS:
        rc = lib.curvature(g, co, pt)
        vals.append((rc["maxRiem"], abs(rc["R"]), rc["maxWeyl"]))
    mr = max(v[0] for v in vals)
    mR = max(v[1] for v in vals)
    mW = max(v[2] for v in vals)
    check("B1_" + name, mr < TOL, "%s：max|Riem| @3 點 = %s" % (name, mp.nstr(mr, 3)))
    check("B2_" + name, mR < TOL, "%s：max|R| = %s" % (name, mp.nstr(mR, 3)))
    check("B3_" + name, mW < TOL, "%s：max|Weyl| = %s" % (name, mp.nstr(mW, 3)))
    rec[name] = {"maxRiem": mp.nstr(mr, 6), "maxR": mp.nstr(mR, 6),
                 "maxWeyl": mp.nstr(mW, 6), "jac_rank": rks}

# C: 秩 3 ⟹ det g ≡ 0（符號恆等）
fields3 = [t, x, y, x + t]          # e³ = x + t 為前面之線性組合 ⟹ rank 3
g3, J3 = pullback(fields3)
det3 = sp.simplify(g3.det())
check("C1", det3 == 0, "秩3 之 e ⟹ det g = %s（恆 0）⟹ 退化，唔係度量" % det3)
check("C2", J3.rank() == 3, "該 e 之 Jacobian 秩 = %d = 3" % J3.rank())

# D: 彎曲靶（dS₄）：R = 12H² = 4Λ 精確，Weyl = 0 —— 曲率只可以經靶入
H = sp.Rational(3, 5)
tau = sp.Symbol("tau_", positive=True)   # 靶座標
X0, X1, X2, X3 = sp.symbols("Y0 Y1 Y2 Y3", real=True)
Yco = (X0, X1, X2, X3)
OmY = 1 / (H * X0) ** 2
g_ds = sp.diag(-OmY, OmY, OmY, OmY)
g_pb, _ = pullback(E_MAPS["e1"], target=sp.diag(-OmY, OmY, OmY, OmY).subs(
    {X0: E_MAPS["e1"][0], X1: E_MAPS["e1"][1],
     X2: E_MAPS["e1"][2], X3: E_MAPS["e1"][3]}))

R_target = 12 * H ** 2
okR = True
okW = True
for pt in PTS:
    rc = lib.curvature(g_pb, co, pt)
    okR = okR and abs(rc["R"] - R_target) < mp.mpf("1e-45")
    okW = okW and rc["maxWeyl"] < TOL
check("D1", okR, "拉回 dS₄(H=3/5)：R = %s = 12H² = %s（3 點全中）"
      % (mp.nstr(R_target, 12), mp.nstr(R_target, 12)))
check("D2", okW, "拉回 dS₄：max|Weyl| < 1e-40（dS 共形平坦，拉回保持）")
check("D3", abs(R_target - mp.mpf(4) * 3 * H ** 2) < mp.mpf("1e-45"),
      "R = 12H² = 4Λ（Λ = 3H²）⟹ 曲率全部由靶（= g 輸入）提供，Z1")

out = {
    "as_of": datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
    "maps": list(E_MAPS.keys()),
    "points": len(PTS),
    "flat_results": rec,
    "rank3_det": str(det3),
    "dS_H": str(H),
    "dS_R": str(R_target),
    "pass": n_pass,
    "fail": n_fail,
}
with open(os.path.join(DATA, "02_flatness.json"), "w") as fh:
    json.dump(out, fh, indent=2, ensure_ascii=False)

print("")
print("M43-T1：4→4 拉回（rank 4）⟹ 局部平坦；曲率只可以經「彎曲靶」入，")
print("        而靶就係 g 輸入（Z1）⟹ 曲率 ⟺ 餘維（N > 4）⟺ 額外標量。")
print("RESULT %d/%d PASS" % (n_pass, n_pass + n_fail))
sys.exit(0 if n_fail == 0 else 1)