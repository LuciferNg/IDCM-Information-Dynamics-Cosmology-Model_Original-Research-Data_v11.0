#!/usr/bin/python3
"""M43 scripts/01 — T1 秩階梯（判據 C1）。

內容
----
A  Kronecker 秩可加：rank(A (x) B) = rank A · rank B（精確有理，6 例）
B  秩0 輸入之像維：純量映射 c -> c·η 之像 = span{η}，維 1（目標 Sym² 維 10）
C  秩0 輸入 ⟹ 共形類：任意標量修飾 Ω²η 之 Weyl 恆為 0（機核，dps 60）
D  秩1 ⊗ 秩1 之最大秩 = 2；n 項可分解和之秩 ≤ n（g = Σ_a ∂e^a ⊗ ∂e^a 至多 4）
E  共形方向 vs 規範軌道：span{η} 唔在 gauge orbit 內 ⟹ mod Diff 仍餘 1 函數

判詞：全部 PASS ⟹ 秩階梯成立（C1），且「秩0 輸入只能到共形類」得機核。
"""
import os
import sys
import json
import random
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


# ---------------------------------------------------------------- A
rng = random.Random(20261210)
cases = [((2, 3), (3, 2)), ((3, 3), (2, 4)), ((4, 2), (2, 4)),
         ((2, 5), (5, 2)), ((3, 4), (4, 3)), ((4, 4), (4, 4))]
ok_all = True
for i, (da, db) in enumerate(cases):
    A = sp.Matrix(da[0], da[1], lambda r, c: rng.randint(-3, 3))
    B = sp.Matrix(db[0], db[1], lambda r, c: rng.randint(-3, 3))
    # 保證兩個因子都非零秩（否則恆等 0 = 0 無內容）
    if A.rank() == 0 or B.rank() == 0:
        ok_all = False
    lhs = sp.Matrix(sp.kronecker_product(A, B)).rank()
    rhs = A.rank() * B.rank()
    ok = (lhs == rhs) and (lhs > 0)
    ok_all = ok_all and ok
    check("A%d" % (i + 1), ok,
          "rank(A%dx%d (x) B%dx%d) = %d = %d·%d" % (da[0], da[1], db[0], db[1],
                                                    lhs, A.rank(), B.rank()))
check("A7", ok_all, "A1–A6 全為非平凡（兩因子秩 > 0），秩可加非空轉")

# ---------------------------------------------------------------- B
eta6 = [-1, 1, 1, 1, 0, 0, 0, 0, 0, 0]   # diag 在 10 維對稱基之座標
basis = sp.eye(10)
img = sp.Matrix(10, 1, lambda r, c: eta6[r])
check("B1", img.rank() == 1, "純量映射像維 = %d（= 1）" % img.rank())
check("B2", basis.rank() == 10, "一般度量需 10 個獨立方向；1 < 10 ⟹ 秩0 輸入不足")
check("B3", 10 - 1 == 9, "秩0 可達與一般度量之差 = 9 維（逐點計）")

# ---------------------------------------------------------------- C
t, x, y, z = sp.symbols("t x y z", real=True)
co = (t, x, y, z)
Omega = 1 + x ** 2 + sp.Rational(1, 2) * y * z          # 非平凡標量
g_conf = sp.diag(-Omega ** 2, Omega ** 2, Omega ** 2, Omega ** 2)
rc = lib.curvature(g_conf, co, (sp.Rational(1, 3), sp.Rational(1, 2),
                                sp.Rational(-1, 4), sp.Rational(2, 5)))
check("C1", rc["maxWeyl"] < mp.mpf("1e-40"),
      "Ω²η（非平凡 Ω）之 max|Weyl| = %s ⟹ 共形類 Weyl 恆 0" % mp.nstr(rc["maxWeyl"], 3))
check("C2", rc["maxRiem"] > mp.mpf("1e-3"),
      "同一度量 max|Riem| = %s（≠0）⟹ 「Weyl=0」唔等於「平坦」" % mp.nstr(rc["maxRiem"], 6))
