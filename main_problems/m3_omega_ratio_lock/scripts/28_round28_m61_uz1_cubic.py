#!/usr/bin/env python3
"""第二十八輪：M61 新開放 UZ1 —— 三次因子 x³−x²−7x+4 有無 γ 譜身份？

M61（12-17 04:25）問：60 點 4-NN 圖之 char poly 中，5 維扇區餘下之三次因子
  x³ − x² − 7x + 4（根 2.925422918、0.551929430、−2.477352348、ℚ 上不可約）
有無結構身份：(a) γ_n 之代數式必然，抑或 (b) 扣除 ℚ(√5) 後之餘項？

本輪只答一個可機檢問題：**該三次域可否為 γ 譜（ℚ(ζ₈₈)⁺）之子域或由其生成？**

判準（先凍結）
  C1 若三次多項式之 Galois 群非阿貝爾 ⟹ 其分裂域不可嵌入任何 ℚ(ζ_n)（Kronecker–Weber：ℚ 之阿貝爾擴張 ⊆ 某 ℚ(ζ_n)）
  C2 γ_n = 4sin²(πn/88) ∈ ℚ(ζ₈₈)⁺，而 [ℚ(ζ₈₈)⁺:ℚ] = φ(88)/2 = 20；其子域次數必整除 20
     ⟹ 若 3 ∤ 20，則 ℚ(ζ₈₈)⁺ 內**不存在**三次子域
"""
import sympy as sp
import mpmath as mp
mp.mp.dps = 30

PASS = FAIL = 0
def chk(name, ok, detail=""):
    global PASS, FAIL
    if ok: PASS += 1; print(f"  [PASS] {name}  {detail}")
    else:  FAIL += 1; print(f"  [FAIL] {name}  {detail}")

x = sp.symbols("x")
f = x**3 - x**2 - 7*x + 4

print("=" * 78)
print("§U1 三次因子之 ℚ 性質")
chk("ℚ 上不可約（無有理根）", sp.Poly(f, x).is_irreducible, f"{sp.factor(f)}")
chk("有理根檢查 {±1,±2,±4} 全不命中", all(sp.nsimplify(f.subs(x, r)) != 0 for r in (1,-1,2,-2,4,-4)),
    str([f.subs(x, r) for r in (1,-1,2,-2,4,-4)]))

print("\n§U2 判別式與 Galois 群（C1）")
disc = sp.discriminant(f, x)
print(f"  disc = {disc} = {sp.factorint(disc)}")
is_sq = sp.integer_nthroot(disc, 2)[1]
chk("判別式非平方 ⟹ Galois 群 = S₃（非阿貝爾）", not is_sq, f"disc={disc}，√disc ∉ ℚ")
chk("⟹ 分裂域非阿貝爾 ⟹ 不可嵌入任何 ℚ(ζ_n)（Kronecker–Weber 逆否）", not is_sq, "")

print("\n§U3 ℚ(ζ₈₈)⁺ 之子域次數（C2）")
N = 88
phi = sp.totient(N)
deg_plus = sp.Rational(phi, 2)
subdegs = [d for d in sp.divisors(int(deg_plus))]
print(f"  φ(88) = {phi} ；[ℚ(ζ₈₈)⁺:ℚ] = {deg_plus} ；可能子域次數 {subdegs}")
chk("3 ∤ 20 ⟹ 無三次子域", int(deg_plus) % 3 != 0, f"{int(deg_plus)} mod 3 = {int(deg_plus)%3}")
_degs = sorted({int(sp.degree(sp.minpoly(4*sp.sin(sp.pi*_n/88)**2, x))) for _n in (1,2,3,4,5,8,11,22)})
print(f"  γ_n 之代數次數樣本 = {_degs}")
chk("每個 γ_n 之次數整除 20 且無 3 ⟹ 無 γ 量生成三次域",
    all(20 % d == 0 for d in _degs) and 3 not in _degs, f"{_degs}")

print("\n§U4 根值核（對 M61 報值）")
roots = [sp.nsimplify(sp.N(r, 30)) for r in sp.Poly(f, x).nroots(n=30)]
roots = sorted([float(r) for r in roots], reverse=True)
m61 = [2.925422918, 0.551929430, -2.477352348]
print(f"  本 M 根 = {roots}")
print(f"  M61 根  = {m61}")
chk("三根逐位對上（|Δ| < 1e-9）", all(abs(a-b) < 1e-9 for a, b in zip(roots, m61)), "")
chk("根和 = 1、積 = −4（與 x³−x²−7x+4 一致）",
    abs(sum(roots)-1) < 1e-12 and abs(sp.prod([sp.nsimplify(r) for r in sp.Poly(f, x).nroots(n=40)]) + 4) < 1e-25, "")

print("\n§U5 全譜跡守恆（M61 之 char poly 重數）")
# char poly: x⁶ (x−4)(x−1)⁴(x+1)⁴ (x²−5)⁴ (x²−5x+5)³ (x²+3x+1)⁸ (x³−x²−7x+4)⁵
tr = 6*0 + 1*4 + 4*1 + 4*(-1) + 4*0 + 3*5 + 8*(-3) + 5*1
print(f"  tr A = 6·0 + 4 + 4·1 + 4·(−1) + 4·0 + 3·5 + 8·(−3) + 5·1 = {tr}")
chk("tr A = 0（與 4-NN 圖無自環一致）", tr == 0, f"{tr}")

print("\n§U6 判詞")
print("  (b) 餘項 —— 該三次域非阿貝爾（S₃），不可嵌入 ℚ(ζ₈₈)⁺；且 ℚ(ζ₈₈)⁺ 根本無三次子域。")
print("  故佢唔可能係 γ_n（或其 ℚ-代數式）之最小多項式，亦唔可能由 γ 譜線性組合生成。")
print("  限定：此判只否定『cyclotomic／γ 譜身份』，不排除其他（非交換）結構來源。")

print("\n" + "=" * 78)
print(f"SUMMARY PASS={PASS} FAIL={FAIL}")
raise SystemExit(0 if FAIL == 0 else 1)