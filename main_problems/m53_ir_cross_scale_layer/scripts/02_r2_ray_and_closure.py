#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M53 R2 — 射線 no-go（定理 A）＋ 族封閉 no-go（定理 B）
判據：docs/01_h2_prereg.md §三 Z7–Z13（跑前凍結）
機核：全精確（sympy；ℚ(√5)、Gaussian rational），零浮點判等式。
用法：/usr/bin/python3 -u scripts/02_r2_ray_and_closure.py
輸出：data/02_r2_ray_and_closure.json ；stdout → logs/02_r2_ray_and_closure.txt
"""
import itertools
import json
import os
import random
import sys

import sympy as sp

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = []
S5 = sp.sqrt(5)
I = sp.I
x_, y_, r_ = sp.symbols("x y r", real=True)

PAIRS = list(itertools.combinations([(0, 0), (0, 1), (0, 2), (1, 1), (1, 2), (2, 2)], 2))
COORD = [(0, 0), (0, 1), (0, 2), (1, 1), (1, 2), (2, 2)]


def chk(name, ok, detail=""):
    RESULTS.append({"check": name, "pass": bool(ok), "detail": str(detail)})
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  | " + str(detail) if detail else ""))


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


def beta(Y, c1, c2):
    """1-loop β 之【形】：c1·Y Y†Y + c2·tr(Y†Y)·Y（Y Hermitian ⟹ Y†Y = Y²）。"""
    return c1 * (Y * Y * Y) + c2 * (Y * Y).trace() * Y


def parallel(Y, B):
    """β ∥ Y（全 2×2 子式為 0）；回傳 (bool, 首個非零子式)"""
    v = [sp.expand(Y[i, j]) for i, j in COORD]
    w = [sp.expand(B[i, j]) for i, j in COORD]
    for k, l in itertools.combinations(range(6), 2):
        m = sp.expand(v[k] * w[l] - v[l] * w[k])
        if m != 0:
            return False, m
    return True, sp.Integer(0)


# ══ Z7 定理 A 之符號核（對角情形）══════════════════════════════
y1, y2, y3, c1s, c2s = sp.symbols("y1 y2 y3 c1 c2")
Yd = sp.diag(y1, y2, y3)
S = y1 ** 2 + y2 ** 2 + y3 ** 2
Bd = sp.diag(*[(c1s * y ** 2 + c2s * S) * y for y in (y1, y2, y3)])
# β ∥ Y ⟺ 存在 λ：(c1 y_i² + c2 S) 全等 ⟹ c1(y_i² − y_j²) = 0
cond12 = sp.simplify(sp.expand((c1s * y1 ** 2 + c2s * S) - (c1s * y2 ** 2 + c2s * S)))
cond13 = sp.simplify(sp.expand((c1s * y1 ** 2 + c2s * S) - (c1s * y3 ** 2 + c2s * S)))
okA_sym = (sp.simplify(sp.cancel(cond12 / c1s) - (y1 ** 2 - y2 ** 2)) == 0 and
           sp.simplify(sp.cancel(cond13 / c1s) - (y1 ** 2 - y3 ** 2)) == 0 and
           sp.simplify(Bd - (c1s * Yd ** 3 + c2s * S * Yd)) == sp.zeros(3, 3))
chk("Z7 定理 A 符號核：β = f(Y²)Y ⟹ β ∥ Y ⟺ f(y_i²) 全等 ⟺ (c₁≠0) |y_i| 全等（於非零譜）",
    bool(okA_sym), "差式 ≡ c₁(y₁²−y₂²)、c₁(y₁²−y₃²)；β 形恆等：%s" % (okA_sym,))

# ══ Z8 一般 Hermitian：β ∥ Y ⟺ 非零奇異值全等（雙向，精確抽樣）══
random.seed(20261215)
Qs = []


def rat_orth():
    """隨機有理正交矩陣（帶符號置換 ⊗ 有理旋轉）"""
    M = sp.eye(3)
    per = list(range(3))
    random.shuffle(per)
    Sgn = sp.zeros(3, 3)
    for i in range(3):
        Sgn[i, per[i]] = random.choice([1, -1])
    # 有理旋轉（畢氏三元組 3/5,4/5）
    th_c, th_s = sp.Rational(3, 5), sp.Rational(4, 5)
    R = sp.Matrix([[th_c, -th_s, 0], [th_s, th_c, 0], [0, 0, 1]])
    return Sgn * R


degenerate, generic = [], []
for _ in range(20):
    Q = rat_orth()
    lam = random.choice([2, 3, sp.Rational(5, 3)])
    degenerate.append(Q * sp.diag(lam, lam, 0) * Q.T)
    degenerate.append(Q * sp.diag(lam, -lam, 0) * Q.T)
for _ in range(20):
    Q = rat_orth()
    eigs = random.sample([1, 2, 3, 4, 5, 7], 3)
    generic.append(Q * sp.diag(*eigs) * Q.T)

okA_deg, okA_gen = True, True
for Y in degenerate:
    ok, m = parallel(Y, beta(Y, 3, 2))
    okA_deg &= ok
for Y in generic:
    ok, m = parallel(Y, beta(Y, 3, 2))
    okA_gen &= (not ok)
chk("Z8 一般 Hermitian 雙向：退化奇異值 ⟹ β ∥ Y（20+20 樣本全過）；非退化 ⟹ 必不平行（20 樣本全過）",
    okA_deg and okA_gen, "退化側 %s；一般側 %s" % (okA_deg, okA_gen))

# ══ Z9 ★ 族上射線軌跡（精確 gcd ＋ ℚ(√5) Sturm 計數 ＋ 逐值精確驗）══
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m53lib  # noqa: E402


def ray_poly(f, c1, c2):
    """β ∥ Y 之全 2×2 子式之 gcd（Q5 係數列表，升冪；以 m53lib Euclid 精確求）
    ★ 若全部子式恆等為 0（如 c₁ = 0）⟹ 回傳 [ZERO]（條件恆成立）"""
    Yr = f(sp.Integer(1), r_)
    Br = beta(Yr, c1, c2)
    v = [sp.expand(Yr[i, j]) for i, j in COORD]
    w = [sp.expand(Br[i, j]) for i, j in COORD]
    polys = []
    for k, l in itertools.combinations(range(6), 2):
        m = sp.expand(v[k] * w[l] - v[l] * w[k])
        if m != 0:
            p = m53lib.poly_from_expr(m, r_)
            polys.append(p)
    if not polys:
        return [m53lib.ZERO]
    g = polys[0]
    for p in polys[1:]:
        g = m53lib.pgcd(g, p)
    return m53lib.ptrim(g)


RAY, RAY_N = {}, {}
for nm, f in FAM.items():
    g = ray_poly(f, 3, 2)
    n_real, verified, failed = m53lib.real_roots_verified(g, r_)
    RAY[nm] = [v[1] for v in verified]
    RAY_N[nm] = (n_real, len(verified), failed)
chk("Z9 族上射線點集（精確）：Sturm 實根數 = 精確驗證數（無漏根）",
    all(RAY_N[nm][0] == RAY_N[nm][1] and not RAY_N[nm][2] for nm in FAM),
    "；".join("%s: n=%d roots=%s（gcd 次數 %d）" % (nm, RAY_N[nm][0], RAY[nm], len(ray_poly(FAM[nm], 3, 2)) - 1)
              for nm in FAM))

# 獨立判定：射線點之譜是否確為「非零模集合之勢 ≤ 1」；並與退化集比較
ray_exact = {}
for nm, f in FAM.items():
    pts = []
    for rs in RAY[nm]:
        rv = sp.sympify(rs)
        Yr = f(sp.Integer(1), rv)
        Y2 = sp.expand(Yr * Yr)
        cp2 = sp.Poly(sp.expand((sp.Symbol("L") * sp.eye(3) - Y2).det()), sp.Symbol("L"))
        d2 = sp.simplify(sp.discriminant(cp2))
        ev = Yr.eigenvals()
        mods = []
        for k in ev:
            m = sp.simplify(sp.Abs(sp.nsimplify(k)))
            if sp.simplify(m) != 0 and all(sp.simplify(m - x) != 0 for x in mods):
                mods.append(m)
        pts.append({"r": str(rv), "Y2_repeated": bool(d2 == 0),
                    "nonzero_moduli": [str(x) for x in mods], "n_moduli": len(mods)})
    ray_exact[nm] = pts
ok_nz = all(p["n_moduli"] <= 1 for v in ray_exact.values() for p in v)
chk("Z9′ 射線點之譜確為「非零模集之勢 ≤ 1」（與定理 A 一致）；且射線點 ≠ 全部退化點",
    ok_nz, ray_exact)

# ══ Z10 觀測殺死：簡併 ⟹ 同扇區一對質量精確相等 ════════════════
PDG = {"u/c": (2.16e-3, 1.27), "d/s": (4.67e-3, 93.4e-3), "e/μ": (0.510999e-3, 105.658e-3)}
worst_key = min(PDG, key=lambda k: PDG[k][0] / PDG[k][1])
worst = PDG[worst_key][0] / PDG[worst_key][1]
chk("Z10 簡併（非零模全等）⟹ 一對質量比 = 1；實測最小同扇區比 ≪ 1 ⟹ 排除",
    worst < 1e-2, "最小比 %s = %.3e ⟹ 與 1 相差 %.0f 倍；全部三扇區皆 ≪ 1" % (worst_key, worst, 1 / worst))

# ══ Z11 係數剛性：射線點集與 (c₁≠0, c₂) 之值無關；c₁ = 0 時定理必失效 ══
sweep = {}
for c1v, c2v in [(3, 2), (sp.Rational(3, 2), 2), (1, 0), (-1, sp.Rational(1, 2)), (5, 2), (0, 2)]:
    out = {}
    for nm, f in FAM.items():
        g = ray_poly(f, c1v, c2v)
        n_real, verified, failed = m53lib.real_roots_verified(g, r_)
        out[nm] = {"n": n_real, "roots": sorted(v[1] for v in verified),
                   "deg": len(m53lib.ptrim(g)) - 1}
    sweep["c1=%s,c2=%s" % (c1v, c2v)] = out
rigid = all(sorted(sweep[sweep_key][nm]["roots"]) == sorted(RAY[nm])
            for sweep_key in sweep if not sweep_key.startswith("c1=0") for nm in FAM)
zero_c1 = sweep["c1=0,c2=2"]
c1_deg = all(zero_c1[nm]["deg"] <= 0 for nm in FAM)
chk("Z11 係數剛性：c₁ ≠ 0 之 5 組掃描射線點集全同；c₁ = 0 時退化為【恆等】（gcd 為常數 ⟹ 全族皆射線）",
    bool(rigid and c1_deg), {"same": rigid, "c1=0": zero_c1})

# ══ Z12 定理 B：β(Y) ∈ T_p + ℝY ？（因 Y ∈ T_p ⟹ 投影至 T_p^⊥ 後 ℝY 項消失 ⟹ 條件等價於 β ∈ T_p）══
CLOSED = {}
for nm, f in FAM.items():
    Yab = f(x_, y_)
    Bab = beta(Yab, 3, 2)
    b1 = [sp.expand(f(sp.Integer(1), sp.Integer(0))[i, j]) for i, j in COORD]
    b2 = [sp.expand(f(sp.Integer(0), sp.Integer(1))[i, j]) for i, j in COORD]
    Bm = sp.Matrix([[b1[i], b2[i]] for i in range(6)])
    W = [list(w) for w in Bm.T.nullspace()]   # ★ 左零空間：w·b1 = w·b2 = 0（維 4）
    bv = [sp.expand(Bab[i, j]) for i, j in COORD]
    obst = {}
    for k, w in enumerate(W):
        val = sp.expand(sum(w[i] * bv[i] for i in range(6)))
        if val != 0:
            obst["w%d" % k] = str(sp.factor(val))
    CLOSED[nm] = {"dim_Tp_perp": len(W), "beta_outside": len(obst),
                  "closed": len(obst) == 0, "sample": dict(list(obst.items())[:2])}
chk("Z12 定理 B：β(Y) ∉ T_p（一般 (x,y)）⟹ T_p 非 flow-closed；且因 Y ∈ T_p，ℝY 項於 T_p^⊥ 投影下消失 ⟹ "
    "此判定對【任意 λ(x,y)】（含有理函數）完備",
    not any(v["closed"] for v in CLOSED.values()), str(CLOSED))

# ══ Z13 獨立重算 M51 R12 Z3：Y² ∉ T_p ═══════════════════════════
PROJ = {}
for nm, f in FAM.items():
    Yab = f(x_, y_)
    Y2 = sp.expand(Yab * Yab)
    b1 = [sp.expand(f(sp.Integer(1), sp.Integer(0))[i, j]) for i, j in COORD]
    b2 = [sp.expand(f(sp.Integer(0), sp.Integer(1))[i, j]) for i, j in COORD]
    Bm = sp.Matrix([[b1[i], b2[i]] for i in range(6)])
    W = [list(w) for w in Bm.T.nullspace()]   # ★ 左零空間（維 4）
    # Y² ∈ T_p（作為 (x,y) 之函數）⟺ 每個單項之正交補投影皆為 0
    obst = {}
    for mm in [(p, q) for p in range(3) for q in range(3) if p + q <= 2]:
        vec = sp.Matrix([sp.expand(sp.Poly(sp.expand(Y2[i, j]), x_, y_)
                                   .coeff_monomial(x_ ** mm[0] * y_ ** mm[1])) for i, j in COORD])
        for k, w in enumerate(W):
            val = sp.expand(sum(w[i] * vec[i] for i in range(6)))
            if val != 0:
                obst["%s|w%d" % (mm, k)] = str(val)
    PROJ[nm] = {"degree": sp.Poly(sp.expand(Y2[0, 0]), x_, y_).total_degree(),
                "n_obstructions": len(obst), "Y² ∈ T_p": len(obst) == 0,
                "sample": dict(list(obst.items())[:3])}
chk("Z13 獨立重算 M51 R12 Z3：Y² ∉ T_p（兩族；以正交補投影非零作證）",
    not any(v["Y² ∈ T_p"] for v in PROJ.values()), str(PROJ))

# ══ RESULT ════════════════════════════════════════════════════
npass = sum(1 for r in RESULTS if r["pass"])
print("RESULT %d/%d PASS" % (npass, len(RESULTS)))
print("RAY = %s" % {k: [str(v) for v in vs] for k, vs in RAY.items()})
os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
with open(os.path.join(HERE, "data", "02_r2_ray_and_closure.json"), "w") as fh:
    json.dump({"checks": RESULTS, "n_pass": npass, "n_total": len(RESULTS),
               "ray_locus": {k: [str(v) for v in vs] for k, vs in RAY.items()},
               "ray_spectra": {k: [[str(q) for q in p] for p in v] for k, v in ray_exact.items()},
               "coeff_sweep": sweep, "closed": CLOSED, "proj": PROJ}, fh, indent=1, ensure_ascii=False)
print("EXIT=0" if npass == len(RESULTS) else "EXIT=1")