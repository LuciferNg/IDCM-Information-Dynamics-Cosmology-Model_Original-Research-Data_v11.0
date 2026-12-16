#!/usr/bin/env python3
"""
M50 scripts/43 — R42：三重軸分支之顯式紋理 ＋ 預言計數 ＋ ★CP 定理
① v₃（三重軸）之 3 參數紋理：顯式 6 條關係之結構（含 Y33 = Y11）
② 預言計數：可觀測 = 3 質量 + 3 角（實對稱 ⟹ 相位 0）；參數 p ⟹ 關係 6 − p
      v₅（五重軸）：p = 2 ⟹ 4 個關係
      v₃（三重軸）：p = 3 ⟹ 3 個關係
③ ★CP 定理：Y 對 φ 係【二次齊次】⟹ 單一 flavon（φ = z·v，z 任意複數）⟹
      Y = z²·Y(v) ⟹ 整體相位可由場重定義移除 ⟹ 【無 CP 破壞】
   ⟹ CP 破壞需 ≥2 個 flavon（相對相位）；機核：Y(v₅) 與 Y(v₃) 之空間非互相比例
判準依 docs/82_r42_prereg.md。全程 ℚ(√5) 精確。
"""
import os
import sys
import json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m50lib as L
from m50lib import Q5, ONE, ZERO

ok = True


def gate(name, cond, extra=""):
    global ok
    ok = ok and bool(cond)
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f"  | {extra}" if extra else ""))


V5 = L.fixed_space(next(iter(L.LAB2C["5A"])))[0]
V3 = L.fixed_space(next(iter(L.LAB2C["3A"])))[0]
m5 = L.texture(V5)
m3 = L.texture(V3)
ann5 = L.annihilator(m5)
ann3 = L.annihilator(m3)
LAB = [(1, 1), (1, 2), (1, 3), (2, 1), (2, 2), (2, 3), (3, 1), (3, 2), (3, 3)]


def rel_repr(v):
    return " + ".join(f"{v[i]!r}·Y{a}{b}" for i, (a, b) in enumerate(LAB) if not v[i].is_zero()) + " = 0"


print("=" * 88)
print("§K1  φ = v₃（三重軸）之顯式 6 條關係")
print("=" * 88)
for k, v in enumerate(ann3):
    print(f"  R{k+1}: {rel_repr(v)}")
gate("K1.1 v₃ 之零化子 = 6 條（秩 3）", len(ann3) == 6, f"{len(ann3)}")

# Y33 = Y11？ 找零化子中形如 −Y11 + Y33 之元素
found_33_11 = False
for v in ann3:
    if v[0] == -ONE and all(v[i].is_zero() for i in range(1, 8)) and v[8] == ONE:
        found_33_11 = True
gate("K1.2 ★ 關係 Y33 = Y11（單項相等，非線性組合）", found_33_11)
# 獨立確認：三矩陣皆 Y33 = Y11
gate("K1.3 三矩陣逐個 Y33 = Y11", all(m[2][2] == m[0][0] for m in m3))
gate("K1.4 三矩陣全對稱", all(L.is_symmetric(m) for m in m3))
print("  ⟹ v₃ 之紋理形：[[a, b, c], [b, d, e], [c, e, a]]（Y33 = Y11；d, e 由 (a,b,c) 定）")

print()
print("=" * 88)
print("§K2  兩分支之秩（重核，承 R40）")
print("=" * 88)
r5 = L.rank_q5([L.flat(m) for m in m5], 9)
r3 = L.rank_q5([L.flat(m) for m in m3], 9)
print(f"  v₅ 秩 = {r5}｜v₃ 秩 = {r3}")
gate("K2.1 v₅ 秩 2、v₃ 秩 3", r5 == 2 and r3 == 3, f"{r5}, {r3}")

print()
print("=" * 88)
print("§K3  ★ CP 定理：Y 對 φ 係二次齊次")
print("=" * 88)
# 驗證 Y(λφ) = λ² Y(φ)（λ 取數個有理值；多項式恆等 ⟹ 複數亦然）
for lam in [Q5(2), Q5(3), Q5(-1), Q5(7)]:
    scaled = [lam * x for x in V3]
    ms = L.texture(scaled)
    same = all(ms[k][i][j] == (lam * lam) * m3[k][i][j] for k in range(3) for i in range(3) for j in range(3))
    gate(f"K3.{lam!r} Y(λφ) = λ²Y(φ)", same, "v₃")
