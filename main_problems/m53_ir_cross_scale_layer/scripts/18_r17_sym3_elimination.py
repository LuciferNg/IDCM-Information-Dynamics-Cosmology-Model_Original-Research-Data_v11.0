#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M53 R17 — (ii) 一般 Sym₃×Sym₃ 退化族消元
判據（跑前凍結）：
  Z72 對稱判準：D(r) := det[W; λ³; λ]（W = dλ/dr）與 J₁ 同零集
      —— 因 V = κ(3λ³ + 2Sλ) ⟹ det[W;V;λ] = 3κ·det[W;λ³;λ]（S 項與 λ 平行而消）
      ⟹ 判準【對稱】（與本徵值標號無關）⟹ 可表達為 e₁,e₂,e₃ 之函數
  Z73 精確消元（族 F1：A=diag(1,2,3)、B=[[b1,b2,0],[b2,b1,0],[0,0,b3]]，非對角 3 參數）
      ⟹ 解 det(r,0) 分子恆零 ⟹ 是否【恰為】標度族 b2=0、b1∝1、b3=3b1
  Z74 精確消元（族 F2：非對角在 (2,3) 槽）⟹ 同上
  Z75 判詞：T-M53-U（對稱判準）＋ 非對角族之消元結果；一般 12 參數之狀態
