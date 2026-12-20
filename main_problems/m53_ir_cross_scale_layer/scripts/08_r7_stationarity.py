#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M53 R7 — XC1 之機制：r ∈ {1/3, 1/√5} 係譜映射 (X,Y) 之【駐點】（精確符號證明）
判據（跑前凍結）：Z30 X'(r*)=Y'(r*)=0 精確；Z31 二階非退化（X''≠0）⟹ 譜像在該處有駐點而非平線
理由：R6 測得 det ∝ H²（5e−12／5e−16／5e−19 對 H = 1e−4／1e−6／1e−8，比值恰 1e4）
      ⟹ X_r = O(H²) ⟹ X'(r*) = 0；本輪以 sympy 精確證之（t = 0 之族本身，無需 ODE）。
用法：/usr/bin/python3 -u scripts/08_r7_stationarity.py
"""
import json
import os

import sympy as sp

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = []
S5 = sp.sqrt(5)
r_ = sp.symbols("r", real=True)


def chk(name, ok, detail=None):
    RESULTS.append({"check": name, "pass": bool(ok), "detail": str(detail) if detail is not None else ""})
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  | " + str(detail) if detail is not None else ""))


def T3c(a, b):
    c = (sp.Rational(3, 2) + S5 / 2) * a - (sp.Rational(7, 2) + 3 * S5 / 2) * b
    d = (2 + 3 * S5 / 5) * a - (3 + 9 * S5 / 5) * b
    e = (1 + 2 * S5 / 5) * a - (2 + 6 * S5 / 5) * b
    return sp.Matrix([[a, b, c], [b, d, e], [c, e, d]])


def T5(a, b):
    c = (sp.Rational(3, 2) - S5 / 2) * a - (sp.Rational(7, 2) - 3 * S5 / 2) * b
    d = S5 * a + (3 - 3 * S5) * b
    return sp.Matrix([[a, b, c], [b, d, b], [c, b, a]])


def XY(f, rv):
    M = f(sp.Integer(1), rv)
    e1 = sp.expand(M.trace())
    e2 = sp.expand((M.trace() ** 2 - (M * M).trace()) / 2)
    e3 = sp.expand(M.det())
    return sp.simplify(e2 / e1 ** 2), sp.simplify(e3 / e1 ** 3)


# ══ Z30 駐點：X'(r*) = Y'(r*) = 0（精確）═══════════════════════════
CAND = {"T3c": [sp.Rational(1, 3), 1 / S5],           # R12/R13 之退化方向
        "T5": [sp.Rational(1, 3), -(2 + S5)]}
out = {}
ok30 = True
for nm, f in (("T3c", T3c), ("T5", T5)):
    X, Y = XY(f, r_)
    dX, dY = sp.simplify(sp.diff(X, r_)), sp.simplify(sp.diff(Y, r_))
    rows = []
    for rv in CAND[nm]:
        vx = sp.simplify(dX.subs(r_, rv))
        vy = sp.simplify(dY.subs(r_, rv))
        rows.append({"r*": str(sp.nsimplify(rv)), "X'": str(vx), "Y'": str(vy),
                     "zero": (vx == 0 and vy == 0)})
        ok30 &= (vx == 0 and vy == 0)
    out[nm] = rows
chk("Z30 精確：X'(r*) = Y'(r*) = 0 於 R12/R13 之全部退化方向（兩族）", bool(ok30), out)

# ══ Z31 二階非退化：X''(r*) ≠ 0 ⟹ 譜像非「平線」════════════════════
out31 = {}
ok31 = True
for nm, f in (("T3c", T3c), ("T5", T5)):
    X, Y = XY(f, r_)
    d2X, d2Y = sp.simplify(sp.diff(X, r_, 2)), sp.simplify(sp.diff(Y, r_, 2))
    rows = []
    for rv in CAND[nm]:
        a = sp.simplify(d2X.subs(r_, rv))
        b = sp.simplify(d2Y.subs(r_, rv))
        rows.append({"r*": str(sp.nsimplify(rv)), "X''": str(a), "Y''": str(b),
                     "nonzero": (a != 0 or b != 0)})
        ok31 &= (a != 0 or b != 0)
    out31[nm] = rows
chk("Z31 二階非退化：X''(r*) 或 Y''(r*) ≠ 0 ⟹ 退化方向為【譜像之駐點】（譜像仍在動，只是速度為 0）",
    bool(ok31), out31)

npass = sum(1 for r in RESULTS if r["pass"])
print("RESULT %d/%d PASS" % (npass, len(RESULTS)))
os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
with open(os.path.join(HERE, "data", "08_r7_stationarity.json"), "w") as fh:
    json.dump({"checks": RESULTS, "n_pass": npass, "n_total": len(RESULTS),
               "first_order": out, "second_order": out31}, fh, indent=1, ensure_ascii=False)
print("EXIT=0" if npass == len(RESULTS) else "EXIT=1")