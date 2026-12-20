#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M53 R1 — 族重建（T3c／T5）＋ 匹配層關係獨立重算
判據：docs/01_h2_prereg.md §三 Z1–Z6（跑前凍結）
機核：全程 sympy 精確（ℚ(√5)），零浮點判等式。
★ 執行註（2026-12-15）：v1 以 `sp.nsimplify`／泛用 `solve` 作集合比對，600s 未完成（超時非判準失敗）。
  v2 改為【同精度之更快精確路線】：`linsolve`（線性）＋判別式【因式分解取線性因子】＋`simplify` 逐值比。
  判據 Z1–Z6 一條不減、無浮點門檻、無放寬。
用法：/usr/bin/python3 -u scripts/01_r1_texture_rebuild.py
輸出：data/01_r1_texture_rebuild.json ；stdout → logs/01_r1_texture_rebuild.txt
"""
import json
import os
import sys

import sympy as sp

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = []
S5 = sp.sqrt(5)
x_, y_, r_, X, Y = sp.symbols("x y r X Y", real=True)


def chk(name, ok, detail=""):
    RESULTS.append({"check": name, "pass": bool(ok), "detail": str(detail)})
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  | " + str(detail) if detail else ""))


# ══ 族定義（M51 scripts/16_r17_ratio_relation.py 之顯式係數；本記錄獨立重建）══
def T3c(a, b):
    c = (sp.Rational(3, 2) + S5 / 2) * a - (sp.Rational(7, 2) + 3 * S5 / 2) * b
    d = (2 + 3 * S5 / 5) * a - (3 + 9 * S5 / 5) * b
    e = (1 + 2 * S5 / 5) * a - (2 + 6 * S5 / 5) * b
    return sp.Matrix([[a, b, c], [b, d, e], [c, e, d]])


def T5(a, b):
    c = (sp.Rational(3, 2) - S5 / 2) * a - (sp.Rational(7, 2) - 3 * S5 / 2) * b
    d = S5 * a + (3 - 3 * S5) * b
    return sp.Matrix([[a, b, c], [b, d, b], [c, b, a]])


FAM = {"T3c": T3c, "T5": T5}

# ══ Z1 兩族皆 2 參數（係數秩 2）════════════════════════════════
z1 = {}
for nm, f in FAM.items():
    M = f(x_, y_)
    rows = []
    for k in range(3):
        for j in range(k, 3):
            dx, dy = sp.diff(M[k, j], x_), sp.diff(M[k, j], y_)
            if dx != 0 or dy != 0:
                rows.append([sp.sympify(dx), sp.sympify(dy)])
    rank = sp.Matrix(rows).rank()
    z1[nm] = rank
chk("Z1 T3c／T5 參數秩皆 = 2", set(z1.values()) == {2}, z1)

# ══ Z2 dim(T3c ∩ T5) = 1，交集 = 2·1 + J ═══════════════════════
p, q, s, t = sp.symbols("p q s t", real=True)
D = sp.expand(T3c(p, q) - T5(s, t))
eqs = [sp.expand(D[k, j]) for k in range(3) for j in range(k, 3)]
Ls = sp.linsolve(eqs, [p, q, s, t])
sol = list(Ls)[0]
freevars = sorted(set().union(*[v.free_symbols for v in sol]) & {p, q, s, t}, key=lambda v: v.name)
dim_int = len(freevars)
tau = sp.Symbol("tau", real=True)
submap = {v: tau for v in freevars}
Inter = sp.expand(T3c(sol[0], sol[1]).subs(submap))
target = 2 * sp.eye(3) + sp.ones(3, 3)
nz = [(k, j) for k in range(3) for j in range(k, 3) if target[k, j] != 0]
r0 = sp.simplify(Inter[nz[0]] / target[nz[0]])
prop = all(sp.simplify(Inter[k, j] - r0 * target[k, j]) == 0 for k in range(3) for j in range(k, 3))
chk("Z2 dim(T3c ∩ T5) = 1 且交集 ∝ (2·1 + J)", dim_int == 1 and prop,
    "dim=%d；∝2·1+J=%s；交集 = %s×(2·1+J)" % (dim_int, prop, r0))

# ══ Z3 兩個已知譜 ═════════════════════════════════════════════
M31 = sp.Matrix(T3c(sp.Integer(3), sp.Integer(1)))
cp31 = sp.expand((sp.Symbol("L") * sp.eye(3) - M31).det())
ok3a = sp.simplify(cp31 - (sp.Symbol("L") - 5) * (sp.Symbol("L") - 2) ** 2) == 0
M15 = sp.Matrix(T3c(sp.Integer(1), 1 / S5))
cp15 = sp.expand((sp.Symbol("L") * sp.eye(3) - M15).det())
ok3b = sp.simplify(cp15 - sp.Symbol("L") ** 2 * (sp.Symbol("L") - sp.Rational(7, 5))) == 0
u = sp.Matrix([1, 1 / S5, -1 / S5])
ok3c = sp.simplify(M15 - u * u.T) == sp.zeros(3, 3) and M15.rank() == 1
chk("Z3 T3c(3,1) 譜 {5,2,2}；T3c(1,1/√5) 譜 {7/5,0,0} 且 = u uᵀ（秩 1）",
    bool(ok3a and ok3b and ok3c),
    "char(3,1) 相符=%s｜char(1,1/√5) 相符=%s｜=u uᵀ 且秩 1 =%s" % (ok3a, ok3b, ok3c))

# ══ Z4 T5 之退化方向（判別式實根）= {1/3, −(2+√5)} ═════════════
# 精確路線：ℚ(√5) 上 Sturm 計數（m53lib）＋ 兩個候選逐值精確代入
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m53lib  # noqa: E402

lam = sp.Symbol("lam")
M5 = sp.Matrix(T5(sp.Integer(1), r_))
cp = sp.expand((lam * sp.eye(3) - M5).det())
disc = sp.expand(sp.discriminant(sp.Poly(cp, lam)))
dn, dd = sp.fraction(sp.together(disc))
dn = sp.expand(dn)
n_real = m53lib.sturm_count_real(m53lib.poly_from_expr(dn, r_))
z13 = sp.simplify(dn.subs(r_, sp.Rational(1, 3)))
z2s = sp.simplify(dn.subs(r_, -(2 + S5)))
ok4 = (n_real == 2) and z13 == 0 and z2s == 0
chk("Z4 T5 退化方向 = {1/3, −(2+√5)}（Sturm 實根數 = 2；兩候選精確代入 = 0）", bool(ok4),
    "Sturm distinct 實根 = %d；disc(1/3) = %s；disc(−(2+√5)) = %s" % (n_real, z13, z2s))

# ══ Z5 隱式關係獨立重算（resultant 消 r）＋ 與凍結係數逐項比 ═══
def invariants(f, a, b):
    M = sp.Matrix(f(a, b))
    e1 = sp.expand(M.trace())
    e2 = sp.expand((M.trace() ** 2 - (M * M).trace()) / 2)
    e3 = sp.expand(M.det())
    return e1, e2, e3


Fs = {}
for nm, f in FAM.items():
    e1, e2, e3 = invariants(f, sp.Integer(1), r_)
    A = sp.expand(e2 - X * e1 ** 2)
    B = sp.expand(e3 - Y * e1 ** 3)
    Fres = sp.resultant(A, B, r_)
    nu, de = sp.fraction(sp.together(Fres))
    Fs[nm] = sp.expand(nu)

TARGET = 17500 * X ** 3 - 3675 * X ** 2 - 90630 * X * Y + 185193 * Y ** 2 + 16940 * Y
P = sp.Poly(sp.expand(Fs["T3c"]), X, Y)
Tp = sp.Poly(TARGET, X, Y)
mons = sorted(set(list(P.monoms()) + list(Tp.monoms())), reverse=True)
cv = [P.coeff_monomial(X ** a * Y ** b) if (a, b) in P.monoms() else sp.Integer(0) for a, b in mons]
tv = [Tp.coeff_monomial(X ** a * Y ** b) if (a, b) in Tp.monoms() else sp.Integer(0) for a, b in mons]
# ★ resultant 之係數 ∈ ℚ(√5)（T3c 本身含 √5），故比【ℚ(√5) 內之比例】而非有理比例
sc = [m53lib.to_q5(cv[i]) / m53lib.to_q5(tv[i]) for i in range(len(mons)) if tv[i] != 0]
prop = (len(set(sc)) == 1) and all(cv[i] == 0 for i in range(len(mons)) if tv[i] == 0)
chk("Z5 消 r 重算之隱式方程與凍結係數逐項成比例（比例 ∈ ℚ(√5)）", bool(prop),
    "單項 %s；比例 %s；T3c 總次數 %d、T5 總次數 %d"
    % (mons, sc[0].tex() if sc else None, P.total_degree(), sp.Poly(Fs["T5"], X, Y).total_degree()))

# ══ Z6 t=0 時譜像維數 = 1（雅可比秩 1，非開集）═════════════════
rows = []
ok6 = True
for nm, f in FAM.items():
    e1, e2, e3 = invariants(f, sp.Integer(1), r_)
    Xr = sp.simplify(e2 / e1 ** 2)
    Yr = sp.simplify(e3 / e1 ** 3)
    ranks = set()
    for rv in [sp.Rational(1, 3), sp.Rational(1, 2), sp.Integer(2), sp.Integer(5), sp.Rational(-1, 3)]:
        dX = sp.simplify(sp.diff(Xr, r_)).subs(r_, rv)
        dY = sp.simplify(sp.diff(Yr, r_)).subs(r_, rv)
        ranks.add(sp.Matrix([[dX], [dY]]).rank())
    rows.append((nm, sorted(ranks)))
    ok6 &= ranks == {1}
chk("Z6 t=0 之譜像維數 = 1（固定 t 只有一條曲線 ⟹ 恰 1 條關係）", bool(ok6), rows)

# ══ RESULT ════════════════════════════════════════════════════
npass = sum(1 for r in RESULTS if r["pass"])
print("RESULT %d/%d PASS" % (npass, len(RESULTS)))
print("F_T3c = %s" % sp.Poly(Fs["T3c"], X, Y).as_expr())
print("F_T5  = %s" % sp.Poly(Fs["T5"], X, Y).as_expr())

os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
with open(os.path.join(HERE, "data", "01_r1_texture_rebuild.json"), "w") as fh:
    json.dump({"checks": RESULTS, "n_pass": npass, "n_total": len(RESULTS),
               "F_T3c": str(sp.Poly(Fs["T3c"], X, Y).as_expr()),
               "F_T5": str(sp.Poly(Fs["T5"], X, Y).as_expr())}, fh, indent=1, ensure_ascii=False)
print("EXIT=0" if npass == len(RESULTS) else "EXIT=1")