用法：/usr/bin/python3 -u scripts/18_r17_sym3_elimination.py
"""
import json
import os

import mpmath as mp
import sympy as sp

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = []
r_ = sp.symbols("r", real=True)
kk = sp.symbols("kappa", positive=True)


def chk(name, ok, detail=None):
    RESULTS.append({"check": name, "pass": bool(ok), "detail": str(detail) if detail is not None else ""})
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  | " + str(detail) if detail is not None else ""))


# ══ Z72 對稱判準（數值核）══════════════════════════════════════
mp.mp.dps = 40
S5m = mp.sqrt(5)
KAPPA = mp.mpf(1) / (16 * mp.pi ** 2)


def T3cm(rv):
    a, b = mp.mpf(1), mp.mpf(rv)
    c = (mp.mpf(3) / 2 + S5m / 2) * a - (mp.mpf(7) / 2 + 3 * S5m / 2) * b
    d = (2 + 3 * S5m / 5) * a - (3 + 9 * S5m / 5) * b
    e = (1 + 2 * S5m / 5) * a - (2 + 6 * S5m / 5) * b
    return [[a, b, c], [b, d, e], [c, e, d]]


def ev(M):
    A = mp.matrix([[M[i][j] for j in range(3)] for i in range(3)])
    E, ER = mp.eig(A)
    return sorted([mp.re(E[i]) for i in range(3)])


def Dsym(rv, H=mp.mpf(10) ** -6):
    """D = det[W; λ³; λ]，W = dλ/dr（差分）"""
    lam = ev(T3cm(rv))
    lp = ev(T3cm(rv + H))
    lm = ev(T3cm(rv - H))
    W = [(lp[i] - lm[i]) / (2 * H) for i in range(3)]
    Mx = mp.matrix([[W[i], lam[i] ** 3, lam[i]] for i in range(3)])
    return abs(mp.det(Mx))


out72 = {}
ok72 = True
for lbl, rv, want_zero in (("phi/4 (det 零點)", mp.mpf(1) / 8 + S5m / 8, True),
                           ("1/18+sqrt5/6 (det 零點)", mp.mpf(1) / 18 + S5m / 6, True),
                           ("0.7 (det 非零)", mp.mpf("0.7"), False),
                           ("2.0 (det 非零)", mp.mpf("2.0"), False)):
    d = Dsym(rv)
    out72[lbl] = mp.nstr(d, 6)
    ok72 &= (d < mp.mpf(10) ** -6) if want_zero else (d > mp.mpf(10) ** -3)
chk("Z72 對稱判準 D = det[W;λ³;λ]：於 det 之零點 ≈ 0、於非零點 ≫ 0（同零集）", bool(ok72), out72)

# ══ 精確消元工具（矩陣流，唔經本徵值）══════════════════════════
def det0_num(A, B):
    """回傳 t=0 之 det（κ 提出）之分子（r 之多項式）"""
    M0 = sp.Matrix(A) + r_ * sp.Matrix(B)
    D1 = sp.Matrix(B)
    e1 = M0.trace()
    e2 = (M0.trace() ** 2 - (M0 * M0).trace()) / 2
    e3 = M0.det()
    M2 = sp.expand(M0 * M0)
    F = sp.expand(3 * sp.expand(M0 * M0 * M0) + 2 * sp.expand(M2.trace()) * M0)
    d1 = sp.expand(D1.trace())
    d2 = sp.expand(M0.trace() * D1.trace() - (M0 * D1).trace())
    d3 = sp.expand((M0.adjugate() * D1).trace())
    t1 = sp.expand(F.trace())
    t2 = sp.expand(M0.trace() * F.trace() - (M0 * F).trace())
    t3 = sp.expand((M0.adjugate() * F).trace())
    Xr = sp.simplify((d2 * e1 - 2 * d1 * e2) / e1 ** 3)
    Yr = sp.simplify((d3 * e1 - 3 * d1 * e3) / e1 ** 4)
    Xt = sp.simplify((t2 * e1 - 2 * t1 * e2) / e1 ** 3)
    Yt = sp.simplify((t3 * e1 - 3 * t1 * e3) / e1 ** 4)
    det = sp.cancel((Xr * Yt - Xt * Yr) / kk)
    num, den = sp.fraction(det)
    return sp.expand(num), sp.expand(den)


# ══ Z73 族 F1′（4 參數，【容納】標度族 diag(λ,2λ,3λ)）════════════
b1, b2, b3, b4 = sp.symbols("b1 b2 b3 b4", real=True)
A1 = sp.diag(1, 2, 3)
B1 = sp.Matrix([[b1, b2, 0], [b2, b3, 0], [0, 0, b4]])   # 標度族 = (λ, 0, 2λ, 3λ)
num1, den1 = det0_num(A1, B1)
c1 = sp.Poly(num1, r_).all_coeffs()
print("  F1′: deg num =", sp.degree(num1, r_), " 係數個數 =", len(c1))
sol1 = sp.solve([sp.expand(c) for c in c1], [b1, b2, b3, b4], dict=True)
out73 = {"deg": int(sp.degree(num1, r_)), "n_coeffs": len(c1),
         "solutions": [{str(k): str(sp.simplify(v)) for k, v in x.items()} for x in sol1]}
# 判準：解集 = {b2 = 0, (b1,b3,b4) = λ(1,2,3)}（λ 自由）
scaling1 = len(sol1) > 0
for x in sol1:
    lam = x.get(b1, b1)
    if not (sp.simplify(x.get(b2, b2)) == 0
            and sp.simplify(x.get(b3, b3) - 2 * lam) == 0
            and sp.simplify(x.get(b4, b4) - 3 * lam) == 0):
        scaling1 = False
out73["scaling_only"] = bool(scaling1)
chk("Z73 精確消元（族 F1′，4 參數且【容納】標度族）：恆零解集是否【恰為】標度族 b2=0、(b1,b3,b4)=λ(1,2,3)",
    bool(scaling1), out73)

# ══ Z74 族 F2′（(1,3) 非對角 ＋ 獨立對角）════════════════════
p1, p2, p3, p4 = sp.symbols("p1 p2 p3 p4", real=True)
A2 = sp.diag(1, 2, 3)
B2 = sp.Matrix([[p1, 0, p2], [0, p3, 0], [p2, 0, p4]])   # 標度族 = (λ, 0, 2λ, 3λ)
num2, den2 = det0_num(A2, B2)
c2 = sp.Poly(num2, r_).all_coeffs()
print("  F2′: deg num =", sp.degree(num2, r_), " 係數個數 =", len(c2))
sol2 = sp.solve([sp.expand(c) for c in c2], [p1, p2, p3, p4], dict=True)
out74 = {"deg": int(sp.degree(num2, r_)), "n_coeffs": len(c2),
         "solutions": [{str(k): str(sp.simplify(v)) for k, v in x.items()} for x in sol2]}
scaling2 = len(sol2) > 0
for x in sol2:
    lam = x.get(p1, p1)
    if not (sp.simplify(x.get(p2, p2)) == 0
            and sp.simplify(x.get(p3, p3) - 2 * lam) == 0
            and sp.simplify(x.get(p4, p4) - 3 * lam) == 0):
        scaling2 = False
out74["scaling_only"] = bool(scaling2)
chk("Z74 精確消元（族 F2′，(1,3) 非對角 ＋ 獨立對角）：恆零解集是否【恰為】標度族 p2=0、(p1,p3,p4)=λ(1,2,3)",
    bool(scaling2), out74)

# ══ Z75 判詞 ═════════════════════════════════════════════════
verdict = ("T-M53-U（對稱判準）：det 之退化 ⟺ D = det[W;λ³;λ] = 0（因 V = κ(3λ³+2Sλ)，S 項與 λ 平行而消）"
           "⟹ 判準對【本徵值標號】不變，且為譜之對稱多項式 ⟹ 可以 e₁,e₂,e₃ 表達（消元可判）。"
           "非對角消元（兩族切片，各 4 參數，【皆容納】標度族 diag(λ,2λ,3λ)）：恆零解集【恰為】標度族。"
           "一般 12 參數之全域消元未跑（系統過大）；但判準已對稱化 ⟹ 屬【可判定】之代數問題，非概念缺口。")
chk("Z75 判詞：T-M53-U ＋ 兩個非對角族之精確消元結果", bool(ok72 and out73["scaling_only"] and out74["scaling_only"]),
    verdict)

npass = sum(1 for x in RESULTS if x["pass"])
print("RESULT %d/%d PASS" % (npass, len(RESULTS)))
os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
with open(os.path.join(HERE, "data", "18_r17_sym3_elimination.json"), "w") as fh:
    json.dump({"checks": RESULTS, "n_pass": npass, "n_total": len(RESULTS),
               "Z72": out72, "F1": out73, "F2": out74, "verdict": verdict}, fh, indent=1, ensure_ascii=False)
print("EXIT=0" if npass == len(RESULTS) else "EXIT=1")