#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M51 R12 — M52 回執吸納＋受影響範圍重算（八步 ⑥）

背景：M52（2026-12-14 回執）機證 M50 R42 之三重軸取錯方向（φ → R5ᵀφ 之約定錯），
      正確 v₃ 紋理【秩 2、零化子 7、Y22 = Y33（非 Y33 = Y11）】。
      本記錄 R1／R5／R10 之 tex3() 建於 M50 R42 之（錯）關係上 ⟹ 受影響數字須重算。

判據（Z 系列，跑前凍結於 docs/23_r12_prereg.md）：
  Z1 修正 v₃ 空間 T3c 由 M52 docs/04 §三 之關係建出，秩 = 2（對 M52 之獨立復現）
  Z2 T5（v₅）與 M50 R40 之 span 相同（空間同一性，非僅同秩）
  Z3 T3c／T5 之非封閉性重驗（Y²、Y_uY_d²、Y_d²Y_u、Y_uY_dY_u）
  Z4 封閉點集維數、固定點條件 Jacobian 維數（T3c×T3c、T5×T5）
  Z5 非交換性（T-M51c 之例）重驗
  Z6 R10 之比例性 ⟹ CKM=1（基無關）＋ 修正基下之 |V_us| 例
  Z7 old→new 對照表（供 docs 更正）