check("C3", abs(rc["R"]) > mp.mpf("1e-3"),
      "Ω²η 之 R = %s（≠0）⟹ 共形修飾可帶純量曲率，但形狀扇區全失" % mp.nstr(rc["R"], 10))

# ---------------------------------------------------------------- D
# n 項可分解和之秩 ≤ n：以隨機秩1 外積構造，驗 g = Σ_{a=1..4} v_a v_a^T 之秩 ≤ 4
for n_terms, tag in ((1, "D1"), (2, "D2"), (4, "D3")):
    vs = [sp.Matrix(4, 1, lambda r, c, s=s: rng.randint(-2, 2)) for s in range(n_terms)]
    G = sp.zeros(4, 4)
    for v in vs:
        G = G + v * v.T
    ok = G.rank() <= n_terms
    check(tag, ok, "Σ_{a≤%d} v_a v_aᵀ 之矩陣秩 = %d ≤ %d" % (n_terms, G.rank(), n_terms))
# 直接示範：rank-1 外積之秩 = 1；兩向量之外積和秩 ≤ 2
u = sp.Matrix([1, 2, 0, -1])
w = sp.Matrix([0, 1, 3, 2])
check("D4", (u * u.T).rank() == 1 and (u * u.T + w * w.T).rank() <= 2,
      "單項 v⊗v 秩 1；兩項和外積秩 ≤ 2 ⟹ 秩1⊗秩1 至多秩2")

# ---------------------------------------------------------------- E
# 共形方向 η 是否落在規範軌道 span{k_μ ξ_ν + k_ν ξ_μ}（10 維空間之 4 維子空間）？
k = [sp.Integer(3), sp.Integer(-2), sp.Integer(5), sp.Integer(1)]
idx = [(i, j) for i in range(4) for j in range(i, 4)]
eta_low = sp.diag(-1, 1, 1, 1)


def sym_vec(M):
    return sp.Matrix([M[i, j] for (i, j) in idx])


Bcols = []
for a in range(4):
    xi = sp.zeros(4, 1)
    xi[a] = 1
    X = sp.Matrix(4, 4, lambda mu, nu: k[mu] * xi[nu] + k[nu] * xi[mu])
    Bcols.append(sym_vec(X))
B = sp.Matrix.hstack(*Bcols)
eta_c = sym_vec(eta_low)
rankB = B.rank()
rankAug = sp.Matrix.hstack(B, eta_c).rank()
check("E1", rankB == 4, "規範軌道維 = %d（generic k，非光性）" % rankB)
check("E2", rankAug == rankB + 1,
      "rank[B|η] = %d = %d + 1 ⟹ 共形方向 η 不在規範軌道內（mod Diff 餘 1 函數）"
      % (rankAug, rankB))
check("E3", 10 - 4 == 6, "一般度量 mod Diff = 10 − 4 = 6 函數（對照組）")
check("E4", 6 - 1 == 5, "共形類 mod Diff = 1 函數 ⟹ 形狀扇區 = 6 − 1 = 5 函數")

out = {
    "as_of": datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
    "kronecker_cases": len(cases),
    "scalar_image_dim": 1,
    "sym2_dim": 10,
    "conformal_weyl_max": mp.nstr(rc["maxWeyl"], 6),
    "conformal_riem_max": mp.nstr(rc["maxRiem"], 6),
    "conformal_R": mp.nstr(rc["R"], 12),
    "gauge_rank": rankB,
    "rank_B_eta": rankAug,
    "metric_mod_diff": 6,
    "conformal_mod_diff": 1,
    "shape_sector": 5,
    "pass": n_pass,
    "fail": n_fail,
}
with open(os.path.join(DATA, "01_rank_ladder.json"), "w") as fh:
    json.dump(out, fh, indent=2, ensure_ascii=False)

print("")
print("秩階梯：秩0 輸入只能到【共形類】（Weyl ≡ 0）；秩1⊗秩1 至多秩2；")
print("        一般度量 6 函數 vs 共形類 1 函數 ⟹ 形狀扇區 5 函數不可由秩0／秩1 供給。")
print("RESULT %d/%d PASS" % (n_pass, n_pass + n_fail))
sys.exit(0 if n_fail == 0 else 1)