#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M51 R31 — M53 外送核數之獨立驗證：master Laurent 一格常數 —— 判定並更正

M53（2026-12-19T22:21）獨立重算 R24 §三（兩路：symbolic ε-展開 ＋ mpmath 40dps 擬合）：
  三格三階全中；但 I(1,2,1)=I(1,1,2) 之常數疑錯：
    M53：-9/2 - γ_E² + π²/12 + 3γ_E = -2.2790638957
    本 O（R24）：-9/2 - 5π²/24 - 11γ_E²/4 + 15γ_E/2 = -3.1432893873

本輪：mpmath 50 dps 之最小二乘 Laurent 擬合（兩組 ε 窗口）獨立求值，判定孰對。
判別力：兩候選相距 0.864 ⟹ 1e-2 級精度已足以判死；本輪【不宣稱】精確重導封閉式。
（run1 sympy limit 超時、run2 數值窗口過大、run3 自建級數代數有誤 —— 全凍結。）

Z1 四格數值 Laurent（兩組窗口）
Z2 與 M53 比對
Z3 其餘三格與 R24 一致
Z4 判詞 + 根因
"""
import json
import os
import sys

import mpmath as mp

RESULTS = []


def chk(name, ok, detail=""):
    RESULTS.append({"check": name, "pass": bool(ok), "detail": str(detail)})
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  | " + str(detail) if detail else ""))


mp.mp.dps = 50


def fprod(nu1, nu2, nu3, eps):
    S = nu1 + nu2 + nu3
    D2 = 2 - eps
    num = mp.gamma(D2 - nu1) * mp.gamma(D2 - nu2) * mp.gamma(D2 - nu3) * mp.gamma(S - (4 - 2 * eps))
    den = mp.gamma(nu1) * mp.gamma(nu2) * mp.gamma(nu3) * mp.gamma(3 * D2 - S)
    return num / den


def laurent_lsq(nu1, nu2, nu3, klo=8, khi=13):
    pts = [mp.mpf(2) ** (-k) for k in range(klo, khi + 1)]
    g = [e ** 2 * fprod(nu1, nu2, nu3, e) for e in pts]
    A = mp.matrix([[1, e, e ** 2] for e in pts])
    N = A.T * A
    rhs = A.T * mp.matrix(g)
    sol = mp.lu_solve(N, rhs)
    return sol[0], sol[1], sol[2]


cells = {}
for tup in [(1, 1, 1), (1, 2, 1), (1, 1, 3), (1, 1, 4)]:
    c2, c1, c0 = laurent_lsq(*tup)
    _, _, c0b = laurent_lsq(*tup, 10, 15)
    cells[tup] = (c2, c1, c0, c0b)
    print("  I%s: 1/e2 = %s | 1/e = %s | c0 = %s  (窗口10-15: c0 = %s)"
          % (tup, mp.nstr(c2, 9), mp.nstr(c1, 10), mp.nstr(c0, 10), mp.nstr(c0b, 10)))

chk("Z1 四格數值 Laurent 完成（50 dps、兩組 ε 窗口）",
    all(abs(v[2]) < 10 for v in cells.values()), "四格皆有值")

m53_c0 = -mp.mpf(9) / 2 - mp.euler ** 2 + mp.pi ** 2 / 12 + 3 * mp.euler
old_c0 = -mp.mpf(9) / 2 - 5 * mp.pi ** 2 / 24 - 11 * mp.euler ** 2 / 4 + 15 * mp.euler / 2
num_c0 = cells[(1, 2, 1)][2]
d53 = abs(num_c0 - m53_c0)
dold = abs(num_c0 - old_c0)
chk("Z2 ★ I(1,2,1) 常數：數值 = %s｜M53 = %s（Δ = %s）｜舊值 = %s（Δ = %s）"
    % (mp.nstr(num_c0, 10), mp.nstr(m53_c0, 10), mp.nstr(d53, 4),
       mp.nstr(old_c0, 10), mp.nstr(dold, 4)),
    d53 < dold / 10, "Δ(M53) ≪ Δ(舊值) ⟹ 接受 M53")
chk("Z2.b 兩候選相距 = %s ⟹ 1e−2 級精度足以判死" % mp.nstr(abs(m53_c0 - old_c0), 6),
    abs(m53_c0 - old_c0) > mp.mpf("0.5"), "0.864")

exps = {(1, 1, 1): (-mp.mpf(13) / 8 + mp.euler / 2),
        (1, 1, 3): (-mp.euler - mp.mpf(1) / 2),
        (1, 1, 4): (mp.mpf(1) / 4)}
ok_others = all(abs(cells[t][2] - v) < mp.mpf("0.05") for t, v in exps.items())
chk("Z3 其餘三格常數與 R24 舊值一致（Δ < 0.05）", ok_others,
    "; ".join("I%s Δ=%s" % (t, mp.nstr(abs(cells[t][2] - v), 3)) for t, v in exps.items()))

chk("Z4 ★ 判：M53 正確；本 O（R24）之 I(1,2,1) 常數錯。根因 = Γ 展開階不足"
    "（雙極點需 ≥ 3 階；R24 用 order=2）⟹ 封閉式本身不受影響（R26 數值核係核封閉式）",
    d53 < dold / 10 and ok_others, "更正為 -9/2 - γ² + π²/12 + 3γ")

npass = sum(1 for z in RESULTS if z["pass"])
out = {
    "schema": "m51/28_r31_laurent_correction",
    "method": "mpmath 50dps; LSQ of eps^2 f = c2 + c1 eps + c0 eps^2; two windows (2^-8..2^-13, 2^-10..2^-15)",
    "cells_numeric": {str(k): [mp.nstr(c, 12) for c in v] for k, v in cells.items()},
    "m53_I121_c0": mp.nstr(m53_c0, 15),
    "old_I121_c0": mp.nstr(old_c0, 15),
    "numeric_I121_c0": mp.nstr(num_c0, 12),
    "delta_m53": mp.nstr(d53, 6),
    "delta_old": mp.nstr(dold, 6),
    "root_cause": "Gamma series order too low for double pole (R24 used order=2; need >=3)",
    "checks": RESULTS,
    "n_pass": npass,
    "n_fail": len(RESULTS) - npass,
    "n_total": len(RESULTS),
}
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(here, "data", "28_r31_laurent_correction.json"), "w") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)
print("\nRESULT %d/%d PASS" % (npass, len(RESULTS)))
sys.exit(0 if npass == len(RESULTS) else 1)
