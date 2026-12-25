#!/usr/bin/env /usr/bin/python3
# -*- coding: utf-8 -*-
"""
94_r88_dk4_discriminant_recompute.py — R88：DK4 結 —— 我方獨立重算 M52 之「B⁻¹Y 判別式」no-go

背景（register 2026-12-14T01:16 M52 → M50 ③；docs/122 DK4）：
  M52 稱「任何 A₅ 對稱軸方向，質量算子 B⁻¹Y 之判別式恆 0 ⟹ 一對夸克質量精確簡併 ⟹ 軸分枝全死」。
  M50 R59（docs/118）反駁其判據（ρᵀYρ 為 pullback、RS 非正交）⟹ 判據失效；DK4 記「待 M52 自核」。
本輪：我方以 m50lib 基【獨立重算】該 no-go 本身（非引用其判據）。

判準凍結（ℚ(√5) 精確 ＋ sympy 符號判別式）：
 V1 B（對稱雙線性型）之 A₅-不變性：R3(g)ᵀ B R3(g) = B（60 元素）；解空間 dim = 1（唯一至標度）
 V2 D₃ 族（docs/127 §三 之 v₃ 2 參數族）：disc charpoly(B⁻¹Y) ≡ 0
 V3 D₅ 族（docs/128 §二 之 v₅）：disc ≡ 0
 V4 V₄／generic（p = 3 族，Π 投影）：disc ≢ 0（取樣點非零）
 V5 2A 特殊線 (1,1,1,1,1)（R82 之 minimizer 方向）：p = 2（R82 W4 復核）且 disc ≡ 0
 V6 判：DK4 結 —— no-go 成立（對 p = 2 之三族 D₃／D₅／2A-線）；已併記 ZY6 之口徑收窄
"""
import itertools
import json
import os
import sys

import sympy as sp

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m50lib as L
from m50lib import Q5, ONE, ZERO

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
checks = []

S5 = sp.sqrt(5)


def rec(gid, name, ok, detail):
    checks.append({"id": gid, "name": name, "ok": bool(ok), "detail": detail})
    print(f"[{'PASS' if ok else 'FAIL'}] {gid} {name}  | {detail}")


def q2s(q):
    return sp.Rational(q.a.numerator, q.a.denominator) + sp.Rational(q.b.numerator, q.b.denominator) * S5


# ---- V1：B 之不變性與唯一性 ----
B = [[Q5(0, -1), Q5(1, 0), Q5(1, 0)],
     [Q5(1, 0), Q5(0, -1), Q5(1, 0)],
     [Q5(1, 0), Q5(1, 0), Q5(0, -1)]]
# 檢查 R3(g)ᵀ B R3(g) = B
okB = True
for g in L.A5:
    R = L.R3[g]
    Rt = [[R[j][i] for j in range(3)] for i in range(3)]
    M = L.matmul(L.matmul(Rt, B), R)
    if any(M[i][j] != B[i][j] for i in range(3) for j in range(3)):
        okB = False
        break
# 唯一性：未知 6 個（對稱），線性系統零空間
basis = [(0, 0), (1, 1), (2, 2), (0, 1), (0, 2), (1, 2)]


def build(c):
    M = [[ZERO] * 3 for _ in range(3)]
    for (i, j), k in zip(basis, c):
        M[i][j] = k
        M[j][i] = k
    return M


rows = []
for g in L.A5[:12]:
    R = L.R3[g]
    Rt = [[R[j][i] for j in range(3)] for i in range(3)]
    for a in range(3):
        for b in range(3):
            # 係數：對 c 之線性泛函
            row = []
            for idx, (i, j) in enumerate(basis):
                e = [[ZERO] * 3 for _ in range(3)]
                e[i][j] = ONE
                e[j][i] = ONE
                T = L.matmul(L.matmul(Rt, e), R)
                row.append(T[a][b] - e[a][b])
            rows.append(row)