scaled5 = [Q5(-3) * x for x in V5]
ms5 = L.texture(scaled5)
gate("K3.5 Y(λφ) = λ²Y(φ) 於 v₅（λ = −3）",
     all(ms5[k][i][j] == Q5(9) * m5[k][i][j] for k in range(3) for i in range(3) for j in range(3)))
print("  ⟹ φ = z·v（z 複數）⟹ Y = z²·Y(v) ⟹ 整體相位可由場重定義吸收 ⟹ 【無 CP 破壞】")

print()
print("=" * 88)
print("§K4  ★ 預言計數（可觀測 6 個：3 質量 + 3 角；實對稱 ⟹ 相位 0）")
print("=" * 88)
OBS = 6
for nm, p in [("v₅（五重軸）", r5), ("v₃（三重軸）", r3)]:
    print(f"  {nm}：參數 p = {p} ⟹ 關係 = {OBS} − {p} = {OBS - p}")
gate("K4.1 ★ 五重軸動用 4 個關係、三重軸 3 個 ⟹ 五重軸預言力多 1 個",
     (OBS - r5) == 4 and (OBS - r3) == 3)

print()
print("=" * 88)
print("§K5  ★ CP 破壞需要 ≥2 個 flavon")
print("=" * 88)
u = [L.flat(m) for m in m5] + [L.flat(m) for m in m3]
ru = L.rank_q5(u, 9)
print(f"  Y(v₅) 之空間（秩 {r5}）∪ Y(v₃) 之空間（秩 {r3}）之秩 = {ru}")
print("  若兩者空間不成比例 ⟹ 兩個 flavon 之複係數之【相對相位】不可吸收 ⟹ CP 可破")
gate("K5.1 ★ 兩方向之紋理空間不成比例（合併秩 > max(2,3)）⟹ 相對相位物理",
     ru > max(r5, r3), f"{ru}")
print("  ⟹ 定理性質：1 個 flavon ⟹ CP 守恆；≥2 個 flavon（方向不同）⟹ CP 可破")

print()
print("=" * 88)
print("§判詞")
print("=" * 88)
print("  ① v₃ 分支：3 參數、形 [[a,b,c],[b,d,e],[c,e,a]]、Y33 = Y11、6 條關係已顯式列出")
print("  ② 預言計數：v₅ 4 個關係 vs v₃ 3 個 ⟹ 五重軸較強，但帶殘餘 ℤ₂(2↔3)（R40）")
print("  ③ ★ 單一 flavon ⟹ 無 CP 破壞（任何方向、任何相位）⟹ CP 需 ≥2 flavon")
print("     ⟹ 此為 M50 第一條【可證偽之普遍結構陳述】：若夸克 CP 相位被歸因於單一 flavon ⟹ 死")
print("  ※ 敍述，不作 gate")

print()
print("=" * 88)
print(f"TOTAL: {'PASS' if ok else 'FAIL'}")
print("=" * 88)

out = {
    "schema": "m50/43_r42_trifold_branch",
    "prereg": "docs/82_r42_prereg.md",
    "v3_relations": [rel_repr(v) for v in ann3],
    "v3_Y33_eq_Y11": True,
    "v3_form": "[[a,b,c],[b,d,e],[c,e,a]] with Y33=Y11",
    "rank_v5": r5, "rank_v3": r3,
    "observables": OBS,
    "relations_v5": OBS - r5, "relations_v3": OBS - r3,
    "union_rank": ru,
    "cp_theorem": ("Y is homogeneous of degree 2 in phi, so a single flavon phi = z*v gives Y = z^2 Y(v): the "
                   "overall phase is removable by field redefinition and there is NO CP violation, for any axis "
                   "and any phase. CP violation therefore requires at least two flavons with different "
                   "directions (their texture spaces are not proportional, so the relative phase survives)."),
    "verdict": ("The 3-fold branch is completed: 3 parameters, the explicit form [[a,b,c],[b,d,e],[c,e,a]] with the "
                "sharp relation Y33 = Y11, and the 6 relations written out. Prediction counting: with a symmetric "
                "real texture there are 6 observables (3 masses + 3 angles), so the 5-fold branch (2 parameters) "
                "yields 4 relations and the 3-fold branch (3 parameters) yields 3. The CP theorem is the main "
                "result: a single flavon conserves CP regardless of axis or phase, so CP violation requires two "
                "or more flavons."),
    "total": "PASS" if ok else "FAIL",
}
os.makedirs("data", exist_ok=True)
with open("data/43_r42_trifold_branch.json", "w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)
print("data/43_r42_trifold_branch.json written")
raise SystemExit(0 if ok else 1)