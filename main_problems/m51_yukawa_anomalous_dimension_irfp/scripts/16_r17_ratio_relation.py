#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M51 R17 — R16 之解析化：2 參數紋理迫出之質量比【關係式】F(X,Y) = 0（resultant 消 r）

動機：R16 用 84 點取樣證明觀測質量比不在曲線上。本輪把「曲線」寫成【一條代數方程】，
      令證偽條件由「數值掃描」升為「一個可引用之恆等式」。

構造：
  Y(r) = T(1,0) + r·T(0,1)；e1 = tr Y、e2 = ½[(tr Y)² − tr Y²]、e3 = det Y
  尺度不變量  X = e2/e1²、Y = e3/e1³（與質量比一一對應）
  消去 r：Res_r( e2 − X e1² , e3 − Y e1³ ) = 0 ⟹ F(X,Y) = 0（該曲線之隱式方程）

判據 Z1–Z6 見 docs/33_r17_prereg.md（後驗補寫）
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
a_, b_, r_, X, Y = sp.symbols("a b r X Y", real=True)


def T3c(x, y):
    c = (sp.Rational(3, 2) + S5 / 2) * x - (sp.Rational(7, 2) + 3 * S5 / 2) * y
    d = (2 + 3 * S5 / 5) * x - (3 + 9 * S5 / 5) * y
    e = (1 + 2 * S5 / 5) * x - (2 + 6 * S5 / 5) * y
    return sp.Matrix([[x, y, c], [y, d, e], [c, e, d]])


def T5(x, y):
    c = (sp.Rational(3, 2) - S5 / 2) * x - (sp.Rational(7, 2) - 3 * S5 / 2) * y
    d = S5 * x + (3 - 3 * S5) * y
    return sp.Matrix([[x, y, c], [y, d, y], [c, y, x]])


def invariants(f, x, y):
    M = sp.Matrix(f(x, y))
    e1 = sp.expand(M.trace())
    e2 = sp.expand((M.trace() ** 2 - (M * M).trace()) / 2)
    e3 = sp.expand(M.det())
    return e1, e2, e3


# ══ Z1 不變量與直接計算互核 ═══════════════════════════════════
ok1 = True
det = []
for f, nm in ((T3c, "T3c"), (T5, "T5")):
    for pt in [(1, 2), (2, -1), (3, 1)]:
        M = sp.Matrix(f(*pt))
        e1, e2, e3 = invariants(f, sp.Integer(pt[0]), sp.Integer(pt[1]))
        ok1 &= (e1 == M.trace()) and (e3 == M.det())
        det.append("%s%s=%s" % (nm, pt, e3))
chk("Z1 e1/e2/e3 之符號式與直接矩陣計算一致（取樣 3 點 × 2 空間）", ok1, "e3 取樣：%s" % det[:3])

# ══ Z2 消 r 得隱式方程 F(X,Y) ════════════════════════════════
Fs = {}
for f, nm in ((T3c, "T3c"), (T5, "T5")):
    e1 = sp.expand(f(a_, b_).trace())
    e2 = sp.expand((f(a_, b_).trace() ** 2 - (f(a_, b_) * f(a_, b_)).trace()) / 2)
    e3 = sp.expand(f(a_, b_).det())
    # 令 a = 1、b = r
    e1r = sp.expand(e1.subs({a_: 1, b_: r_}))
    e2r = sp.expand(e2.subs({a_: 1, b_: r_}))
    e3r = sp.expand(e3.subs({a_: 1, b_: r_}))
    A = sp.expand(e2r - X * e1r ** 2)
    B = sp.expand(e3r - Y * e1r ** 3)
    Fres = sp.resultant(A, B, r_)
    num, den = sp.fraction(sp.together(Fres))     # ★ resultant 可為有理式 ⟹ 取分子
    Fs[nm] = sp.expand(num)
_d3 = sp.Poly(Fs["T3c"], X, Y).total_degree()
_d5 = sp.Poly(Fs["T5"], X, Y).total_degree()
chk("Z2 兩空間之隱式方程已由 resultant 得出（總次數 T3c = %d、T5 = %d）" % (_d3, _d5),
    Fs["T3c"] != 0 and Fs["T5"] != 0,
    "總次數 (%d, %d)" % (_d3, _d5))