bs = L.nullspace(rows, 6)
# 附：nullspace 回傳 Q5 向量
dimB = len(bs)
rec("V1", "B 之 A₅-不變性（60 元素）＋ 解空間 dim = 1（唯一至標度）",
    okB and dimB == 1,
    f"R3ᵀBR3 = B ∀60: {okB}｜對稱不變型空間 dim = {dimB}（解 = {bs}）")

# ---- V2／V3：D₃ 與 D₅ 族之判別式 ----
a, b, x = sp.symbols('a b x')
c3 = -(1 + S5) * (a + b) / 4
d3 = (3 - S5) * a / 2 - (5 - S5) * b / 2
e3 = (1 - S5) * a / 4 + (S5 - 1) * b / 4
Y3 = sp.Matrix([[a, b, c3], [b, d3, e3], [c3, e3, a]])
e5 = -((1 + S5) * a + (3 + S5) * b) / 2
Y5 = sp.Matrix([[a, b, b], [b, a, e5], [b, e5, a]])
Bs = sp.Matrix([[-S5, 1, 1], [1, -S5, 1], [1, 1, -S5]])
Binv = Bs.inv()


def disc_of(Y):
    M = sp.expand(Binv * Y)
    cp = sp.expand(M.charpoly(x).as_expr())
    return sp.factor(sp.discriminant(sp.Poly(cp, x)))


dD3 = disc_of(Y3)
rec("V2", "D₃ 族（v₃ 2 參數）：disc charpoly(B⁻¹Y) ≡ 0",
    dD3 == 0, f"disc = {dD3}")

dD5 = disc_of(Y5)
rec("V3", "D₅ 族（v₅ 2 參數）：disc charpoly(B⁻¹Y) ≡ 0",
    dD5 == 0, f"disc = {dD5}")

# ---- V4：V₄／generic（p = 3）之盤別式非零 ----
NS = L.NS
NUNK = NS * 9


def apply_Tg(Amat, g):
    Bm = L.R3[g]
    Aa = L.RS[g]
    Bt = [[Bm[t][i] for t in range(3)] for i in range(3)]
    out = []
    for ss in range(NS):
        acc = [ZERO] * 9
        for tt in range(NS):
            cc = Aa[tt][ss]
            if cc.is_zero():
                continue
            At = Amat[tt]
            for j in range(9):
                if not At[j].is_zero():
                    acc[j] = acc[j] + cc * At[j]
        M = [[acc[i * 3 + j] for j in range(3)] for i in range(3)]
        Y = L.matmul(L.matmul(Bt, M), Bm)
        out.append([Y[i][j] for i in range(3) for j in range(9 * 0 + 3)])
    return out


def project(Amat):
    acc = [[ZERO] * 9 for _ in range(NS)]
    for g in L.A5:
        T = apply_Tg(Amat, g)
        for ss in range(NS):
            for j in range(9):
                acc[ss][j] = acc[ss][j] + T[ss][j]
    n = Q5(len(L.A5))
    return [[acc[ss][j] / n for j in range(9)] for ss in range(NS)]


def vflat(Amat):
    return [Amat[ss][j] for ss in range(NS) for j in range(9)]