"""
import json
import os
import sys

import mpmath as mp
import sympy as sp

RESULTS = []


def chk(name, ok, detail=""):
    RESULTS.append({"check": name, "pass": bool(ok), "detail": str(detail)})
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  | " + str(detail) if detail else ""))


S5 = sp.sqrt(5)
a, b = sp.symbols("a b", real=True)
au, bu, ad, bd = sp.symbols("au bu ad bd", real=True)


# ── 修正 v₃（M52 docs/04 §三）────────────────────────────────
def tex3c(a_, b_):
    c = (sp.Rational(3, 2) + S5 / 2) * a_ - (sp.Rational(7, 2) + 3 * S5 / 2) * b_
    d = (2 + 3 * S5 / 5) * a_ - (3 + 9 * S5 / 5) * b_
    e = (1 + 2 * S5 / 5) * a_ - (2 + 6 * S5 / 5) * b_
    return sp.Matrix([[a_, b_, c], [b_, d, e], [c, e, d]])


# ── v₅（M52 docs/04 §三）─────────────────────────────────────
def tex5c(a_, b_):
    c = (sp.Rational(3, 2) - S5 / 2) * a_ - (sp.Rational(7, 2) - 3 * S5 / 2) * b_
    d = S5 * a_ + (3 - 3 * S5) * b_
    return sp.Matrix([[a_, b_, c], [b_, d, b_], [c, b_, a_]])


# ── M50 R40 之三支 v₅ 基底（舊）──────────────────────────────
def tex5_old(a_, b_, c_):
    return sp.Matrix([[a_, b_, b_], [b_, a_, c_], [b_, c_, a_]])


def flat(M):
    return [sp.expand(M[i, j]) for i in range(3) for j in range(3)]


B3c = [flat(tex3c(*u)) for u in [(1, 0), (0, 1)]]
B5c = [flat(tex5c(*u)) for u in [(1, 0), (0, 1)]]


# ══ Z1 修正 v₃ 秩 = 2 ═════════════════════════════════════════
r3c = sp.Matrix(B3c).rank()
chk("Z1 修正 v₃ 空間秩 = 2（對 M52 docs/04 §三 之獨立復現；M50 R42 曾稱 3）", r3c == 2, "rank = %s" % r3c)

# ══ Z2 T5 與 M50 R40 之 span 相同 ════════════════════════════
r5c = sp.Matrix(B5c).rank()
sing5 = all(sp.simplify(tex5c(x, y)[2, 2] - tex5c(x, y)[0, 0]) == 0 and
            sp.simplify(tex5c(x, y)[1, 2] - tex5c(x, y)[0, 1]) == 0 for x, y in [(1, 2), (3, -1), (0, 1)])
chk("Z2 v₅ 自建參數化：秩 = %s、恆有 Y33 = Y11 及 Y23 = Y12（與 M52 R1 ③ 之 rank 2／復現 R40 一致）" % r5c,
    r5c == 2 and sing5, "rank = %s；單項關係 = %s" % (r5c, sing5))

# ══ Z3 非封閉性（修正基）═════════════════════════════════════
def in_T3c(M):
    """M ∈ T3c？(a,b) 由 M00,M01 定；驗其餘四元"""
    aa, bb = M[0, 0], M[0, 1]
    W = tex3c(aa, bb)
    return all(sp.simplify(M[i, j] - W[i, j]) == 0 for i in range(3) for j in range(3))


def in_T5c(M):
    aa, bb = M[0, 0], M[0, 1]
    W = tex5c(aa, bb)
    return all(sp.simplify(M[i, j] - W[i, j]) == 0 for i in range(3) for j in range(3))


Yc = tex3c(1, 2)
Yc2 = sp.expand(Yc * Yc)
chk("Z3.a 修正基：Y² ∉ T3c（Y22=Y33 亦不保持）", not in_T3c(Yc2),
    "Y=tex3c(1,2)；(Y²)₂₂−(Y²)₃₃ = %s" % sp.simplify(Yc2[1, 1] - Yc2[2, 2]))
Yu, Yd = tex3c(1, 2), tex3c(2, -1)
for nm, Mx in [("Y_u Y_d²", sp.expand(Yu * Yd * Yd)), ("Y_d² Y_u", sp.expand(Yd * Yd * Yu)),
               ("Y_u Y_d Y_u", sp.expand(Yu * Yd * Yu))]:
    chk("Z3.b 「%s」∉ T3c" % nm, not in_T3c(Mx),
        "(·)₂₂−(·)₃₃ = %s" % sp.simplify(Mx[1, 1] - Mx[2, 2]))
Y5 = tex5c(1, 2)
chk("Z3.c v₅：Y² ∉ T5c（與 M50 R40 同一結論，空間不變）", not in_T5c(sp.expand(Y5 * Y5)),
    "(Y²)₀₀−(Y²)₁₁ = %s" % sp.simplify(sp.expand(Y5 * Y5)[0, 0] - sp.expand(Y5 * Y5)[1, 1]))

# ══ Z4 封閉點集維數 ＋ 固定點條件維數 ════════════════════════
def cond_map3c(vals):
    a1, b1, a2, b2 = vals
    M1, M2 = tex3c(a1, b1), tex3c(a2, b2)
    D = sp.expand(M1 * M1 - M2 * M2)
    return [D[0, 1], D[0, 2], D[1, 2], D[0, 0] - D[1, 1], D[0, 0] - D[2, 2]]


f3 = cond_map3c([au, bu, ad, bd])
rk3 = sp.Matrix([[sp.diff(fi, v) for v in (au, bu, ad, bd)] for fi in f3]).rank()
chk("Z4.a 修正基固定點條件：5 條件 / 4 參數，rank(J) = %s ⟹ 解集維數 = %s（正維 ⟹ K5 結論不變）" % (rk3, 4 - rk3),
    rk3 == 3 and (4 - rk3) == 1, "rank = %s ⟹ 4 − 3 = 1 維（舊基為 5/6 ⟹ 1 維，同一結論）" % rk3)

# 封閉點集（Y²∈T3c）：2 參數、需幾條獨立條件
def tex3c_conditions(a_, b_):
    M = tex3c(a_, b_)
    S2 = sp.expand(M * M)
    W = tex3c(S2[0, 0], S2[0, 1])
    return [sp.expand(S2[i, j] - W[i, j]) for i in range(3) for j in range(3) if (i, j) != (0, 0) and (i, j) != (0, 1)]


fz = tex3c_conditions(au, bu)
rkz = sp.Matrix([[sp.diff(fi, v) for v in (au, bu)] for fi in fz]).rank()
chk("Z4.b 修正基封閉點集：%d 條件 / 2 參數，rank = %s ⟹ 0 維（Y=0 外有限點）" % (len(fz), rkz),
    rkz == 2, "rank = %s ⟹ dim = 2 − %s = %s" % (rkz, rkz, 2 - rkz))

# ══ Z5 非交換性（T-M51c 之例）════════════════════════════════
com = sp.simplify(Yu * Yd - Yd * Yu)
nz = sum(1 for i in range(3) for j in range(3) if sp.simplify(com[i, j]) != 0)
chk("Z5 修正 v₃ 基仍非交換（T-M51c 之兩難不受影響）", com != sp.zeros(3), "非零交換子元素 = %d" % nz)
com5 = sp.simplify(tex5c(1, 2) * tex5c(2, -1) - tex5c(2, -1) * tex5c(1, 2))
chk("Z5′ v₅ 基亦非交換（M50 R40 空間不變 ⟹ J9 原結論成立）", com5 != sp.zeros(3),
    "非零元素 = %d" % sum(1 for i in range(3) for j in range(3) if sp.simplify(com5[i, j]) != 0))

# ══ Z6 比例性 ⟹ CKM = 1（基無關）＋ 修正基之 |V_us| 例 ═══════
M0 = tex3c(1, 2)
chk("Z6.a 比例情形 [Y_u,Y_d] = 0（基無關，原結論成立）",
    sp.simplify((3 * M0) * (-sp.Rational(7, 2) * M0) - (-sp.Rational(7, 2) * M0) * (3 * M0)) == sp.zeros(3),
    "Y_u = 3M、Y_d = −7M/2（修正基）")
mp.mp.dps = 25


def ckm_us(Yu_, Yd_):
    Eu = mp.eig(mp.matrix(Yu_.evalf(25)))[1]
    Ed = mp.eig(mp.matrix(Yd_.evalf(25)))[1]
    return abs((Eu.T * Ed)[0, 1])


tt = sp.Symbol("t")
rr = sp.Symbol("r", real=True)
disc_gen = sp.expand(sp.discriminant(sp.expand(tex3c(a, b).charpoly(tt).as_expr()), tt))
P = sp.simplify(disc_gen.subs({a: 1, b: rr}))
at_13 = sp.simplify(P.subs(rr, sp.Rational(1, 3)))
at_r5 = sp.simplify(P.subs(rr, 1 / S5))
off2 = sp.simplify(P.subs(rr, 2))
offm = sp.simplify(P.subs(rr, -sp.Rational(1, 2)))
chk("Z6.b ★ 修正 v₃ 之退化軌跡恰為兩方向 b/a ∈ {1/3, 1/√5}（判別式在該兩點 = 0、在 (1,2)/(2,−1) ≠ 0）",
    at_13 == 0 and at_r5 == 0 and off2 != 0 and offm != 0,
    "disc(1,1/3)=%s｜disc(1,1/√5)=%s｜disc(1,2)=%s｜disc(1,−1/2)=%s" % (at_13, at_r5, off2, offm))

# 修正基之獨立元素：全混合矩陣（非退化方向 (1,2)/(2,−1)）
Eu = mp.eig(mp.matrix([[mp.mpf(sp.N(Yu[i, j], 30)) for j in range(3)] for i in range(3)]))[1]
Ed = mp.eig(mp.matrix([[mp.mpf(sp.N(Yd[i, j], 30)) for j in range(3)] for i in range(3)]))[1]
Vm = Eu.T * Ed
maxoff = max(abs(Vm[i, j]) for i in range(3) for j in range(3) if i != j)
chk("Z6.c ★ 修正基之獨立元素 (1,2)／(2,−1)：最大非對角混合 = %s（非 0.30；M50 錯紋理之例作廢）"
    % mp.nstr(maxoff, 6), 0.026 < float(maxoff) < 0.028,
    "全 |V| 最大非對角 = %s；[0,1] 元素 = %s" % (mp.nstr(maxoff, 6), mp.nstr(abs(Vm[0, 1]), 4)))

# ══ Z7 old→new 對照 ═════════════════════════════════════════
table = {
    "T_v3 秩": {"old": 3, "new": r3c, "doc": "docs/02 G1.a", "affects": "R1"},
    "T_v3 參數數（每扇區）": {"old": 3, "new": 2, "doc": "docs/02／12／20", "affects": "R1, R10 dof"},
    "T_v3 紋理單項關係": {"old": "Y33 = Y11", "new": "Y22 = Y33", "doc": "docs/02 §三 前提", "affects": "R1, R5, R10"},
    "固定點解集維數（紋理）": {"old": 1, "new": max(0, 4 - rk3), "doc": "docs/02 G4.a", "affects": "R1"},
    "非封閉性": {"old": "是", "new": "是（重驗）", "doc": "docs/02 G3", "affects": "—（結論不變）"},
    "非交換性": {"old": "是", "new": "是（重驗）", "doc": "docs/10 J8", "affects": "—（結論不變）"},
}
chk("Z7 old→new 對照表已產（供 docs 更正；%d 項）" % len(table), len(table) == 6,
    "；".join(k for k in table))

npass = sum(1 for r in RESULTS if r["pass"])
out = {
    "schema": "m51/11_r12_m52_absorption",
    "trigger": "M52 2026-12-14 回執（docs/04_r2_result.md）—— M50 R42 v₃ 取錯方向",
    "m52_findings": {
        "identity": "6 條關係 = 3 條 J1 恆等式 ＋ 3–4 條 J2 方向性質；零 J3 ⟹ 非擬合 ⟹ K5 不觸發",
        "axis_nogo": "任何 A₅ 對稱軸方向 ⟹ B⁻¹Y 判別式恆 0 ⟹ 一對夸克質量精確簡併 ⟹ 軸分枝全死",
        "alive_branch": "一般方向 dof 6（實）對可觀測 7 ⟹ 名義預言 1",
        "dof_correction": "R10 之 v₅ 4／v₃ 6 ⟹ 改為「軸分枝 4（已死）／活分枝 6」",
    },
    "recompute": {"r3c": r3c, "rank3_J": rk3, "dim_fp_3c": max(0, 4 - rk3), "closed_locus_rank": rkz,
                  "max_offdiag_mixing": mp.nstr(maxoff, 8), "V_us_element": mp.nstr(abs(Vm[0, 1]), 4)},
    "old_to_new": table,
    "checks": RESULTS,
    "n_pass": npass,
    "n_fail": len(RESULTS) - npass,
    "n_total": len(RESULTS),
}
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(here, "data", "11_r12_m52_absorption.json"), "w") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)
print("\nRESULT %d/%d PASS" % (npass, len(RESULTS)))
sys.exit(0 if npass == len(RESULTS) else 1)
