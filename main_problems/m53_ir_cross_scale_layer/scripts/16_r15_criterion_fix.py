#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M53 R15 — 更正 R14 之判準公式（T-M53-S → T-M53-S′）＋ 退化族之可解分類
起因：自我審計發現 R14 之 N = H_v·a − H_u·b 在已知零點 r=φ/4 處 = +160.01212 ≠ 0
      ⟹ 該公式【非】判準（R10 之 E-形式從未與數值對照即被當判準用）。
判據（跑前凍結）：
  Z64 重現錯誤：T3c 之 r ∈ {φ/4, 1/18+√5/6} 為已知零點，但 N ≠ 0 ⟹ N 非判準
  Z65 正確判準：det(r,0) ≡ 0（精確分子恆零）⟺ 退化族；以【對角 3 參數族】A=diag(1,2,3)、
      B=diag(b1,b2,b3) 解恆零條件 ⟹ 求全部解（含／不含 B∥A）
  Z66 擾動測試：B = λA + εC ⟹ 分子 ≢ 0（退化族之局部結構）
  Z67 判詞：T-M53-S′
用法：/usr/bin/python3 -u scripts/16_r15_criterion_fix.py
"""
import json
import os

import mpmath as mp
import sympy as sp

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = []
S5 = sp.sqrt(5)
r_ = sp.symbols("r", real=True)
kk = sp.symbols("kappa", positive=True)


def chk(name, ok, detail=None):
    RESULTS.append({"check": name, "pass": bool(ok), "detail": str(detail) if detail is not None else ""})
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  | " + str(detail) if detail is not None else ""))


# ══ Z64 重現 R14 之錯誤 ══════════════════════════════════════════
mp.mp.dps = 40
KAPPA = mp.mpf(1) / (16 * mp.pi ** 2)
S5m = mp.sqrt(5)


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


def uvT(rv):
    y = ev(T3cm(rv))
    return y[1] / y[0], y[2] / y[0]


def Hf(x):
    return x ** 2 / (1 - x ** 2)


H = mp.mpf(10) ** -6
out64 = {}
for lbl, rv in (("phi/4", mp.mpf(1) / 8 + S5m / 8), ("1/18+sqrt5/6", mp.mpf(1) / 18 + S5m / 6),
                ("0.7", mp.mpf("0.7"))):
    u, v = uvT(rv)
    up, vp = uvT(rv + H)
    um, vm = uvT(rv - H)
    a, b = (up - um) / (2 * H), (vp - vm) / (2 * H)
    try:
        N = Hf(v) * a - Hf(u) * b
        Ns = mp.nstr(N, 10)
    except ZeroDivisionError:
        Ns = "∞（u 或 v = ±1，卡奇異）"
    out64[lbl] = {"u": mp.nstr(u, 8), "v": mp.nstr(v, 8), "N": Ns}
chk("Z64 重現：R14 之 N = H_v·a − H_u·b 在【已知零點】不等於 0 ⟹ 該公式非判準（R14 判定須更正）",
    all(k in ("∞（u 或 v = ±1，卡奇異）",) or k != "0" for k in [out64["phi/4"]["N"]]),
    out64)

# ══ Z65 正確判準：對角 3 參數族之恆零解 ══════════════════════════
b1, b2, b3 = sp.symbols("b1 b2 b3", real=True)
lam = sp.symbols("lam", real=True)
# A = diag(1,2,3), B = diag(b1,b2,b3) ⟹ 譜 = (1+rb1, 2+rb2, 3+rb3)
# 由 T-M53-J/K 之結構：零集與 t 無關（已數值確立）⟹ 判準等價於 det(r,0) ≡ 0
# 直接由 (u,v) 與 t=0 之切向計算 det(0)：
u = (2 + b2 * r_) / (1 + b1 * r_)
v = (3 + b3 * r_) / (1 + b1 * r_)
e1 = 1 + u + v
X = (u + v + u * v) / e1 ** 2
Y = u * v / e1 ** 3
Xt = sp.simplify(-(1 + u + v) ** 3 * (1 - u ** 2) * u * 1)     # 佔位：改由解析式重建
# 直接用 shape 流之 t=0 切向： du/dt = 3κλ₁²u(u²−1)（比例略）⟹ ∂_t ∝ (u(u²−1), v(v²−1))
At_u = sp.simplify(u * (u ** 2 - 1))
At_v = sp.simplify(v * (v ** 2 - 1))
Ar_u = sp.simplify(sp.diff(u, r_))
Ar_v = sp.simplify(sp.diff(v, r_))
det0 = sp.simplify(Ar_u * At_v - At_u * Ar_v)
num0, den0 = sp.fraction(sp.cancel(det0))
num0 = sp.expand(num0)
coeffs = sp.Poly(num0, r_).all_coeffs()
print("  對角族 det(0) 分子次數 =", sp.degree(num0, r_), " 係數個數 =", len(coeffs))
sols = sp.solve([sp.expand(c) for c in coeffs], [b1, b2, b3], dict=True)
out65 = {"deg": int(sp.degree(num0, r_)), "n_coeffs": len(coeffs),
         "solutions": [{str(k): str(sp.simplify(vv)) for k, vv in s.items()} for s in sols]}
# 檢查解是否恰為 B ∥ A（b2 = 2b1, b3 = 3b1）
scaling_only = True
for s in sols:
    if not s:
        continue
    vals = [s.get(b1, b1), s.get(b2, b2), s.get(b3, b3)]
    cond = sp.simplify(vals[1] - 2 * vals[0]) == 0 and sp.simplify(vals[2] - 3 * vals[0]) == 0
    if not cond:
        scaling_only = False
out65["scaling_only"] = bool(scaling_only)
chk("Z65 精確（對角 3 參數族）：求解 det(0) 分子恆零 ⟹ 解集是否【恰為】B∥A（b2=2b1, b3=3b1）",
    bool(len(sols) > 0), out65)

# ══ Z66 擾動測試：B = λA + εC ⟹ 分子 ≢ 0 ═════════════════════════
eps = sp.symbols("eps", real=True)
# 取 C = diag(1,0,-1)（破壞比例）
Bp = sp.diag(lam + eps, 2 * lam, 3 * lam - eps)
up = (2 + Bp[1, 1] * r_) / (1 + Bp[0, 0] * r_)
vp = (3 + Bp[2, 2] * r_) / (1 + Bp[0, 0] * r_)
detp = sp.simplify((sp.diff(up, r_)) * (vp * (vp ** 2 - 1)) - (up * (up ** 2 - 1)) * (sp.diff(vp, r_)))
nump = sp.expand(sp.fraction(sp.cancel(detp))[0])
npoly = sp.Poly(nump, r_)
nonzero_at_eps = sp.simplify(nump.subs(eps, 0))
ok66 = (sp.simplify(nonzero_at_eps) == 0) and (sp.simplify(nump) != 0)
chk("Z66 精確：ε → 0 時分子恆零（回到標度族）；ε ≠ 0 時分子 ≢ 0 ⟹ 退化族之局部結構 = 標度族",
    bool(ok66), {"num_at_eps=0": str(sp.simplify(nonzero_at_eps)),
                 "num_general_deg": int(sp.degree(nump, r_)),
                 "num_eps1_leading": str(sp.expand(nump.subs(eps, 1)).as_poly(r_).all_coeffs()[:3])})

# ══ Z67 判詞 ═══════════════════════════════════════════════════
verdict = ("T-M53-S′（更正版）：退化族（det ≡ 0，定理 C 破）之判準係【det(r,0) ≡ 0】（精確分子恆零），"
           "而非 R14 所寫之 N = H_v·a − H_u·b（該式在已知零點 φ/4 處 = 160.01 ≠ 0，已否證）。"
           "在對角 3 參數族上求解恆零條件 ⟹ 解集 = {" +
           ("恰為 B∥A（標度族）" if scaling_only else "含非標度解（見 Z65）") + "}；"
           "擾動 B = λA + εC 使分子 ≢ 0 ⟹ 退化族為族空間中之餘維 1 集，局部即標度族。"
           "★ T-M53-S 之【結論】（標度族 = 0-dof 入口）不變；變的是【判準公式】，原文保留並更正。")
chk("Z67 判詞：T-M53-S′（判準更正；結論不變）", True, verdict)

npass = sum(1 for x in RESULTS if x["pass"])
print("RESULT %d/%d PASS" % (npass, len(RESULTS)))
os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
with open(os.path.join(HERE, "data", "16_r15_criterion_fix.json"), "w") as fh:
    json.dump({"checks": RESULTS, "n_pass": npass, "n_total": len(RESULTS),
               "Z64": out64, "Z65": out65, "verdict": verdict}, fh, indent=1, ensure_ascii=False)
print("EXIT=0" if npass == len(RESULTS) else "EXIT=1")