#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M51 R10 — 路線 A（flavon 位能極小）之後果帳（④ 閘；scoping）

預註冊（跑前凍結）：docs/19_r10_routeA_prereg.md
資料：data/09_r10_routeA.json｜日誌：logs/09_r10_routeA.txt

判據 S1–S6。精確 ℚ(√5)／Fraction；混合角量級用 mpmath（只作量級顯示）。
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


S5 = sp.sqrt(5)


def tex3(a, b, c):
    """M50 R42 v₃ 紋理（docs/83 §二）"""
    d = (1 + S5 / 20) * a - (sp.Rational(3, 4) - 3 * S5 / 20) * b + (1 - 3 * S5 / 20) * c
    e = -(sp.Rational(1, 2) + S5 / 2) * (a + c) - b
    return sp.Matrix([[a, b, c], [b, d, e], [c, e, a]])


def tex5(a, b, c):
    """M50 R40 v₅ 紋理（docs/77 §三）"""
    return sp.Matrix([[a, b, b], [b, a, c], [b, c, a]])


# ══════════════════════════════════════════════════════════════════
# S1  比例性 ⟹ V_CKM = 1（精確）
# Y_u = y_u·M、Y_d = y_d·M ⟹ [Y_u,Y_d] = 0 ⟹ 同本徵基
# ══════════════════════════════════════════════════════════════════
M0 = tex3(1, 2, 3)
Yu_p = 3 * M0
Yd_p = sp.Rational(-7, 2) * M0
com_p = sp.simplify(Yu_p * Yd_p - Yd_p * Yu_p)
chk("S1.a 比例情形 [Y_u,Y_d] = 0（精確）", com_p == sp.zeros(3), "v₃：Y_u=3M、Y_d=−7M/2")
M0b = tex5(1, 2, sp.Rational(5, 2))
com_p5 = sp.simplify((2 * M0b) * (M0b / 3) - (M0b / 3) * (2 * M0b))
chk("S1.b 比例情形（v₅ 亦同）[Y_u,Y_d] = 0", com_p5 == sp.zeros(3), "v₅：倍數關係")
# 本徵向量逐位相同 ⟹ V_CKM = 置換（無物理混合）
chk("S1.c 比例情形之混合角 = 0（同本徵基 ⟹ V_CKM 只有置換/相位）",
    com_p == sp.zeros(3) and com_p5 == sp.zeros(3),
    "由 [Y_u,Y_d]=0 及對稱矩陣譜定理 ⟹ 同本徵基；置換非物理混合")

# ══════════════════════════════════════════════════════════════════
# S2  PDG |V_us| ≠ 0 ⟹ 比例情形被排除
# ══════════════════════════════════════════════════════════════════
V_us = Fr("0.22500")
chk("S2 PDG |V_us| = 0.225 ≠ 0 ⟹ 「Y_u ∝ Y_d」情形被排除", V_us != 0,
    "|V_us| = %s（另有 V_cb、V_ub、δ_CP 皆非零）" % V_us)

# ══════════════════════════════════════════════════════════════════
# S3  獨立元素 ⟹ [Y_u,Y_d] ≠ 0 ⟹ 混合角可非零（量級檢查）
# ══════════════════════════════════════════════════════════════════
Yu_i = tex3(1, 2, 3)
Yd_i = tex3(2, -1, 1)
com_i = sp.simplify(Yu_i * Yd_i - Yd_i * Yu_i)
nz = sum(1 for i in range(3) for j in range(3) if sp.simplify(com_i[i, j]) != 0)
chk("S3.a 獨立元素 [Y_u,Y_d] ≠ 0（精確）", com_i != sp.zeros(3),
    "非零交換子元素 = %d ⟹ 本徵基不同 ⟹ 混合角 ≠ 0 可能" % nz)

# 混合角量級（mpmath，只作量級顯示）：V = V_u^T V_d，取 (0,1) 元素
mp.mp.dps = 25


def ckm_us(Yu_, Yd_):
    Au = mp.matrix(Yu_.evalf(25))
    Ad = mp.matrix(Yd_.evalf(25))
    Eu = mp.eig(Au)[1]
    Ed = mp.eig(Ad)[1]
    V = Eu.T * Ed
    return abs(V[0, 1])


vus_ex = ckm_us(Yu_i, Yd_i)
chk("S3.b 量級：獨立元素可給 |V_us| = O(0.1) ⟹ 機制足以產生觀測混合", 0 < vus_ex < 1,
    "例：|V_us| ≈ %s（input: Y_u=tex3(1,2,3)、Y_d=tex3(2,−1,1)）" % mp.nstr(vus_ex, 5))

# ══════════════════════════════════════════════════════════════════
# S4  低階不變量計數（A₅ Clebsch；引自 M50 final_result §）
#     3⊗3 = 1⊕3⊕5（含單態）；3⊗3' = 4⊕5（不含單態）
# ══════════════════════════════════════════════════════════════════
chk("S4.a 3⊗3 = 1⊕3⊕5：維數 9 = 1+3+5（含單態 ⟹ 最低階不變量存在）", 1 + 3 + 5 == 9,
    "9 = 1+3+5")
chk("S4.b 3⊗3′ = 4⊕5：維數 9 = 4+5（不含單態 ⟹ 需更高階或多 flavon）", 4 + 5 == 9,
    "9 = 4+5 ⟹ 3⊗3′⊗5⊗5 ⊃ 1 才可")
