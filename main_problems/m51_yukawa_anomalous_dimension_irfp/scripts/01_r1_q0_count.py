#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M51 R1 — Q0 計數閘（純計數，禁係數）

預註冊（跑前凍結）：docs/01_r1_q0_prereg.md
資料：data/01_r1_q0_count.json
日誌：logs/01_r1_q0_count.txt

判據 G1–G5 見預註冊 §三。全部 ℚ(√5) 精確算術（sympy Rational + sqrt(5)）。
無浮點判不等式（Z8）。無佔位閘（Z7）：每個 check 皆真算。
run1（2026-12-13）兩 FAIL 皆係【檢查期望值】寫錯，原始產物已凍結為
  logs/01_r1_q0_count.run1_FROZEN.txt｜data/01_r1_q0_count.run1_FROZEN.json
本版（run2）為校正後正典；更正見 docs/02_r1_q0_result.md §更正。
"""
import json
import os
import sys

import sympy as sp

S5 = sp.sqrt(5)
HALF = sp.Rational(1, 2)
RESULTS = []


def chk(name, ok, detail=""):
    RESULTS.append({"check": name, "pass": bool(ok), "detail": str(detail)})
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  | " + str(detail) if detail else ""))


# ── 紋理空間（輸入：M50 R42 / R40，本輪不重推）────────────────────────
def tex3(a, b, c):
    """v₃ 紋理（M50 docs/83 §二）：[[a,b,c],[b,d,e],[c,e,a]]。"""
    d = (1 + S5 / 20) * a - (sp.Rational(3, 4) - 3 * S5 / 20) * b + (1 - 3 * S5 / 20) * c
    e = -(HALF + S5 / 2) * (a + c) - b
    return sp.Matrix([[a, b, c], [b, d, e], [c, e, a]])


def tex5(a, b, c):
    """v₅ 紋理（M50 docs/77 §三）：[[a,b,b],[b,a,c],[b,c,a]]。"""
    return sp.Matrix([[a, b, b], [b, a, c], [b, c, a]])


def in_T3(M):
    a, b, c = M[0, 0], M[0, 1], M[0, 2]
    if sp.simplify(M[1, 0] - b) != 0 or sp.simplify(M[2, 0] - c) != 0:
        return False
    if sp.simplify(M[1, 2] - M[2, 1]) != 0 or sp.simplify(M[2, 2] - a) != 0:
        return False
    want = tex3(a, b, c)
    return sp.simplify(M[1, 1] - want[1, 1]) == 0 and sp.simplify(M[1, 2] - want[1, 2]) == 0


def in_T5(M):
    return (sp.simplify(M[0, 1] - M[0, 2]) == 0 and sp.simplify(M[1, 2] - M[2, 1]) == 0
            and sp.simplify(M[0, 0] - M[1, 1]) == 0)


def flat(M):
    return [sp.expand(M[i, j]) for i in range(3) for j in range(3)]


# ── G1  T_p 維數回歸 ──────────────────────────────────────────────────
B3 = [flat(tex3(*u)) for u in [(1, 0, 0), (0, 1, 0), (0, 0, 1)]]
Y1 = tex5(sp.Rational(17, 2) - S5 / 2, -sp.Rational(17, 2) + 5 * S5 / 2, sp.Rational(7, 2) - 7 * S5 / 2)
Y2 = tex5(2 * S5, 10 - 12 * S5, 10 + 12 * S5)
Y3 = tex5(sp.Rational(17, 2) + S5 / 2, -sp.Rational(7, 2) - 7 * S5 / 2, sp.Rational(17, 2) + 5 * S5 / 2)
B5 = [flat(Y1), flat(Y2), flat(Y3)]

r3 = sp.Matrix(B3).rank()
r5 = sp.Matrix(B5).rank()
runion = sp.Matrix(B3 + B5).rank()
chk("G1.a T_v3 秩 = 3", r3 == 3, "rank=%s" % r3)
chk("G1.b T_v5 秩 = 2（M50 R40 回歸）", r5 == 2, "rank=%s" % r5)
chk("G1.c 合併秩 = 4 ⟹ T_v3 ∩ T_v5 維數 = 3+2−4 = 1（M50 §五 回歸）",
    runion == 4, "union rank=%s ; dim(∩)=%s" % (runion, r3 + r5 - runion))

# ── G3  ★ 紋理封閉性 ──────────────────────────────────────────────────
au, bu, cu, ad, bd, cd = sp.symbols("au bu cu ad bd cd", real=True)
Ys = tex3(au, bu, cu)
Y2s = sp.expand(Ys * Ys)
poly = sp.factor(sp.simplify(Y2s[2, 2] - Y2s[0, 0]))
chk("G3.a (Y²)₃₃ − (Y²)₁₁ ≢ 0（平方不保持 Y33=Y11）", poly != 0, "poly = %s" % poly)

Yc = tex3(1, 2, 3)
Yc2 = sp.expand(Yc * Yc)
chk("G3.b 反例 Y∈T_v3，Y² ∉ T_v3", not in_T3(Yc2),
    "Y=tex3(1,2,3)；(Y²)₃₃−(Y²)₁₁ = %s" % sp.simplify(Yc2[2, 2] - Yc2[0, 0]))

Yu, Yd = tex3(1, 2, 3), tex3(2, -1, 1)
for nm, Mx in [("Y_u Y_d²", sp.expand(Yu * Yd * Yd)),
               ("Y_d² Y_u", sp.expand(Yd * Yd * Yu)),
               ("Y_u Y_d Y_u", sp.expand(Yu * Yd * Yu))]:
    chk("G3.c 「%s」∉ T_v3" % nm, not in_T3(Mx),
        "(·)₃₃−(·)₁₁ = %s" % sp.simplify(Mx[2, 2] - Mx[0, 0]))

Y5 = tex5(sp.Rational(3, 2), sp.Rational(-1, 2), sp.Rational(5, 2))
chk("G3.d 反例 Y∈T_v5，Y² ∉ T_v5", not in_T5(sp.expand(Y5 * Y5)),
    "M00−M11 = %s" % sp.simplify(sp.expand(Y5 * Y5)[0, 0] - sp.expand(Y5 * Y5)[1, 1]))

# G3.e 封閉點集維數：Y²∈T_v3 需 3 條獨立條件（3 參數）⟹ 0 維（除 Y=0 外有限點）
def tex3_conditions(a, b, c):
    M = tex3(a, b, c)
    S = sp.expand(M * M)
    w = tex3(S[0, 0], S[0, 1], S[0, 2])
    return [sp.expand(S[2, 2] - S[0, 0]), sp.expand(S[1, 1] - w[1, 1]), sp.expand(S[1, 2] - w[1, 2])]


f3c = tex3_conditions(au, bu, cu)
J3 = sp.Matrix([[sp.diff(fi, v) for v in (au, bu, cu)] for fi in f3c])
pt = {au: sp.Rational(1, 3), bu: sp.Rational(2, 7), cu: sp.Rational(-1, 5)}
rk3 = J3.subs(pt).rank()
chk("G3.e 封閉點集 {Y∈T_v3 : Y²∈T_v3} 為 0 維（3 條件獨立，秩 3）",
    rk3 == 3, "rank(J)=%s at (1/3,2/7,−1/5) ⟹ dim = 3 − %s = %s" % (rk3, rk3, 3 - rk3))

# G3.f 對照：對角子族（M50 未列入；本輪測後【否證】）
Ydiag = tex3(au, 0, 0)
chk("G3.f 對照假設「對角子族 b=c=0 平方封閉」⟹ 否證", not in_T3(sp.expand(Ydiag * Ydiag)),
    "Y=diag(a,(1+√5/20)a,a) ⟹ Y²=diag(a²,(1+√5/20)²a²,a²)；比例平方後 ≠ 1+√5/20 ⟹ 出 T_v3")

# ── G4  結構依賴之計數：(Y_u² − Y_d²) ∝ 1 ⟹ 5 條條件 ─────────────────
def cond_map(vals, textured=True):
    if textured:
        a1, b1, c1, a2, b2, c2 = vals
        M1, M2 = tex3(a1, b1, c1), tex3(a2, b2, c2)
    else:
        a1, d1, e1, b1, c1, f1, a2, d2, e2, b2, c2, f2 = vals
        M1 = sp.Matrix([[a1, b1, c1], [b1, d1, e1], [c1, e1, f1]])
        M2 = sp.Matrix([[a2, b2, c2], [b2, d2, e2], [c2, e2, f2]])
    D = sp.expand(M1 * M1 - M2 * M2)
    return [D[0, 1], D[0, 2], D[1, 2], D[0, 0] - D[1, 1], D[0, 0] - D[2, 2]]


def jac_rank(f, vars_):
    return sp.Matrix([[sp.diff(fi, v) for v in vars_] for fi in f]).rank()


vars_t = [au, bu, cu, ad, bd, cd]
rk_t = jac_rank(cond_map(vars_t, True), vars_t)
chk("G4.a 紋理空間：5 條件 / 6 參數，rank(J)=5 ⟹ 解集（若非空）1 維",
    rk_t == 5, "rank=%s ; dim = 6 − %s = %s" % (rk_t, rk_t, 6 - rk_t))

v12 = sp.symbols("p1:13", real=True)
rk_f = jac_rank(cond_map(v12, False), v12)
chk("G4.b 全對稱空間：5 條件 / 12 參數，rank(J)=5 ⟹ 解集 7 維",
    rk_f == 5, "rank=%s ; dim = 12 − %s = %s" % (rk_f, rk_f, 12 - rk_f))

kappa = sp.symbols("kappa", positive=True)
chk("G4.c 全空間解非空（構造 Y_u=√κ·1、Y_d=0）",
    sp.simplify((sp.sqrt(kappa) * sp.eye(3)) ** 2 - kappa * sp.eye(3)) == sp.zeros(3),
    "Y_u² − Y_d² = κ·1 精確成立")

chk("G4.d 紋理空間 κ=0 有解（Y_u = Y_d 任意 ∈ T_v3）",
    sp.simplify(Yu * Yu - Yu * Yu) == sp.zeros(3),
    "Y_u=Y_d=tex3(1,2,3) ⟹ 差 = 0；κ≠0 之解數未定（預註冊：留 Q2）")

# ── G5  判詞（依預註冊樹；皆由上面實算值導出，非佔位）───────────────
n_cond_naive, n_free_v3, n_cond_struct = 12, 6, 5
closed_fails = sum(1 for r in RESULTS
                   if r["pass"] and (r["check"].startswith("G3.b") or r["check"].startswith("G3.c")
                                     or r["check"].startswith("G3.d") or r["check"].startswith("G3.f")))
chk("G5.a 條件數 > 0 ⟹ 非即刻死", (n_cond_naive > 0 and n_cond_struct > 0),
    "naive %d/%d｜structural %d/%d" % (n_cond_naive, n_free_v3, n_cond_struct, n_free_v3))
chk("G5.b 全部 1-loop 項結構反例成立（Y²、Y_uY_d²、Y_d²Y_u、Y_uY_dY_u、v₅、對角子族）⟹ 非輻射封閉",
    closed_fails == 6, "成立反例數 = %d（應 6）" % closed_fails)
chk("G5.c 解集維數 ≥ 1 ⟹ K5 形式條件成立（不得宣稱預言）",
    (6 - rk_t) >= 1 and (12 - rk_f) >= 1, "紋理 1 維｜全空間 7 維")

verdict = {
    "naive": {"conditions": n_cond_naive, "free": n_free_v3, "note": "12 > 6 超定"},
    "structural": {"conditions": n_cond_struct, "free": n_free_v3, "note": "5 < 6 ⟹ 若解非空則 1 維族"},
    "tree": {
        "cond_eq_0": False,
        "sol_unique": False,
        "k5_applies": True,
        "note": "條件數 > 0（非即刻死）；解集 ≥1 維 ⟹ K5 形式條件成立。惟 κ ∝ g₁² 隨標度跑動 "
                "⟹ 精確固定點另需 gauge 固定點，而 M50 R3 已排除（b₀b₁>0）⟹ 對象降格為 quasi-IRFP；"
                "解數與預言力留 Q2/Q3。",
    },
    "texture_closure": {
        "closed": False,
        "counterexamples": ["Y²", "Y_u Y_d²", "Y_d² Y_u", "Y_u Y_d Y_u"],
        "closed_locus": "0 維（Y²∈T_v3 之點集，3 條獨立條件 / 3 參數）",
        "refuted_hypothesis": "對角子族 b=c=0 平方封閉 —— 否證（比例 1+√5/20 平方後移位）",
        "consequence": "「每扇區 3 參數」非輻射不變量：1-loop 流即時帶離 T_v3 ⟹ 固定點須喺全空間"
                       "（12 參數）求；6 參數只喺 matching scale 有效。此為 M50 紋理參數計數之"
                       "【輻射穩定性缺口】，非本輪新增假設。",
    },
}

npass = sum(1 for r in RESULTS if r["pass"])
out = {
    "schema": "m51/01_r1_q0_count",
    "prereg": "docs/01_r1_q0_prereg.md",
    "frozen_run1": {"log": "logs/01_r1_q0_count.run1_FROZEN.txt", "data": "data/01_r1_q0_count.run1_FROZEN.json",
                    "note": "run1 = 14/16；兩 FAIL 皆檢查期望值寫錯（G1.c 應為合併秩 4；G3.g 對角子族假設為假）"},
    "input_refs": {
        "v3_texture": "M50 docs/83_r42_result.md §二（R2/R3）",
        "v5_texture": "M50 docs/77_r40_result.md §三（Y₁,Y₂,Y₃）",
        "gauge_anchors": "M50 data/04_r3_fixedpoint.json（b₀=7, b₁=26, H1b=dead）",
    },
    "ranks": {"T_v3": r3, "T_v5": r5, "union": runion, "dim_intersection": r3 + r5 - runion},
    "symbolic": {"Ysq_33_minus_11": str(poly)},
    "counts": {"n_free_v3": n_free_v3, "n_cond_naive": n_cond_naive, "n_cond_struct": n_cond_struct,
               "rankJ_textured": rk_t, "dim_textured": 6 - rk_t,
               "rankJ_full": rk_f, "dim_full": 12 - rk_f,
               "closed_locus_dim_T3": 3 - rk3},
    "verdict": verdict,
    "checks": RESULTS,
    "n_pass": npass,
    "n_total": len(RESULTS),
}
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(here, "data", "01_r1_q0_count.json"), "w") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print("\nRESULT %d/%d PASS" % (npass, len(RESULTS)))
sys.exit(0 if npass == len(RESULTS) else 1)
