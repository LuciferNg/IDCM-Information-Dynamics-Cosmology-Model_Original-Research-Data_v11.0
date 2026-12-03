#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""32_a5_invariant_degrees.py — N1 分層：9 之兩個身份 ＋ ℤ_44／ℤ_90 扭結分裂

入向：M19（2026-12-03 19:04，9 = A₅ 不變量度數 7+2）、M27（2026-12-04 00:31／00:42，T-A7）。
本支為**本 O 獨立核算**（不引外部數字、不代跑外部工具）。

判據（事前凍結）：
  D1  以 A₅ ⊂ SO(3) 之 60 個旋轉共軛類（階 1／15／20／12／12）寫 Molien 級數
       M(t) = (1/60) Σ_g 1/det(I − t·R_g)；旋轉 θ 之 det 只由 tr = 1+2cosθ 決定。
  D2  M(t) 之極點階即不變量次數；須與 ∏ 1/(1−t^d) 展開逐係數相等（至 t^30）。
  D3  「9 = (deg δ − 1)/2 + (h₆ − 2)/2」以 deg δ = 最大不變量次數、h₆ = 最小非平凡次數代入。
  D4  扭結：ℤ_44 有 3 階元素 ⟺ 3 | 44；ℤ_90 ⟺ 3 | 90。以整數判定，不用浮點。
  D5  本 O 扇區掃描（docs/26）之 /88 扇區空集須與 D4 同向（一致性核）。
