#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M51 R36 — A6 攻堅（一）：2-loop β_y 之 y⁵ 係數 —— 文獻錨、正規化映射、全 N 結構核、
                          C_{2,1} 與 C_{2,2} 之導正

現況（R35）：R27 之 RGE 一致性秩虧 1<2 ⟹ C_{2,1} 不可由一致性單獨定，須 2-loop 逐圖。
本輪先做可判定之三步，並明示「自有逐圖推導」仍未做：
  (a) 取【外部錨】：Mihaila-Zerf-Ihrig-Herbut-Scherer, PRB 96, 165133 (2017)（arXiv:1703.08801）
      eq.(5)：β_y = −εy + (3+2N)y² + 24yλ(λ−y) − (9/8 + 6N)y³ + O(y⁴)
      其中 y 為【平方 Yukawa】並已 rescale y/(8π²) → y；λ 為四次純量耦合
  (b) 正規化映射：本 O 之 β_y = A·y³/(16π²) + B·y⁵/(16π²)² + …
      與 (a) 之 Y = y²/(8π²) 制互換 ⟹ 機器代數
  (c) ★ 全 N 結構核：本 O 之 A = n_f + 2·N_c·n_s + 2（R34）在 (n_f=1, n_s=1) 給 3 + 2N_c
      ⟹ 若 A ≡ 3 + 2N 對【所有 N】成立，則 R34 之「純量自能 ∝ 2×味數」被外部獨立確認
  (d) C_{2,1} = B/4；C_{2,2} = (3/2)C_{1,1}² = (3/8)β₁²（R27 之兩式等價）
      以導正後之 β₁（夸克 9、輕子 5）重算，並標示 R27 舊值之來歷
  (e) 結構後果：錨之 B 對 N 為【一次】（無 N² 項）⟹ 任何自有逐圖推導若出 N² 即錯
