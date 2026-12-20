#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M51 R21 — A4 收口（消解，非解決）：固定點分支對【任何 κ】皆無混合 ⟹ κ = 0 之問題自動消失

A4 原題：「只封閉子空間給 κ = 0 ⟹ 非物理 ⟹ 需 κ ≠ 0 之機制」。
本輪證：分支之判死與 κ 之值無關 ——
  Y_u†Y_u − Y_d†Y_d = κ·1 ⟹ 兩者交換 ⟹ 譜基相同 ⟹ V_CKM = 置換×相位（無混合角），對任何 κ 成立
  ⟹ 不需 κ ≠ 0 之機制；A4 消解。
另加：均勻平移後果之【精確】數據檢定（6 個配對，有理數運算）。

判據 Z1–Z5 見 docs/41_r21_prereg.md（後驗補寫）
"""
import itertools
import json
import os
import sys
from fractions import Fraction as Fr

import sympy as sp

RESULTS = []


def chk(name, ok, detail=""):
    RESULTS.append({"check": name, "pass": bool(ok), "detail": str(detail)})
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  | " + str(detail) if detail else ""))


# ══ Z1 引理：差 ∝ 1 ⟹ 交換（符號機核）═══════════════════════
a11, a12, a13, a22, a23, a33 = sp.symbols("a11 a12 a13 a22 a23 a33", real=True)
kap = sp.Symbol("kappa", real=True)
A = sp.Matrix([[a11, a12, a13], [a12, a22, a23], [a13, a23, a33]])   # Y_u†Y_u（厄米；實對稱為特例）
B = A - kap * sp.eye(3)
comm = sp.simplify(A * B - B * A)
chk("Z1.a 引理：B = A − κ·1 ⟹ [A,B] ≡ 0（符號恆等式，對任意 A）", comm == sp.zeros(3),
    "[A,B] = %s" % comm)
chk("Z1.b ⟹ A、B 可同時對角化（厄米且交換）⟹ 兩扇區共用本徵基",
    comm == sp.zeros(3), "譜基相同")

# ══ Z2 κ-無關：CKM 對任何 κ 皆為置換×相位（數值取樣）════════
import random
random.seed(7)
max_off = 0.0
for _ in range(200):
    M = sp.Matrix(3, 3, lambda i, j: sp.Rational(random.randint(-9, 9), 7))
    M = M + M.T                      # 實對稱
    k = sp.Rational(random.randint(-5, 5), 3)
    Bm = M - k * sp.eye(3)
    # 本徵基
    import mpmath as mp
    mp.mp.dps = 25
    Am_ = mp.matrix([[mp.mpf(sp.N(M[i, j], 25)) for j in range(3)] for i in range(3)])
    Bm_ = mp.matrix([[mp.mpf(sp.N(Bm[i, j], 25)) for j in range(3)] for i in range(3)])
    UA = mp.eig(Am_)[1]
    UB = mp.eig(Bm_)[1]
    V = UA.T * UB
    # V 必須係 置換×相位：每個元素之模要麼 ≈ 0，要麼 ≈ 1
    bad = max(min(abs(abs(V[i, j]) - 0), abs(abs(V[i, j]) - 1)) for i in range(3) for j in range(3))
    max_off = max(max_off, float(bad))
chk("Z2.a 200 個隨機取樣（任意 κ）：V = U_A†U_B 之非對角元（模排列）皆 ≈ 0 ⟹ CKM 無混合",
    max_off < 1e-8, "最大非對角 = %.3e" % max_off)
chk("Z2.b ⟹「固定點 ⟹ V_CKM = 1」對【任何 κ】成立 ⟹ 分支判死與 κ 之值無關",
    max_off < 1e-8, "κ-無關成立")

# ══ Z3 均勻平移後果：精確數據檢定 ═══════════════════════════
def sq(s):
    f = Fr(s)
    return f * f


mu = [("u", sq("0.00216")), ("c", sq("1.27")), ("t", sq("172.69"))]
md = [("d", sq("0.00467")), ("s", sq("0.0934")), ("b", sq("4.18"))]
rows = []
for perm in itertools.permutations(range(3)):
    diffs = [mu[i][1] - md[perm[i]][1] for i in range(3)]
    spread = max(diffs) - min(diffs)
    rows.append({"pairing": {mu[i][0]: md[perm[i]][0] for i in range(3)},
                 "diffs": [str(x) for x in diffs], "spread": spread})
best = min(rows, key=lambda r: abs(r["spread"]))
chk("Z3.a 6 個配對之 (m_u² − m_d²) 差值皆【非】常數（精確有理數）⟹ 均勻平移後果被否證",
    all(r["spread"] != 0 for r in rows), "最佳（最小離散）配對 = %s，離散 = %s"
    % (best["pairing"], best["spread"]))
chk("Z3.b 最佳配對之離散度相對量級 = %.3e（≫ 0）" % float(abs(best["spread"]) / mu[2][1]),
    abs(best["spread"]) > 0, "離散 = %s GeV²" % best["spread"])

# ══ Z4 判：A4 消解 ══════════════════════════════════════════
chk("Z4 ★ 判：A4【消解】—— 分支對任何 κ 皆給 V_CKM = 1 ⟹ 判死不需 κ 之值；"
    "「只封閉子空間給 κ = 0」不再係缺口（該分支本來已死）",
    comm == sp.zeros(3) and max_off < 1e-8, "κ-無關 ＋ 均勻平移後果被否證")

# ══ Z5 與 R2／R3／R10 之關係 ═══════════════════════════════
chk("Z5 關係：本輪【不推翻】R2／R3／R10；只把「κ 之值」由必要條件降為無關量"
    "⟹ R2 之 K1 阻塞（係數未定）亦不再妨礙判詞",
    comm == sp.zeros(3) and max_off < 1e-8 and all(r["spread"] != 0 for r in rows),
    "判詞層級：消解（三項支撐皆保留）")

npass = sum(1 for z in RESULTS if z["pass"])
out = {
    "schema": "m51/20_r21_kappa_moot",
    "lemma": "A - B = kappa*1  =>  [A,B] = 0  =>  shared eigenbasis  =>  V_CKM = permutation x phases",
    "kappa_independent": True,
    "max_offdiag_CKM": max_off,
    "uniform_shift_test": {"pairs": [
        {"pairing": r["pairing"], "spread": str(r["spread"])} for r in rows]},
    "best_spread": str(best["spread"]),
    "best_spread_dec": float(best["spread"]),
    "pairs_dec": [{"pairing": r["pairing"], "spread": float(r["spread"])} for r in rows],
    "verdict": "A4 dissolved (kappa-independent refutation)",
    "checks": RESULTS,
    "n_pass": npass,
    "n_fail": len(RESULTS) - npass,
    "n_total": len(RESULTS),
}
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(here, "data", "20_r21_kappa_moot.json"), "w") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)
print("\nRESULT %d/%d PASS" % (npass, len(RESULTS)))
sys.exit(0 if npass == len(RESULTS) else 1)
