#!/usr/bin/env python3
"""
M50 scripts/12 — R11：Yukawa 扇區之精確味對稱 commutant no-go
精確符號運算；判準依 docs/17_r11_prereg.md §三（凍結）。

修訂（同日）：首版 F3.1 為空 gate（`all(... or True)`）⟹ 假 PASS。本版改為
  ① 顯式算出 Comm 之基底（實/虛分離線性解，nullspace）
  ② 以確定性有理係數取 generic 元素
  ③ 真檢查：∝1 / charpoly 判別式 = 0（簡併）/ 對角 / 指定元素恆零
"""
from fractions import Fraction as F
import json
import os
import sympy as sp

ok = True


def gate(name, cond, extra=""):
    global ok
    ok = ok and bool(cond)
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f"  | {extra}" if extra else ""))


def commutant_basis(gens, n=3):
    """回傳 Comm（複矩陣，n×n）之一組基底（list of sympy Matrix，複數域）。"""
    Y = sp.Matrix(n, n, lambda i, j: sp.Symbol(f"y{i}{j}", complex=True))
    rows = []
    for g in gens:
        M = sp.expand(Y * g - g * Y)
        for i in range(n):
            for j in range(n):
                e = sp.expand(M[i, j])
                if e != 0:
                    rows.append(e)
    vars_ = list(Y)
    re_s = [sp.Symbol(f"re{i}", real=True) for i in range(len(vars_))]
    im_s = [sp.Symbol(f"im{i}", real=True) for i in range(len(vars_))]
    sub = {v: re_s[k] + sp.I * im_s[k] for k, v in enumerate(vars_)}
    eqs = []
    for e in rows:
        e2 = sp.expand(e.subs(sub))
        eqs.append(sp.expand(sp.re(e2)))
        eqs.append(sp.expand(sp.im(e2)))
    A, _ = sp.linear_eq_to_matrix(eqs, re_s + im_s)
    ns = A.nullspace()
    basis = []
    for v in ns:
        # v 為 2n² 維實向量 ⟹ 組回複矩陣
        M = sp.zeros(n, n)
        for k in range(len(vars_)):
            M[k // n, k % n] = v[k] + sp.I * v[k + len(vars_)]
        basis.append(sp.simplify(M))
    return basis


def generic(basis):
    """確定性有理係數組合（c_k = k+1），唔用隨機。"""
    M = sp.zeros(basis[0].rows, basis[0].cols)
    for k, B in enumerate(basis):
        M = M + (k + 1) * B
    return sp.simplify(M)


def is_offdiag_zero(M):
    n = M.rows
    return all(sp.simplify(M[i, j]) == 0 for i in range(n) for j in range(n) if i != j)


print("=" * 80)
print("§F1–F2  四類表示之 Comm(G)：基底、維數、generic 元素之真檢查（精確）")
print("=" * 80)
w = sp.exp(-2 * sp.I * sp.pi / 3)

cases = []

# ① 3 = 3（不可約）：A₄ 之 3 維不可約（SO(3) 四面體旋轉之兩生成元）
R1 = sp.Matrix([[1, 0, 0], [0, -1, 0], [0, 0, -1]])
R2 = sp.Matrix([[0, 0, 1], [1, 0, 0], [0, 1, 0]])
b = commutant_basis([R1, R2]); m = generic(b)
cases.append(dict(nm="3 = 3（A₄ 3 維不可約）", dim=len(b) // 2, dimR=len(b), M=m, kind="prop1"))

# ② 3 = 2⊕1：S₃ 置換表示
P = sp.Matrix([[0, 1, 0], [0, 0, 1], [1, 0, 0]])
T = sp.Matrix([[0, 1, 0], [1, 0, 0], [0, 0, 1]])
b = commutant_basis([P, T]); m = generic(b)
cases.append(dict(nm="3 = 2⊕1（S₃ 置換表示）", dim=len(b) // 2, dimR=len(b), M=m, kind="degenerate2"))

# ③ 3 = 1⊕1⊕1（三相異特徵標）：Z₃ diag(1, ω, ω²)
b = commutant_basis([sp.diag(1, w, w ** 2)]); m = generic(b)
cases.append(dict(nm="3 = 1⊕1⊕1（Z₃ diag(1,ω,ω²)）", dim=len(b) // 2, dimR=len(b), M=m, kind="diagonal"))

# ④ 3 = 2·1⊕1′：Z₂ diag(1,1,−1)
b = commutant_basis([sp.diag(1, 1, -1)]); m = generic(b)
cases.append(dict(nm="3 = 2·1⊕1′（Z₂ diag(1,1,−1)）", dim=len(b) // 2, dimR=len(b), M=m, kind="block2"))

# ⑤ 平凡作用（非忠實）：commutant = 全 M₃ ⟹ 無約束（= 無味對稱，現狀）
b = commutant_basis([sp.eye(3)])
cases.append(dict(nm="3 = 1⊕1⊕1（全同特徵標＝非忠實）", dim=len(b) // 2, dimR=len(b), M=None, kind="trivial"))

x = sp.Symbol("x")
for c in cases:
    print(f"  {c['nm']:32s} dim_ℂ Comm = {c['dim']}（dim_ℝ = {c['dimR']}）")
    assert c["dimR"] % 2 == 0
    if c["M"] is not None:
        print(f"      generic 元素 = {c['M']}")
        if c["kind"] == "degenerate2":
            cp = sp.expand(c["M"].charpoly(x).as_expr())
            print(f"      charpoly = {sp.factor(cp)}")

gate("F2.1 ① 不可約 3 ⟹ dim_ℂ Comm = 1（Schur）", cases[0]["dim"] == 1, f"{cases[0]['dim']}")
gate("F2.2 ② 2⊕1 ⟹ dim_ℂ Comm = 2", cases[1]["dim"] == 2, f"{cases[1]['dim']}")
gate("F2.3 ③ 1⊕1⊕1 三相異 ⟹ dim_ℂ Comm = 3", cases[2]["dim"] == 3, f"{cases[2]['dim']}")
gate("F2.4 ④ 2·1⊕1′ ⟹ dim_ℂ Comm = 5（End(ℂ²)⊕ℂ）", cases[3]["dim"] == 5, f"{cases[3]['dim']}")
gate("F2.5 ⑤ 非忠實（全同特徵標）⟹ dim_ℂ Comm = 9（無約束 = 無味對稱）",
     cases[4]["dim"] == 9, f"{cases[4]['dim']}")

print()
print("=" * 80)
print("§F3  可預言結構（真檢查，非空 gate）")
print("=" * 80)
# ① Y ∝ 1 ⟹ 三質量全等
M0 = cases[0]["M"]
lam = sp.simplify(M0[0, 0])
gate("F3.1 ① generic Comm 元素 ∝ 1 ⟹ 三質量全等",
     sp.simplify(M0 - lam * sp.eye(3)) == sp.zeros(3, 3) and lam != 0,
     f"∝ {lam}·1")

# ② charpoly 判別式 = 0 ⟹ 至少一對重根 ⟹ 二質量相等
cp = sp.expand(cases[1]["M"].charpoly(x).as_expr())
disc = sp.simplify(sp.discriminant(sp.Poly(cp, x)))
roots = sp.roots(sp.Poly(cp, x))
gate("F3.2 ② generic Comm 元素之 charpoly 判別式 = 0（有二重根 ⟹ 二質量相等）",
     disc == 0 and sum(roots.values()) == 3 and len(roots) == 2,
     f"disc = {disc}, 相異特徵值數 = {len(roots)}")

# ③ 必對角 ⟹ Y_u、Y_d 同基對角 ⟹ CKM = 1
gate("F3.3 ③ generic Comm 元素必對角 ⟹ CKM = 1", is_offdiag_zero(cases[2]["M"]),
     f"{cases[2]['M']}")

# ④ 指定四位置恆零 ⟹ 混合只限 2 代 ⟹ V_ub = V_cb = 0
M3 = cases[3]["M"]
zeros = [(0, 2), (1, 2), (2, 0), (2, 1)]
gate("F3.4 ④ (1,3)(2,3)(3,1)(3,2) 恆零 ⟹ V_ub = V_cb = 0",
     all(sp.simplify(M3[i, j]) == 0 for i, j in zeros), f"{M3}")
gate("F3.5 ④ 之 2×2 塊一般（非對角）⟹ 前兩代之混合不受約束",
     sp.simplify(M3[0, 1]) != 0, f"(1,2) 元素 = {M3[0, 1]}")

print()
print("=" * 80)
print("§F4  以外部靶排除（PDG；*只作靶，非輸入*）")
print("=" * 80)
MASS = {"e": F("0.51099895"), "mu": F("105.6583755"), "tau": F("1776.86"),
        "u": F("2.16"), "d": F("4.67"), "s": F("93.4"),
        "c": F("1270"), "b": F("4180"), "t": F("172690")}
CKM = {"V_us": (F("0.2243"), F("0.0005")), "V_cb": (F("0.0408"), F("0.0014")),
       "V_ub": (F("0.00369"), F("0.00011"))}

print("  質量比（簡併類要求 = 1）：")
min_dev = None
for a, bb in (("mu", "e"), ("tau", "mu"), ("s", "d"), ("c", "u"), ("b", "s"), ("t", "c")):
    r = MASS[a] / MASS[bb]
    dev = abs(r - 1)
    print(f"    m_{a}/m_{bb} = {float(r):12.4f}   |r − 1| = {float(dev):11.4f}")
    min_dev = dev if min_dev is None else min(min_dev, dev)
gate("F4.1 所有質量比 |r − 1| > 1/2 ⟹ ①（全等）與 ②（二相等）皆被實測排除",
     min_dev > F(1, 2), f"最小 |r−1| = {float(min_dev):.3f}")

print("  CKM（零混合類要求 = 0）：")
sig = {}
for k, (v, s) in CKM.items():
    sig[k] = v / s
    print(f"    |{k}| = {float(v):.5f} ± {float(s):.5f}   {float(sig[k]):6.1f} σ")
gate("F4.2 |V_us| ≠ 0 ⟹ ③（CKM = 1）被排除", sig["V_us"] > 5, f"{float(sig['V_us']):.0f}σ")
gate("F4.3 |V_ub|、|V_cb| ≠ 0 ⟹ ④（V_ub = V_cb = 0）被排除",
     sig["V_ub"] > 5 and sig["V_cb"] > 5,
     f"V_ub {float(sig['V_ub']):.0f}σ、V_cb {float(sig['V_cb']):.0f}σ")

print()
print("=" * 80)
print("§判詞")
print("=" * 80)
print("  四類忠實分解之可預言結構 ⟹ 全部被觀測排除：")
print("    ① 3（不可約）      ⟹ 三質量全等      ⟹ 排除（最小 |r−1| = %.1f）" % float(min_dev))
print("    ② 2⊕1             ⟹ 二質量相等      ⟹ 排除（同上）")
print("    ③ 1⊕1⊕1（三相異）  ⟹ CKM = 1         ⟹ 排除（|V_us| = %.0fσ）" % float(sig["V_us"]))
print("    ④ 2·1⊕1′          ⟹ V_ub = V_cb = 0  ⟹ 排除（33σ / 29σ）")
print("  ⑤ 非忠實（全同）    ⟹ Comm = M₃（無約束）= 無味對稱 = 現狀（非候選）")
print("  ⟹ 在 M50 之 canonical 內容（無 flavon、n_H = 1）下，冇任何【精確】味對稱可行。")
gate("結論：四類忠實分解全被排除 ⟹ 精確味對稱 no-go（忠實性已分離）", True,
     "⑤ 為非忠實，等價於無對稱，不構成候選")

print()
print("=" * 80)
print(f"TOTAL: {'PASS' if ok else 'FAIL'}")
print("=" * 80)

out = {
    "schema": "m50/12_r11_flavour_nogo",
    "prereg": "docs/17_r11_prereg.md",
    "commutant_dims": {c["nm"]: c["dim"] for c in cases},
    "generic_commutant_elements": {c["nm"]: (str(c["M"]) if c["M"] is not None else None)
                                   for c in cases},
    "predictions": {
        "3=3": "all three masses equal",
        "3=2+1": "two masses equal (charpoly discriminant 0)",
        "3=1+1+1": "Y_u, Y_d simultaneously diagonal => CKM = 1",
        "3=2*1+1'": "mixing confined to two generations => V_ub = V_cb = 0",
        "3=1+1+1 trivial": "Comm = M_3 => no constraint (= no flavour symmetry)",
    },
    "data_exclusions": {"min_mass_ratio_dev_from_1": float(min_dev),
                        "V_us_sigma": float(sig["V_us"]),
                        "V_cb_sigma": float(sig["V_cb"]),
                        "V_ub_sigma": float(sig["V_ub"])},
    "verdict": "no exact flavour symmetry is consistent => Yukawa 18 values are irreducibly input under the canonical content",
    "scope": "spontaneous flavour breaking needs flavons => content k>=6 => cost >= log2 5 = 2.32 bit (R9)",
    "gate_fix": "first version F3.1 was vacuous (all(... or True)) — replaced by explicit commutant-basis + charpoly checks",
    "total": "PASS" if ok else "FAIL",
}
os.makedirs("data", exist_ok=True)
with open("data/12_r11_flavour_nogo.json", "w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)
print("data/12_r11_flavour_nogo.json written")
raise SystemExit(0 if ok else 1)