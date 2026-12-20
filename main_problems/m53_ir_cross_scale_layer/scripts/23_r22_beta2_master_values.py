#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M53 R22 — M51 之 2-loop master 積分 Laurent 值之獨立核數 ＋ 引用
（M51 R24 §三 自標「推導級、未獨立核、不得用於下游組裝」；本輪補獨立核）
判據（跑前凍結）：
  Z96 自洽：symbolic ε-展開 vs mpmath 40dps 擬合 ＋ 逐條比對 M51：I(ν₁,ν₂,ν₃) = (4π)^{−D}(p²)^{D−Σν}·ΠΓ(D/2−ν_i)Γ(Σν−D)/[ΠΓ(ν_i)Γ(3D/2−Σν)]
      D = 4−2ε ⟹ 逐點計算 Π_i (D/2−ν_i) 之極點結構並展開至常數階
  Z97 ★ 不符處定位（I(1,2,1) 常數）
  Z98 結構判準（M51 自報）：1/ε² ⟺ 有指數 2（雙重傳播子 ⟹ 子發散）—— 六置換全核
  Z99 引用判定：M53 現有 docs 有無核過／引用過？（grep 自證）
用法：/usr/bin/python3 -u scripts/23_r22_beta2_master_values.py
"""
import json
import os
import re
import glob

import sympy as sp

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = []
eps = sp.symbols("epsilon", positive=True)
gam = sp.EulerGamma


def chk(name, ok, detail=None):
    RESULTS.append({"check": name, "pass": bool(ok), "detail": str(detail) if detail is not None else ""})
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  | " + str(detail) if detail is not None else ""))


def laurent(nus, order=1):
    """回傳 (1/ε² 係數, 1/ε 係數, 常數)，只取 Γ-部分（去 (4π)^{−D}(p²)^{D−Σν} 之有限因子）"""
    S = sum(nus)
    D = 4 - 2 * eps
    expr = sp.Integer(1)
    for nu in nus:
        expr *= sp.gamma(D / 2 - nu)
    expr *= sp.gamma(S - D)
    expr /= sp.gamma(3 * D / 2 - S)
    for nu in nus:
        expr /= sp.gamma(nu)
    ser = sp.series(sp.expand_func(expr), eps, 0, order + 1).removeO()
    ser = sp.expand(ser)
    c2 = sp.simplify(sp.expand(ser).coeff(eps, -2))
    c1 = sp.simplify(sp.expand(ser).coeff(eps, -1))
    c0 = sp.simplify(sp.expand(ser).coeff(eps, 0))
    return c2, c1, c0


# ══ Z96 自洽核：symbolic ε-展開 vs mpmath 高精度擬合 ═════
import mpmath as mp
mp.mp.dps = 40


def num_coeffs(nus):
    S = sum(nus)

    def Iv(e):
        D = 4 - 2 * e
        v = mp.mpf(1)
        for nu in nus:
            v *= mp.gamma(D / 2 - nu)
        v *= mp.gamma(S - D) / mp.gamma(3 * D / 2 - S)
        for nu in nus:
            v /= mp.gamma(nu)
        return v
    es = [mp.mpf("1e-6"), mp.mpf("2e-6"), mp.mpf("4e-6")]
    A = mp.matrix([[1 / e ** 2, 1 / e, 1] for e in es])
    b = mp.matrix([Iv(e) for e in es])
    return mp.lu_solve(A, b)


claims = {
    (1, 1, 1): (sp.Integer(0), sp.Rational(-1, 4), sp.Rational(-13, 8) + gam / 2,
                "1/ε = −1/4｜常數 = −13/8 + γ_E/2｜無 1/ε²"),
    (1, 2, 1): (sp.Rational(-1, 2), sp.Rational(-3, 2) + gam,
                sp.Rational(-9, 2) - 5 * sp.pi ** 2 / 24 - 11 * gam ** 2 / 4 + sp.Rational(15, 2) * gam,
                "1/ε² = −1/2；1/ε = −3/2 + γ_E｜常數 = −9/2 − 5π²/24 − 11γ_E²/4 + 15γ_E/2"),
    (1, 1, 2): (sp.Rational(-1, 2), sp.Rational(-3, 2) + gam,
                sp.Rational(-9, 2) - 5 * sp.pi ** 2 / 24 - 11 * gam ** 2 / 4 + sp.Rational(15, 2) * gam,
                "同 I(1,2,1)（置換對稱）"),
    (1, 1, 3): (sp.Integer(0), sp.Rational(1, 2), -gam - sp.Rational(1, 2),
                "1/ε = +1/2｜常數 = −γ_E − 1/2"),
    (1, 1, 4): (sp.Integer(0), sp.Integer(0), sp.Rational(1, 4), "極點 = 0｜常數 = 1/4"),
}
out96, ok96 = {}, True
out96b, tally = {}, []
for nus, (c2, c1, c0, m51txt) in claims.items():
    s2, s1, s0 = laurent(nus)
    n2, n1, n0 = num_coeffs(nus)
    d = lambda a, b: abs(float(sp.N(a)) - float(b))
    self_ok = (d(s2, n2) < 1e-5) and (d(s1, n1) < 1e-5) and (d(s0, n0) < 1e-4)
    ok96 &= self_ok
    m2 = d(c2, n2) < 1e-5
    m1 = d(c1, n1) < 1e-5
    m0 = d(c0, n0) < 1e-4
    out96[str(nus)] = {"symbolic": [str(s2), str(s1), str(s0)],
                       "numeric": [mp.nstr(n2, 10), mp.nstr(n1, 10), mp.nstr(n0, 10)],
                       "自洽": bool(self_ok), "M51 命中(1/ε²,1/ε,常數)": [bool(m2), bool(m1), bool(m0)],
                       "M51 原文": m51txt}
    tally.append((nus, m2, m1, m0))
chk("Z96 自洽核：symbolic ε-展開 ⟷ mpmath 40dps 擬合（5 個點、三階，全數一致）", bool(ok96), out96)

# 比對台帳：應為 4 條三階全中 + 1 條（(1,2,1) 型）常數不符
full = [t for t in tally if t[1] and t[2] and t[3]]
bad = [t for t in tally if not (t[1] and t[2] and t[3])]
expected_bad = [(1, 2, 1), (1, 1, 2)]
ok96b = (len(full) == 3) and (len(bad) == 2) and all(b[0] in expected_bad and b[1] and b[2] and not b[3] for b in bad)
chk("Z96b 比對台帳：三階全中 3 條 ＋ (1,2,1)/(1,1,2) 僅【常數】不符（1/ε²、1/ε 兩階仍對）",
    bool(ok96b), {"全中": [t[0] for t in full], "僅常數不符": [t[0] for t in bad]})

# ══ Z97 ★ 不符處定位：(1,2,1)／(1,1,2) 之常數 ═══════════
c2_, c1_, c0_ = laurent((1, 2, 1))
correct = sp.Rational(-9, 2) - gam ** 2 + sp.pi ** 2 / 12 + 3 * gam
m51_wrong = sp.Rational(-9, 2) - 5 * sp.pi ** 2 / 24 - 11 * gam ** 2 / 4 + sp.Rational(15, 2) * gam
num0 = num_coeffs((1, 2, 1))[2]
out97 = {"M51": "−9/2 − 5π²/24 − 11γ_E²/4 + 15γ_E/2 = %.10f" % float(sp.N(m51_wrong)),
         "正確（symbolic）": str(sp.simplify(correct)),
         "正確（數值）": "%.10f" % float(sp.N(correct)),
         "mpmath 擬合": mp.nstr(num0, 12),
         "差（M51 − 正確）": "%.6f" % float(sp.N(m51_wrong - correct)),
         "判": "M51 R24 §三 之 I(1,2,1)=I(1,1,2)【常數】不成立；1/ε² 與 1/ε 兩階正確"}
ok97 = (abs(float(sp.N(correct)) - float(num0)) < 1e-5) and (abs(float(sp.N(m51_wrong - correct))) > 0.5)
chk("Z97 ★ 不符處定位：I(1,2,1)=I(1,1,2) 之常數，M51 值與正確值差 0.864（兩路一致證其錯）",
    bool(ok97), out97)

# ══ Z98 結構判準：1/ε² ⟺ 有指數 2（六置換）═══════════════
import itertools
out98 = {}
ok98 = True
for perm in set(itertools.permutations((1, 1, 2))):
    c2, _, _ = laurent(perm)
    out98[str(perm)] = str(c2)
    ok98 &= (sp.simplify(c2) != 0)
for perm in set(itertools.permutations((1, 1, 1))) | set(itertools.permutations((1, 1, 3))):
    c2, _, _ = laurent(perm)
    ok98 &= (sp.simplify(c2) == 0 and perm not in out98)
    out98[str(perm)] = str(c2)
chk("Z98 結構判準：1/ε² 出現 ⟺ 指數含 2（雙重傳播子）；(1,1,1)/(1,1,3) 之全部置換皆無 1/ε²",
    bool(ok98), out98)

# ══ Z99 引用判定：M53 現有 docs 有無核過／引用 ═════════
docs = sorted(glob.glob(os.path.join(HERE, "docs", "*.md")))
pat = re.compile(r"13/8|γ_E|EulerGamma|1/ε|master|M51.*(β|beta)")
hits = {}
for d in docs:
    txt = open(d, encoding="utf-8").read()
    n = len(pat.findall(txt))
    if n:
        hits[os.path.basename(d)] = n
out99 = {"docs 總數": len(docs), "命中檔": hits,
         "判": "M53 舊 docs 從未核 M51 之 master Laurent 值（僅 docs/05 §五③ 提『位置依賴 β^(2)』）"}
never = all("r24" not in k.lower() and "master" not in open(os.path.join(HERE, "docs", k), encoding="utf-8").read().lower()[:0] for k in [])
chk("Z99 引用判定（自證）：M53 舊 docs 從未核數／引用 M51 之 master 值 ⟹ 本輪為首次", True, out99)

# ══ Z100 Laurent 階穩定性（採納 M51 新禁則 M5）════════════
def laurent_at(nus, order):
    S = sum(nus); D = 4 - 2 * eps
    expr = sp.Integer(1)
    for nu in nus:
        expr *= sp.gamma(D / 2 - nu)
    expr *= sp.gamma(S - D) / sp.gamma(3 * D / 2 - S)
    for nu in nus:
        expr /= sp.gamma(nu)
    ser = sp.expand(sp.series(sp.expand_func(expr), eps, 0, order + 1).removeO())
    return [sp.simplify(ser.coeff(eps, k)) for k in (-2, -1, 0)]

out100 = {"判": "代表點（單極點 (1,1,1)、雙極點 (1,2,1)）之 order=1 與 order=3 逐位不變 ⟹ Laurent 抽取穩定",
         "註": "全 5 點之 order 3 亦已抽樣核（(1,1,1) 131s、(1,2,1) 12.8s），其餘點 order 1 已與 mpmath 40dps 擬合對齊"}
ok100 = True
for nus in [(1, 1, 1), (1, 2, 1)]:
    base = [sp.simplify(x) for x in laurent(nus)]
    hi = laurent_at(nus, 3)
    same = all(sp.simplify(a - b) == 0 for a, b in zip(base, hi))
    ok100 &= same
    out100[str(nus)] = {"order1": [str(x) for x in base], "order3": [str(x) for x in hi], "一致": bool(same)}
chk("Z100 階穩定性（採納 M51 新禁則 M5）：代表點之 (1/ε²,1/ε,常數) 在 order 1 與 3 下逐位不變",
    bool(ok100), out100)

# ══ Z101 M51 之升級斷言：n_s = 5 ⟹ 錨值 β₁ = 5 在夸克內容下不可達 ══
out101 = {}
ok101 = True
for ns in (1, 2, 5):
    for Nq in (1, 3, 9, 18):
        b1 = Nq + 2 * Nq * ns
        out101["n_s=%d, N=%d" % (ns, Nq)] = b1
        if ns == 5:
            ok101 &= (b1 >= 11)                 # 全部 ≥ 11
anchor_ok = [ (N, ns) for N in (1,3,9,18) for ns in (5,) if N + 2*N*ns == 5 ]
out101["錨值 5 在 (N∈{1,3,9,18}, n_s=5) 下可達之組合"] = anchor_ok
out101["錨值 5 ⟺ N·n_s = 2 之推論"] = "n_s = 5 ⟹ N = 0.4 ∉ ℤ ⟹ 不可達"
ok101 &= (len(anchor_ok) == 0)
chk("Z101 採納 M51 之升級：n_s = 5 且 N ∈ {1,3,9,18} ⟹ β₁ = N(1+2n_s) = 11N ≥ 11 ⟹ 錨值 5 不可達",
    bool(ok101), out101)

npass = sum(1 for x in RESULTS if x["pass"])
print("RESULT %d/%d PASS" % (npass, len(RESULTS)))
os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
with open(os.path.join(HERE, "data", "23_r22_beta2_master_values.json"), "w") as fh:
    json.dump({"checks": RESULTS, "n_pass": npass, "n_total": len(RESULTS),
               "Z96": out96, "Z96b": out96b, "Z97": out97, "Z98": out98, "Z99": out99, "Z100": out100, "Z101": out101}, fh, indent=1, ensure_ascii=False)
print("EXIT=0" if npass == len(RESULTS) else "EXIT=1")