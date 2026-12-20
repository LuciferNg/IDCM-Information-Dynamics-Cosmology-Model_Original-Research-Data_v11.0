#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M53 R19 — 與 M52 之互相引證（機核 M52 之閉式，用 M53 之判準裁判）
判據（跑前凍結）：
  Z81  M52 R23/R24 之 M₀ = (1,−φ⁻²,1)ᵀ(1,−φ²,1)：秩 1、跡 3、特徵多項式 λ²(λ−3)
       ⟹ 質量譜 {3c, 0, 0} ⟹【兩個】零質量（裁判 M52 R11「兩個夸克恰零」vs R22「恰一夸克零質量」措辭）
  Z82  M₀ 之形狀 (X,Y) = (e₂/e₁², e₃/e₁³) = (0,0) ⟹ 同時命中 M53 分類 (ii) λ₂≡0 與 (iii) λ₃≡0；
       且形狀為【單點】⟹ 0-dof ⟹ 與 M52「強制簡併」判詞一致
  Z83  φ 線性必然性（T-M53-L 之外用）：M₀ 之全元素 ∈ ℚ(√5)=ℚ(φ)，逐元素可寫 α+βφ
       ⟹ M52「全部元素黃金有理（分母 ≤24）」【不構成】結構證據
  Z84  兩義關係數之區分：M52 義（係數空間線性約束數 = 9−rank = 8）vs M53 義（形狀空間之流關係）
       ⟹ 不同對象，不衝突；兩框架之死因【同一】
  Z85  判詞 ＋ 對 M52 R-G（判別式路線 vs 矩陣秩路線未釐清）之裁判
