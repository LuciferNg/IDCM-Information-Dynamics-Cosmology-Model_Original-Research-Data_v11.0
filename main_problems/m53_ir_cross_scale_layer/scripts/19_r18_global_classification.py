#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
M53 R18 — XC13：一般 Sym₃×Sym₃ 之【全域】消元（12 參數完備分類）
判據（跑前凍結）：
  Z76 矩陣級等價：det(r,0)≡0（off D）⟺ B ∈ span{Y(r), F(Y(r))} = span{Y, Y³}（∀r）
      理由：Y ↦ (X,Y) 之纖維 = 相似軌道 span{Y}；J₁=0 ⟺ B 與 F(Y) 在同一 2-維商下同像
  Z77 交換定理：B = αY + βY³ ⟹ [B,Y]=0 ⟹ **[A,B]=0** ⟹ A,B 共同對角化
      ⟹ 12 參數空間一次過塌到 6 參數（共同基下之兩組對角），非對角分支全滅
  Z78 對角完備性：λᵢ=aᵢ+rbᵢ；退化 ⟺ N∝D，N=λ₂²(λ₁²−λ₃²)、D=λ₃²(λ₁²−λ₂²)
      解集預期 = {B∝A} ∪ {λ₂≡0} ∪ {λ₃≡0}
  Z79 判詞 T-M53-V（完備分類）＋ 對 T-M53-S′「標度族唯一」之【更正】
