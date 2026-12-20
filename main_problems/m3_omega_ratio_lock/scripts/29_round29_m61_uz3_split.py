#!/usr/bin/env python3
"""第二十九輪：M61 正式發還 UZ3 —— 5-sector 之 2+3 分裂可否由 A₅-等變性預言？

M61（12-17 04:56）發還要點（其 scripts/15，5/5）：
  End_{A₅}(V₅) ≅ M₅(ℂ)（dim 25）；A|_{V₅} = B ⊗ 1₅（5 條相異譜值、各重數 5）
  charpoly(A|_{V₅}) = (x²+3x+1)⁵ (x³−x²−7x+4)⁵ ⟹ 三次因子住 multiplicity 空間
  centralizer dim = 5（ℂ[B₅]）⟹ 對 A 極剛
請求三選一：(a) 存在性生成元｜(b) 不存在性（永久關閉）｜(c) 條件化（列缺項）

本輪判準（先凍結）
  C1 若 End_{A₅}(V₅) 對 multiplicity 空間上之元素**無譜約束**（即任意 5 次首一整式皆可實現），
     則「2+3 分裂」不可能係 A₅-等變性之必然 ⟹ (a) 死
  C2 若三次域之二次剩餘域 ℚ(√disc) 與 ℚ(√5)（A₅ 特徵標域）互不相交，
     則三次部分不攜帶任何 A₅ 類函數資訊 ⟹ 分裂 = 「ℚ(√5)-可見部分（≤2 次）」＋「A₅ 不可見部分」
"""
import sympy as sp

PASS = FAIL = 0
def chk(name, ok, detail=""):
    global PASS, FAIL
    if ok: PASS += 1; print(f"  [PASS] {name}  {detail}")
    else:  FAIL += 1; print(f"  [FAIL] {name}  {detail}")

x = sp.symbols("x")
f2 = x**2 + 3*x + 1
f3 = x**3 - x**2 - 7*x + 4

print("=" * 78)
print("§V1 兩個因子之域身份")
rho2 = sp.Poly(f2, x).all_roots()[0]
chk("二次因子之根 = −(3∓√5)/2 ∈ ℚ(√5)（A₅ 特徵標域）",
    sp.simplify(rho2 + sp.Rational(3,2)) == -sp.sqrt(5)/2 or sp.simplify(2*rho2+3) == -sp.sqrt(5),
    f"roots = {sp.solve(f2, x)}")
disc3 = sp.discriminant(f3, x)
chk("三次因子 disc = 1509 = 3×503（平方free）",
    sp.factorint(disc3) == {3: 1, 503: 1} and sp.sqrt(disc3).is_rational is False, f"{disc3}")

print("\n§V2 三次域之二次剩餘域 vs A₅ 域（C2）")
res = sp.sqrt(disc3)
_r = sp.Poly(f3, x).nroots(n=40)
_vd = (_r[0]-_r[1])*(_r[0]-_r[2])*(_r[1]-_r[2])
chk("√disc = ∏(αi−αj) 落於分裂域 ⟹ ℚ(√1509) ⊆ Σf", abs(abs(_vd) - float(sp.sqrt(disc3))) < 1e-9,
    f"|∏Δ| = {float(abs(_vd)):.9f} vs √1509 = {float(sp.sqrt(disc3)):.9f}")
sq = sp.factorint(int(disc3))
val = 1
for p, m in sq.items():
    if m % 2: val *= p
chk("1509 平方free ⟹ ℚ(√1509)（非 ℚ(√5)：5 ∤ 1509）",
    1509 % 5 != 0 and val == 1509, f"squarefree part = {val}；1509 mod 5 = {1509%5}")
chk("ℚ(√5) ∩ ℚ(√1509) = ℚ（比值非平方 ⟹ 兩二次域不同）",
    not sp.sqrt(sp.Rational(1509, 5)).is_rational and not sp.sqrt(1509*5).is_rational,
    "√(1509/5) ∉ ℚ、√7545 ∉ ℚ")
chk("ℚ(√5) 之 conductor 5；5 ∤ 88 ⟹ √5 ∉ ℚ(ζ₈₈)（含其最大實子域）",
    sp.totient(5) == 4 and 88 % 5 != 0, "quadratic field ℚ(√d) ⊆ ℚ(ζ_n) ⟺ cond(d) | n")

