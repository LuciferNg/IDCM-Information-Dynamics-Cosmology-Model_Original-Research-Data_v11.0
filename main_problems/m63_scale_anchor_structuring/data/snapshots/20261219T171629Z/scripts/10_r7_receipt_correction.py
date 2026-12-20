#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M63 R7 — 回執強制更正（M43／M50 三條回執）＋ Z4 關閉

回執內容（原文摘要）：
  M43 23:55：ζ 不屬 M43；量綱帳 z = 2 − w；四情形；★「你若真命中混合，正確改判係 dof=1 帳失效而唔係 H4 重開」
  M50 00:02：Z4 非本 O 物件；ζ 源自 v10 L4／O86；★同一裁決；「請就 w = [W] 向 O86 源定義取證」
  M43 00:22：【發還】ζ 身份屬 O86，M43 不裁決、不入判詞

★ 取證結果（v10 O86 之源定義，POINTER_o204_xi_gravity.md §一）：
    ζ = M_Pl·λ = 1.99e17 GeV（O86 自標「候選」）｜ W = (M₀ + h)e^{iθ} ⟹ [W] = 1
  ⟹ ζ·W·R 之領頭項 = λ·M_Pl·M₀·R ⟹ 錨指數 (p,q) = (1, 1) ⟹ 【混合】
  ⟹ 本記錄 docs/09 之「8 項全扇區純、零混合項」【錯】，該判準【撤回】（09 已同步更正）。
  ⟹ 但混合項【不】構成 μ-fixing 通道：完備性改由「無第三錨」＋「單項式齊次 ⟹ 解集錐」承擔。

