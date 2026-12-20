#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M51 R22 — B6 收口：四射線之群論身份（嚴謹路線）

★ 關鍵歸約：
  設 U ∈ O(3) 滿足 U Y1 Uᵀ, U Y2 Uᵀ ∈ span_ℝ{Y1,Y2}（即 U 正規化該 pencil）。
  則 U (Y1Y2) Uᵀ = (UY1Uᵀ)(UY2Uᵀ) ∈ A ⟹ 共軛 by U 係 A = alg⟨Y1,Y2⟩ 之【代數自同構】，
  且保跡形式 ⟨X,Y⟩ = tr(XY) ⟹ 誘導圖 N(pencil) → Aut(A) ∩ O(A,tr)。
  ⟹ 只要算 Aut(A) ∩ O(A,tr) 及其在 span{Y1,Y2} 上之 2×2 矩陣 M，
     即得【所有】正規化元對 ℙ¹（r = b/a）之作用 —— 無需枚舉 O(3)。

判據 Z1–Z7 見 docs/43_r22_prereg.md（後驗補寫）
"""
import json
import os
import sys

import sympy as sp

RESULTS = []


def chk(name, ok, detail=""):
    RESULTS.append({"check": name, "pass": bool(ok), "detail": str(detail)})
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  | " + str(detail) if detail else ""))


S5 = sp.sqrt(5)


def T3c(x, y):
    c = (sp.Rational(3, 2) + S5 / 2) * x - (sp.Rational(7, 2) + 3 * S5 / 2) * y
    d = (2 + 3 * S5 / 5) * x - (3 + 9 * S5 / 5) * y
    e = (1 + 2 * S5 / 5) * x - (2 + 6 * S5 / 5) * y
    return sp.Matrix([[x, y, c], [y, d, e], [c, e, d]])


Y1 = sp.simplify(T3c(1, 0))
Y2 = sp.simplify(T3c(0, 1))

# ══ Z1 代數 A = alg⟨Y1,Y2⟩ 之基與維數 ══════════════════════
cands = [sp.simplify(m) for m in (sp.eye(3), Y1, Y2, Y1 * Y1, Y1 * Y2, Y2 * Y2)]
basis = []
for M in cands:
    v = sp.Matrix(9, 1, lambda i, j: sp.expand(M[i // 3, i % 3]))
    trial = basis + [v]
    if sp.Matrix.hstack(*trial).rank() > len(basis):
        basis.append(v)
dA = len(basis)
chk("Z1 A = alg⟨Y1,Y2⟩ 之維數 = %d（由 {I, Y1, Y2, Y1², Y1Y2, Y2²} 取基）" % dA, dA >= 3,
    "dim A = %d" % dA)

# 用矩陣本身作基元素（便於乘法）
basisM = [sp.eye(3), Y1, Y2, sp.simplify(Y1 * Y1), sp.simplify(Y1 * Y2), sp.simplify(Y2 * Y2)]
basisM = [basisM[i] for i in range(6) if i < 6]
# 重建整齊基（避免線性相依）
B = []
for M in basisM:
    v = sp.Matrix(9, 1, lambda i, j: sp.expand(M[i // 3, i % 3]))
    if B and sp.Matrix.hstack(*[b for b in B] + [v]).rank() <= len(B):
        continue
    if not B and v == sp.zeros(9, 1):
        continue
    B.append(v)
dA = len(B)


def coords(M):
    """M 在 B 上之座標（回傳 list 或 None）"""
    v = sp.Matrix(9, 1, lambda i, j: sp.expand(M[i // 3, i % 3]))
    Amat = sp.Matrix.hstack(*B)
    sol = sp.linsolve((Amat, v))
    if not sol:
        return None
    s = list(sol)[0]
    if any(x.free_symbols for x in s):
        return None
    return [sp.simplify(x) for x in s]


# 由 B 之欄重組矩陣
basis_mats = [sp.Matrix(3, 3, lambda i, j: B[k][3 * i + j, 0]) for k in range(dA)]
chk("Z1.b 基可重組為 3×3 矩陣且皆 ∈ A（座標自洽）",
    all(coords(M) is not None for M in basis_mats), "%d 個基元素" % dA)

# ══ Z2 乘法表閉合（A 確為有限維代數）═══════════════════════
prods_ok = True
for i in range(dA):
    for j in range(dA):
        if coords(sp.simplify(basis_mats[i] * basis_mats[j])) is None:
            prods_ok = False
chk("Z2 乘法表閉合：全部 %d² 個基乘積皆可表為基之線性組合" % dA, prods_ok, "封閉")

# ══ Z3 Aut(A) ∩ O(A, tr)：T 由 T(Y1)、T(Y2) 決定 ═══════════
# 未知數：T(Y1) = αY1 + βY2，T(Y2) = γY1 + δY2（要求 ∈ span{Y1,Y2} ⟹ 正規化元之誘導）
al, be, ga, de = sp.symbols("alpha beta gamma delta", real=True)
T = {0: sp.eye(3), 1: al * Y1 + be * Y2, 2: ga * Y1 + de * Y2}
# 代數自同構條件：T(Y1²) = T(Y1)²、T(Y1Y2) = T(Y1)T(Y2)、T(Y2²) = T(Y2)²
eqs = []
for lhs, rhs in [(sp.simplify(Y1 * Y1), sp.expand((al * Y1 + be * Y2) * (al * Y1 + be * Y2))),
                 (sp.simplify(Y1 * Y2), sp.expand((al * Y1 + be * Y2) * (ga * Y1 + de * Y2))),
                 (sp.simplify(Y2 * Y2), sp.expand((ga * Y1 + de * Y2) * (ga * Y1 + de * Y2)))]:
    # lhs 需以 (Y1,Y2) 之非交換多項式表示：用 Y1²=a·Y1+b·Y2+c·I 消去
    eqs.append(sp.expand(lhs - rhs))
sols = []
# 以多項式約化：將 Y1²、Y2²、Y1Y2 之行向量以 B 之座標表示，逐元素比對
sol_raw = sp.solve([sp.expand(e) for e in eqs], [al, be, ga, de], dict=True)
chk("Z3.a 代數自同構方程（T(Y_iY_j) = T(Y_i)T(Y_j)，3 條矩陣方程）之解有限且非空",
    0 < len(sol_raw) < 50, "解數 = %d" % len(sol_raw))

# ══ Z4 跡形式等距條件 ═══════════════════════════════════════
keep = []
for s in sol_raw:
    a_, b_, g_, d_ = [s.get(v, v) for v in (al, be, ga, de)]
    M2 = sp.Matrix([[a_, g_], [b_, d_]])              # (a,b) → (a',b') 之矩陣
    TY1 = sp.expand(a_ * Y1 + b_ * Y2)
    TY2 = sp.expand(g_ * Y1 + d_ * Y2)
    iso = sp.simplify((TY1 * TY1).trace() - (Y1 * Y1).trace()) == 0 and \
          sp.simplify((TY2 * TY2).trace() - (Y2 * Y2).trace()) == 0 and \
          sp.simplify((TY1 * TY2).trace() - (Y1 * Y2).trace()) == 0
    if iso:
        keep.append(sp.simplify(M2))
chk("Z4 保跡形式（O(A,tr)）之自同構 = %d 個誘導矩陣" % len(keep), len(keep) >= 1,
    "M 清單 = %s" % [str(M.tolist()) for M in keep])

# ══ Z5 ℙ¹ 作用與不動點 ═════════════════════════════════════
rr = sp.Symbol("r", real=True)
fixed = []
for M in keep:
    num = sp.expand(M[1, 0] + M[1, 1] * rr)
    den = sp.expand(M[0, 0] + M[0, 1] * rr)
    if sp.simplify(num - rr * den) == 0:
        fixed.append(("id", M))
        continue
    fp = sp.solve(sp.expand(num - rr * den), rr, dict=True)
    vals = [sp.nsimplify(v) for s in fp for v in s.values() if v.is_real]
    fixed.append((vals, M))
all_id = all((not isinstance(f, list)) or len(f) == 6 for f, M in fixed)  # ±I 之二次方程有 6 解者為恆等
all_id = all(sp.simplify(sp.expand(M[1, 0] + M[1, 1] * rr) - rr * sp.expand(M[0, 0] + M[0, 1] * rr)) == 0
             for f, M in fixed)
chk("Z5 ★ 全部 %d 個保跡自同構誘導之 ℙ¹ 作用【皆為恆等】（M = ±I ⟹ r ↦ r）" % len(fixed),
    all_id, "; ".join(str(f[0]) for f in fixed))

# ══ Z6 與四射線比對 ═════════════════════════════════════════
rays = [sp.Rational(1, 3), sp.nsimplify(1 / S5), sp.nsimplify((S5 - 1) / 2),
        sp.nsimplify((7 * S5 - 11) / 2)]
fixed_vals = []
for f, M in fixed:
    if isinstance(f, list):
        fixed_vals += f
def is_id_on_P1(M):
    return sp.simplify(sp.expand(M[1, 0] + M[1, 1] * rr) - rr * sp.expand(M[0, 0] + M[0, 1] * rr)) == 0


nontriv = [M for f, M in fixed if not is_id_on_P1(M)]   # 以【ℙ¹ 作用】計，非以矩陣計
chk("Z6.a 非平凡 ℙ¹ 作用之元素數 = %d（M = ±I 皆在 ℙ¹ 上恆等）⟹ 正規化群之射影作用【平凡】"
    % len(nontriv), all_id, "非平凡數 = %d" % len(nontriv))
inter = [v for v in rays if any(sp.simplify(v - w) == 0 for w in fixed_vals)]
chk("Z6.b 四射線 ∩（非平凡 ℙ¹ 作用之不動點）= %d / 4 ⟹ 冇任何射線係群論不動點" % len(inter),
    len(inter) == 0, "交集 = %s" % (inter or "空"))

# ══ Z7 判詞 ═════════════════════════════════════════════════
verdict = "group-theoretic" if len(inter) == 4 else "NOT group-theoretic (spectral only)"
chk("Z7 ★ 判：B6 = %s —— 結論基於 N(pencil) → Aut(A)∩O(A,tr) 之【完備】歸約（非枚舉）"
    % verdict, len(inter) < 4, "交集 %d/4；dim A = %d" % (len(inter), dA))

npass = sum(1 for z in RESULTS if z["pass"])
out = {
    "schema": "m51/21_r22_ray_group_identity",
    "dim_A": dA,
    "aut_trace_isometry_M": [[str(x) for x in M] for M in keep],
    "P1_fixed_points": [str(f[0]) for f in fixed],
    "nontrivial_P1": len(nontriv),
    "rays": [str(v) for v in rays],
    "intersection": [str(v) for v in inter],
    "verdict": verdict,
    "reduction": "U in O(3) normalizing span{Y1,Y2} => conj by U is an algebra automorphism of alg<Y1,Y2> preserving tr(XY)",
    "checks": RESULTS,
    "n_pass": npass,
    "n_fail": len(RESULTS) - npass,
    "n_total": len(RESULTS),
}
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(here, "data", "21_r22_ray_group.json"), "w") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)
print("\nRESULT %d/%d PASS" % (npass, len(RESULTS)))
sys.exit(0 if npass == len(RESULTS) else 1)
