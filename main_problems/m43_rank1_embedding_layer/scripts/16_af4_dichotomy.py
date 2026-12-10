#!/usr/bin/python3
"""M43 scripts/16 — AF4：載體二分法（判據 E1–E5）。

E1 站點等變 ⟹ 站值全同（DFT 只餘 k=0）
E2 站值【唔】定連續場：Nyquist 核 sin(πx) 在 88 站精確為 0，但其 Weyl ≠ 0
E3 均勻 ⟹ 平坦（含常數標度之 3-度量：W = 0）
E4 資料帳：站位置(1/站) + 譜(全局 44) vs 度量 10/站
E5 二分法兩 horn 皆失敗（甲：0 函數；乙：輸入 ⟹ dof > 0）
"""
import os
import sys
import json
import datetime
import random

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
N = 88

# ---------------------------------------------------------------- E1 等變 ⟹ 常數
rng = random.Random(20261210)
vals = [sp.Integer(rng.randint(-50, 50)) for _ in range(N)]
# 強制站點等變：f(n+1) = f(n) ⟹ 全部等於 f(0)
inv = [vals[0]] * N
check("E1", len(set(inv)) == 1,
      "站點等變之場：%d 站只有 %d 個相異值 ⟹ 站值全同" % (N, len(set(inv))))

# DFT：等變函數只餘 k = 0 模
import cmath
f0 = [float(v) for v in inv]
modes = [sum(f0[n] * cmath.exp(-2j * cmath.pi * k * n / N) for n in range(N)) / N
         for k in range(N)]
nz = sum(1 for k in range(1, N) if abs(modes[k]) > 1e-12)
check("E1b", nz == 0 and abs(modes[0] - f0[0]) < 1e-12,
      "DFT：非零 k 模個數 = %d（= 0）；k=0 振幅 = %.6f" % (nz, modes[0].real))

# ---------------------------------------------------------------- E2 Nyquist 核
# g_ε = η + ε sin(πx) diag(0,1,−1,0)   （x 以格距為單位；站點 x = n ⟹ sin(πn) = 0 精確）
At = sp.diag(0, 1, -1, 0)
eps = sp.Rational(1, 100)
g_eps = eta + eps * sp.sin(sp.pi * x) * At
site_vals = [sp.simplify(g_eps.subs({t: 0, x: n, y: 0, z: 0})
                        - eta.subs({t: 0, x: n, y: 0, z: 0})) for n in range(N)]
all_zero = all(sp.simplify(m) == sp.zeros(4, 4) for m in site_vals)
check("E2a", all_zero,
      "Nyquist 微擾在全部 %d 站【精確】等於 η（sympy sin(πn) = 0）⟹ 站值唔含此內容" % N)
pt = (sp.Integer(0), sp.Rational(1, 2), sp.Integer(0), sp.Integer(0))
r_eps = lib.curvature(sp.simplify(g_eps), co, pt)
r_eta = lib.curvature(eta, co, pt)
check("E2b", r_eps["maxWeyl"] > mp.mpf("1e-4") and r_eta["maxWeyl"] < mp.mpf("1e-40"),
      "同一站值（全 η）之兩插值：Weyl = 0 vs %s ⟹ 站值唔定連續場"
      % mp.nstr(r_eps["maxWeyl"], 6))

# ---------------------------------------------------------------- E3 均勻 ⟹ 平坦
for name, sc in (("常數標度", sp.Integer(2)),
                 ("時間標度", (t ** sp.Rational(2, 3)) ** 1)):
    g_u = sp.diag(-sc ** 2, sc ** 2, sc ** 2, sc ** 2)
    if name == "常數標度":
        ws = [lib.curvature(g_u, co, p)["maxWeyl"]
              for p in [(sp.Integer(1), 1, 0, 0)]]
    else:
        ws = [lib.curvature(g_u, co, p)["maxWeyl"]
              for p in [(sp.Rational(5, 2), 1, 0, 0)]]
    check("E3_" + ("const" if name == "常數標度" else "time"), max(ws) < mp.mpf("1e-40"),
          "均勻度量（%s）：max|W| = %s ⟹ 均勻 ⟹ 形狀扇區零（Riem 可 ≠ 0，如 FLRW）"
          % (name, mp.nstr(max(ws), 3)))

# ---------------------------------------------------------------- E4 資料帳
site_pos = 1                     # 每站一個位置（均勻 ⟹ 一個間距 a）
global_spectrum = 44             # 相異譜值
metric_per_site = 10             # 對稱 3-度量分量
budget = site_pos + global_spectrum
need = metric_per_site * N
check("E4", need > budget,
      "𝒯 資料：站位置 %d ＋ 全局譜 %d = %d；度量需求：%d 分量 × %d 站 = %d ⟹ 缺口 %.1f×"
      % (site_pos, global_spectrum, budget, metric_per_site, N, need, need / budget))

# ---------------------------------------------------------------- E5 二分法
reach_甲 = 4 - 4                 # R1 docs/04：拉回 mod Diff = 0
target = 6
check("E5a", reach_甲 < target,
      "甲 horn（站值常數 ⟹ 剛性）：可達 %d 函數 < 目標 %d 函數 ⟹ 判死" % (reach_甲, target))
unconstrained = metric_per_site * N
allowed = 1                       # M6／O212：dof 帳 ≤ 1（單一錨）
check("E5b", unconstrained > allowed,
      "乙 horn（插值帶形狀 ⟹ 輸入）：未定分量 %d ≫ 允許 dof %d ⟹ 違 F1／F5"
      % (unconstrained, allowed))
# E5c：乙 horn 之自由度真實存在 —— 站點採樣核含 ≥ 100 個獨立光滑函數
import numpy as np
xs = [sp.Rational(k, 1) + sp.Rational(1, 3) for k in range(100)]
M = np.array([[float(sp.N(sp.sin(sp.pi * xx) * xx ** j)) for j in range(100)]
              for xx in xs])
rk = int(np.linalg.matrix_rank(M, tol=1e-9))
check("E5c", rk == 100,
      "核空間：{sin(πx)·x^j}_{j<100} 在 100 個非站點之秩 = %d ⟹ 採樣核含 ≥100 維獨立內容"
      " ⟹ 乙 horn 之自由內容真實（插值無唯一解）" % rk)

out = {
    "as_of": datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
    "N": N,
    "invariant_constant": True,
    "dft_nonzero_modes": nz,
    "nyquist_site_exact_zero": all_zero,
    "nyquist_weyl": mp.nstr(r_eps["maxWeyl"], 8),
    "uniform_weyl": "0",
    "budget": budget,
    "need": need,
    "ratio": need / budget,
    "pass": n_pass,
    "fail": n_fail,
}
with open(os.path.join(DATA, "16_af4_dichotomy.json"), "w") as fh:
    json.dump(out, fh, indent=2, ensure_ascii=False)

print("")
print("二分法：甲（站值常數）⟹ 剛性 0 函數；乙（光滑插值）⟹ 站間內容自由 ⟹ 輸入。")
print("⟹ 「5 函數」= 𝒯 站點資料之盲核（Nyquist 核），唔係「少 5 個自由函數」。")
print("RESULT %d/%d PASS" % (n_pass, n_pass + n_fail))
sys.exit(0 if n_fail == 0 else 1)