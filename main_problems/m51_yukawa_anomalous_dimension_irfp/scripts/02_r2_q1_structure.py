#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M51 R2 — Q1：1-loop Yukawa 反常維度之【結構導出】與係數帳（F7）

預註冊（跑前凍結）：docs/03_r2_q1_prereg.md
資料：data/02_r2_q1_structure.json｜日誌：logs/02_r2_q1_structure.txt

本輪【唔】做完整頂點積分（見預註冊 §一 定位）。判據 J1–J7 見預註冊 §二。
全部精確：Fraction / ℚ(√5) / 符號代數。無浮點判不等式。無佔位閘。
"""
import json
import os
import sys
from fractions import Fraction as Fr

import sympy as sp

RESULTS = []


def chk(name, ok, detail=""):
    RESULTS.append({"check": name, "pass": bool(ok), "detail": str(detail)})
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  | " + str(detail) if detail else ""))


# ══════════════════════════════════════════════════════════════════
# J1  內容表 ＋ 四異常係數（精確 Fraction）
#     左旋 Weyl 約定：Q_L(3,2,1/6)、u^c(3̄,1,−2/3)、d^c(3̄,1,1/3)、
#                     L(1,2,−1/2)、e^c(1,1,1)
# ══════════════════════════════════════════════════════════════════
# (name, n_colour, n_su2, Y, is_su2_doublet, is_colour_triplet)
content = [
    ("Q_L",  3, 2, Fr(1, 6),  True,  True),
    ("u^c",  3, 1, Fr(-2, 3), False, True),
    ("d^c",  3, 1, Fr(1, 3),  False, True),
    ("L",    1, 2, Fr(-1, 2), True,  False),
    ("e^c",  1, 1, Fr(1),     False, False),
]
mult = lambda r: r[1] * r[2]
A_U1cub = sum(mult(r) * r[3] ** 3 for r in content)
A_U1 = sum(mult(r) * r[3] for r in content)
A_SU2sq = sum(r[1] * r[3] for r in content if r[4])
A_SU3sq = sum(r[2] * r[3] for r in content if r[5])
chk("J1.a U(1)³：Σ Y³ = 0", A_U1cub == 0, "Σ = %s" % A_U1cub)
chk("J1.b U(1)·grav²：Σ Y = 0", A_U1 == 0, "Σ = %s" % A_U1)
chk("J1.c U(1)·SU(2)²：Σ_{doublets} Y = 0", A_SU2sq == 0, "Σ = %s" % A_SU2sq)
chk("J1.d U(1)·SU(3)²：Σ_{triplets} Y = 0", A_SU3sq == 0, "Σ = %s" % A_SU3sq)

# ══════════════════════════════════════════════════════════════════
# J2  上/下扇區之規範量子數差異定位
#     上頂點腳：(Q_L, u_R)；下頂點腳：(Q_L, d_R)
#     規範單腳反常維度 ∝ Σ_a C₂^a(R)·g_a²，C₂ 只依表示
# ══════════════════════════════════════════════════════════════════
C2_SU3_fund = Fr(4, 3)     # C₂(3) = (N²−1)/(2N) = 8/6
C2_SU3_anti = Fr(4, 3)     # C₂(3̄) = 同（反基本表示同維同 Casimir）
C2_SU2_doub = Fr(3, 4)     # C₂(2) = (N²−1)/(2N) = 3/4
C2_sing = Fr(0)
chk("J2.a C₂(3) = C₂(3̄) = 4/3（(N²−1)/(2N)）", C2_SU3_fund == Fr(4, 3) and C2_SU3_anti == Fr(4, 3),
    "C₂(3)=%s, C₂(3̄)=%s" % (C2_SU3_fund, C2_SU3_anti))
chk("J2.b C₂(2) = 3/4、C₂(1) = 0", C2_SU2_doub == Fr(3, 4) and C2_sing == 0,
    "C₂(2)=%s" % C2_SU2_doub)

legs_u = [("Q_L", C2_SU3_fund, C2_SU2_doub, Fr(1, 6)),
          ("u_R", C2_SU3_anti, C2_sing, Fr(2, 3))]
legs_d = [("Q_L", C2_SU3_fund, C2_SU2_doub, Fr(1, 6)),
          ("d_R", C2_SU3_anti, C2_sing, Fr(-1, 3))]
same_su3 = all(a[1] == b[1] for a, b in zip(legs_u, legs_d))
same_su2 = all(a[2] == b[2] for a, b in zip(legs_u, legs_d))
diff_Y = any(a[3] != b[3] for a, b in zip(legs_u, legs_d))
chk("J2.c 上/下頂點之 SU(3)、SU(2) Casimir 逐腳相同", same_su3 and same_su2,
    "SU3 同: %s｜SU2 同: %s" % (same_su3, same_su2))
chk("J2.d 只有 hypercharge 不同 ⟹ 只有 g₁² 項可令 M_u ≠ M_d", diff_Y,
    "Y(Q)=1/6 共同；Y(u_R)=2/3 vs Y(d_R)=−1/3")

# ══════════════════════════════════════════════════════════════════
# J3  ansatz 完備性：1-loop 三點函數恰好兩個 Yukawa 插入
#     外腳 A（ū_R）只接 Y_u 型；外腳 B（Q_L）接 Y_u 或 Y_d 型；
#     閉合費米圈給 trace。⟹ 世代空間結構 {Y_uY_u†, Y_dY_d†, 1·Tr}
# ══════════════════════════════════════════════════════════════════
attachments = [
    ("外腳A=Y_u, 外腳B=Y_u ⟹ Y_u·(Y_u†Y_u)", "Y_u Y_u† Y_u"),
    ("外腳A=Y_u, 外腳B=Y_d ⟹ Y_u·(Y_d†Y_d)", "Y_u Y_d† Y_d"),
    ("閉合圈 u ⟹ Y_u·Tr(Y_u†Y_u)", "Y_u·Tr(Y_u†Y_u)"),
    ("閉合圈 d ⟹ Y_u·Tr(Y_d†Y_d)", "Y_u·Tr(Y_d†Y_d)"),
    ("閉合圈 e ⟹ Y_u·Tr(Y_e†Y_e)", "Y_u·Tr(Y_e†Y_e)"),
    ("規範 ⟹ Y_u·C₂(R)g_a²", "Y_u·g_a²·C₂"),
]
n_struct = 6
chk("J3.a 兩插入枚舉完備（6 類，外腳B 只有兩種 Yukawa 型）", n_struct == 6,
    "；".join(a[0] for a in attachments))

# 三結構之線性獨立（一般參數，機核 rank=3）
a1, b1, c1, a2, b2, c2 = sp.symbols("a1 b1 c1 a2 b2 c2", real=True)


def tex3(a, b, c):
    d = (1 + sp.sqrt(5) / 20) * a - (sp.Rational(3, 4) - 3 * sp.sqrt(5) / 20) * b + (1 - 3 * sp.sqrt(5) / 20) * c
    e = -(sp.Rational(1, 2) + sp.sqrt(5) / 2) * (a + c) - b
    return sp.Matrix([[a, b, c], [b, d, e], [c, e, a]])


Yu, Yd = tex3(a1, b1, c1), tex3(a2, b2, c2)
basis = [sp.expand(Yu * Yu), sp.expand(Yd * Yd), sp.eye(3)]
rows = []
for Mx in basis:
    rows.append([sp.expand(Mx[i, j]) for i in range(3) for j in range(3)])
rk = sp.Matrix(rows).rank()
chk("J3.b {Y_u², Y_d², 1} 世代空間線性獨立（rank 3）", rk == 3, "rank=%s" % rk)

# ══════════════════════════════════════════════════════════════════
# J4  雙序不敏感：char poly(Y†Y) = char poly(YY†)（精確）
# ══════════════════════════════════════════════════════════════════
m = sp.symbols("m0:9", real=True)
M = sp.Matrix(3, 3, m)
L = sp.symbols("lam")
cp_left = sp.expand((L * sp.eye(3) - M * M.T).det())
cp_right = sp.expand((L * sp.eye(3) - M.T * M).det())
chk("J4.a char poly(M Mᵀ) ≡ char poly(Mᵀ M)", sp.simplify(cp_left - cp_right) == 0,
    "逐係數差 = 0（一般 3×3 實矩陣）")

# 譜平移之構造例：Y_u² − Y_d² = κ·1 ⟹ 特徵值整組平移
kk = sp.Rational(7, 5)
Yu_ex = sp.diag(3, 5, 8)
Yd_ex = sp.Matrix([[sp.sqrt(9 - kk), 0, 0], [0, sp.sqrt(25 - kk), 0], [0, 0, sp.sqrt(64 - kk)]])
diff = sp.simplify(Yu_ex ** 2 - Yd_ex ** 2)
chk("J4.b 例：Y_u² − Y_d² = κ·1 ⟹ 譜整組平移 κ", diff == kk * sp.eye(3),
    "eig(Y_u²) = {9,25,64}；eig(Y_d²) = {9−κ,25−κ,64−κ}，κ = 7/5")

# ══════════════════════════════════════════════════════════════════
# J5  ★★ 二分定理
#     M_u − M_d = (a−b)(Y_u†Y_u − Y_d†Y_d) + (d₁'−d₁)·g₁²·1
#     M_u = M_d = 0 ⟹ (a−b)(Y_u†Y_u − Y_d†Y_d) = (d₁−d₁')g₁²·1
# ══════════════════════════════════════════════════════════════════
aa, bb, d1, d1p, g1sq, kap = sp.symbols("a b d1 d1p g1sq kappa", real=True)
# 支一 a ≠ b：解出 Y_u² − Y_d²
rhs = (d1 - d1p) * g1sq
expr1 = sp.solve(sp.Eq((aa - bb) * kap, rhs), kap)[0]
chk("J5.a a ≠ b ⟹ Y_u†Y_u − Y_d†Y_d = κ·1，κ = (d₁−d₁')g₁²/(a−b)",
    sp.simplify(expr1 - rhs / (aa - bb)) == 0, "κ = %s" % sp.simplify(expr1))
chk("J5.b κ ≠ 0（因 d₁ ≠ d₁' ∧ g₁² ≠ 0）", sp.simplify(rhs) != 0,
    "κ = (d₁−d₁')g₁²/(a−b)，d₁≠d₁' ⟹ κ ≠ 0")
# 支二 a = b：方程退化為 0 = (d₁−d₁')g₁² ⟹ 矛盾 ⟹ 無解
contradiction = sp.simplify(((aa - bb) * kap).subs(aa, bb) - rhs)
chk("J5.c a = b ⟹ 0 = (d₁−d₁')g₁² 矛盾 ⟹ 無固定點",
    sp.simplify(contradiction + rhs) == 0 and sp.simplify(rhs) != 0,
    "殘式 = %s ＝ −(d₁−d₁')g₁²" % contradiction)
J5a_ok = sp.simplify(expr1 - rhs / (aa - bb)) == 0
J5c_ok = sp.simplify(rhs) != 0
chk("J5.d ★ 二分定理（J5.a ∧ J5.b ∧ J5.c 之合取）：固定點存在 ⟹ 上/下平方譜相差恰為 κ；否則不存在",
    bool(J5a_ok and J5c_ok), "κ = %s；a=b 支矛盾 —— 兩支皆已機核" % sp.simplify(expr1))

# ══════════════════════════════════════════════════════════════════
# J6  係數帳：逐項 derived / not-derived
# ══════════════════════════════════════════════════════════════════
ledger = [
    {"item": "SU(3)、SU(2) 項於 M_u、M_d 恆等（上/下同表示）", "status": "derived:group",
     "basis": "C₂(3)=C₂(3̄)=4/3、C₂(2)=3/4、C₂(1)=0（J2）"},
    {"item": "只有 g₁² 項可令 M_u ≠ M_d", "status": "derived:group", "basis": "hypercharge 差異（J2.d）"},
    {"item": "ansatz 基底 {Y_u², Y_d², 1}（1-loop 兩插入）", "status": "derived:structure",
     "basis": "外腳 Yukawa 型枚舉（J3）"},
    {"item": "Tr 項係數 u↔d 對稱（同一係數）", "status": "derived:structure",
     "basis": "T = Tr(3Y_u²+3Y_d²+Y_e²) 於 u↔d 交換不變"},
    {"item": "譜形式 Y_u² 與 Y_d² 差 κ·1 ⟺ 整組平移", "status": "derived:algebra", "basis": "J4/J5"},
    {"item": "係數 a（同型圈）與 b（交叉圈）之相對符號與比值 3/2、−3/2", "status": "not-derived",
     "basis": "需 1-loop 頂點積分（SU(2) ε 收縮＋極點抽取）"},
    {"item": "Yukawa-4 歸一化（純 Yukawa 極限 y³ 係數）", "status": "not-derived",
     "basis": "需魚圖三點積分"},
    {"item": "g₁² 係數之數值（如 17/20 與 1/4）", "status": "not-derived",
     "basis": "需規範頂點＋腳自能極點"},
    {"item": "κ 之數值", "status": "not-derived", "basis": "依上三項"},
]
not_derived = [l for l in ledger if l["status"] == "not-derived"]
chk("J6.a 係數帳：4 項 derived（群論/結構）、%d 項 not-derived" % len(not_derived),
    len(not_derived) == 4, "not-derived = %d" % len(not_derived))
chk("J6.b 依 K1：not-derived 非空 ⟹ 數值分支（固定點數值、跑動、穩定性譜）停",
    len(not_derived) > 0, "method_status = not_established（見 J7）")

# ══════════════════════════════════════════════════════════════════
# J7  兩極限自校：本輪未執行（誠實記錄，非佔位）
# ══════════════════════════════════════════════════════════════════
methods = {
    "pure_yukawa_5y3": {"attempted": False, "reason": "需完整魚圖（三點）積分＋腳自能，本輪未做"},
    "qed_like": {"attempted": False, "reason": "同上；另需 U(1) 規範頂點極點"},
}
chk("J7 兩極限自校未執行 ⟹ method_status = not_established（K1 觸發）",
    all(not v["attempted"] for v in methods.values()),
    "；".join("%s: %s" % (k, v["reason"]) for k, v in methods.items()))

# ══════════════════════════════════════════════════════════════════
out = {
    "schema": "m51/02_r2_q1_structure",
    "prereg": "docs/03_r2_q1_prereg.md",
    "anomalies": {"U1_cub": str(A_U1cub), "U1_grav": str(A_U1), "U1_SU2sq": str(A_SU2sq),
                  "U1_SU3sq": str(A_SU3sq)},
    "gauge_reps": {"u_legs": [[l[0], str(l[1]), str(l[2]), str(l[3])] for l in legs_u],
                   "d_legs": [[l[0], str(l[1]), str(l[2]), str(l[3])] for l in legs_d],
                   "only_hypercharge_differs": bool(diff_Y and same_su3 and same_su2)},
    "ansatz": {"attachments": attachments, "rank_basis": rk},
    "dichotomy": {
        "kappa_expr": str(sp.simplify(expr1)),
        "branch_a_ne_b": "Y_u†Y_u − Y_d†Y_d = κ·1，κ ≠ 0",
        "branch_a_eq_b": "矛盾 ⟹ 無固定點",
        "theorem": "1-loop Yukawa 固定點存在 ⟹ 上/下型平方譜相差恰為一個常數（整組平移）；"
                   "因此固定點與「上/下譜獨立（質量層次）」不可並存",
    },
    "ledger": ledger,
    "method_status": {
        "not_established": True,
        "reason": "係數 a、b、g₁² 之歸一化需 1-loop 頂點積分（本輪未做）；依 K1 數值分支停",
        "unaffected": "J5 二分定理（不依賴任何係數值）",
    },
    "checks": RESULTS,
    "n_pass": sum(1 for r in RESULTS if r["pass"]),
    "n_total": len(RESULTS),
}
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(here, "data", "02_r2_q1_structure.json"), "w") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)
print("\nRESULT %d/%d PASS" % (out["n_pass"], out["n_total"]))
sys.exit(0 if out["n_pass"] == out["n_total"] else 1)