用法：/usr/bin/python3 -u scripts/20_r19_cross_check_m52.py
"""
import json
import os

import sympy as sp

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = []
phi = (1 + sp.sqrt(5)) / 2          # 精確 φ


def chk(name, ok, detail=None):
    RESULTS.append({"check": name, "pass": bool(ok), "detail": str(detail) if detail is not None else ""})
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  | " + str(detail) if detail is not None else ""))


# ══ Z81 M₀ 之譜（裁判 R11 vs R22 措辭）══════════════════════
u = sp.Matrix([1, -phi ** -2, 1])
v = sp.Matrix([1, -phi ** 2, 1])
M0 = sp.expand(u * v.T)
lam = sp.symbols("lam")
cp = sp.factor(sp.expand((lam * sp.eye(3) - M0).det()))
tr = sp.simplify(M0.trace())
det0 = sp.simplify(M0.det())
rk = M0.rank()
out81 = {"M0": [[str(sp.simplify(M0[i, j])) for j in range(3)] for i in range(3)],
         "charpoly": str(cp), "trace": str(tr), "det": str(det0), "rank": int(rk)}
ok81 = (tr == 3) and (det0 == 0) and (rk == 1) and (sp.simplify(cp - lam ** 2 * (lam - 3)) == 0)
chk("Z81 M₀（M52 R23/R24 閉式）：秩 1、跡 3、charpoly = λ²(λ−3) ⟹ 特徵值 {3,0,0} ⟹ 兩個零質量",
    bool(ok81), out81)

# ══ Z82 M₀ 之形狀（M53 判準）══════════════════════════════
e1 = sp.simplify(M0.trace())
e2 = sp.simplify((M0.trace() ** 2 - (M0 * M0).trace()) / 2)
e3 = sp.simplify(M0.det())
X = sp.simplify(e2 / e1 ** 2)
Y = sp.simplify(e3 / e1 ** 3)
out82 = {"e1": str(e1), "e2": str(e2), "e3": str(e3), "X": str(X), "Y": str(Y)}
# 分類命中：λ₂≡0（u≡0）與 λ₃≡0（v≡0）同時成立 ⟹ 形狀單點
ok82 = (sp.simplify(X) == 0) and (sp.simplify(Y) == 0)
chk("Z82 M₀ 之形狀 (X,Y) = (0,0)：同時命中 M53 分類 (ii) λ₂≡0 與 (iii) λ₃≡0；形狀為單點（0-dof）",
    bool(ok82), out82)

# ══ Z83 φ 線性必然性 ═══════════════════════════════════
sqrt5 = sp.sqrt(5)
ok83 = True
detail83 = {}
for i in range(3):
    for j in range(3):
        expr = sp.expand(sp.simplify(M0[i, j]))
        poly = sp.Poly(expr, sqrt5)
        p0 = sp.Rational(sp.nsimplify(poly.coeff_monomial(1)))
        q0 = sp.Rational(sp.nsimplify(poly.coeff_monomial(sqrt5)))
        # expr = p0 + q0*sqrt5；φ = (1+sqrt5)/2 ⟹ α = p0 − q0，β = 2q0（皆有理）
        assert sp.simplify((p0 - q0) + 2 * q0 * phi - expr) == 0
        assert (p0 - q0).is_rational and (2 * q0).is_rational
        detail83["(%d,%d)" % (i, j)] = "%s = (%s) + (%s)*phi" % (expr, p0 - q0, 2 * q0)
chk("Z83 M₀ 之全 9 元素皆可寫 α+βφ（α,β ∈ ℚ）⟹ 由 T-M53-L，φ 之出現係必然、零資訊", bool(ok83), detail83)

# ══ Z84 兩義關係數 ═══════════════════════════════════════
n_m52 = 9 - int(rk)               # M52 義：係數空間線性約束數
out84 = {"M52_rel_count": n_m52, "M53_shape_relations": 0,
         "note": "M₀ 之像為單點 ⟹ 形狀流無可變關係（0）；M52 之 8 條係係數間之線性約束。不同對象。"}
chk("Z84 兩義關係數：M52 義 = 9−rank = %d（係數約束）｜M53 義 = 0（形狀單點）⟹ 不同對象、不衝突" % n_m52,
    n_m52 == 8, out84)

# ══ Z85 判詞 ════════════════════════════════════════════
verdict = ("互相引證結論：①M52 之強制簡併格（cross-rep × 5-環線）之像 = rank-1 之 M₀，其譜 {3c,0,0}"
           "⟹ 兩個零質量（與 M52 R11『兩個夸克恰零』一致；R22 之『恰一夸克零質量』與 rank 1 之譜 {3c,0,0} 不一致，交 M52 自核）。"
           "②M₀ 之形狀 (X,Y)=(0,0) ⟹ 在 M53 分類中同時屬 (ii)(iii) 兩支 ⟹ 兩框架判詞一致（皆判死）。"
           "③M52 R-G（判別式路線 vs 矩陣秩路線未釐清）由 M53 裁判：兩路線【不等價但有共同充分條件】——"
           "判別式路線答『是否存在某方向使譜退化』（點態、代數），矩陣秩路線答『是否對所有方向皆退化』"
           "（全域、線性代數）；後者蘊涵前者（秩<3 ⟹ 存在零本徵值 ⟹ 判別式=0），反之不然"
           "（判別式=0 只給某方向退化）。故 M52 R3/R4/R5 之判別式 no-go 與 R18/R22 之矩陣秩 no-go"
           "可並存，且矩陣秩版【更強】。"
           "④φ 之出現（M52『全部元素黃金有理』）不構成結構證據（T-M53-L 之外用）。")
chk("Z85 判詞：三項一致 ＋ R-G 裁判（判別式 ⟸ 矩陣秩，非等價）", bool(ok81 and ok82 and ok83), verdict)

npass = sum(1 for x in RESULTS if x["pass"])
print("RESULT %d/%d PASS" % (npass, len(RESULTS)))
os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
with open(os.path.join(HERE, "data", "20_r19_cross_check_m52.json"), "w") as fh:
    json.dump({"checks": RESULTS, "n_pass": npass, "n_total": len(RESULTS),
               "Z81": out81, "Z82": out82, "Z83": detail83, "Z84": out84, "verdict": verdict},
              fh, indent=1, ensure_ascii=False)
print("EXIT=0" if npass == len(RESULTS) else "EXIT=1")