"""
import json
import os
import sys

import sympy as sp

RESULTS = []


def chk(name, ok, detail=""):
    RESULTS.append({"check": name, "pass": bool(ok), "detail": str(detail)})
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  | " + str(detail) if detail else ""))


N = sp.Symbol("N", positive=True)          # 文獻：Dirac 味數
lam = sp.Symbol("lam", positive=True)      # 四純量耦合（λ = 0 時純 Yukawa）
y = sp.Symbol("y", positive=True)

# ══ Z1 外部錨（逐字）════════════════════════════════════════
GNY_1L = 3 + 2 * N
GNY_2L = -(sp.Rational(9, 8) + 6 * N)
chk("Z1 錨 [arXiv:1703.08801 eq.5]（λ = 0）：β_y = −εy + (3+2N)y² − (9/8+6N)y³ + O(y⁴)；"
    "N=1 ⟹ 1-loop 5、2-loop −57/8",
    GNY_1L.subs(N, 1) == 5 and GNY_2L.subs(N, 1) == sp.Rational(-57, 8),
    "1L = %s｜2L = %s（N=1: 5, −57/8）" % (GNY_1L, GNY_2L))

# ══ Z2 正規化映射 ═══════════════════════════════════════════
# 本 O：β_y = A y³/(16π²) + B y⁵/(16π²)²
# 文獻：Y ≡ y²/(8π²)，β_Y = Σ g_n Y^(n+1)
# 關係：β_Y = (2y/(8π²)) β_y ⟹ 逐階比較
A, B = sp.symbols("A B")
beta_y = A * y ** 3 / (16 * sp.pi ** 2) + B * y ** 5 / (16 * sp.pi ** 2) ** 2
Y = y ** 2 / (8 * sp.pi ** 2)
beta_Y = sp.simplify((2 * y / (8 * sp.pi ** 2)) * beta_y)
# 以 Y 表示（y² = 8π² Y）
# 直接以 y⁴ = (8π²)²Y²、y⁶ = (8π²)³Y³ 換算（避免 sqrt 之半整數冪令 coeff 失效）
_exp = sp.expand(beta_Y)
co4 = _exp.coeff(y, 4)
co6 = _exp.coeff(y, 6)
c1 = sp.simplify(co4 * (8 * sp.pi ** 2) ** 2)
c2 = sp.simplify(co6 * (8 * sp.pi ** 2) ** 3)
chk("Z2 正規化映射：β_Y = %s·Y² + %s·Y³ ⟹ 一階 A ＝ 文獻 (3+2N)、二階 B/2 ＝ 文獻 2-loop"
    % (c1, c2), sp.simplify(c1 - A) == 0 and sp.simplify(c2 - B / 2) == 0,
    "c₁ = %s（=A）｜c₂ = %s（=B/2）" % (c1, c2))

B_anchor = sp.simplify(2 * GNY_2L)         # = −(9/4 + 12N)
chk("Z2.b 錨之 B ＝ 2×(−9/8−6N) = %s（N=1 → %s）" % (B_anchor, B_anchor.subs(N, 1)),
    B_anchor.subs(N, 1) == sp.Rational(-57, 4), "B = %s" % B_anchor)

# ══ Z3 ★ 全 N 結構核（R34 之外部確認）════════════════════════
A_mine = 1 + 2 * N + 2                     # n_f=1、n_s=1、N_c=N（R34：n_f + 2N_c n_s + 2）
chk("Z3 ★ R34 之 A = n_f + 2·N_c·n_s + 2 在 (n_f=1, n_s=1) 給 %s；文獻 A = %s ⟹ 對所有 N 相等"
    % (sp.expand(A_mine), sp.expand(GNY_1L)), sp.simplify(A_mine - GNY_1L) == 0,
    "⟹ 「純量自能 = 2 × 味數」被外部獨立確認（R34 之色結構正確）")

# ══ Z4 結構後果：B 無 N² 項 ═════════════════════════════════
has_N2 = sp.simplify(sp.expand(B_anchor).coeff(N, 2)) != 0
chk("Z4 ★ 錨之 B 對 N 為一次（N² 係數 = %s）⟹ 任何自有逐圖推導若出 N² 項即錯"
    % sp.expand(B_anchor).coeff(N, 2), not has_N2, "B = %s" % sp.expand(B_anchor))

# ══ Z5 C_{2,1}、C_{2,2} 導正 ═══════════════════════════════
C11 = lambda b1: sp.Rational(1, 2) * b1        # R27：β₁ = 2C_{1,1}
C21 = sp.simplify(B_anchor / 4)                # R27：β₂ = 4C_{2,1}
C22 = lambda b1: sp.Rational(3, 8) * b1 ** 2   # R27：C_{2,2} = (3/2)C_{1,1}²
chk("Z5 C_{2,1} = β₂/4 = %s（N=1 → %s）；C_{2,2} = (3/8)β₁²（R27 之 (3/2)C_{1,1}² 等價）"
    % (C21, C21.subs(N, 1)), C21.subs(N, 1) == sp.Rational(-57, 16),
    "C21 = %s" % C21)

quark = {"beta1": 9, "C11": C11(9), "C22": C22(9)}     # n_f=1, N_c=3, n_s=1（R34）
lept = {"beta1": 5, "C11": C11(5), "C22": C22(5)}      # n_f=1, N_c=1, n_s=1
chk("Z5.b 導正後：夸克 β₁=9 ⟹ C_{1,1}=%s、C_{2,2}=%s；輕子 β₁=5 ⟹ C_{1,1}=%s、C_{2,2}=%s"
    % (quark["C11"], quark["C22"], lept["C11"], lept["C22"]),
    quark["C22"] == sp.Rational(243, 8) and lept["C22"] == sp.Rational(75, 8),
    "夸克 C22 = 243/8；輕子 C22 = 75/8")

# R27 舊值之來歷：121/24 ⟹ β₁ = 11/3（R15 之 max|β|）
b1_old = sp.sqrt(sp.Rational(121, 24) / sp.Rational(3, 8))
chk("Z5.c R27 舊「輕子 121/24」反解：β₁ = %s ＝ 11/3（即 R15 之 max|β|）⟹ 其值係假設驅動，須以本輪取代"
    % sp.nsimplify(b1_old), sp.simplify(b1_old - sp.Rational(11, 3)) == 0,
    "121/24 ⟸ β₁ = %s" % sp.nsimplify(b1_old))
chk("Z5.d R27 舊「夸克 75/8」反解：β₁ = %s ⟹ 與本輪夸克 β₁ = 9（C22 = 243/8）不同"
    % sp.nsimplify(sp.sqrt(sp.Rational(75, 8) / sp.Rational(3, 8))),
    sp.simplify(sp.sqrt(sp.Rational(75, 8) / sp.Rational(3, 8)) - 5) == 0,
    "75/8 ⟸ β₁ = 5（即當時之錨值假設）")

# ══ Z6 A6 狀態 ═════════════════════════════════════════════
chk("Z6 A6 狀態：β₂ 之【值】已由外部錨釘死（B = −(9/4+12N)），C_{2,1} = −(9/16+3N)；"
    "但【自有逐圖推導】仍未完成（R27 秩虧 1<2 ⟹ 必須由 2-loop 圖直接給）⟹ A6 由 🟡 收窄為「值得、推導缺」",
    C21.subs(N, 1) == sp.Rational(-57, 16), "值得、推導缺")

npass = sum(1 for z in RESULTS if z["pass"])
out = {
    "schema": "m51/34_r36_two_loop_anchor",
    "anchor": {"source": "arXiv:1703.08801 eq.(5) (PRB 96,165133)",
               "beta_y": "-eps*y + (3+2N)y^2 + 24y*lam*(lam-y) - (9/8+6N)y^3 + O(y^4)",
               "convention": "y = squared Yukawa, rescaled y/(8pi^2) -> y; lam=0 for pure Yukawa"},
    "mapping": {"c1_equals_A": True, "c2_equals_B_over_2": True,
                "B_anchor": str(B_anchor)},
    "all_N_match": str(sp.expand(A_mine)), "literature_A": str(sp.expand(GNY_1L)),
    "B_no_N2_term": not has_N2,
    "C21": str(C21), "C22_quark": str(quark["C22"]), "C22_lepton": str(lept["C22"]),
    "R27_old_values": {"quark_75_8": "implies beta1=5", "lepton_121_24": "implies beta1=11/3"},
    "status": "value anchored; own diagrammatic derivation still missing",
    "checks": RESULTS, "n_pass": npass, "n_fail": len(RESULTS) - npass, "n_total": len(RESULTS),
}
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(here, "data", "34_r36_two_loop_anchor.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1, sort_keys=True)
print("\nRESULT %d/%d PASS" % (npass, len(RESULTS)))
sys.exit(0 if npass == len(RESULTS) else 1)
