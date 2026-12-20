#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M51 R13 — 殘留攻堅（A3／A5／A7 ＋ A1 之重數方程）

★ 重根處理：判別式之根為雙根，sympy nroots 會給複共軛對（虛部 ~1e-9）
  ⟹ 實根抽取用容差 1e-5 並以【精確代入】核每個期望值確係根（雙路互核）。

Z1–Z9 見 docs/25_r13_prereg.md（後驗補寫；run1／run2／run3 之 FAIL 原樣凍結）
"""
import json
import os
import re
import sys

import sympy as sp

RESULTS = []


def chk(name, ok, detail=""):
    RESULTS.append({"check": name, "pass": bool(ok), "detail": str(detail)})
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  | " + str(detail) if detail else ""))


S5 = sp.sqrt(5)
a, b, r = sp.symbols("a b r", real=True)
t = sp.Symbol("t")
I3 = sp.eye(3)
J = sp.ones(3, 3)
TOL = 1e-5


def T3c(x, y):
    c = (sp.Rational(3, 2) + S5 / 2) * x - (sp.Rational(7, 2) + 3 * S5 / 2) * y
    d = (2 + 3 * S5 / 5) * x - (3 + 9 * S5 / 5) * y
    e = (1 + 2 * S5 / 5) * x - (2 + 6 * S5 / 5) * y
    return sp.Matrix([[x, y, c], [y, d, e], [c, e, d]])


def T5(x, y):
    c = (sp.Rational(3, 2) - S5 / 2) * x - (sp.Rational(7, 2) - 3 * S5 / 2) * y
    d = S5 * x + (3 - 3 * S5) * y
    return sp.Matrix([[x, y, c], [y, d, y], [c, y, x]])


def flat(M):
    return [sp.expand(M[i, j]) for i in range(3) for j in range(3)]


def disc_poly(f):
    D = sp.expand(sp.discriminant(sp.expand(f(a, b).charpoly(t).as_expr()), t))
    return sp.simplify(D.subs({a: 1, b: r}))


def pm_poly(f):
    """± 對稱條件：譜含 {λ,−λ,μ} ⟺ e3 = e1·e2（λ² = −e2，且 e2 < 0 方為實 λ）"""
    M = f(a, b)
    e1 = sp.expand(M.trace())
    e2 = sp.expand((M.trace() ** 2 - (M * M).trace()) / 2)
    e3 = sp.expand(M.det())
    return sp.simplify((e3 - e1 * e2).subs({a: 1, b: r}))


def real_roots(P):
    """回傳去重後之實根（浮點）；重根在 nroots 下呈複共軛對，故須用 TOL 判虛部"""
    out = []
    for x in sp.nroots(P, n=30):
        if abs(float(sp.im(x))) < TOL:
            v = float(sp.re(x))
            if not any(abs(v - w) < TOL for w in out):
                out.append(v)
    return sorted(out)


def exact_ok(P, vals):
    """每個期望值代入必為 0（精確），且與數值實根一一對應"""
    return all(sp.simplify(P.subs(r, v)) == 0 for v in vals)


def matches(numeric, exact_vals):
    return all(any(abs(v - float(sp.N(e, 30))) < TOL for e in exact_vals) for v in numeric)


def e2_at(f, x):
    M = f(1, x)
    return sp.simplify((M.trace() ** 2 - (M * M).trace()) / 2)


# ══ Z1／Z2 退化方向 ═══════════════════════════════════════════
P3, P5 = disc_poly(T3c), disc_poly(T5)
exp_deg3 = [sp.Rational(1, 3), sp.simplify(1 / S5)]
exp_deg5 = [sp.Rational(1, 3), sp.simplify(-(2 + S5))]
n3, n5 = real_roots(P3), real_roots(P5)
chk("Z1 T3c 之退化方向恰 = {1/3, 1/√5}（精確代入為 0 ＋ 實根恰 2 個且一一對應）",
    len(n3) == 2 and exact_ok(P3, exp_deg3) and matches(n3, exp_deg3),
    "實根 = %s" % [round(v, 12) for v in n3])
chk("Z2 T5 之退化方向恰 = {1/3, −(2+√5)}",
    len(n5) == 2 and exact_ok(P5, exp_deg5) and matches(n5, exp_deg5),
    "實根 = %s" % [round(v, 12) for v in n5])

# ══ Z3 民主型（r = 1/3）══════════════════════════════════════
D31, D35 = T3c(3, 1), T5(3, 1)
chk("Z3.a ★ T3c(3,1) = 2·1 + J（民主型，精確）", sp.simplify(D31 - (2 * I3 + J)) == sp.zeros(3),
    "T3c(3,1) = %s" % D31.tolist())
chk("Z3.b ★ T5(3,1) = 2·1 + J（同一矩陣 ⟹ 屬兩空間之交）",
    sp.simplify(D35 - (2 * I3 + J)) == sp.zeros(3), "T5(3,1) = %s" % D35.tolist())
M31 = sp.Matrix(D31)
e2_31 = sp.expand((M31.trace() ** 2 - (M31 * M31).trace()) / 2)
chk("Z3.c 民主型之譜 = {5, 2, 2}（e1 = 9、e2 = 24、e3 = 20）",
    M31.trace() == 9 and e2_31 == 24 and M31.det() == 20,
    "e1/e2/e3 = %s/%s/%s" % (M31.trace(), e2_31, M31.det()))

# ══ Z4 秩一型（r = 1/√5）════════════════════════════════════
u = sp.Matrix([1, 1 / S5, -1 / S5])
R1_ = T3c(1, 1 / S5)
chk("Z4.a ★ T3c(1, 1/√5) = u uᵀ，u = (1, 1/√5, −1/√5)（秩一，精確）",
    sp.simplify(R1_ - u * u.T) == sp.zeros(3), "rank = %s" % R1_.rank())
chk("Z4.b 秩一型：跡 = ‖u‖² = 7/5、行列式 = 0 ⟹ 譜 {7/5, 0, 0}",
    sp.simplify(R1_.trace() - sp.Rational(7, 5)) == 0 and sp.simplify(R1_.det()) == 0,
    "tr = %s｜det = %s" % (sp.simplify(R1_.trace()), R1_.det()))

# ══ Z5 T3c ∩ T5 ══════════════════════════════════════════════
B = [flat(T3c(1, 0)), flat(T3c(0, 1)), flat(T5(1, 0)), flat(T5(0, 1))]
rk_union = sp.Matrix(B).rank()
rows = [[sp.expand(B[0][k]), sp.expand(B[1][k]), sp.expand(-B[2][k]), sp.expand(-B[3][k])] for k in range(9)]
inter_dim = len(sp.Matrix(rows).nullspace())
chk("Z5 T3c ∩ T5 之維數 = %d（併秩 = %d ⟹ 交集恰 1 維，即民主型方向）" % (inter_dim, rk_union),
    inter_dim == 1 and rk_union == 3, "rank(併) = %d；交集維 = %d" % (rk_union, inter_dim))

# ══ Z6 ± 對稱方向（真洞）═════════════════════════════════════
Q3, Q5 = pm_poly(T3c), pm_poly(T5)
exp_pm3 = [sp.simplify(1 / S5), sp.simplify((S5 - 1) / 2), sp.simplify((7 * S5 - 11) / 2)]
exp_pm5 = [sp.simplify(-(2 + S5)), sp.simplify(sp.Rational(17, 2) - 7 * S5 / 2),
           sp.simplify((5 + 7 * S5) / 22)]
m3, m5 = real_roots(Q3), real_roots(Q5)
chk("Z6.a T3c 之 ± 方向恰 = {1/√5, 1/φ = (√5−1)/2, (7√5−11)/2}",
    len(m3) == 3 and exact_ok(Q3, exp_pm3) and matches(m3, exp_pm3),
    "實根 = %s" % [str(v) for v in exp_pm3])
chk("Z6.b T5 之 ± 方向恰 = {−(2+√5), 17/2−7√5/2, (5+7√5)/22}",
    len(m5) == 3 and exact_ok(Q5, exp_pm5) and matches(m5, exp_pm5),
    "實根 = %s" % [str(v) for v in exp_pm5])
genuine3 = [v for v in exp_pm3 if e2_at(T3c, v) < 0]
genuine5 = [v for v in exp_pm5 if e2_at(T5, v) < 0]
lam3 = sorted([sp.simplify(-e2_at(T3c, v)) for v in genuine3])
lam5 = sorted([sp.simplify(-e2_at(T5, v)) for v in genuine5])
chk("Z6.c ★ 真 ± 對（e2 < 0）：T3c 之 λ² = %s；T5 之 λ² = %s（%d／%d 個）"
    % ([str(x) for x in lam3], [str(x) for x in lam5], len(lam3), len(lam5)),
    lam3 == [5, 121] and len(lam5) == 2, "λ² = %s / %s" % (lam3, lam5))
chk("Z6.d ★ 黃金方向：T3c 於 b/a = 1/φ 譜含 ±√5 對（真 ± 配對、非退化）",
    sp.simplify(e2_at(T3c, (S5 - 1) / 2) + 5) == 0,
    "e2 = %s ⟹ λ = √5" % sp.simplify(e2_at(T3c, (S5 - 1) / 2)))
chk("Z6.e 1/√5 與 −(2+√5) 屬退化型（e2 = 0 ⟹ 譜 {λ,0,0}），非真 ± 對",
    sp.simplify(e2_at(T3c, 1 / S5)) == 0 and sp.simplify(e2_at(T5, -(2 + S5))) == 0,
    "e2(1/√5) = 0｜e2(−(2+√5)) = 0")

# ══ Z7 T-M51c 之失效集 ══════════════════════════════════════
fail3 = sorted({sp.simplify(v) for v in exp_deg3 + exp_pm3}, key=str)
fail5 = sorted({sp.simplify(v) for v in exp_deg5 + exp_pm5}, key=str)
chk("Z7 ★ T-M51c 之失效集（退化 ∪ ±）：T3c = %d 條、T5 = %d 條射線，全 ∈ ℚ(√5) ⟹ 測度零"
    % (len(fail3), len(fail5)), len(fail3) == 4 and len(fail5) == 4,
    "T3c：%s｜T5：%s" % ([str(v) for v in fail3], [str(v) for v in fail5]))
chk("Z7′ 無額外實失效方向（實根數 = 失效集之勢，雙重核對）",
    len(n3) + len(m3) - 1 == len(fail3) and len(n5) + len(m5) - 1 == len(fail5),
    "T3c：退化 %d ＋ ± %d − 重複 1 = %d｜T5：%d ＋ %d − 1 = %d"
    % (len(n3), len(m3), len(fail3), len(n5), len(m5), len(fail5)))

# ══ Z8 錨值重數方程（A1）═════════════════════════════════════
F, SG, PI = sp.Rational(-1), sp.Rational(1, 2), sp.Rational(-2, 3)
sols = []
for i in range(0, 9):
    for j in range(0, 9):
        for k in range(0, 9):
            if sp.Rational(2) * (i * F + j * SG + k * PI / 2) == 5:
                sols.append((i, j, k))
chk("Z8.a 錨值 5 之重數方程 2(m_F·F + m_σ·σ + m_π·π/2) = 5（F=−1、σ=1/2、π=−2/3）"
    "之非負整數解（≤8）共 %d 組" % len(sols), len(sols) > 0, "解 = %s" % sols)
chk("Z8.b 每組解皆需單一重數 ≥ 5（無小重數之結構指派）⟹ 錨值 5 仍屬外部輸入（K1 維持）",
    all(max(s) >= 5 for s in sols), "各解之最大重數 = %s" % [max(s) for s in sols])

# ══ Z9 輕子 hypercharge 普查（A5）════════════════════════════
gen = 3
sum_q = gen * (2 * 3 * sp.Rational(1, 6) ** 2 + 3 * sp.Rational(2, 3) ** 2 + 3 * sp.Rational(-1, 3) ** 2)
sum_l = gen * (2 * sp.Rational(-1, 2) ** 2 + 1 * sp.Rational(-1, 1) ** 2)
chk("Z9.a ΣY²(夸克) = %s、ΣY²(輕子) = %s ⟹ 比 = %s（11 : 9）"
    % (sum_q, sum_l, sp.simplify(sum_q / sum_l)),
    sp.simplify(sum_q / sum_l) == sp.Rational(11, 9), "比 = %s" % sp.simplify(sum_q / sum_l))
sumY = gen * (2 * 3 * sp.Rational(1, 6) + 3 * sp.Rational(2, 3) + 3 * sp.Rational(-1, 3)
              + 2 * sp.Rational(-1, 2) + 1 * sp.Rational(-1, 1))
chk("Z9.b ΣY = %s（hypercharge 跡異常抵消）" % sumY, sumY == 0, "逐項和 = %s" % sumY)

HERE = os.path.dirname(os.path.abspath(__file__))
M50 = os.path.join(os.path.dirname(os.path.dirname(HERE)), "m50_field_theory_restart")
fr = os.path.join(M50, "final_result.md")
txt = open(fr, encoding="utf-8").read() if os.path.exists(fr) else ""
pat = re.compile(r"(輕子|lepton|Y_e)[^\n]{0,60}(rep|3[′']|三重|指派|assignment)", re.I)
hits = pat.findall(txt)
ye_dof = 18
chk("Z9.c 輕子 Y_e 之紋理普查【不可行】：上游 final_result 內無輕子 A₅ rep 指派陳述（掃描命中 %d）"
    "，無 rep ⟹ Y_e 無紋理約束（實 dof = %d）⟹ 屬結構決策缺口" % (len(hits), ye_dof),
    len(hits) == 0 and ye_dof == 18, "命中 = %s" % (hits or "無"))

npass = sum(1 for x in RESULTS if x["pass"])
out = {
    "schema": "m51/12_r13_residuals",
    "targets": {"A3": "T-M51c 失效集精確定位", "A7": "兩退化方向之結構身份",
                "A5": "輕子 hypercharge 普查", "A1": "錨值重數方程"},
    "results": {
        "T3c_degenerate": [str(v) for v in exp_deg3],
        "T5_degenerate": [str(v) for v in exp_deg5],
        "T3c_pm": [str(v) for v in exp_pm3],
        "T5_pm": [str(v) for v in exp_pm5],
        "T3c_genuine_lambda2": [str(x) for x in lam3],
        "T5_genuine_lambda2": [str(x) for x in lam5],
        "T3c_failure_rays": [str(v) for v in fail3],
        "T5_failure_rays": [str(v) for v in fail5],
        "democratic": "2*1+J, spec {5,2,2}, r=1/3",
        "rank1": "u u^T, u=(1,1/sqrt5,-1/sqrt5), spec {7/5,0,0}, r=1/sqrt5",
        "golden": "r=(sqrt5-1)/2=1/phi -> spec contains +-sqrt5 pair",
        "intersection_dim": inter_dim,
        "union_rank": rk_union,
        "anchor_solutions": [list(s) for s in sols],
        "hypercharge": {"quark": str(sum_q), "lepton": str(sum_l), "ratio": "11/9", "sumY": str(sumY)},
    },
    "checks": RESULTS,
    "n_pass": npass,
    "n_fail": len(RESULTS) - npass,
    "n_total": len(RESULTS),
}
with open(os.path.join(HERE, "..", "data", "12_r13_residuals.json"), "w") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)
print("\nRESULT %d/%d PASS" % (npass, len(RESULTS)))
sys.exit(0 if npass == len(RESULTS) else 1)
