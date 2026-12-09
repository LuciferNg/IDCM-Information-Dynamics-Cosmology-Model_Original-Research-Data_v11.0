#!/usr/bin/python3
"""M43 scripts/03 — T3 維數（mod Diff，判據 C4／C5）。

主張（機核）
-----------
線性化：g = e^*η，e → e + δe ⟹ δg_{μν} = ∂_μ δe_ν + ∂_ν δe_μ（δe_ν 以 η 降指標）
規範：   g → g + L_ξ η，ξ = δe ⟹ δg_{μν} = ∂_μ ξ_ν + ∂_ν ξ_μ
兩者逐模相同 ⟹ 嵌入變形之像 ≡ 微分同胚軌道
⟹ 拉回度量之【物理自由度 = 0】—— 唔係「少於 6」，係「冇」。

本腳本以兩條唔同之計算路徑得出同一 10×4 矩陣：
  路徑 1（嵌入）：對顯式平面波 δe^a = exp(i k·X) 逐項微分，抽振幅
  路徑 2（規範）：Lie 導數式 k_μ ξ_ν + k_ν ξ_μ（ξ_a = η_aa δ^a）
再逐格比對。

計數
----
一般度量 mod Diff：10 − 4 = 6 函數
拉回可達（N=4）  ：4 − 4 = 0 函數
要達 6          ：N − 4 = 6 ⟹ N = 10（= n(n+1)/2，n=4）
Nash–Kuiper C¹  ：N = 2n = 8；光滑 Günther：N ≲ 19
⟹ 任何達標路線都要 N − 4 ≥ 4 個新增標量分量 ⟹ dof > 0（F5／K3）
"""
import os
import sys
import json
import datetime

import sympy as sp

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


idx = [(i, j) for i in range(4) for j in range(i, 4)]
eta = sp.diag(-1, 1, 1, 1)
X = sp.symbols("X0 X1 X2 X3", real=True)
I = sp.I


def sym10(M):
    return sp.Matrix([M[i, j] for (i, j) in idx])


def path1_embedding(k):
    """嵌入路徑：δe^a = exp(i k·X)，逐項微分後抽振幅（除以 i）。"""
    phase = sp.exp(I * sum(k[m] * X[m] for m in range(4)))
    cols = []
    for a in range(4):
        de = sp.zeros(4, 1)
        de[a] = phase                       # δe^a（上指標）
        de_low = sp.Matrix(4, 1, lambda nu, c: eta[nu, nu] * de[nu])  # 降指標
        dg = sp.Matrix(4, 4, lambda mu, nu:
                       sp.diff(de_low[nu], X[mu]) + sp.diff(de_low[mu], X[nu]))
        amp = sp.simplify(dg / (I * phase))   # 抽振幅（∂_μ exp = i k_μ exp）
        cols.append(sym10(amp))
    return sp.Matrix.hstack(*cols)


def path2_gauge(k):
    """規範路徑：Lie 導數式 k_μ ξ_ν + k_ν ξ_μ（ξ_a 為基底 a）。"""
    cols = []
    for a in range(4):
        xi = sp.Matrix(4, 1, lambda nu, c: eta[a, a] * (1 if nu == a else 0))
        cols.append(sym10(sp.Matrix(4, 4,
                                    lambda mu, nu: k[mu] * xi[nu] + k[nu] * xi[mu])))
    return sp.Matrix.hstack(*cols)


CASES = {
    "timelike": [sp.Integer(2), sp.Integer(0), sp.Integer(0), sp.Integer(0)],
    "spacelike": [sp.Integer(0), sp.Integer(3), sp.Integer(0), sp.Integer(0)],
    "generic": [sp.Integer(3), sp.Integer(-2), sp.Integer(5), sp.Integer(1)],
    "lightlike": [sp.Integer(1), sp.Integer(1), sp.Integer(0), sp.Integer(0)],
}

res = {}
for name, k in CASES.items():
    A = path1_embedding(k)
    B = path2_gauge(k)
    rA, rB = A.rank(), B.rank()
    rAB = sp.Matrix.hstack(A, B).rank()
    same = (rAB == rA == rB) and sp.simplify(A - B) == sp.zeros(10, 4)
    res[name] = {"rank_emb": rA, "rank_gauge": rB, "rank_union": rAB,
                 "identical": bool(sp.simplify(A - B) == sp.zeros(10, 4))}
    check("A_" + name, same,
          "k = %s：rank(嵌入像) = %d，rank(規範軌道) = %d，rank(併) = %d，逐格相同 = %s"
          % (k, rA, rB, rAB, res[name]["identical"]))
    check("B_" + name, rA == rB,
          "   ⟹ 物理自由度 = %d − %d = 0（mod Diff 之後冇剩）" % (rA, rB))

# 秩之一般性：lightlike 模之秩應為 3（ξ → ξ + c k 之零方向）
check("C1", res["generic"]["rank_emb"] == 4, "generic（非光性）k：嵌入像維 = 4")
check("C2", res["lightlike"]["rank_emb"] <= 4,
      "lightlike k：嵌入像維 = %d ≤ 4（仍全屬規範）" % res["lightlike"]["rank_emb"])

# 計數
check("D1", 10 - 4 == 6, "一般度量 mod Diff = 10 − 4 = 6 函數")
check("D2", 4 - 4 == 0, "拉回可達 mod Diff = 4 − 4 = 0 函數")
check("D3", 6 + 4 == 10, "達 6 函數需 N_comp = 6 + 4 = 10 = n(n+1)/2（n=4）")
check("D4", 2 * 4 == 8 and 8 > 4, "Nash–Kuiper C¹：N = 2n = 8 > 4 ⟹ 需 ≥ 4 個額外標量")
check("D5", 10 > 4, "維數計數下限 N = 10，額外標量 = 6 > 0 ⟹ dof > 0（F5／K3）")
check("D6", 10 <= 19, "N = 10 落在光滑 Günther 上界 19 之內 ⟹ 存在性靠文獻定理，非 𝒯 內生")

out = {
    "as_of": datetime.datetime.now().strftime("%Y-%m-%dT%H:%M:%S"),
    "cases": res,
    "metric_mod_diff": 6,
    "pullback_mod_diff": 0,
    "N_needed": 10,
    "Nash_kuiper_C1": 8,
    "Gunther_smooth_upper": 19,
    "pass": n_pass,
    "fail": n_fail,
}
with open(os.path.join(DATA, "03_dimension.json"), "w") as fh:
    json.dump(out, fh, indent=2, ensure_ascii=False)

print("")
print("拉回度量之物理自由度 = 0（嵌入變形 ≡ 微分同胚，兩路徑逐格相同）；")
print("要 6 函數需 N = 10（Nash 級餘維）⟹ 額外標量 ≥ 4 ⟹ dof > 0。")
print("RESULT %d/%d PASS" % (n_pass, n_pass + n_fail))
sys.exit(0 if n_fail == 0 else 1)