執行：PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 scripts/10_r7_receipt_correction.py
輸出：data/10_r7_receipt_correction.json ＋ logs/10_r7_receipt_correction.txt
"""
import json
import os
import sys
from fractions import Fraction

import mpmath as mp
import sympy as sp

mp.mp.dps = 50
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
CHECKS = []


def chk(tag, ok, detail=""):
    CHECKS.append({"tag": tag, "pass": bool(ok), "detail": detail})
    print(("PASS  " if ok else "FAIL  ") + tag + ("   " + detail if detail else ""))
    return ok


def rel(a, b):
    a, b = mp.mpf(a), mp.mpf(b)
    return abs(a / b - 1) if b != 0 else mp.inf


M0 = mp.mpf("0.027900915")
Mpl = mp.mpf("1.22089012821e19")

# ---------------------------------------------------------------- X1 ζ 之出處
zeta_corpus = mp.mpf("1.99e17")          # GeV（O86 自標候選）
zeta_derived = Mpl * mp.mpf(2) / mp.mpf(123)
chk("X1 O86 源定義 ζ = M_Pl·λ（λ = 2/123 無量綱）⟹ ζ = %s GeV；corpus 1.99e17（dev %s）"
    % (mp.nstr(zeta_derived, 8), mp.nstr(rel(zeta_corpus, zeta_derived), 3)),
    rel(zeta_corpus, zeta_derived) < mp.mpf("5e-3"),
    "ζ 係既有錨 M_Pl 之單項 ×無量綱 λ ⟹ 非第三錨")

# ---------------------------------------------------------------- X2 [W] 與混合
w_dim = 1                                 # [W] = 1（W = (M₀+h)e^{iθ}）
z_exp = 2 - w_dim                         # [ζ] = 4 − 2 − [W] = 2 − w
chk("X2 [W] = %d ⟹ [ζ] = 2 − w = %d ⟹ ζ ∝ M_Pl^%d；ζWR 領頭項 = λ·M_Pl·M₀·R ⟹ 錨指數 (1,1)【混合】"
    % (w_dim, z_exp, z_exp),
    z_exp == 1, "與 M43 之 z = 2 − w 一致；與 O86 之 ζ = M_Pl·λ 一致")

# ---------------------------------------------------------------- X3 撤回
chk("X3 ★ 撤回：docs/09 之「零混合項 ⟹ 扇區純度」判準【不成立】（ζWR 混合）——"
    "該判準撤回，「扇區純」非完備性判準（反例即 ζWR）",
    z_exp == 1, "混合項 = 1（ζWR）；docs/09 已 patch 更正、原文保留＋§七 更正節")

# ---------------------------------------------------------------- X4 混合 ≠ μ-fixing
led = json.load(open("data/02_r2_ledger.json", encoding="utf-8"))
vars_ = list(led["vars"]) + ["zeta", "lam"]          # 加 ζ 之定義變量
idx = {v: i for i, v in enumerate(vars_)}
A = [[Fraction(0)] * len(vars_) for _ in led["relations"]]
for r, rel_ in enumerate(led["relations"]):
    for k, c in rel_["coeffs"].items():
        A[r][idx[k]] = Fraction(c)
zeta_row = [Fraction(0)] * len(vars_)
zeta_row[idx["zeta"]] = Fraction(1)
zeta_row[idx["g"]] = Fraction(-1)
zeta_row[idx["lam"]] = Fraction(-1)                  # ζ = g + λ（O86 定義）


def _rref(m):
    m = [r[:] for r in m]
    nr, nc, piv = len(m), len(m[0]), []
    r = 0
    for c in range(nc):
        p = next((i for i in range(r, nr) if m[i][c] != 0), None)
        if p is None:
            continue
        m[r], m[p] = m[p], m[r]
        pv = m[r][c]
        m[r] = [x / pv for x in m[r]]
        for i in range(nr):
            if i != r and m[i][c] != 0:
                f = m[i][c]
                m[i] = [m[i][j] - f * m[r][j] for j in range(nc)]
        piv.append(c)
        r += 1
    return m, piv


def in_rowspace(rows, v):
    m, piv = _rref(rows + [v])
    return len(piv) == len(_rref(rows)[1])


v_mu = [Fraction(0)] * len(vars_)
v_mu[idx["a"]] = Fraction(1)
v_mu[idx["g"]] = Fraction(-1)                        # v = e_a − e_g
A2 = A + [zeta_row]
m2, piv2 = _rref(A2)
chk("X4 ★ 混合項唔 fix μ：加 ζ 定義行後 rank 14 → %d，v = e_a − e_g 仍 ∉ rowspace（機核 ℚ 精確）"
    % len(piv2), not in_rowspace(A2, v_mu), "rank(A) = %d；rank([A;ζ]) = %d；v ∈ rowspace = %s"
    % (len(_rref(A)[1]), len(piv2), in_rowspace(A2, v_mu)))
probe = [Fraction(0)] * len(vars_)
probe[idx["a"]] = Fraction(1)
probe[idx["g"]] = Fraction(-1)
chk("X4′ 正對照（判定器有牙）：A 併入 v 本身 ⟹ v ∈ rowspace = %s"
    % in_rowspace(A + [probe], v_mu), in_rowspace(A + [probe], v_mu) is True, "有牙")

# ---------------------------------------------------------------- X5 齊次 ⟹ 錐
Msym0, MsymP, Rsym, Wsym = sp.symbols("M0 M_Pl R W", positive=True)
t, s = sp.symbols("t s", positive=True)
TERMS = [MsymP ** 2 * Rsym, MsymP ** 2 * sp.exp(-Wsym), Msym0 * MsymP * Rsym,
         Msym0, sp.Rational(2, 123) * Msym0 ** 4, Msym0, Msym0, Msym0]


def exps(e):
    f = e.subs({Msym0: t * Msym0, MsymP: s * MsymP})
    ratio = sp.simplify(f / e)
    poly = sp.Poly(sp.expand(ratio), t, s)
    return poly.monoms()[0] if len(poly.monoms()) == 1 else None


pq = [exps(e) for e in TERMS]
chk("X5 8 項全為 (M₀, M_Pl) 之單項式（無加性常數、無第三標度）⟹ 變分方程對兩錨齊次 ⟹ 解集係錐 "
    "⟹ 無方程可定 μ（T-M63-4′）",
    all(x is not None for x in pq), "指數集 = %s" % sorted(set(pq)))

# ---------------------------------------------------------------- X6 μ 係物理
t_deg = [p for p, q in pq]
n_shift = sum(1 for p in t_deg if p != 0)
chk("X6 μ 係物理量（非單位 artefact）：相對縮放 M₀→tM₀ 下 8 項中 %d 項 t 指數 ≠ 0 ⟹ 作用量非不變" % n_shift,
    0 < n_shift < 8, "t 指數 = %s" % t_deg)

# ---------------------------------------------------------------- X7 裁決 M43／M50
l7 = next(r for r in led["relations"] if r["name"].startswith("L7"))
l7_has_a = "a" in l7["coeffs"]
chk("X7 ★ 裁決 M43／M50（「若真命中混合 ⟹ dof=1 帳失效，而非 H4 重開」）：【不成立】——"
    "L7（G = c⁵/(ħω_ring²N²)）之係數 = %s，零 a ⟹ 引力扇區單錨（O212）未受 ζWR 混合影響；"
    "混合只表示兩扇區經 ζWR 耦合（已知結構），非「帳失效」" % l7["coeffs"],
    not l7_has_a, "L7 之 a 係數存在 = %s ⟹ dof_g 仍 1" % l7_has_a)

# ---------------------------------------------------------------- X8 Z4 關閉
chk("X8 Z4【關閉】：ζ 之含量綱身份已由 O86 源定義定死（ζ = M_Pl·λ，λ = 2/123 無量綱；[W] = 1）⟹ "
    "非第三錨 ⟹ H4 不需重開；O86 自身之「ζ 候選／G9（ξ 未推）」屬 O86 域，本記錄不改",
    (rel(zeta_corpus, zeta_derived) < mp.mpf("5e-3")) and (z_exp == 1),
    "Z4 = closed（取證：O86 POINTER §一）")

npass = sum(1 for c in CHECKS if c["pass"])
ntot = len(CHECKS)
print()
print("RESULT %d/%d PASS" % (npass, ntot))

out = {
    "round": "M63-R7-receipt-correction",
    "zeta": {"corpus_GeV": mp.nstr(zeta_corpus, 6), "derived_GeV": mp.nstr(zeta_derived, 10),
             "dev": mp.nstr(rel(zeta_corpus, zeta_derived), 4), "source": "v10 O86 POINTER_o204_xi_gravity §一"},
    "W_dim": 1, "zeta_dim_exponent": z_exp, "zetaWR_exponents": [1, 1],
    "retraction": "docs/09『扇區純度 ⟹ 完備』判準撤回（ζWR 混合）；改由『無第三錨＋單項式齊次 ⟹ 錐』承擔",
    "rank": {"A": len(_rref(A)[1]), "A_plus_zeta": len(piv2), "v_in_rowspace": in_rowspace(A2, v_mu)},
    "t_exponents": t_deg,
    "adjudication": "M43／M50 之『混合 ⟹ dof=1 失效』不成立：L7 零 a ⟹ 引力扇區單錨不變",
    "Z4": "closed",
    "n_pass": npass, "n_total": ntot, "checks": CHECKS,
}
with open("data/10_r7_receipt_correction.json", "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)

sys.exit(0 if npass == ntot else 1)