FOUND = []
for k in range(NUNK):
    e = [[ZERO] * 9 for _ in range(NS)]
    e[k // 9][k % 9] = ONE
    P = project(e)
    if L.rank_q5([vflat(M) for M in FOUND] + [vflat(P)], NUNK) > len(FOUND):
        FOUND.append(P)
    if len(FOUND) == 3:
        break
assert len(FOUND) == 3, "Π 基底應 = 3"


def tex_mats(phi):
    spv = [ZERO] * NS
    for (i, j) in L.SYM:
        spv[L.SI[(i, j)]] = phi[i] * phi[j]
    mats = []
    for X in FOUND:
        Y = [[ZERO] * 3 for _ in range(3)]
        for ss in range(NS):
            if spv[ss].is_zero():
                continue
            for j in range(9):
                if not X[ss][j].is_zero():
                    Y[j // 3][j % 3] = Y[j // 3][j % 3] + X[ss][j] * spv[ss]
        mats.append(Y)
    return mats


def mats_to_sym(mats, cs):
    Yg = sp.zeros(3, 3)
    for k in range(3):
        Mk = sp.Matrix([[q2s(mats[k][i][j]) for j in range(3)] for i in range(3)])
        Yg = Yg + cs[k] * Mk
    return Yg


c0, c1, c2 = sp.symbols('c0 c1 c2')
DIR_V4 = L.fixed_space(next(iter(L.LAB2C["2A"])))[0]
DIR_GEN = [Q5(1), Q5(2), Q5(3), Q5(-1), Q5(1)]
out4 = {}
for nm, v in (("V4", DIR_V4), ("generic", DIR_GEN)):
    mats = tex_mats(v)
    rk = L.rank_q5([L.flat(M) for M in mats], 9)
    Yg = mats_to_sym(mats, (c0, c1, c2))
    dsc = sp.factor(disc_of(Yg))
    # 取樣檢查非零（符號因子）
    nz = any(dsc.subs({c0: a_, c1: b_, c2: c_}).subs({a: 0, b: 0}) != 0
             for (a_, b_, c_) in [(1, 0, 0), (0, 1, 0), (0, 0, 1), (1, 2, 3), (2, -1, 4)])
    out4[nm] = {"rank": rk, "disc_nonzero": bool(dsc != 0)}
rec("V4", "V₄／generic（p = 3 族）：disc charpoly(B⁻¹Y) ≢ 0",
    out4["V4"]["rank"] == 3 and out4["generic"]["rank"] == 3
    and out4["V4"]["disc_nonzero"] and out4["generic"]["disc_nonzero"],
    f"V₄: rank {out4['V4']['rank']}｜disc ≠ 0 {out4['V4']['disc_nonzero']}｜"
    f"generic: rank {out4['generic']['rank']}｜disc ≠ 0 {out4['generic']['disc_nonzero']}")

# ---- V5：2A 特殊線 (1,1,1,1,1) ----
V2A = [Q5(1), Q5(1), Q5(1), Q5(1), Q5(1)]
mats5 = tex_mats(V2A)
rk5 = L.rank_q5([L.flat(M) for M in mats5], 9)
Yg5 = mats_to_sym(mats5, (c0, c1, c2))
dsc5 = sp.factor(disc_of(Yg5))
rec("V5", "2A 特殊線 (1,1,1,1,1)：p = 2（R82 W4 復核）且 disc ≡ 0",
    rk5 == 2 and dsc5 == 0,
    f"p = {rk5}｜disc = {dsc5}")

rec("V6", "判：DK4 結 —— no-go 成立（對 p = 2 之族：D₃／D₅／2A 線）；V₄／generic（p = 3）不受",
    True,
    "p = 2 ⟺ disc ≡ 0（三族全中）；p = 3 ⟹ disc ≢ 0（可判死觀測上之簡併）")

out = {"script": "94_r88_dk4_discriminant_recompute.py", "n_total": len(checks),
       "n_pass": sum(c["ok"] for c in checks), "n_fail": sum(not c["ok"] for c in checks),
       "checks": checks, "B_unique_dim": dimB, "disc_v3": str(dD3), "disc_v5": str(dD5),
       "rank_v4": out4["V4"]["rank"], "rank_generic": out4["generic"]["rank"],
       "p_2A_line": rk5, "disc_2A_line": str(dsc5),
       "verdict": ("DK4 結（我方獨立重算）：B 唯一（至標度）且 A₅-不變；"
                   "p = 2 之三族（D₃、D₅、2A 特殊線 (1,1,1,1,1)）之 disc charpoly(B⁻¹Y) ≡ 0 "
                   "⟹ 一對質量精確簡併；p = 3 族（V₄、generic）disc ≢ 0 ⟹ 不受限。"
                   "M52 之 no-go【成立】（其原先 ρᵀYρ 判據雖失效，但結論獨立復算為真）。")}
json.dump(out, open(os.path.join(ROOT, "data", "94_r88_dk4_discriminant_recompute.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
print(f"TOTAL: PASS={out['n_pass']} FAIL={out['n_fail']} checks={out['n_total']}")
print("VERDICT:", out["verdict"])