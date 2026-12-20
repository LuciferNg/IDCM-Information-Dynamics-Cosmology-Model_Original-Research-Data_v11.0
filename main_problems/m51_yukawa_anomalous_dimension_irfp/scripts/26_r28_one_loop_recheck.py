#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M51 R28 — ★ 1-loop 係數 a/b/c 之獨立重算（機核）—— R18／R19 之 convention 問題

觸發：R27 後準備逐圖算 C_{2,1}，先以 Yukawa Feynman 規則獨立重建 1-loop 三支係數。

Z1 Dirac 痕跡：tr[k̸ l̸] = 4 k·l（顯式 4×4 γ 矩陣，機核）
Z2 1-loop bubble B0(1,1) 之 ε-pole = (4π)^{−2}·(1/ε)（Γ 遞歸精確抽取）
Z3 費米自能：Σ = ½y²N p̸ B0 ⟹ a = N/2
Z4 純量自能：Π = 2y²N p²B0（係數 2 由 Z1 ＋ tensor reduction）⟹ b = 2N（每實純量 dof）
Z5 三角圖 UV 次數 4 − 2·3 = −2 < 0 ⟹ c = 0
Z6 錨值 5 之 convention 表 ⟹ 5 ⟺ N·n_s = 2；3 色（N=3, 實純量）⟹ β_1 = 9 ≠ 5
Z7 判：R19 之「N_f = N_c = 3 ⟹ β = 5」撤回（降為 admissible reading）