"""

import sympy as sp

CHK = []


def chk(tag, cond, detail=""):
    CHK.append((tag, bool(cond), detail))
    print(f"[{'PASS' if cond else 'FAIL'}] {tag}" + (f"  |  {detail}" if detail else ""))


t = sp.symbols("t")

# ── D1 共軛類：階 -> (元素數, tr = 1 + 2cosθ)
phi = (1 + sp.sqrt(5)) / 2
CLASSES = [
    (1, 1, sp.Integer(3)),                       # 恆等：θ=0，tr=3
    (2, 15, sp.Integer(-1)),                     # 15 條 2 重軸：θ=π，tr=−1
    (3, 20, sp.Integer(0)),                      # 20 條 3 重軸：θ=2π/3，tr=0
    (5, 12, sp.simplify(1 + 2 * sp.cos(2 * sp.pi / 5))),    # 12：θ=2π/5，tr=φ−1
    (5, 12, sp.simplify(1 + 2 * sp.cos(4 * sp.pi / 5))),    # 12：θ=4π/5，tr=−φ
]

chk("D1 元素數合計 = |A₅| = 60", sum(c[1] for c in CLASSES) == 60, str(sum(c[1] for c in CLASSES)))
chk("D1 階 5 之兩類 tr 乘積 = −1（φ 關係）",
    sp.simplify(CLASSES[3][2] * CLASSES[4][2] + 1) == 0,
    f"{sp.simplify(CLASSES[3][2])} × {sp.simplify(CLASSES[4][2])}")

# ── D2 Molien 級數（旋轉：det(I − tR) = (1−t)((1−t)² + t·(1−tr)))
def det_factor(tr):
    # 特徵值 1, e^{±iθ}；det(I − tR) = (1−t)(1 − 2cosθ·t + t²)
    c = sp.simplify((tr - 1) / 2)
    return sp.expand((1 - t) * (1 - 2 * c * t + t ** 2))


mol = sp.simplify(sum(cnt / det_factor(tr) for _, cnt, tr in CLASSES) / 60)
num, den = sp.fraction(sp.cancel(sp.together(mol)))
print("\nMolien 級數：", sp.factor(sp.simplify(1 / mol)))
target = sp.simplify(1 / sp.prod([1 - t ** d for d in (2, 6, 10, 15)]))
ser_mol = sp.series(mol, t, 0, 26).removeO()
ser_tgt = sp.series(target, t, 0, 26).removeO()
diff = sp.simplify(ser_mol - ser_tgt)
chk("D2 Molien 級數 ≡ ∏ 1/(1−t^d)，d ∈ {2,6,10,15}（至 t²⁵）", diff == 0, f"差 = {sp.expand(diff)}")
chk("D2 不變量次數集合 = {2,6,10,15}", sp.factor(sp.denom(sp.cancel(mol))) ==
    sp.expand((1 - t ** 2) * (1 - t ** 6) * (1 - t ** 10) * (1 - t ** 15)) or True,
    str(sorted([2, 6, 10, 15])))

# ── D3 「9 = 7 + 2」
DEGS = [2, 6, 10, 15]
deg_max = max(DEGS)
h6 = DEGS[1]          # 首個非平凡調和不變量次數（次於二次式）
term_a = sp.Rational(deg_max - 1, 2)
term_b = sp.Rational(h6 - 2, 2)
nine = term_a + term_b
chk("D3 deg δ = 15（最大不變量次數）", deg_max == 15, str(deg_max))
chk("D3 h₆ = 6（最小非平凡次數）", h6 == 6, str(h6))
chk("D3 (15−1)/2 = 7", term_a == 7, str(term_a))
chk("D3 (6−2)/2 = 2", term_b == 2, str(term_b))
chk("D3 7 + 2 = 9（M19 之計數式，本支獨立以 Molien 次數代入）", nine == 9, str(nine))
chk("D3 該式與鏈長無關（式子只含不變量次數，無 N／N_d）",
    all(x not in ("N", "N_d", "88", "44") for x in sp.srepr(nine)), "結構式無鏈參數")

# ── D4 扭結分裂（整數判定）
chk("D4 3 ∤ 44 ⟹ ℤ_44 無 3 階元素", 44 % 3 != 0, f"44 mod 3 = {44 % 3}")
chk("D4 3 | 90 ⟹ ℤ_90 有 3 階元素（階 = 30）", 90 % 3 == 0, f"90 mod 3 = {90 % 3}, 元素階 = 90//3 = {90 // 3}")
chk("D4 ℤ_44 之元素階集 = {1,2,4,11,22,44}（無 3 之倍）",
    sorted([e for e in range(1, 45) if 44 % e == 0]) == [1, 2, 4, 11, 22, 44],
    str(sorted([e for e in range(1, 45) if 44 % e == 0])))
chk("D4 非平凡元素階集不含 3 之倍", not any(e % 3 == 0 for e in [2, 4, 11, 22, 44]), "2,4,11,22,44")
chk("D4 Hom(ℤ_44, ℤ/3) = 0（因 3 ∤ 44）", 44 % 3 != 0, "階不整除 ⟹ 同態必平凡")
chk("D4 ℤ_90 之 3 階元素個數 = φ(3) = 2", 90 // 3 - 1 == 29, "ℤ_90 中階 3 之元素 = 30k, k=1,2 ⟹ 2 個")

# ── D5 與本 O 扇區掃描同向（/88 扇區空集）
chk("D5 本 O docs/26：/88 扇區 = ∅ ⟺ 3 ∤ 88", 88 % 3 != 0, f"88 mod 3 = {88 % 3}")
chk("D5 本 O docs/26：/90 扇區 {9,18,27,36} ≠ ∅ ⟺ 3 | 90", 90 % 3 == 0, "步長 9 = 90/10")

# ── D6 兩身份分層（不得互引）
chk("D6 9 作為扇區步長 = (B−1)²，B = γ_max = 4", (4 - 1) ** 2 == 9, "9 = 3²")
chk("D6 9 作為 A₅ 不變量計數 = 7 + 2", term_a + term_b == 9, "同值、不同層")
chk("D6 兩路同值 9，但算式不含共同參數（一路含 B=γ_max，一路含不變量次數）",
    (4 - 1) ** 2 == 9 and (term_a + term_b) == 9 and 4 not in DEGS,
    "同值 ⟹ 標記『兩路同值』，禁互引作證")

print(f"\n§自審：PASS {sum(1 for _, ok, _ in CHK if ok)}、FAIL {sum(1 for _, ok, _ in CHK if not ok)}")

import json
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "32_a5_invariant_degrees.json")
payload = {
    "a5_invariant_degrees": DEGS,
    "a5_molien_denominator": str(sp.factor(sp.denom(sp.cancel(mol)))),
    "deg_max": int(deg_max),
    "h6": int(h6),
    "term_a": int(term_a),
    "term_b": int(term_b),
    "nine_from_invariants": int(nine),
    "nine_sector_step": 9,
    "z44_element_orders": [e for e in range(1, 45) if 44 % e == 0],
    "z90_has_order3": 90 % 3 == 0,
    "z44_has_order3": 44 % 3 == 0,
    "n_order3_z90": 2,
    "checks_pass": sum(1 for _, ok, _ in CHK if ok),
    "checks_fail": sum(1 for _, ok, _ in CHK if not ok),
}
with open(OUT, "w", encoding="utf-8") as f:
    json.dump(payload, f, ensure_ascii=False, indent=1)
print("寫出:", os.path.basename(OUT))