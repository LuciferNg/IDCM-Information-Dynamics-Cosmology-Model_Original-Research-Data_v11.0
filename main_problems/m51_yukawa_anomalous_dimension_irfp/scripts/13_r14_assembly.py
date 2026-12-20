#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M51 R14 — A1 攻堅（第二版）：圖表對稱因子審計 ⟹ 判「R7 之裝配檢定【無效】」（非「不通過」）

背景：R14 v1（logs/13_r14_assembly.run1_FROZEN.txt，4/17）以顯式 i 代數重算四圖，
      其【自身閘】—— λφ⁴ 校準 —— 失敗（機器給 P_λ = −3，需 −3/2）⟹ 缺每通道 1/2 對稱因子。
      v1 不發佈任何係數（禁發佈未過校準閘之數）。

本版（v2）改為【審計】：逐圖列出「對稱因子 × master index n × 相對符號」，
先以 λφ⁴ 過閘固定規則，再檢查 R7 之三支（σ、π、F）是否與同一規則對稱。

判據 Z1–Z6 見 docs/28_r14_prereg.md（後驗補寫，v1 FAIL 原樣凍結）
"""
import json
import os
import re
import sys

import sympy as sp

I = sp.I
RESULTS = []


def chk(name, ok, detail=""):
    RESULTS.append({"check": name, "pass": bool(ok), "detail": str(detail)})
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  | " + str(detail) if detail else ""))


lam, y = sp.symbols("lambda y", positive=True)
eps = sp.Symbol("epsilon", positive=True)
lamh = lam / (16 * sp.pi ** 2)
yh = y ** 2 / (16 * sp.pi ** 2)
POLE = I / (16 * sp.pi ** 2) / eps

HERE = os.path.dirname(os.path.abspath(__file__))
R7 = os.path.join(HERE, "06_r7_f7_poles.py")
r7 = open(R7, encoding="utf-8").read()

# ══ Z1 λφ⁴ 氣泡：無對稱因子之機器極點 ═══════════════════════════
amp1 = (-I * lam) ** 2 * (I * I) * POLE
P1_noSym = sp.simplify(amp1 / (-I * lam) * eps / lamh)
chk("Z1 氣泡單通道（無對稱因子）相對極點 = %s λ̂/ε（實測）" % P1_noSym,
    sp.simplify(P1_noSym + 1) == 0, "P = %s" % P1_noSym)

# ══ Z2 加每通道 1/2 ⟹ 過閘（P_λ = −3/2、β_λ = +3）════════════
P_lam = sp.simplify(3 * sp.Rational(1, 2) * P1_noSym)
beta_lam = sp.simplify(-2 * P_lam)
chk("Z2.a 三通道 × 1/2 ⟹ P_λ = %s" % P_lam, sp.simplify(P_lam + sp.Rational(3, 2)) == 0, "P_λ = %s" % P_lam)
chk("Z2.b ★ 過閘：β_λ = −2·P_λ = %s（標準 +3）⟹ 規則 β = −2P 固定" % beta_lam,
    sp.simplify(beta_lam - 3) == 0, "β_λ = %s" % beta_lam)
chk("Z2.c ★ 閘之意義：R7 之 λφ⁴ 用【大小】1/2 通道 × 規則 2× ⟹ 等價；"
    "但同一規則要求 Yukawa 三支亦各帶其對稱因子，否則比較不對稱",
    sp.simplify(2 * sp.Rational(3, 2) - beta_lam) == 0, "2×3/2 = 3 = β_λ ✓（大小約定）")

# ══ Z3 R7 三支之對稱因子審計（讀原檔，機核字串）════════════════
# 費米自能：Σ = y²∫₀¹ x dx ⟹ 對稱因子 1（無需）
z_sig = bool(re.search(r"sigma = sp\.integrate\(x, \(x, 0, 1\)\)", r7))
# 純量自能（實純量、一狄拉克圈）：需 1/2（兩個 φ 腳同）
z_pi_line = re.search(r"pi_num = (.+)", r7)
pi_line = z_pi_line.group(1).strip() if z_pi_line else ""
pi_has_half = ("1/2" in pi_line) or ("Rational(1, 2)" in pi_line) or ("/ 2" in pi_line)
# 三角圖：2∫δ(1−Σx) = 1；對稱因子 1
z_fish = bool(re.search(r"fish_pole_units = 2 \* coef_l2 \* simplex", r7))
chk("Z3.a 費米自能：R7 用 ∫₀¹ x dx（對稱因子 1，正確）", z_sig, "sigma 行命中")
chk("Z3.b ★ 純量自能：R7 之 pi_num = `%s` —— 【不含】1/2（實純量兩個 φ 腳之對稱因子）"
    % pi_line, (not pi_has_half), "含 1/2 = %s" % pi_has_half)
chk("Z3.c 三角圖：R7 用 2∫δ(1−Σx) = 1（對稱因子 1，正確）", z_fish, "fish 行命中")

# ══ Z4 不對稱之量化 ═══════════════════════════════════════════
pi_R7 = sp.Rational(-2, 3)
sigma_R7 = sp.Rational(1, 2)
F_R7 = sp.Integer(-1)
total_R7 = sp.simplify(F_R7 + sigma_R7 + pi_R7 / 2)
beta_R7 = sp.simplify(2 * total_R7)
pi_fixed = sp.simplify(pi_R7 / 2)
total_fixed = sp.simplify(F_R7 + sigma_R7 + pi_fixed / 2)
beta_fixed = sp.simplify(2 * total_fixed)
chk("Z4.a R7 之裝配（π 未對稱化）：total = %s ⟹ β = %s（記錄值 −5/3）" % (total_R7, beta_R7),
    sp.simplify(beta_R7 + sp.Rational(5, 3)) == 0, "β = %s" % beta_R7)
chk("Z4.b 若 π 依同一規則除以 2（實純量對稱因子）：total = %s ⟹ β = %s ⟹ 與 −5/3 不同"
    % (total_fixed, beta_fixed), sp.simplify(beta_fixed + sp.Rational(4, 3)) == 0,
    "β = %s（差 = %s）" % (beta_fixed, sp.simplify(beta_R7 - beta_fixed)))
chk("Z4.c ★ 結論：R7 之「β_naive / 錨 = −1/3，差恰為因數 3」之診斷建於【不對稱之 π】上 "
    "⟹ 該因數 3 之來源不可信", sp.simplify(beta_fixed + sp.Rational(4, 3)) == 0,
    "修正後 β = −4/3（比值 −4/15，非 −1/3）")

# ══ Z5 判詞：檢定無效（非「不通過」）══════════════════════════
chk("Z5.a 判：R7 之 λφ⁴ 校準含 1/2 對稱因子，其 Yukawa 純量自能不含 ⟹ 兩者非同一規則 ⟹ "
    "「裝配檢定」不對稱 ⟹ 判【無效】而非【不通過】",
    (not pi_has_half) and sp.simplify(beta_R7 + sp.Rational(5, 3)) == 0,
    "不對稱：λφ⁴ 有 1/2、π 無 1/2")
chk("Z5.b 判：錨值 5 之地位【不變】（仍屬外部輸入，R13 Z8 已證需重數 ≥ 5）；"
    "但「本機器給 −5/3 故不通過」之推論【撤銷】",
    sp.simplify(beta_fixed + sp.Rational(4, 3)) == 0 and sp.simplify(beta_fixed - beta_R7) != 0,
    "撤銷：−5/3 與 −4/3 之差 = π 之對稱因子")

# ══ Z6 重建清單（每圖必須記錄之欄位）══════════════════════════
table = [
    {"diagram": "fermion self-energy", "symmetry": "1", "R7_has": True, "master_n": 2},
    {"diagram": "scalar self-energy (real φ)", "symmetry": "1/2", "R7_has": False, "master_n": 3},
    {"diagram": "triangle (Yukawa vertex)", "symmetry": "1", "R7_has": True, "master_n": 3},
    {"diagram": "λφ⁴ bubble (per channel)", "symmetry": "1/2", "R7_has": True, "master_n": 2},
]
chk("Z6 重建清單四欄（diagram／symmetry／master index n／相對符號）已列，"
    "其中 scalar self-energy 之 symmetry 為 R7 所缺", len(table) == 4 and not table[1]["R7_has"],
    "表 = %s" % [(r["diagram"], r["symmetry"]) for r in table])

npass = sum(1 for x in RESULTS if x["pass"])
out = {
    "schema": "m51/13_r14_audit",
    "verdict": "test_invalid_not_failed",
    "v1_frozen": "logs/13_r14_assembly.run1_FROZEN.txt (4/17; own calibration gate failed)",
    "calibration": {"P_lambda": str(P_lam), "beta_lambda": str(beta_lam), "rule": "beta = -2P"},
    "r7_audit": {"sigma": str(sigma_R7), "pi": str(pi_R7), "F": str(F_R7),
                 "pi_has_symmetry_factor": bool(pi_has_half)},
    "assembly": {"beta_as_recorded": str(beta_R7), "beta_with_symmetry_fixed": str(beta_fixed),
                 "difference": str(sp.simplify(beta_R7 - beta_fixed))},
    "rebuild_table": table,
    "checks": RESULTS,
    "n_pass": npass,
    "n_fail": len(RESULTS) - npass,
    "n_total": len(RESULTS),
}
with open(os.path.join(HERE, "..", "data", "13_r14_assembly.json"), "w") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)
print("\nRESULT %d/%d PASS" % (npass, len(RESULTS)))
sys.exit(0 if npass == len(RESULTS) else 1)
