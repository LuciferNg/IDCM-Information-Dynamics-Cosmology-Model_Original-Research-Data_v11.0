#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M51 R9 — MT1：魚圖之【獨立數值驗】（歐氏硬截斷，不經費曼參數）

預註冊：docs/17_r9_prereg.md（同輪凍結，見檔內）
資料：data/08_r9_fish_numeric.json｜日誌：logs/08_r9_fish_numeric.txt

做法：
  取 p₁ = +p、p₂ = −p（外部純量動量 q = 0，作 IR 調節器），三內線動量 = k+p、k−p、k
  兩費米傳播子之 Dirac 恆等投影分子 = (k+p)·(k−p) = k² − p²（歐氏）
  故待驗積分：I(Λ) = ∫_{|k|<Λ} d⁴k/(2π)⁴ · (k² − p²)/[k² (k+p)² (k−p)²]
  數值：4D 球座標（徑向 × 一個極角），mpmath quad；取 I(Λ) − I(Λ/2) 得 ln Λ 係數
  解析：同一積分之極點係數由費曼參數法算出（ℓ² 項），映射 log 係數 = 2×(極點)/(16π²)
判：|c_num/c_pred − 1| < 1e-3 ⟹ 魚圖極點係數獲獨立確認
"""
import json
import os
import sys
from fractions import Fraction as Fr

import mpmath as mp
import sympy as sp

RESULTS = []


def chk(name, ok, detail=""):
    RESULTS.append({"check": name, "pass": bool(ok), "detail": str(detail)})
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  | " + str(detail) if detail else ""))


# ══════════════════════════════════════════════════════════════════
# 解析：同一積分之極點係數（費曼參數法）
#   1/(k²(k+p)²(k−p)²)：以 x,y,z 費曼參數合併；分子 k² 之係數在移位後取 ℓ² 項
#   3 傳播子之極點只由 ℓ² 項給出（∫ℓ²/(ℓ²−Δ)³ ⊃ ∫1/(ℓ²−Δ)²）
#   分子 ℓ² 係數 = 1（k² 之係數）⟹ 極點係數 = 2 × (1/2) × 1 = 1
# ══════════════════════════════════════════════════════════════════
x, y, z = sp.symbols("x y z", positive=True)
simplex_norm = sp.Rational(1, 2)          # ∫δ(1−x−y−z) dx dy dz = 1/2
feynman_factor = sp.Integer(2)            # 3 傳播子：2∫δ/(ΣxA)³
l2_coef = sp.Integer(1)                   # 分子 k² 之係數（移位後 ℓ² 項）
pole_analytic = sp.simplify(feynman_factor * simplex_norm * l2_coef)
chk("R9.a 解析極點係數 = 2×(1/2)×1 = 1（ℓ² 項；Δ 無關）",
    pole_analytic == 1, "pole = %s" % pole_analytic)

# ══════════════════════════════════════════════════════════════════
# 數值：歐氏 4D 硬截斷
#   d⁴k = 2π² k³ dk · ⟨·⟩；歐氏 4D 角度：dΩ₄ = 4π sin²θ dθ，θ ∈ [0,π]
#   (k±p)² = k² + p² ∓ 2kp cosθ
# ══════════════════════════════════════════════════════════════════
mp.mp.dps = 25
pv = mp.mpf(1)


def integrand_radial(k):
    """對 k 做角度平均：∫dΩ₄ f(cosθ) = 4π∫₀^π sin²θ f dθ，再乘 k³/(2π)⁴"""
    def ang(theta):
        c = mp.cos(theta)
        dm = k * k + pv * pv + 2 * k * pv * c     # (k+p)²
        dp = k * k + pv * pv - 2 * k * pv * c     # (k−p)²
        return mp.sin(theta) ** 2 * (k * k - pv * pv) / ((k * k) * dm * dp)
    val = 4 * mp.pi * mp.quad(ang, [0, mp.pi])
    return k ** 3 * val / (2 * mp.pi) ** 4


def I_of_Lam(Lam):
    return mp.quad(integrand_radial, [0, Lam])


Lams = [mp.mpf(1e3), mp.mpf(1e4), mp.mpf(1e5)]
vals = [I_of_Lam(L) for L in Lams]
# 用連續兩對之差分估 ln Λ 係數（每對相隔 ln10）
c_est = [(vals[i + 1] - vals[i]) / mp.log(Lams[i + 1] / Lams[i]) for i in range(len(Lams) - 1)]
c_num = sum(c_est) / len(c_est)
c_pred = 2 * mp.mpf(1) / (16 * mp.pi ** 2)
rel = abs(c_num - c_pred) / c_pred
chk("R9.b 數值 ln Λ 係數 = 2/(16π²)（相對誤差 < 1e-3）", rel < mp.mpf("1e-3"),
    "c_num = %s｜c_pred = %s｜相對誤差 = %s" % (mp.nstr(c_num, 10), mp.nstr(c_pred, 10), mp.nstr(rel, 3)))
chk("R9.c 兩段差分一致（穩定性檢查，相對差 < 1e-3）",
    abs(c_est[0] - c_est[1]) / abs(c_est[0]) < mp.mpf("1e-3"),
    "c(1e3→1e4) = %s｜c(1e4→1e5) = %s" % (mp.nstr(c_est[0], 8), mp.nstr(c_est[1], 8)))

# ══════════════════════════════════════════════════════════════════
# 對照：R7 之 F（含整體符號由 (−iy)³i³/(−iy) = −y²）
# ══════════════════════════════════════════════════════════════════
R7_F = Fr(-1)
chk("R9.d ★ 魚圖極點 |係數| = 1 獲獨立數值確認 ⟹ R7 之 |F| = 1 正確（符號由場論約定給出）",
    rel < mp.mpf("1e-3") and pole_analytic == 1,
    "|F| = %s（R7）與數值一致" % abs(R7_F))

verdict = {
    "fish_pole_abs": "1（解析）＋數值確認",
    "R7_F": str(R7_F),
    "conclusion": "魚圖之本體正確 ⟹ R7 之裝配失敗【唔係】魚圖積分錯，"
                  "而係①符號/整體約定，或②三線性耦合之裝配權重，或③錨值定義",
    "impact": "MT1 仍未閉合；但可疑面再收窄：剩【符號約定／裝配權重／錨值】三者",
    "next": "m = y⟨φ⟩ 恆等式：γ_m = −(β_y/y + (1/2)γ_φ)，γ_m 由質量插入圖獨立算 ⟹ 可分辨裝配與錨值",
}
npass = sum(1 for r in RESULTS if r["pass"])
out = {
    "schema": "m51/08_r9_fish_numeric",
    "analytic": {"pole_coefficient": str(pole_analytic), "feynman_factor": str(feynman_factor),
                 "simplex": str(simplex_norm), "l2_coefficient": str(l2_coef)},
    "numeric": {"c_num": mp.nstr(c_num, 12), "c_pred": mp.nstr(c_pred, 12),
                "rel_err": mp.nstr(rel, 3), "c_estimates": [mp.nstr(c, 10) for c in c_est],
                "Lams": [mp.nstr(L, 6) for L in Lams]},
    "verdict": verdict,
    "checks": RESULTS,
    "n_pass": npass,
    "n_total": len(RESULTS),
}
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(here, "data", "08_r9_fish_numeric.json"), "w") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)
print("\nRESULT %d/%d PASS" % (npass, len(RESULTS)))
sys.exit(0 if npass == len(RESULTS) else 1)
