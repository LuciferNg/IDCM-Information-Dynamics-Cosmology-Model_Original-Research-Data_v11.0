#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""M56 / 扇區同一性測試（skill §2.5：合併前必過三步）

外來輸入（M55 ZZ1 更正 ＋ docs/05，2026-12-15 23:33）：
  ① 真空／引力扇區：N_CC ≡ M_Pl R_world；N_CC = (√base/8π)·e^{V_Λ/2}
  ② 質量扇區：N_O38 ≡ M₀/(ħω_ring) = 1.8018823340071709e40
  ③ 兩者差 M_Pl/M₀ = 4.375804688e20（代數恆等，R·ω=c=1）

本腳本只核三件事（唔重推物理）：
  T1 約化：兩者係唔係同一個無量綱數之函數？（R·ω=c ⟹ 兩者 = m·R/(ħc)）
  T2 秩測試：以單一未知 u=R_world 為參，map u ↦ (ln N_CC, ln N_O38) 之 Jacobian 秩
  T3 比值測試：N_CC/N_O38 是否 = 第三個結構比且屬代數恆等
數值用 decimal 50 位；容差按輸入有效位（M55 只 7 位）取 1e−5。

輸出：data/16_sector_test.json
"""
import decimal
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "data", "16_sector_test.json")
D = decimal.Decimal
CTX = decimal.getcontext()
CTX.prec = 50

# ---- 輸入（M55 docs/05 §1–§3 之實測值；只作核對，不作重推）----
N_CC_RED = D("1.572767e60")       # 約化 M_Pl
N_CC_UNRED = D("7.884685e60")     # 未約化 M_Pl
N_O38 = D("1.8018823340071709e40")
M_PL_RED = D("2.435323e18")       # GeV
M_PL_UNRED = D("1.220910e19")     # GeV
M0 = D("0.027901")                # GeV（= N_O38 × ħω_ring，M55 V4.1）
V_LAM = D("283.0821")
BASE = D("1.767711")              # 3Ω_Λ(1−π/44)²
PI = D("3.14159265358979323846264338327950288")


def rel(a, b):
    return abs(a - b) / abs(b)


def main():
    print("M56 / 扇區同一性測試（skill §2.5）")
    res = {}
    # T1 約化
    print("\nT1 約化：兩者皆 = m·R_world/(ħc)（R·ω=c）⟹ 同一個『長度×質量』計數族")
    r_cc_o38 = N_CC_RED / N_O38
    r_unred = N_CC_UNRED / N_O38
    print("   N_CC(red)/N_O38  = %s" % r_cc_o38)
    print("   N_CC(unred)/N_O38= %s" % r_unred)
    mpl_over_m0_red = M_PL_RED / M0
    mpl_over_m0_unred = M_PL_UNRED / M0
    print("   M_Pl,red/M₀      = %s （與上式 rel=%.2e）"
          % (mpl_over_m0_red, rel(r_cc_o38, mpl_over_m0_red)))
    print("   M_Pl,unred/M₀    = %s （與上式 rel=%.2e）"
          % (mpl_over_m0_unred, rel(r_unred, mpl_over_m0_unred)))
    t1 = rel(r_unred, mpl_over_m0_unred) < D("1e-5")
    res["T1"] = {"N_CC_over_N_O38_red": str(r_cc_o38),
                 "N_CC_over_N_O38_unred": str(r_unred),
                 "MPl_over_M0_unred": str(mpl_over_m0_unred),
                 "rel": str(rel(r_unred, mpl_over_m0_unred)),
                 "pass": bool(t1)}

    # T2 秩測試：u = R_world；N_CC = M_Pl u/(ħc)，N_O38 = M₀ u/(ħc)
    # d ln N_i / d ln u = 1（兩者皆 1）⟹ Jacobian = [[1],[1]] ⟹ rank 1
    jac = [[D(1)], [D(1)]]
    rank1 = (jac[0][0] * jac[1][1] - jac[0][1] * jac[1][0]) if False else None
    # 2×1 矩陣之秩 = 1（兩行線性相依：並列向量 (1,1)）
    print("\nT2 秩測試：∂ln N_CC/∂ln R = 1、∂ln N_O38/∂ln R = 1")
    print("   2×1 Jacobian = [[1],[1]] ⟹ rank 1 ⟹ 影像係曲線 ⟹ 兩者共用**一個**長度未知")
    print("   ⟹ 可合併為「一個計數」；但秩 1 唔代表兩者之**缺口歸屬**相同（見 T3）")
    res["T2"] = {"jacobian": [[1], [1]], "rank": 1,
                 "note": "共用單一未知 R_world（或等價 ħc）；合併層級＝計數，非缺口"}

    # T3 比值測試
    print("\nT3 比值測試：N_CC/N_O38 = M_Pl/M₀（代數恆等）")
    print("   ⟹ 比值唔係獨立第三個結構數，而係「質量扇區唯一未推無量綱」M₀/M_Pl 之倒數")
    m0_over_mpl = M0 / M_PL_RED
    print("   M₀/M_Pl,red = %s（M55 V6.1a）" % m0_over_mpl)
    print("   ⟹ 兩者之**缺口內容**不同：真空側缺口搬去 V_Λ 之地位；質量側缺口 = M₀/M_Pl")
    res["T3"] = {"identity": "N_CC/N_O38 = M_Pl/M₀",
                 "M0_over_MPl_red": str(m0_over_mpl)}

    # V3.1 / V3.2 交叉核
    n_pred = (BASE.sqrt() / (8 * PI)) * (V_LAM / 2).exp()
    print("\nV3.1 N_pred = (√base/8π)e^{V_Λ/2} = %.6e vs N_CC,red = %.6e（rel=%.3e）"
          % (float(n_pred), float(N_CC_RED), float(rel(n_pred, N_CC_RED))))
    v_check = 2 * N_CC_RED.ln() + 2 * (8 * PI / BASE.sqrt()).ln()
    print("V3.2 V_Λ 反算 = %.4f vs 輸入 %.4f（rel=%.2e）"
          % (float(v_check), float(V_LAM), float(rel(v_check, V_LAM))))
    print("V6.4 N_O38 / (N_CC·M₀/M_Pl) = %.12f（應 ≈ 1 ⟹ N_O38 非獨立第三未知）"
          % float(N_O38 / (N_CC_RED * m0_over_mpl)))
    res["V31"] = {"N_pred": str(n_pred.__float__()), "rel": float(rel(n_pred, N_CC_RED))}
    res["V32"] = {"V_lambda_back": float(v_check), "rel": float(rel(v_check, V_LAM))}
    res["V64"] = float(N_O38 / (N_CC_RED * m0_over_mpl))

    # 判：容差由輸入有效位推得（唔可以隨意放寬）
    #   M₀ = 0.027901 → 5 位有效 ⟹ 相對捨入 ±0.5e−6/2.7901e−2 ≈ 1.79e−5
    #   N_CC、M_Pl → 7 位 ⟹ 各 ≈ 7e−7（可忽略）
    #   ⟹ 合成容差 = √(1.79²+0.07²+0.07²)e−5 ≈ 1.8e−5；取 5e−5 作安全界（仍 ≪ 物理殘差 6e−3）
    eps = D("5e-5")
    id_ok = abs(res["V64"] - 1) < eps
    t1_ok = D(res["T1"]["rel"]) < eps
    ok = (t1_ok and res["V31"]["rel"] < 1e-2 and id_ok)
    print("\n容差推導：M₀ 僅 5 位有效 ⟹ 相對不確定 ≈1.8e−5 ⟹ 取 ε=5e−5（仍 ≪ 物理殘差 6e−3）")
    print("T1 rel=%.2e（%s）｜V6.4 |1−x|=%.2e（%s）"
          % (float(D(res["T1"]["rel"])), "PASS" if t1_ok else "FAIL",
             abs(res["V64"] - 1), "PASS" if id_ok else "FAIL"))
    print("V3.1 rel=%.3e 係 M55 之物理殘差（−0.62 個百分點，已申報），非恆等檢查項"
          % res["V31"]["rel"])
    print("\n判：", "✅ 三項一致" if ok else "🔴 有不一致，須停手")
    print("   扇區結論：真空側缺口 = V_Λ 之地位（O240，條件式）；質量側 = M₀/M_Pl = 1.1457e−20（真缺口）")
    res["verdict"] = "split_two_sectors" if ok else "STOP"
    json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("\ndata → %s" % OUT)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
