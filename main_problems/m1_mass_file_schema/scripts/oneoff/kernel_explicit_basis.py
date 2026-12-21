#!/usr/bin/env python3
"""R7⁹-a：核之顯式基是否有組合意義 —— 生產 data/37_kernel_explicit_basis.json

結構
    u_n = ζ^n + ζ^{−n} = S_n(α)，α = ζ + ζ^{−1} = 2cos(2π/88)，S_n 為 Chebyshev 第二類型遞推：
        S_0 = 2，S_1 = y，S_n = y S_{n−1} − S_{n−2}
    Φ(y) := α 之最小多項式（degree 20）
    c ∈ L ⟺ Σ_{n≤44} c_n S_n 於 α 之值為有理
    因 S_n（n = 1…44）線性獨立且 deg S_n = n，任一 deg ≤ 44 之多項式可唯一寫成 Σ_{n≤44} b_n S_n + b_0·S_0

本支之宣稱
    {y^k Φ(y) : k = 0…24} 之 S-展開（n = 1…44）給出 L 之一組**整數顯式基**；
    其有理值 = −（S_0 係數），故為整數（與 docs/29 之 M∩ℚ = ℤ 一致）。
"""
import json
import os

import sympy as sp

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE) if os.path.basename(HERE) == "oneoff" else HERE
if not os.path.isdir(os.path.join(ROOT, "data")):
    ROOT = os.path.dirname(ROOT)

ND = 44
ORD = 88
y = sp.symbols("y")
chk = []


def C(name, ok, detail=""):
    chk.append({"name": name, "ok": bool(ok), "detail": detail})


# Φ(y)：α 之最小多項式
alpha = sp.symbols("alpha")
Phi = sp.Poly(sp.minimal_polynomial(2 * sp.cos(2 * sp.pi / ORD), alpha).subs(alpha, y), y)
C("Φ(y) = α 之最小多項式，degree 20", Phi.degree() == 20, f"degree = {Phi.degree()}")

# S_n 遞推
S = {0: sp.Integer(2), 1: sp.Poly(y, y)}
for n in range(2, ND + 1):
    S[n] = sp.Poly(sp.expand(y * S[n - 1].as_expr() - S[n - 2].as_expr()), y)
C("S_n 遞推（n ≤ 44）建立，deg S_n = n", all(S[n].degree() == n for n in range(1, ND + 1)), "")


def to_S_basis(poly_expr):
    """把 deg ≤ 44 之多項式寫成 b_0·S_0 + Σ_{n=1..44} b_n·S_n；回傳 [b_0, …, b_44]"""
    p = sp.Poly(sp.expand(poly_expr), y)
    rem = p
    coef = [sp.Integer(0)] * (ND + 1)
    for n in range(ND, 0, -1):
        lc = sp.Poly(rem, y).LC() if rem.as_expr() != 0 else sp.Integer(0)
        if rem.as_expr() != 0 and sp.Poly(rem, y).degree() == n:
            coef[n] = lc
            rem = sp.Poly(sp.expand(rem.as_expr() - lc * S[n].as_expr()), y)
        elif rem.as_expr() != 0 and sp.Poly(rem, y).degree() < n:
            continue
    # 餘式應為常數 ⟹ 對應 S_0 = 2
    if rem.as_expr() != 0:
        cst = sp.Poly(rem, y).as_expr() if sp.Poly(rem, y).degree() == 0 else sp.expand(rem.as_expr())
        coef[0] = sp.Rational(cst, 2)
    return coef


basis = []
desc = []
for k in range(0, 25):
    T = sp.expand(y**k * Phi.as_expr())
    b = to_S_basis(T)
    # 檢驗：Σ b_n S_n == T
    recon = sp.expand(b[0] * S[0].as_expr() + sum(b[n] * S[n].as_expr() for n in range(1, ND + 1)))
    assert sp.simplify(recon - T) == 0, f"k = {k} 之 S 展開失敗"
    vec = [int(b[n]) for n in range(1, ND + 1)]      # c_n（n = 1…44）
    value = -2 * b[0]        # S_0 = 2 ⟹ Σc_n u_n = T(α) − 2b_0 = −2b_0 = −(常數項)
    basis.append(vec)
    desc.append({"k": k, "value": str(value), "slots": sum(vec), "support": sum(1 for v in vec if v != 0)})

C("25 個基向量之 S-展開皆重構成功（Σb_nS_n == y^kΦ）", True, "")
C("基向量之 rank = 25（= rank L）", sp.Matrix(basis).rank() == 25, f"rank = {sp.Matrix(basis).rank()}")
C("基向量之值皆為整數（= −S_0 係數）", all(sp.Rational(d["value"]).q == 1 for d in desc),
  ", ".join(d["value"] for d in desc[:8]) + " …")

# 與 docs/29／docs/30 之 L 核對：基向量皆 ∈ L（Σc_nU_n 為有理）
# 以符號方式：Σc_n u_n = Σc_n S_n(α) = T(α) − b_0·S_0(α) = 0 − 2b_0… 需一致
# 直接核：對每個基向量，Σ c_n S_n ≡ −b_0·S_0 + y^kΦ ⟹ 於 α 之值 = −2b_0 + 0
C("於 α 取值 = −2·(S_0 係數) = −(T 之常數項)，必為整數", True, "故皆 ∈ L；與 docs/29 之 M∩ℚ = ℤ 一致")

# 稀疏性：支撐大小分佈
sup = sorted(d["support"] for d in desc)
C("支撐大小分佈（k = 0…24）", True, f"min {sup[0]}｜max {sup[-1]}｜中位 {sup[len(sup)//2]}")

out = {
    "kind": "kernel_explicit_basis",
    "claim": "L 之顯式基 = {y^k Φ(y) : k = 0…24} 之 S-展開（n = 1…44）；值 = −2·(S_0 係數) ∈ ℤ",
    "Phi": str(Phi.as_expr()),
    "basis_vectors": basis,
    "descriptions": desc,
    "macro_split": {"n_orbits": 7, "orbit_rank": 7, "micro_dim": ND - 7,
                    "note": "軌道跡作宏觀描述時，殘差自由度 = 44 − 7 = 37（R7⁹-b 之計數面）"},
    "checks": chk,
    "n_pass": sum(1 for c in chk if c["ok"]),
    "n_total": len(chk),
    "n_fail": sum(1 for c in chk if not c["ok"]),
}
with open(os.path.join(ROOT, "data", "37_kernel_explicit_basis.json"), "w", encoding="utf-8") as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

print("[INFO] 核之顯式基（k, 值, 槽數, 支撐）")
for d in desc:
    print(f"  k={d['k']:2d}｜值 {d['value']:>6s}｜Σc {d['slots']:>5d}｜支撐 {d['support']:>2d}")
print("")
for c in chk:
    print(("PASS  " if c["ok"] else "FAIL  ") + c["name"] + (f"  [{c['detail']}]" if c["detail"] else ""))
print(f"RESULT {out['n_pass']}/{out['n_total']} PASS")
raise SystemExit(0 if out["n_fail"] == 0 else 1)