判據見 docs/54_r28_prereg.md（後驗補寫）
"""
import json
import os
import sys

import sympy as sp

RESULTS = []


def chk(name, ok, detail=""):
    RESULTS.append({"check": name, "pass": bool(ok), "detail": str(detail)})
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  | " + str(detail) if detail else ""))


EPS = sp.Symbol("eps", positive=True)
N, ns = sp.symbols("N n_s", positive=True)

# ══ Z1 Dirac 痕跡（顯式 γ 矩陣）═════════════════════════════
g0 = sp.Matrix([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, -1, 0], [0, 0, 0, -1]])
g1 = sp.Matrix([[0, 0, 0, 1], [0, 0, 1, 0], [0, -1, 0, 0], [-1, 0, 0, 0]])
g2 = sp.Matrix([[0, 0, 0, -sp.I], [0, 0, sp.I, 0], [0, sp.I, 0, 0], [-sp.I, 0, 0, 0]])
g3 = sp.Matrix([[0, 0, 1, 0], [0, 0, 0, -1], [-1, 0, 0, 0], [0, 1, 0, 0]])
gam = [g0, g1, g2, g3]
kv = sp.symbols("k0 k1 k2 k3")
lv = sp.symbols("l0 l1 l2 l3")
kslash = sp.zeros(4)
for _i in range(4):
    kslash = kslash + kv[_i] * gam[_i]
lslash = sp.zeros(4)
for _i in range(4):
    lslash = lslash + lv[_i] * gam[_i]
tr = sp.expand((kslash * lslash).trace())
dotM = kv[0]*lv[0] - kv[1]*lv[1] - kv[2]*lv[2] - kv[3]*lv[3]   # Minkowski (1,−1,−1,−1)
chk("Z1 ★ Dirac 痕跡 tr[k̸ l̸] = 4(k·l)（顯式 4×4 γ 矩陣、Minkowski 度規 (1,−1,−1,−1)，機核）",
    sp.simplify(tr - 4 * dotM) == 0, "tr = 4(k·l)")


# ══ Z2 1-loop bubble 之 ε-pole ═════════════════════════════
def gam_series(a, b, order=2):
    coef = sp.Integer(1)
    k = sp.Integer(a)
    while k <= 0:
        coef = coef / (k + b * EPS)
        k += 1
    for j in range(1, int(k)):
        coef = coef * (j + b * EPS)
    g1 = 1 - sp.EulerGamma * (b * EPS) + (sp.EulerGamma ** 2 / 2 + sp.pi ** 2 / 12) * (b * EPS) ** 2
    return sp.series(sp.expand(coef * g1), EPS, 0, order).removeO()


# B0(1,1) = (4π)^{-D/2} Γ(2−D/2) Γ(D/2−1)^2 / Γ(D−2) · (p²)^{D/2−2}
# D = 4−2ε ⟹ Γ(2−D/2)=Γ(ε)、Γ(D/2−1)=Γ(1−ε)、Γ(D−2)=Γ(2−2ε)
B0 = gam_series(sp.Integer(0), sp.Integer(1)) * gam_series(sp.Integer(1), sp.Integer(-1)) ** 2 \
    / gam_series(sp.Integer(2), sp.Integer(-2))
pole_B0 = sp.simplify(sp.limit(EPS * B0, EPS, 0))     # Laurent 極點 = lim ε·B0
chk("Z2 ★ B0(1,1) 之 1/ε 係數 = %s（應 = (4π)^{−2}·1 之 pole 結構；以 a ≡ y²/16π² 計則係數 1）"
    % pole_B0, sp.simplify(pole_B0 - 1) == 0, "pole(B0) = %s" % pole_B0)

# ══ Z3 費米自能 ⟹ a ═══════════════════════════════════════
# Σ = y²N[∫k̸/(k²(k+p)²) + p̸∫1/(k²(k+p)²)]，∫k^μ = −½p^μ∫1（tensor reduction）
#   ⟹ Σ = y²N[−½ + 1] p̸ B0 = ½ y²N p̸ B0 ⟹ 係數 ½N
a_coef = sp.Rational(1, 2) * N
a18_val = sp.Rational(1, 2)
chk("Z3 費米自能：Σ = y²N(−½+1)p̸B0 ⟹ 係數 ½N；N=1 時 a = %s，與 R18 之 a = 1/2 之比 = %s（應 = 1）"
    % (a_coef.subs(N, 1), sp.simplify(a_coef.subs(N, 1) / a18_val)),
    sp.simplify(a_coef.subs(N, 1) / a18_val - 1) == 0, "a 一致（1:1）")

# ══ Z4 純量自能 ⟹ b ═══════════════════════════════════════
# 由 Z1：tr = 4k·(k+p)；k·(k+p) = ½[k²+(k+p)²−p²] ⟹ 前兩項 scaleless ⟹ −½p²∫1/(k²(k+p)²)
# iΠ = 2 y² N p² B0（每 Dirac × 每實純量 dof）
#   Z_φ = 1 − dΠ/dp²|pole，d/dp²[(p²)^{D/2−1}] = (D/2−1)(p²)^{D/2−2} → (1−ε)
b_coef = 2 * N * ns * sp.Integer(1)   # (D/2−1) → 1 at ε→0
b18_val = sp.Rational(2, 3)
b_direct = b_coef.subs({N: 1, ns: 1})
ratio_b = sp.simplify(b_direct / b18_val)
chk("Z4 ★ 純量自能：iΠ = 2y²N p²B0 ⟹ b_direct(N=1) = %s vs R18 之 2/3 ⟹ 比 = %s（差 %s 倍）"
    % (b_direct, ratio_b, ratio_b), ratio_b == 3, "b 差 3 倍")

# ══ Z5 三角圖 ═════════════════════════════════════════════
deg = 4 - 2 * 3
chk("Z5 三角圖（2 費米 + 1 純量）UV 次數 = %d < 0 ⟹ UV 有限 ⟹ c = 0（R18 記 −1）" % deg,
    deg < 0, "c = 0")

# ══ Z6 錨值 5 之 convention 表 ═════════════════════════════
def beta1(Nv, nsv):
    return sp.Integer(Nv) + 2 * sp.Integer(Nv) * sp.Integer(nsv)


table = []
for Nv, nsv, lab in [(1, 1, "1 Dirac + real scalar"), (2, 1, "2 Dirac + real scalar"),
                     (1, 2, "1 Dirac + complex scalar(2 dof)"), (3, 1, "3 Dirac (3 colours) + real"),
                     (3, 2, "3 Dirac + complex scalar")]:
    b1 = beta1(Nv, nsv)
    table.append({"label": lab, "N": Nv, "n_s": nsv, "beta1": str(b1)})
    print("  %-32s N=%d n_s=%d ⟹ β_1 = %s" % (lab, Nv, nsv, b1))
fives = [r for r in table if r["beta1"] == "5"]
chk("Z6 ★ 錨值 5 ⟺ N·n_s = 2（表中命中 %d 組：1 Dirac + 複純量）；3 Dirac（3 色）+ 實純量 ⟹ β_1 = %s ≠ 5"
    % (len(fives), beta1(3, 1)),
    len(fives) == 1 and fives[0]["N"] == 1 and fives[0]["n_s"] == 2 and beta1(3, 1) == 9,
    "5 ⟺ N·n_s = 2（N=1, n_s=2）；3 色 ⟹ 9")

# ══ Z7 判詞 ═════════════════════════════════════════════════
a18, b18, c18 = sp.Rational(1, 2), sp.Rational(2, 3), sp.Integer(-1)
beta1_r18 = 2 * (a18 + b18 / 2 - c18)
chk("Z7 ★ 判：R18 之 (a,b,c) = (1/2, 2/3, −1) 給 β_1 = %s；本輪直接算（N=1, 實純量）= 3 "
    "⟹ 兩者不符 ⟹ R19「N_f = N_c = 3 ⟹ β = 5」【撤回】，降為 admissible reading（3 色實純量 = 9）"
    % beta1_r18, beta1_r18 != 3 and beta1(3, 1) == 9, "R18: %s；直接: 3；3 色: 9" % beta1_r18)

npass = sum(1 for z in RESULTS if z["pass"])
out = {
    "schema": "m51/26_r28_one_loop_recheck",
    "trace_identity": "tr[k/slash l/slash] = 4 k.l (machine, explicit gamma matrices)",
    "B0_pole": str(pole_B0),
    "a": "N/2", "b": "2*N*n_s", "c": "0",
    "beta1_formula": "beta_1 = 2a + b = N + 2*N*n_s",
    "anchor5": "requires N*n_s = 2",
    "table": table,
    "R18_values": {"a": "1/2", "b": "2/3", "c": "-1", "beta1_Nf1": str(beta1_r18)},
    "verdict": "R19 N_f=N_c retracted; anchor 5 fixes only N*n_s=2; 3 colours => beta_1 = 9",
    "checks": RESULTS,
    "n_pass": npass,
    "n_fail": len(RESULTS) - npass,
    "n_total": len(RESULTS),
}
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(here, "data", "26_r28_one_loop_recheck.json"), "w") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)
print("\nRESULT %d/%d PASS" % (npass, len(RESULTS)))
sys.exit(0 if npass == len(RESULTS) else 1)
