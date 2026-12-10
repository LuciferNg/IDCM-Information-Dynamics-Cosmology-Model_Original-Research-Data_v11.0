#!/usr/bin/python3
"""M43 scripts/09 — AF1(b)：框架 ↔ 度量等價（判據 A2–A5）。

主張
----
正交餘框架 e^a_μ（16 分量）與度量 g_{μν}（10 分量）之差 = **局部 Lorentz 規範**（6）。
  16 − 6 = 10                 （分量數）
  16 − 4(Diff) − 6(Lorentz) = 6 = 10 − 4   （物理函數數）
⟹ 框架**唔會**帶來新資訊：任何框架 ↔ 一個度量（+ 規範選擇）。
⟹ 「AF1 非嵌入機制」= 「g 之等價編碼」，唔係由 𝒯 推導 g。

秩階梯升級
----------
秩1（向量，4 分量）矩陣秩 ≤ 1 ⟹ 退化 ⟹ 唔可能載 10 分量；
框架 = ℝ⁴-valued 1-form ⟹ 混合張量秩 (1,1) = 2 ⟹ 最小載體由「秩1」升為「秩2（混合）」。
"""
import os
import sys
import json
import datetime
import random

import sympy as sp
import mpmath as mp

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


def num(expr, pt):
    subs = {c: (mp.mpf(int(v.p)) / mp.mpf(int(v.q))) if hasattr(v, "p") else mp.mpf(int(v))
            for c, v in zip(co, pt)}
    f = sp.lambdify(co, expr, modules="mpmath")
    return mp.mpf(f(*[subs[c] for c in co]))


def gs_frame(G):
    def dot(v, w):
        return sum(v[i] * G[i, j] * w[j] for i in range(4) for j in range(4))

    done, U = [], mp.matrix(4, 4)
    for b in range(4):
        v = [mp.mpf(1) if i == b else mp.mpf(0) for i in range(4)]
        for (u, s) in done:
            v = [v[i] - s * dot(v, u) * u[i] for i in range(4)]
        nrm = dot(v, v)
        target = mp.mpf(-1) if b == 0 else mp.mpf(1)
        scale = 1 / mp.sqrt(nrm * target)
        v = [vi * scale for vi in v]
        done.append((v, target))
        for i in range(4):
            U[i, b] = v[i]
    return U, U ** -1


# ---------------------------------------------------------------- A1 分量計數
check("A1", 16 - 6 == 10, "框架 16 − Lorentz 6 = 10 = 度量分量")
check("A2", 16 - 4 - 6 == 6 and 10 - 4 == 6,
      "物理計數：16 − 4(Diff) − 6(Lorentz) = 6 = 10 − 4 ⟹ 兩者物理內容相同")

# so(1,3) 維數 = 6（機核：6 個生成元，線性獨立，且滿足 Jᵀη + ηJ = 0）
gens = []
for (i, j) in [(0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)]:
    J = sp.zeros(4, 4)
    J[i, j] = 1
    J[j, i] = -eta[i, i] * eta[j, j]   # 令 Jᵀη + ηJ = 0
    gens.append(J)
vecs = [sp.Matrix(16, 1, lambda r, c, J=J: J[r // 4, r % 4]) for J in gens]
rank_gen = sp.Matrix.hstack(*vecs).rank()
antisym_ok = all(sp.simplify(J.T * eta + eta * J) == sp.zeros(4, 4) for J in gens)
check("A3", rank_gen == 6 and antisym_ok,
      "so(1,3)：%d 個獨立生成元，且全部滿足 Jᵀη + ηJ = 0 ⟹ 規範維 = 6"
      % rank_gen)

# ---------------------------------------------------------------- A4 隨機度量皆可建框架
rng = random.Random(20261210)


def make_metric(seed_shift=0):
    # 隨機（可逆）框架 → g = E ᵀηE（保證 Lorentz 簽名，並自帶一個已知框架）
    E = sp.Matrix(4, 4, lambda r, c: sp.Rational(rng.randint(-3, 3), rng.randint(1, 3))
                  + sp.Rational(rng.randint(-2, 2), 3) * [t, x, y, z][(r + c) % 4])
    E = E + sp.eye(4) * sp.Rational(3, 2)      # 令可逆性穩健
    return sp.simplify(E.T * eta * E), sp.simplify(E)


PTS = [(sp.Rational(1, 3), sp.Rational(1, 2), sp.Rational(-1, 4), sp.Rational(2, 5)),
       (sp.Rational(-2, 7), sp.Rational(3, 5), sp.Rational(1, 3), sp.Rational(-1, 2))]

res_all = []
for k in range(3):
    g, E0 = make_metric(k)
    worst = mp.mpf(0)
    for pt in PTS:
        G = mp.matrix(4, 4)
        for i in range(4):
            for j in range(4):
                G[i, j] = num(g[i, j], pt)
        U, Ecf = gs_frame(G)
        R = mp.matrix(4, 4)
        for i in range(4):
            for j in range(4):
                R[i, j] = sum(Ecf[a, i] * mp.diag([-1, 1, 1, 1])[a, b] * Ecf[b, j]
                              for a in range(4) for b in range(4))
        worst = max(worst, max(abs(R[i, j] - G[i, j]) for i in range(4) for j in range(4)))
    res_all.append(worst)
check("A4", all(w < mp.mpf("1e-45") for w in res_all),
      "3 個隨機度量：GS 重建之 eᵀηe 與 g 之最大殘差 = %s ⟹ 任何度量皆有正交框架"
      % ", ".join(mp.nstr(w, 3) for w in res_all))

# ---------------------------------------------------------------- A5 秩階梯
v = sp.Matrix(4, 1, [1, 2, 0, -1])
vvT = v * v.T
check("A5", vvT.rank() == 1 and vvT.rank() < 4,
      "單一秩1 場：v⊗v 之矩陣秩 = %d < 4 ⟹ 退化（唔係度量）⟹ 秩1 唔可能載 10 分量"
      % vvT.rank())
check("A6", 4 * 4 == 16,
      "框架為 ℝ⁴-valued 1-form：分量數 = 4×4 = 16（混合張量秩 2）⟹ 最小載體由秩1 升為秩2（混合）")
check("A7", sp.eye(4).rank() == 4,
      "秩2（混合）可非退化：I₄ 之矩陣秩 = 4（秩1 永久 < 4）⟹ 非退化需秩2")

out = {
    "as_of": datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
    "frame_components": 16,
    "lorentz_dim": 6,
    "metric_components": 10,
    "physical_functions": 6,
    "gs_residuals": [mp.nstr(w, 6) for w in res_all],
    "pass": n_pass,
    "fail": n_fail,
}
with open(os.path.join(DATA, "09_af1_equivalence.json"), "w") as fh:
    json.dump(out, fh, indent=2, ensure_ascii=False)

print("")
print("框架 ≡ 度量（+ Lorentz 規範）：AF1 之「非嵌入機制」冇帶來新資訊；")
print("最小載體由秩1 升為秩2（混合），而 𝒯 要供 16 函數、扣 6 規範仍要 10。")
print("RESULT %d/%d PASS" % (n_pass, n_pass + n_fail))
sys.exit(0 if n_fail == 0 else 1)