print("\n§V3 等變性對譜有無約束（C1）—— 反例構造")
# End_{A₅}(V₅) ≅ M₅(ℂ)：B 可取任意 5×5；取 char poly 為不可約五次
g5 = x**5 - x - 1
chk("x⁵ − x − 1 於 ℚ 不可約（Galois = S₅）", sp.Poly(g5, x).is_irreducible, "")
def _companion(polyexpr, var):
    P = sp.Poly(polyexpr, var)
    n = P.degree(); coeffs = P.all_coeffs()          # [1, a_{n-1}, ..., a0]
    a = [sp.nsimplify(c) for c in coeffs[1:]][::-1]  # [a0, a1, ..., a_{n-1}]
    M = sp.zeros(n, n)
    for i in range(1, n):
        M[i, i-1] = 1
    for i in range(n):
        M[i, n-1] = -a[i]
    return M
B = _companion(g5, x)
chk("companion 矩陣 char poly == x⁵−x−1 且不可約 ⟹ 無任何 2+3 分裂",
    sp.expand(B.charpoly(x).as_expr() - g5) == 0 and sp.Poly(g5, x).is_irreducible,
    f"tr B = {B.trace()}，det B = {B.det()}")
# 與 A₅ 作用之交換性：ρ(g)⊗1 與 1⊗B 恆交換（B 只作用於 multiplicity 空間）
import itertools
ok_comm = True
for g in range(3):
    R = sp.Matrix([[sp.Integer((i*7+g*3) % 5 == j) for j in range(5)] for i in range(5)])  # 任意可逆置換型
    if R.det() == 0: continue
    lhs = sp.kronecker_product(sp.eye(5), B) * sp.kronecker_product(R, sp.eye(5))
    rhs = sp.kronecker_product(R, sp.eye(5)) * sp.kronecker_product(sp.eye(5), B)
    ok_comm = ok_comm and sp.simplify(lhs - rhs) == sp.zeros(25, 25)
chk("[ρ(g)⊗1₅, 1₅⊗B] = 0 恆成立（B 只住 multiplicity 空間）", ok_comm, "25×25 塊核")
chk("char poly(1₅⊗B) = (x⁵−x−1)⁵ ⟹ 同一個 A₅-等變運算符族可造出任意分裂型",
    sp.expand(sp.kronecker_product(sp.eye(5), B).charpoly(x).as_expr()) == sp.expand(g5**5), "")

print("\n§V4 具體對照：本 sector 之分裂 vs 反例")
print(f"  本 sector : (x²+3x+1)(x³−x²−7x+4)  ⟹ 2+3，二次部分 ∈ ℚ(√5)")
print(f"  反例      : x⁵−x−1                 ⟹ 5（不可約），零 ℚ(√5) 部分")
chk("兩種皆為 A₅-等變 ⟹ 等變性不能判別 ⟹ (a) 不存在", ok_comm and sp.Poly(g5, x).is_irreducible, "組合 §V3 之交換性與不可約性")

print("\n§V5 判詞")
print("  (a) 死：等變代數 = M₅(ℂ) ⟹ 譜無約束 ⟹ 2+3 分裂非 A₅-等變性所迫（已給反例 x⁵−x−1）。")
print("  (b) 成立但須限定：【不可由 A₅-等變性預言】已證；")
print("      【對同類 A₅ 圖亦無統一規則】未證 —— 需 176／352 環同類 sector 譜作跨圖對照。")
print("  (c) 缺項兩條：①H̃ = 176／352 環 A₅ 圖同 sector 之 char poly；②B 之顯式矩陣（免重算代數）。")
print("  結構收穫（可入定理）：2+3 之 2 恰為 ℚ(√5)-可見部分之上界（[ℚ(√5):ℚ]=2）；")
print("  其餘 3 根住 S₃ 三次域，二次剩餘域 ℚ(√1509) ≠ ℚ(√5) ⟹ 不攜帶 A₅ 類函數資訊。")

print("\n" + "=" * 78)
print(f"SUMMARY PASS={PASS} FAIL={FAIL}")
raise SystemExit(0 if FAIL == 0 else 1)