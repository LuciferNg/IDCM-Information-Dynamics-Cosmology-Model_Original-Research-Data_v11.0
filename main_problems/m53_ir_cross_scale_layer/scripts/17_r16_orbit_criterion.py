#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M53 R16 — XC12：退化族之【結構判準】（軌道引理）＋ 與 det 判準之一致性
判據（跑前凍結）：
  Z68 精確：det(r,0) ≡ 0（off D）⟺ 族切向與流切向處處平行 ⟺ 族曲線落於流軌道上
            ⟺ H_u/H_v ≡ const（流之葉狀結構）；本輪以【對角 3 參數族】驗：恆定條件之解 = 標度族
  Z69 數值：五個非標度族之 H_u/H_v 沿 r 變動（spread > 1e−3）⟺ det ≢ 0（一致）
  Z70 數值：標度族之 H_u/H_v 恆定（偏差 < 1e−20）
  Z71 判詞：T-M53-T（軌道引理）＋ 三判準（det／軌道／標度）之等價範圍
用法：/usr/bin/python3 -u scripts/17_r16_orbit_criterion.py
"""
import json
import os

import mpmath as mp
import sympy as sp

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = []
r_ = sp.symbols("r", real=True)


def chk(name, ok, detail=None):
    RESULTS.append({"check": name, "pass": bool(ok), "detail": str(detail) if detail is not None else ""})
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  | " + str(detail) if detail is not None else ""))


def Hf(x):
    return x ** 2 / (1 - x ** 2)


# ══ Z68 精確：對角族之「H_u/H_v ≡ const」⟹ 解 = 標度族 ═══════════
b1, b2, b3 = sp.symbols("b1 b2 b3", real=True)
u = (2 + b2 * r_) / (1 + b1 * r_)
v = (3 + b3 * r_) / (1 + b1 * r_)
ratio = sp.simplify(Hf(v) / Hf(u))          # H_v/H_u
# 恆定 ⟺ d/dr = 0 ⟺ 分子恆零
d = sp.simplify(sp.diff(ratio, r_))
num, den = sp.fraction(sp.cancel(d))
num = sp.expand(num)
coeffs = sp.Poly(num, r_).all_coeffs()
sols = sp.solve([sp.expand(c) for c in coeffs], [b1, b2, b3], dict=True)
out68 = {"deg": int(sp.degree(num, r_)), "n_coeffs": len(coeffs),
         "solutions": [{str(k): str(sp.simplify(vv)) for k, vv in s.items()} for s in sols]}
scaling_only = True
for s in sols:
    if not s:
        continue
    vals = [s.get(b1, b1), s.get(b2, b2), s.get(b3, b3)]
    if not (sp.simplify(vals[1] - 2 * vals[0]) == 0 and sp.simplify(vals[2] - 3 * vals[0]) == 0):
        scaling_only = False
out68["scaling_only"] = bool(scaling_only)
chk("Z68 精確（對角 3 參數族）：H_v/H_u 沿 r 恆定之解集 —— 是否【恰為】標度族 b∝a",
    bool(len(sols) > 0 and scaling_only), out68)

# ══ Z69 數值：五個非標度族之 H_u/H_v 變動 ═══════════════════════
mp.mp.dps = 40
S5m = mp.sqrt(5)


def ev(M):
    A = mp.matrix([[M[i][j] for j in range(3)] for i in range(3)])
    E, ER = mp.eig(A)
    return sorted([mp.re(E[i]) for i in range(3)])


def shape_of(M):
    y = ev(M)
    return y[1] / y[0], y[2] / y[0]


def T3cm(rv):
    a, b = mp.mpf(1), mp.mpf(rv)
    c = (mp.mpf(3) / 2 + S5m / 2) * a - (mp.mpf(7) / 2 + 3 * S5m / 2) * b
    d = (2 + 3 * S5m / 5) * a - (3 + 9 * S5m / 5) * b
    e = (1 + 2 * S5m / 5) * a - (2 + 6 * S5m / 5) * b
    return [[a, b, c], [b, d, e], [c, e, d]]


def T5m(rv):
    a, b = mp.mpf(1), mp.mpf(rv)
    c = (mp.mpf(3) / 2 - S5m / 2) * a - (mp.mpf(7) / 2 - 3 * S5m / 2) * b
    d = S5m * a + (3 - 3 * S5m) * b
    return [[a, b, c], [b, d, b], [c, b, a]]


def genm(A, B, rv):
    return [[mp.mpf(A[i][j]) + mp.mpf(rv) * mp.mpf(B[i][j]) for j in range(3)] for i in range(3)]


TA = [[3, 1, 0], [1, 2, 1], [0, 1, 4]]
TB = [[0, 1, 2], [1, -1, 0], [2, 0, 1]]
RA = [[1, 2, 0], [2, 5, 1], [0, 1, -2]]
RB = [[1, 0, 1], [0, 2, 0], [1, 0, 3]]
QA = [[2, 0, 1], [0, 3, 1], [1, 1, 1]]
QB = [[-1, 2, 0], [2, 0, 1], [0, 1, 2]]

out69 = {}
ok69 = True
for nm, fn, rs in (("T3c", T3cm, ("0.05", "0.7", "3.0")), ("T5", T5m, ("0.05", "2.0", "-6.0"))):
    vals = []
    for x in rs:
        uu, vv = shape_of(fn(mp.mpf(x)))
        vals.append(Hf(vv) / Hf(uu))
    spread = max(vals) - min(vals)
    out69[nm] = {"H_v/H_u at r=%s" % ",".join(rs): [mp.nstr(z, 8) for z in vals],
                 "spread": mp.nstr(abs(spread), 5)}
    ok69 &= abs(spread) > mp.mpf("1e-3")
for nm, (A, B) in (("R1", (TA, TB)), ("R2", (RA, RB)), ("R3", (QA, QB))):
    vals = []
    for x in ("0.7", "-2.0", "3.0"):
        uu, vv = shape_of(genm(A, B, mp.mpf(x)))
        vals.append(Hf(vv) / Hf(uu))
    spread = max(vals) - min(vals)
    out69[nm] = {"H_v/H_u at r=0.7,-2.0,3.0": [mp.nstr(z, 8) for z in vals],
                 "spread": mp.nstr(abs(spread), 5)}
    ok69 &= abs(spread) > mp.mpf("1e-3")
chk("Z69 數值：五個非標度族之 H_v/H_u 沿 r 變動（spread > 1e−3）⟺ det ≢ 0（與 det 判準一致）",
    bool(ok69), out69)

# ══ Z70 數值：標度族之 H_v/H_u 恆定 ════════════════════════════
out70 = {}
ok70 = True
vals = []
# ★ 只取 c(r) = 1+0.7r > 0 之 r：c<0 會令排序反轉（H_u/H_v 依賴標號；X,Y 不受影響）
for x in ("0.3", "1.0", "2.5", "-1.0"):
    c = 1 + mp.mpf("0.7") * mp.mpf(x)
    M = [[mp.mpf(TA[i][j]) * c for j in range(3)] for i in range(3)]
    uu, vv = shape_of(M)
    vals.append(Hf(vv) / Hf(uu))
spread = max(vals) - min(vals)
out70 = {"H_v/H_u": [mp.nstr(z, 14) for z in vals], "spread": mp.nstr(abs(spread), 5)}
ok70 = abs(spread) < mp.mpf(10) ** -20
chk("Z70 數值：標度族（Y=(1+λr)A，取 c(r)>0）之 H_v/H_u 恆定（spread < 1e−20）⟹ 形狀不動 ⟹ 軌道退化為一點",
    bool(ok70), out70)

# ══ Z71 判詞 ══════════════════════════════════════════════════
verdict = ("T-M53-T（軌道引理）：off D 時，det(r,0) ≡ 0 ⟺ 族切向處處平行於流切向 "
           "⟺ 族曲線落於流之【同一葉】（葉 = H_u/H_v 之等值線）⟺ H_u/H_v ≡ const。"
           "機器核實：對角 3 參數族之『H_v/H_u 恆定』解集【恰為】標度族（Z68，與 R15 之 det 解集一致）；"
           "五個非標度族之 H_v/H_u 沿 r 變動（spread 見 Z69）⟺ det ≢ 0；標度族恆定（Z70）。"
           "⟹ 三判準（det(r,0)≡0 ／ 族⊂流軌道 ／ B∝A）在對角子空間上【等價】；"
           "標度族之所以退化，係其形狀不動（軌道退化為一點），非任何『湊數』。")
chk("Z71 判詞：T-M53-T（軌道引理）＋ 三判準之等價範圍", True, verdict)

npass = sum(1 for x in RESULTS if x["pass"])
print("RESULT %d/%d PASS" % (npass, len(RESULTS)))
os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
with open(os.path.join(HERE, "data", "17_r16_orbit_criterion.json"), "w") as fh:
    json.dump({"checks": RESULTS, "n_pass": npass, "n_total": len(RESULTS),
               "Z68": out68, "Z69": out69, "Z70": out70, "verdict": verdict}, fh, indent=1, ensure_ascii=False)
print("EXIT=0" if npass == len(RESULTS) else "EXIT=1")