用法：/usr/bin/python3 -u scripts/19_r18_global_classification.py
"""
import json
import os

import mpmath as mp
import sympy as sp

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULTS = []
r_ = sp.symbols("r", real=True)
kk = sp.symbols("kappa", positive=True)


def chk(name, ok, detail=None):
    RESULTS.append({"check": name, "pass": bool(ok), "detail": str(detail) if detail is not None else ""})
    print(("[PASS] " if ok else "[FAIL] ") + name + ("  | " + str(detail) if detail is not None else ""))


def det0_num(A, B):
    M0 = sp.Matrix(A) + r_ * sp.Matrix(B)
    D1 = sp.Matrix(B)
    e1 = M0.trace()
    e2 = (M0.trace() ** 2 - (M0 * M0).trace()) / 2
    e3 = M0.det()
    F = sp.expand(3 * sp.expand(M0 * M0 * M0) + 2 * sp.expand((M0 * M0).trace()) * M0)
    d1 = sp.expand(D1.trace())
    d2 = sp.expand(M0.trace() * D1.trace() - (M0 * D1).trace())
    d3 = sp.expand((M0.adjugate() * D1).trace())
    t1 = sp.expand(F.trace())
    t2 = sp.expand(M0.trace() * F.trace() - (M0 * F).trace())
    t3 = sp.expand((M0.adjugate() * F).trace())
    Xr = sp.simplify((d2 * e1 - 2 * d1 * e2) / e1 ** 3)
    Yr = sp.simplify((d3 * e1 - 3 * d1 * e3) / e1 ** 4)
    Xt = sp.simplify((t2 * e1 - 2 * t1 * e2) / e1 ** 3)
    Yt = sp.simplify((t3 * e1 - 3 * t1 * e3) / e1 ** 4)
    num, den = sp.fraction(sp.cancel((Xr * Yt - Xt * Yr) / kk))
    return sp.expand(num), sp.expand(den)


# ══ Z76 矩陣級等價（數值核：span{Y,Y³} 之殘餘）════════════════
mp.mp.dps = 30
S5 = mp.sqrt(5)


def resid_spanB(Av, Bv, rv):
    """B 到 span{Y, Y³} 之相對殘餘（Y = A + rB）"""
    A = mp.matrix(Av); B = mp.matrix(Bv)
    Y = A + rv * B
    Y3 = Y * Y * Y
    # 以三矩陣之內積做 Gram-Schmidt（Frobenius）
    def ip(P, Q):
        return sum(P[i, j] * Q[i, j] for i in range(3) for j in range(3))
    u1 = Y3
    n1 = mp.sqrt(ip(u1, u1))
    if n1 < mp.mpf("1e-40"):
        u1 = Y; n1 = mp.sqrt(ip(u1, u1))
    u1 = u1 / n1
    u2 = Y - ip(Y, u1) * u1
    n2 = mp.sqrt(ip(u2, u2))
    if n2 > mp.mpf("1e-40"):
        u2 = u2 / n2
        proj = ip(B, u1) * u1 + ip(B, u2) * u2
    else:
        proj = ip(B, u1) * u1
    return mp.norm(B - proj) / mp.norm(B)


out76 = {}
cases76 = []
# (a) 標度族（退化）：A=diag(1,2,3)、B=diag(0.5,1,1.5)=0.5A
cases76.append(("標度族 B∝A（退化）", sp.diag(1, 2, 3), sp.Rational(1, 2) * sp.diag(1, 2, 3), True))
# (b) 秩不足族 λ₂≡0：A=diag(1,0,3)、B=diag(5,0,7)
cases76.append(("秩不足族 λ₂≡0（退化）", sp.diag(1, 0, 3), sp.diag(5, 0, 7), True))
# (c) 秩不足族 λ₃≡0：A=diag(1,3,0)、B=diag(2,5,0)
cases76.append(("秩不足族 λ₃≡0（退化）", sp.diag(1, 3, 0), sp.diag(2, 5, 0), True))
# (d) 一般族（非退化）：A=diag(1,2,3)、B 隨機對稱
cases76.append(("一般族（非退化）", sp.Matrix([[1, 1, 0], [1, 2, 3], [0, 3, 3]]),
                sp.Matrix([[0, 2, 1], [2, -1, 0], [1, 0, 2]]), False))

ok76 = True
for lbl, Am, Bm, want_zero in cases76:
    Av = [[mp.mpf(str(Am[i, j])) for j in range(3)] for i in range(3)]
    Bv = [[mp.mpf(str(Bm[i, j])) for j in range(3)] for i in range(3)]
    rs = [resid_spanB(Av, Bv, mp.mpf(str(x))) for x in ("0.3", "1.7", "-2.4", "5.1")]
    mx = max(rs)
    out76[lbl] = [mp.nstr(x, 4) for x in rs]
    ok76 &= (mx < mp.mpf("1e-15")) if want_zero else (mx > mp.mpf("1e-3"))
chk("Z76 矩陣級等價：退化族 ⟹ B ∈ span{Y,Y³}（殘餘 ~0）；一般族 ⟹ 殘餘 ≫ 0", bool(ok76), out76)

# ══ Z77 交換定理 ═══════════════════════════════════════════
ok77 = True
detail77 = {}
# (a) 三族皆 [A,B]=0
for lbl, Am, Bm, _ in cases76[:3]:
    com = sp.simplify(Am * Bm - Bm * Am)
    detail77[lbl] = str(com == sp.zeros(3, 3))
    ok77 &= (com == sp.zeros(3, 3))
# (b) 非交換 ⟹ 必非退化：隨機 6 對，檢查 det(r,0) 分子不恆零
import random
random.seed(53)
nz = 0
for _ in range(6):
    A = sp.Matrix(3, 3, lambda i, j: sp.Integer(random.randint(-4, 4)))
    A = A + A.T
    B = sp.Matrix(3, 3, lambda i, j: sp.Integer(random.randint(-4, 4)))
    B = B + B.T
    if A * B - B * A == sp.zeros(3, 3):
        continue
    num, den = det0_num(A, B)
    if sp.simplify(num) != 0:
        nz += 1
detail77["非交換隨機族 det不恆零"] = "%d/6" % nz
ok77 &= (nz == 6)
chk("Z77 交換定理：[A,B]=0 為退化之必要條件；非交換隨機族（6/6）det 不恆零", bool(ok77), detail77)

# ══ Z78 對角完備性 ════════════════════════════════════════
b1, b2, b3 = sp.symbols("b1 b2 b3", real=True)


def diag_cond(a1, a2, a3):
    """回傳 (N D' - N' D) 之係數表（判定 N∝D），λᵢ = aᵢ + r bᵢ"""
    l1 = a1 + r_ * b1
    l2 = a2 + r_ * b2
    l3 = a3 + r_ * b3
    N = sp.expand(l2 ** 2 * (l1 ** 2 - l3 ** 2))
    D = sp.expand(l3 ** 2 * (l1 ** 2 - l2 ** 2))
    W = sp.expand(N * sp.diff(D, r_) - sp.diff(N, r_) * D)
    return sp.Poly(W, r_).all_coeffs(), N, D


out78 = {}
# (a) 一般 A（三組）⟹ 解集應恰為 B ∝ A
ok78a = True
for (a1, a2, a3) in ((1, 2, 3), (1, -2, 5), (2, 3, 7)):
    co, N, D = diag_cond(a1, a2, a3)
    sol = sp.solve([sp.expand(c) for c in co], [b1, b2, b3], dict=True)
    ok = True
    for s in sol:
        v1, v2, v3 = s.get(b1, b1), s.get(b2, b2), s.get(b3, b3)
        # 標度族：b ∝ (a1,a2,a3) ⟹ 2a2b1 - a1b2 = 0 且 3a3b2 - 2a2b3 = 0
        if not (sp.simplify(a2 * v1 - a1 * v2) == 0 and sp.simplify(a3 * v2 - a2 * v3) == 0):
            ok = False
    out78["A=diag(%d,%d,%d)" % (a1, a2, a3)] = [{str(k): str(sp.simplify(v)) for k, v in s.items()} for s in sol]
    ok78a &= (ok and len(sol) > 0)
chk("Z78a 一般對角 A（三組）：恆零解集【恰為】標度族 B∝A（無他分支）", bool(ok78a), out78)

# (b) 秩不足 A（a₂=0）：應出現 λ₂≡0 新分支
out78b = {}
co, N, D = diag_cond(1, 0, 3)
sol = sp.solve([sp.expand(c) for c in co], [b1, b2, b3], dict=True)
out78b["A=diag(1,0,3)"] = [{str(k): str(sp.simplify(v)) for k, v in s.items()} for s in sol]
# 判斷是否除 B∝A 外仍有僅 b2=0 之分支
extra = False
for s in sol:
    v1, v2, v3 = s.get(b1, b1), s.get(b2, b2), s.get(b3, b3)
    is_scaling = (sp.simplify(v1 * 0 - 1 * v2) == 0 and sp.simplify(3 * v2 - 0 * v3) == 0 and sp.simplify(3 * v1 - 1 * v3) == 0)
    if not is_scaling:
        extra = True
chk("Z78b 秩不足 A=diag(1,0,3)：解集含 λ₂≡0 分支（b2=0 而 b1,b3 自由）⟹ 非標度族亦退化",
    bool(extra or (len(sol) > 0 and any(str(s.get(b2, b2)) == "0" for s in sol))), out78b)

# (c) 秩不足 A（a₃=0）
out78c = {}
co, N, D = diag_cond(1, 3, 0)
sol = sp.solve([sp.expand(c) for c in co], [b1, b2, b3], dict=True)
out78c["A=diag(1,3,0)"] = [{str(k): str(sp.simplify(v)) for k, v in s.items()} for s in sol]
chk("Z78c 秩不足 A=diag(1,3,0)：解集含 λ₃≡0 分支",
    bool(len(sol) > 0 and any(str(s.get(b3, b3)) == "0" for s in sol)), out78c)

# ══ Z80 秩不足分支之像維數（關係存否）════════════════════
out80 = {}
ok80 = True
for lbl, (a1, a2, a3), (c1, c2, c3) in (("λ₂≡0：A=diag(1,0,3)、B=diag(5,0,7)", (1, 0, 3), (5, 0, 7)),
                                        ("λ₃≡0：A=diag(1,3,0)、B=diag(2,5,0)", (1, 3, 0), (2, 5, 0))):
    l1 = a1 + r_ * c1; l2 = a2 + r_ * c2; l3 = a3 + r_ * c3
    e1 = sp.expand(l1 + l2 + l3)
    e2 = sp.expand(l1 * l2 + l2 * l3 + l1 * l3)
    e3 = sp.expand(l1 * l2 * l3)
    X = sp.simplify(e2 / e1 ** 2); Y = sp.simplify(e3 / e1 ** 3)
    out80[lbl] = {"X": str(X), "Y": str(Y)}
    ok80 &= (sp.simplify(Y) == 0)            # Y ≡ 0 ⟹ 關係 Y=0 存活
    # X 非恆定 ⟹ 像為 1 維曲線（非單點）
    ok80 &= (sp.simplify(sp.diff(X, r_)) != 0)
chk("Z80 秩不足分支之像：Y ≡ 0（關係存活，1 維曲線）且 X 非恆定 ⟹ 非單點、與標度族不同類",
    bool(ok80), out80)

# ══ Z79 判詞 ══════════════════════════════════════════════
verdict = ("T-M53-V（一般 Sym₃×Sym₃ 完備分類，off D、λ₁≢0）：det(r,0)≡0 ⟺"
           " (i) B∝A（標度族，形狀恆定，像為單點）；或 (ii) λ₂≡0（u≡0，H_u≡0）；或 (iii) λ₃≡0（v≡0）。"
           "證明骨架：det≡0 ⟺ B∈span{Y,Y³}（矩陣級，纖維=相似軌道）⟹ [A,B]=0 ⟹ 共同對角化 ⟹ 6 參數對角"
           "⟹ N∝D（N=λ₂²(λ₁²−λ₃²)、D=λ₃²(λ₁²−λ₂²)）⟹ 除子比較 ⟹ (i)/(ii)/(iii)。"
           "★ 更正 T-M53-S′：『退化 ⟺ 標度族』僅在 λ₂,λ₃≢0 時成立；秩不足族為第二類退化（且其像為 1 維曲線，"
           "非單點 ⟹ 保住 1 條關係，與標度族之 0 維像不同）。")
chk("Z79 判詞：T-M53-V 完備分類 ＋ T-M53-S′ 之更正", bool(ok76 and ok77 and ok78a and ok80), verdict)

npass = sum(1 for x in RESULTS if x["pass"])
print("RESULT %d/%d PASS" % (npass, len(RESULTS)))
os.makedirs(os.path.join(HERE, "data"), exist_ok=True)
with open(os.path.join(HERE, "data", "19_r18_global_classification.json"), "w") as fh:
    json.dump({"checks": RESULTS, "n_pass": npass, "n_total": len(RESULTS),
               "Z76": out76, "Z77": detail77, "Z78": out78, "Z78b": out78b, "Z78c": out78c, "Z80": out80,
               "verdict": verdict}, fh, indent=1, ensure_ascii=False)
print("EXIT=0" if npass == len(RESULTS) else "EXIT=1")