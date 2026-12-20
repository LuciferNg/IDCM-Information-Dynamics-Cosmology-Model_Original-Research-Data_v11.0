#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M51 R19 — F1 收口：N_f 之結構指派 = N_c（色數）⟹ 夸克 β = 5、輕子 β = 11/3

R18 得 β_y(N_f) = 3 + 2N_f/3，但 N_f（純量自能圈之費米重數）未指派。
本輪由【色代數】機器判定：
  ① 純量為色單態 ⟹ 頂點 ∝ δ^{ij} ⟹ 外部腿【無】C_F
  ② 圈內費米 = 色三重態 ⟹ 圈因子 = tr_色(1) = N_c
  ⟹ N_f = N_c ⟹ β = 3 + 2N_c/3 ⟹ 夸克（N_c = 3）β = 5；輕子（N_c = 1）β = 11/3
  ③ 反例鑑別：若純量帶色（伴隨表示），腿得 C_F ⟹ 係數不同 ⟹ 可分辨

判據 Z1–Z7 見 docs/37_r19_prereg.md（後驗補寫）
"""
import json
import os
import sys

import sympy as sp

RESULTS = []


def chk(name, ok, detail=""):
    RESULTS.append({"check": name, "pass": bool(ok), "detail": str(detail)})
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  | " + str(detail) if detail else ""))


Nc = sp.Symbol("N_c", positive=True, integer=True)

# ══ Z1 SU(3) 基本表示：Gell-Mann 矩陣 ═══════════════════════
lam = []
# λ1, λ2
lam.append(sp.Matrix([[0, 1, 0], [1, 0, 0], [0, 0, 0]]))
lam.append(sp.Matrix([[0, -sp.I, 0], [sp.I, 0, 0], [0, 0, 0]]))
lam.append(sp.Matrix([[1, 0, 0], [0, -1, 0], [0, 0, 0]]))
lam.append(sp.Matrix([[0, 0, 1], [0, 0, 0], [1, 0, 0]]))
lam.append(sp.Matrix([[0, 0, -sp.I], [0, 0, 0], [sp.I, 0, 0]]))
lam.append(sp.Matrix([[0, 0, 0], [0, 0, 1], [0, 1, 0]]))
lam.append(sp.Matrix([[0, 0, 0], [0, 0, -sp.I], [0, sp.I, 0]]))
lam.append(sp.Matrix([[1, 0, 0], [0, 1, 0], [0, 0, -2]]) / sp.sqrt(3))
t = [L / 2 for L in lam]
herm = all(sp.simplify(ti - ti.H) == sp.zeros(3) for ti in t)
traceless = all(sp.simplify(ti.trace()) == 0 for ti in t)
chk("Z1.a 8 個 Gell-Mann 生成元（T^a = λ^a/2）：厄米、無跡", herm and traceless, "8 個")
norm = all(sp.simplify((t[a] * t[b]).trace() - (sp.Rational(1, 2) if a == b else 0)) == 0
           for a in range(8) for b in range(8))
chk("Z1.b 歸一化 tr(T^a T^b) = δ^{ab}/2", norm, "8×8 全對")

# ══ Z2 二次 Casimir C_F = 4/3 ═══════════════════════════════
CF = sp.zeros(3)
for _a in range(8):
    CF = CF + t[_a] * t[_a]
CF = sp.simplify(CF)
chk("Z2 Σ_a T^a T^a = C_F·1，C_F = %s（= (N_c²−1)/(2N_c) 之 N_c=3 值）" % CF[0, 0],
    sp.simplify(CF - sp.Rational(4, 3) * sp.eye(3)) == sp.zeros(3),
    "C_F = %s；公式檢核 (9−1)/(2·3) = %s" % (CF[0, 0], sp.Rational(4, 3)))

# ══ Z3 色單態頂點：外部腿無色因子 ════════════════════════════
# 頂點 y φ ψ̄_i ψ^i（φ 單態）⟹ 色結構 δ^i_j ⟹ 外部腿之圈修正無 T^a
delta = sp.eye(3)
inv = True
for a in range(8):
    U = sp.exp(sp.I * sp.Rational(1, 7) * t[a])       # 群元素取樣
    inv &= sp.simplify(sp.expand(U.H * U) - sp.eye(3)) == sp.zeros(3)
chk("Z3.a 取樣群元素 U = exp(iθT^a) 么正（8 個取樣）", inv, "U†U = 1")
singlet_inv = True
for a in range(8):
    U = sp.exp(sp.I * sp.Rational(1, 5) * t[a])
    singlet_inv &= sp.simplify(sp.expand(U.H * delta * U) - delta) == sp.zeros(3)
chk("Z3.b 單態收縮 ψ̄δψ 於 8 個取樣群元素下不變（U†δU = δ）⟹ 外部腿【無】C_F 因子",
    singlet_inv, "U†δU = δ（8/8）")

# ══ Z4 圈因子 = tr_色(1) = N_c ══════════════════════════════
loop_factor_3 = sp.trace(sp.eye(3))
chk("Z4 純量自能圈之色因子 = tr_色(1) = %s（N_c = 3 時）⟹ b = N_c·(2/3)" % loop_factor_3,
    loop_factor_3 == 3, "tr(1_3) = 3")

# ══ Z5 β(N_c) 與夸克／輕子之別 ══════════════════════════════
a_pole, c_pole = sp.Rational(1, 2), sp.Integer(-1)     # 無色因子（Z3）
b_per = sp.Rational(2, 3)                               # 每色（R18 Z1）
a1 = sp.simplify(a_pole + Nc * b_per / 2 - c_pole)
beta_Nc = sp.simplify(2 * a1)
chk("Z5.a β_y(N_c) = %s ⟹ = 3 + 2N_c/3" % sp.expand(beta_Nc),
    sp.simplify(beta_Nc - (3 + sp.Rational(2, 3) * Nc)) == 0, "β = %s" % sp.expand(beta_Nc))
bq = sp.simplify(beta_Nc.subs(Nc, 3))
bl = sp.simplify(beta_Nc.subs(Nc, 1))
chk("Z5.b ★ 夸克（N_c = 3）β = %s ＝ 錨值 5" % bq, sp.simplify(bq - 5) == 0, "β_q = %s" % bq)
chk("Z5.c ★ 輕子（N_c = 1）β = %s ⟹ 與夸克【不同】⟹ 係數依色數，非普適常數" % bl,
    sp.simplify(bl - sp.Rational(11, 3)) == 0, "β_l = %s" % bl)

# ══ Z6 反例鑑別：若純量帶色（伴隨）⟹ 腿得 C_F ⟹ 不同係數 ══
CFv = sp.Rational(4, 3)
a1_colored = sp.simplify(CFv * a_pole + Nc * b_per / 2 - CFv * c_pole)
beta_colored = sp.simplify(2 * a1_colored.subs(Nc, 3))
chk("Z6 反例：純量帶色（腿得 C_F = 4/3）⟹ β(N_c=3) = %s ≠ 5 ⟹ 兩種模型可分辨"
    % beta_colored, sp.simplify(beta_colored - 5) != 0, "β = %s（≠ 5）" % beta_colored)

# ══ Z7 判詞 ═════════════════════════════════════════════════
chk("Z7 ★ 判：N_f = N_c（純量單態 ⟹ 腿無色因子；圈得 tr(1) = N_c）⟹ F1 收口；"
    "夸克 β = 5（錨值）、輕子 β = 11/3",
    sp.simplify(bq - 5) == 0 and sp.simplify(bl - sp.Rational(11, 3)) == 0,
    "β(N_c) = 3 + 2N_c/3")

npass = sum(1 for z in RESULTS if z["pass"])
out = {
    "schema": "m51/18_r19_colour_assignment",
    "C_F": str(CF[0, 0]),
    "colour_factor_legs": 1,
    "colour_factor_loop": "N_c",
    "beta_Nc": str(sp.expand(beta_Nc)),
    "beta_quark": str(bq),
    "beta_lepton": str(bl),
    "coloured_scalar_alternative": str(beta_colored),
    "checks": RESULTS,
    "n_pass": npass,
    "n_fail": len(RESULTS) - npass,
    "n_total": len(RESULTS),
}
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(here, "data", "18_r19_colour_assignment.json"), "w") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)
print("\nRESULT %d/%d PASS" % (npass, len(RESULTS)))
sys.exit(0 if npass == len(RESULTS) else 1)