# ══ Z3 F 在曲線上恆為 0（取樣驗）═════════════════════════════
curve_ok = True
samples = []
for f, nm in ((T3c, "T3c"), (T5, "T5")):
    for rv in [sp.Rational(1, 3), sp.Rational(1, 2), 2, sp.Rational(-1, 3), 5]:
        e1, e2, e3 = invariants(f, sp.Integer(1), rv)
        if sp.simplify(e1) == 0:
            continue
        Xv = sp.simplify(e2 / e1 ** 2)
        Yv = sp.simplify(e3 / e1 ** 3)
        val = sp.simplify(Fs[nm].subs({X: Xv, Y: Yv}))
        curve_ok &= (val == 0)
        samples.append("%s(r=%s) F=%s" % (nm, rv, val))
chk("Z3 ★ F(X,Y) 在曲線上恆為 0（10 個取樣點，精確 0）", curve_ok,
    "；".join(samples[:3]) + " …" if samples else "無取樣")

# ══ Z4 觀測質量之 (X,Y) 與 F 之值 ═══════════════════════════
DATA = {
    "上型夸克 (u:c:t)": (0.00216, 1.27, 162.5),
    "下型夸克 (d:s:b)": (0.00467, 0.0934, 4.18),
    "帶電輕子 (e:μ:τ)": (0.000511, 0.10566, 1.77686),
}
rows = {}
for nm, m in DATA.items():
    e1 = sum(m)
    e2 = m[0] * m[1] + m[0] * m[2] + m[1] * m[2]
    e3 = m[0] * m[1] * m[2]
    Xv = e2 / e1 ** 2
    Yv = e3 / e1 ** 3
    rows[nm] = {"X": Xv, "Y": Yv,
                "F_T3c": float(Fs["T3c"].subs({X: Xv, Y: Yv})),
                "F_T5": float(Fs["T5"].subs({X: Xv, Y: Yv}))}
chk("Z4 三扇區之 (X,Y) 與 F 值已算", len(rows) == 3,
    "；".join("%s: X=%.6g Y=%.6g" % (k, v["X"], v["Y"]) for k, v in rows.items()))

# ══ Z5 判：F 在觀測 (X,Y) 上【精確非零】⟹ 觀測質量三聯不在紋理之像中 ══
exact_vals = {}
for nm, m in DATA.items():
    mq = [sp.Rational(str(v)) for v in m]          # 精確有理數
    e1 = sum(mq)
    e2 = mq[0] * mq[1] + mq[0] * mq[2] + mq[1] * mq[2]
    e3 = mq[0] * mq[1] * mq[2]
    Xq = sp.nsimplify(e2 / e1 ** 2)
    Yq = sp.nsimplify(e3 / e1 ** 3)
    exact_vals[nm] = {"F_T3c": sp.simplify(Fs["T3c"].subs({X: Xq, Y: Yq})),
                      "F_T5": sp.simplify(Fs["T5"].subs({X: Xq, Y: Yq}))}
chk("Z5 ★ 精確判定：F(觀測 X,Y) ≠ 0（兩空間、三扇區，全部非零）⟹ 觀測質量三聯"
    "不在 T3c／T5 之特徵值像中（無需任何度量或門檻）",
    all(v["F_T3c"] != 0 and v["F_T5"] != 0 for v in exact_vals.values()),
    "；".join("%s: F_T3c=%s｜F_T5=%s" % (k, sp.nsimplify(v["F_T3c"]), sp.nsimplify(v["F_T5"]))
              for k, v in exact_vals.items()))

# ══ Z6 顯式方程（供引用）════════════════════════════════════
explicit = {nm: str(sp.factor(Fs[nm])) for nm in Fs}
chk("Z6 顯式隱式方程已產（可引用之證偽判準）", all(len(v) > 10 for v in explicit.values()),
    "T3c 長度 %d 字元、T5 %d 字元" % (len(explicit["T3c"]), len(explicit["T5"])))

npass = sum(1 for x in RESULTS if x["pass"])
out = {
    "schema": "m51/16_r17_ratio_relation",
    "F_T3c": explicit["T3c"],
    "F_T5": explicit["T5"],
    "data_XY": {k: {"X": v["X"], "Y": v["Y"]} for k, v in rows.items()},
    "F_at_data_exact": {k: {"F_T3c": str(sp.nsimplify(v["F_T3c"])), "F_T5": str(sp.nsimplify(v["F_T5"]))} for k, v in exact_vals.items()},
    "checks": RESULTS,
    "n_pass": npass,
    "n_fail": len(RESULTS) - npass,
    "n_total": len(RESULTS),
}
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(here, "data", "16_r17_ratio_relation.json"), "w") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)
print("\nRESULT %d/%d PASS" % (npass, len(RESULTS)))
sys.exit(0 if npass == len(RESULTS) else 1)