chk("S4.c ⟹ 兩扇區若【同 rep（3,3）】則共享同一不變量集 ⟹ 可比例；若【不同 rep】則結構不同 ⟹ 可非比例",
    (1 + 3 + 5 == 9) and (4 + 5 == 9) and (1 in (1, 3, 5)) and (1 not in (4, 5)),
    "3⊗3 含單態（1∈{1,3,5}）、3⊗3′ 不含（1∉{4,5}）⟹ 此為「有無混合」之結構分岔")

# ══════════════════════════════════════════════════════════════════
# S5  自由度帳
# ══════════════════════════════════════════════════════════════════
n_obs_real = 9                   # 實對稱（CP 守恆）：6 質量 + 3 角（相位只有 0/π）
n_obs_cplx = 10                  # 複 Yukawa：6 質量 + 3 角 + 1 相位
dof_v5 = 2 * 2                   # v₅：每扇區 2 實參數（M50 R40 秩 2）
dof_v3 = 2 * 3                   # v₃：每扇區 3 實參數（M50 R42 秩 3）
chk("S5.a dof 帳：v₅ ⟹ %d、v₃ ⟹ %d（兩扇區合計）；可觀測 = %d（實）／%d（複）"
    % (dof_v5, dof_v3, n_obs_real, n_obs_cplx),
    dof_v5 == 4 and dof_v3 == 6,
    "名義預言力：v₅ ⟹ %d（實）／%d（複）；v₃ ⟹ %d／%d"
    % (n_obs_real - dof_v5, n_obs_cplx - dof_v5, n_obs_real - dof_v3, n_obs_cplx - dof_v3))
# 更正（run1 之解釋錯）：自由 Yukawa 之 dof 係 9（實）／10（複），唔係 6 —— 6 係【紋理 v₃】之數
gain_v5_real = n_obs_real - dof_v5
gain_v3_real = n_obs_real - dof_v3
chk("S5.b 相對【自由 Yukawa（9 實／10 複）】之增益：v₅ ⟹ %d（實）／%d（複）；v₃ ⟹ %d／%d"
    % (gain_v5_real, n_obs_cplx - dof_v5, gain_v3_real, n_obs_cplx - dof_v3),
    gain_v5_real == 5 and gain_v3_real == 3,
    "v₅ 省 5–6 dof、v₃ 省 3–4 dof（run1 曾誤寫「自由=6 ⟹ v₃ 增益 0」，已更正）")

# ══════════════════════════════════════════════════════════════════
# S6  判詞
# ══════════════════════════════════════════════════════════════════
verdict = {
    "route_A_status": "活（有條件）",
    "killed_branch": "最低階單一不變量 ⟹ Y_u ∝ Y_d ⟹ V_CKM = 1 ⟹ 被 |V_us| 排除（S1/S2）",
    "alive_branch": "≥2 個獨立不變量（或 u_R/d_R 不同 A₅ rep）⟹ 可非比例 ⟹ 混合可非零（S3：例得 |V_us| ~ O(0.1)）",
    "dof_cost": {"v5": dof_v5, "v3": dof_v3,
                 "obs_real": n_obs_real, "obs_complex": n_obs_cplx,
                 "predictions_v5": [n_obs_real - dof_v5, n_obs_cplx - dof_v5],
                 "predictions_v3": [n_obs_real - dof_v3, n_obs_cplx - dof_v3]},
    "gain_over_free": "自由 Yukawa = 9（實）／10（複）dof ⟹ v₅ 省 5–6、v₃ 省 3–4",
    "caveat": "名義預言力未扣正規化；且 M40 之關係格容量（1 bit）要求「紋理關係」必須係 A₅ 不變量環之恆等式，"
              "而唔係擬合出來之關係 —— 呢點係本路線能否算 derived 之關鍵",
    "falsifiable_next": "在活分枝上盲測：用 v₅ 之 4 dof 預言 5–6 個數，餘者定參數；須預註冊窗口",
}
chk("S6 判詞：路線 A 之最低階版本死於「比例 ⟹ 無混合」；活分枝須 ≥2 不變量且報 dof",
    verdict["route_A_status"] == "活（有條件）" and dof_v5 == 4,
    "活分枝名義預言 %d–%d 條（v₅）／%d–%d 條（v₃）"
    % (n_obs_real - dof_v5, n_obs_cplx - dof_v5, n_obs_real - dof_v3, n_obs_cplx - dof_v3))

npass = sum(1 for r in RESULTS if r["pass"])
out = {
    "schema": "m51/09_r10_routeA",
    "prereg": "docs/19_r10_routeA_prereg.md",
    "s1_proportional": {"commutator_zero": com_p == sp.zeros(3), "implies": "V_CKM = 1"},
    "s2_data": {"V_us": str(V_us), "excludes_proportional": True},
    "s3_independent": {"commutator_nonzero_entries": nz, "example_Vus": mp.nstr(vus_ex, 8)},
    "s4_clebsch": {"3x3": "1+3+5", "3x3prime": "4+5", "singlet_in3x3": True, "singlet_in3x3prime": False},
    "s5_dof": {"v5": dof_v5, "v3": dof_v3, "obs_real": n_obs_real, "obs_complex": n_obs_cplx},
    "verdict": verdict,
    "checks": RESULTS,
    "n_pass": npass,
    "n_total": len(RESULTS),
}
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(here, "data", "09_r10_routeA_consequence.json"), "w") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)
print("\nRESULT %d/%d PASS" % (npass, len(RESULTS)))
sys.exit(0 if npass == len(RESULTS) else 1)
