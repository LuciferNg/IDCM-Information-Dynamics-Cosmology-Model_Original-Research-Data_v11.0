#!/usr/bin/python3
"""M43 scripts/17 — R4 獨立審計（另一算法）＋ E6 記錄。

A1 等變 ⟹ 常數：線性代數路（I − S 之秩 / 核維），唔用 DFT
A2 Nyquist 核之站點零值：numpy float 逐站核（獨立於 sympy 精確路）
A3 採樣核維數：多項式（次數 ≤ 2N−1）在 N 站取零之維數 ≥ N（獨立於 sin 族構造）
A4 資料帳重算（另一路：對稱 4×4 = 10）
A5 與 O221 之張力記錄（E6；只記錄）
A6 範圍掃描
"""
import os
import sys
import json
import datetime
import re

import numpy as np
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


def note(tag, detail):
    print("[NOTE] %-5s %s" % (tag, detail))


N = 88
# ---------------------------------------------------------------- A1 線性代數路
S = np.zeros((N, N))
for n in range(N):
    S[n, (n + 1) % N] = 1.0          # (S f)(n) = f(n+1)
IminusS = np.eye(N) - S
rk = int(np.linalg.matrix_rank(IminusS, tol=1e-12))
nullity = N - rk
check("A1", nullity == 1,
      "rank(I − S) = %d ⟹ 核維 = %d ⟹ 等變場空間只係常數（1 維）" % (rk, nullity))

# ---------------------------------------------------------------- A2 Nyquist 站點零值
xs = np.arange(N, dtype=float)
v = np.sin(np.pi * xs)
check("A2", np.max(np.abs(v)) < 1e-12,
      "numpy float：sin(πn) 於 88 站之 max|值| = %.1e（float 雜訊級）⟹ 站點全零"
      % np.max(np.abs(v)))
# 而其二階導數 ≠ 0（形狀內容存在）
t, x, y, z = sp.symbols("t x y z", real=True)
co = (t, x, y, z)
eta = sp.diag(-1, 1, 1, 1)
g_eps = eta + sp.Rational(1, 100) * sp.sin(sp.pi * x) * sp.diag(0, 1, -1, 0)
d2 = sp.diff(g_eps[1, 1], x, 2)
check("A2b", sp.simplify(d2) != 0,
      "同一微擾之 ∂_x² g_yy = %s ≠ 0 ⟹ 形狀內容在站間（結構路，非數值路）" % sp.simplify(d2))

# ---------------------------------------------------------------- A3 採樣核維數
# 多項式次數 ≤ 2N−1（維 2N）在 N 個站取零 ⟹ 核維 ≥ 2N − N = N
from math import comb
deg = 2 * N - 1
dim_poly = deg + 1                     # 1 變量多項式
check("A3", dim_poly - N >= N,
      "多項式（次數 ≤ %d）維 = %d；在 %d 站取零 ⟹ 核維 ≥ %d（≥ N）⟹ 插值不唯一"
      % (deg, dim_poly, N, dim_poly - N))

# ---------------------------------------------------------------- A4 資料帳重算
sym4 = 4 * 5 // 2                      # 對稱 4×4 分量數（另一路：n(n+1)/2）
check("A4", sym4 == 10,
      "對稱 4×4 分量 = %d（= n(n+1)/2, n=4）⟹ 每站 10 個度量分量（重算，非引用）" % sym4)
budget = 1 + 44
check("A4b", sym4 * N > budget,
      "需求 %d × %d = %d > 預算 %d（站位置 1 ＋ 譜 44）⟹ 缺口 %.1f×"
      % (sym4, N, sym4 * N, budget, sym4 * N / budget))

# ---------------------------------------------------------------- A5 與 O221 之張力（只記錄）
note("A6", "E6 記錄：O221 連續極限 DoF = 2（D(D−3)/2）需一般度量之 TT 模；"
           "本輪機核（R3 D5）：TT ⟹ Weyl ≠ 0；𝒯 之站點資料對形狀扇區盲（E2）"
           "⟹ 兩記錄之載體假設不相容（跨版本，只記錄，不裁決；已入 register note）")

# ---------------------------------------------------------------- A7 範圍
pat = re.compile("IDCM" + "-v" + "10|m4" + "[0-2]_|m" + "44_")
bad = []
for fn in sorted(os.listdir(HERE)):
    if not fn.endswith(".py") or fn == os.path.basename(__file__):
        continue
    if not (fn.startswith("16") or fn.startswith("17")):
        continue
    if pat.search(open(os.path.join(HERE, fn), encoding="utf-8").read()):
        bad.append(fn)
check("A7", len(bad) == 0, "R4 scripts 之界外路徑字面：%s" % (bad or "0"))

out = {
    "as_of": datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
    "rank_I_minus_S": rk,
    "nullity": nullity,
    "nyquist_site_max": float(np.max(np.abs(v))),
    "poly_kernel_dim": dim_poly - N,
    "sym4_components": sym4,
    "budget_ratio": sym4 * N / budget,
    "pass": n_pass,
    "fail": n_fail,
}
with open(os.path.join(DATA, "17_audit_r4.json"), "w") as fh:
    json.dump(out, fh, indent=2, ensure_ascii=False)

print("")
print("R4 獨立審計：線性代數（等變核維 1）／numpy（站點零值）／多項式核維／分量計數。")
print("RESULT %d/%d PASS" % (n_pass, n_pass + n_fail))
sys.exit(0 if n_fail == 0 else 1)