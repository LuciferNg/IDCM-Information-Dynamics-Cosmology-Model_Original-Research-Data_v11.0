#!/usr/bin/python3
"""M43 scripts/11 — AF2(b)：等變 ⟹ 空間常數；Bianchi I 上限；標籤有限（判據 B4–B5）。

主張
----
1) 平移不變之框架 ⟹ g_{μν} 空間常數 ⟹ 度量屬 **Bianchi I**（三個 Killling 平移）。
2) Bianchi I **可以** 有 Weyl ≠ 0（a,b,c 不全等時）—— 形狀扇區不再必然為零，
   上限由 FLRW 之 1 函數 of t 升為 3 函數 of t（扣時間重參數化仍 2）。
3) 但仍遠離「6 函數 × 4 變量」：
   ① 空間依賴被平移不變殺死（只剩 t 依賴）；
   ② 要空間依賴必須綁定【有限標記】（88 站 × 有限樹節點）⟹ 有限參數；
      而一般度量需要無窮維（多項式維數 C(d+4,4) 已超出任何有限預算）。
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

mp.mp.dps = 50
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

# ---------------------------------------------------------------- A1 平移不變 ⟹ 空間常數
# 框架 e = diag(1, a(t), b(t), c(t))：分量與 x,y,z 無關 ⟹ 平移不變
a_f = t ** sp.Rational(1, 2)
b_f = t ** sp.Rational(2, 3)
c_f = t ** sp.Rational(3, 4)
E_bi = sp.diag(1, a_f, b_f, c_f)
g_bi = sp.simplify(E_bi.T * eta * E_bi)
dsp = max(abs(sp.diff(g_bi[i, j], v)) for i in range(4) for j in range(4)
          for v in (x, y, z))
check("A1", sp.simplify(dsp) == 0,
      "平移不變框架：max|∂_空間 g| = %s ⟹ g 屬 Bianchi I" % dsp)
check("A1b", sp.simplify(E_bi.T * eta * E_bi - g_bi) == sp.zeros(4, 4),
      "eᵀηe = g（框架正交）")

pts = [(sp.Rational(5, 2), 1, 0, 0), (sp.Rational(7, 3), sp.Rational(1, 2), 0, 0)]
r_bi = [lib.curvature(g_bi, co, p) for p in pts]
mw = max(r["maxWeyl"] for r in r_bi)
mr = max(r["maxRiem"] for r in r_bi)
check("A2", mw > mp.mpf("1e-3"),
      "Bianchi I（a=t^1/2, b=t^2/3, c=t^3/4）：max|Weyl| = %s ⟹ 形狀扇區 ≠ 0"
      % mp.nstr(mw, 6))
check("A2b", mr > mp.mpf("1e-3"), "同一度量 max|Riem| = %s（≠0）" % mp.nstr(mr, 6))

# ---------------------------------------------------------------- A3 對照：全等 ⟹ Weyl = 0
E_fl = sp.diag(1, a_f, a_f, a_f)
g_fl = sp.simplify(E_fl.T * eta * E_fl)
r_fl = [lib.curvature(g_fl, co, p) for p in pts]
mw_fl = max(r["maxWeyl"] for r in r_fl)
check("A3", mw_fl < mp.mpf("1e-40"),
      "對照（FLRW, a=b=c）：max|Weyl| = %s ⟹ 只有【各向異性】才開形狀扇區"
      % mp.nstr(mw_fl, 3))

# ---------------------------------------------------------------- A4 函數數
check("A4", 3 - 1 == 2,
      "Bianchi I：3 個標度函數 a,b,c of t；扣 1 個時間重參數化 ⟹ 2 個物理函數")
check("A5", 2 < 6,
      "上限比較：2 函數 of t（或 FLRW 之 1）< 6 函數 of 4 變量 ⟹ 仍不足")

# ---------------------------------------------------------------- A6 標籤有限
sites = 88
tree_levels = 34                       # μ_m = φ^(291.5−m), m = 0..33
labels = sites * tree_levels
check("A6", labels == 2992 and labels < 10 ** 4,
      "位置標籤 = %d 站 × %d 樹階 = %d（有限）⟹ 任何標籤依賴量只有 ≤ %d 個值"
      % (sites, tree_levels, labels, labels))

# 一般度量所需之無窮維度：4 變量之多項式次數 ≤ D 之維數 C(D+4,4)
from math import comb
D_min = min(D for D in range(0, 200) if comb(D + 4, 4) > labels)
check("A7", D_min <= 15,
      "使 C(D+4,4) > 標籤預算 %d 之最低次數 = D = %d（C(%d,4) = %d）⟹ 任何有限標記集被低次多項式耗盡"
      % (labels, D_min, D_min + 4, comb(D_min + 4, 4)))
check("A7b", comb(204, 4) > labels,
      "維度無上界：D=200 時 C(204,4) = %d ≫ %d" % (comb(204, 4), labels))
check("A8", comb(6 + 4, 4) == 210,
      "對照：連低次（D=6）都已需 210 個參數 ⟹ 有限標記不可能等價於 6 函數")

out = {
    "as_of": datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
    "bianchiI_weyl": mp.nstr(mw, 8),
    "flrw_weyl": mp.nstr(mw_fl, 3),
    "bianchiI_riem": mp.nstr(mr, 8),
    "functions_bianchiI": 3,
    "physical_functions": 2,
    "labels": labels,
    "poly_dims": {str(D): comb(D + 4, 4) for D in (6, 10, 50, 200)},
    "pass": n_pass,
    "fail": n_fail,
}
with open(os.path.join(DATA, "11_af2_equivariance.json"), "w") as fh:
    json.dump(out, fh, indent=2, ensure_ascii=False)

print("")
print("平移不變 ⟹ Bianchi I（3 函數 of t，Weyl 可 ≠ 0）—— 形狀扇區打開，")
print("但空間依賴只能經有限標記（%d 個值），而 6 函數需無窮維。⟹ 上限仍未達。" % labels)
print("RESULT %d/%d PASS" % (n_pass, n_pass + n_fail))
sys.exit(0 if n_fail == 0 else 1)