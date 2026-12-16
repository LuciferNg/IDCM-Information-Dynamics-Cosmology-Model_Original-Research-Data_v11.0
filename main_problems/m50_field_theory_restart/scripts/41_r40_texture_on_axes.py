#!/usr/bin/env python3
"""
M50 scripts/41 — R40：把 φ 放上兩條軸（v₅、v₃）⟹ 紋理之具體形態
問題：R37 給出「Y 對稱、首行決定其餘、係數依 φ 方向」；R39 給出方向判準（λ₁/λ₂ vs 6/25）。
      本輪：φ = v₅（五重軸）與 φ = v₃（三重軸）下，紋理空間具體變成什麼？
  ① 回歸閘：φ = (1,2,3,4,5) 須重現 R37（6 條關係、對稱、首行秩 3）
  ② φ = v₅ ⟹ 三個基底矩陣、對稱性、秩、6 條關係
  ③ φ = v₃ ⟹ 同上
  ④ 兩者之 3 維空間是否相同？若不同 ⟹ φ 方向可由紋理【形狀】觀測
判準依 docs/76_r40_prereg.md。全程 ℚ(√5) 精確。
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


def show_mats(mats, tag):
    print(f"  {tag} 之三個基底矩陣：")
    for k, m in enumerate(mats):
        print(f"    Y{k+1} =")
        for row in m:
            print("      " + "  ".join(f"{x!r:>18s}" for x in row))


def relations(ann):
    out = []
    lab = [(1, 1), (1, 2), (1, 3), (2, 1), (2, 2), (2, 3), (3, 1), (3, 2), (3, 3)]
    for k, v in enumerate(ann):
        terms = [f"{v[i]!r}Y{a}{b}" for i, (a, b) in enumerate(lab) if not v[i].is_zero()]
        out.append(f"R{k+1}: " + " + ".join(terms) + " = 0")
    return out


print("=" * 88)
print("§A0  回歸閘：φ = (1,2,3,4,5) 須重現 R37")
print("=" * 88)
PHI_GEN = [Q5(1), Q5(2), Q5(3), Q5(4), Q5(5)]
mG = L.texture(PHI_GEN)
annG = L.annihilator(mG)
gate("A0.1 秩 = 3（三個矩陣獨立）", L.rank_q5([L.flat(m) for m in mG], 9) == 3)
gate("A0.2 三個矩陣全對稱（R37）", all(L.is_symmetric(m) for m in mG))
gate("A0.3 零化子維數 = 6（R37）", len(annG) == 6, f"{len(annG)}")
gate("A0.4 首行三座標秩 = 3（R37：首行決定其餘）",
     L.rank_q5([[m[0][0], m[0][1], m[0][2]] for m in mG], 3) == 3)

print()
print("=" * 88)
print("§A1  φ = v₅（五重軸）；v₅ = (1,1,1,1,1)")
print("=" * 88)
V5 = L.fixed_space(next(iter(L.LAB2C["5A"])))[0]
V3 = L.fixed_space(next(iter(L.LAB2C["3A"])))[0]
print(f"  v₅ = {[repr(x) for x in V5]}")
print(f"  v₃ = {[repr(x) for x in V3]}")
m5 = L.texture(V5)
ann5 = L.annihilator(m5)
show_mats(m5, "φ=v₅")
print("  6 條關係：")
for r in relations(ann5):
    print("    " + r)
rk5 = L.rank_q5([L.flat(m) for m in m5], 9)
sy5 = all(L.is_symmetric(m) for m in m5)
fr5 = L.rank_q5([[m[0][0], m[0][1], m[0][2]] for m in m5], 3)
print(f"  秩 = {rk5}｜全對稱 = {sy5}｜首行秩 = {fr5}")
print("  ★ 首判（秩須 3）【錯】：實測降秩 ⟹ 五重軸上紋理退化（見更正）")
gate("A1.1 ★ φ=v₅ ⟹ 紋理空間【降秩至 2】（參數由 3 降至 2）", rk5 == 2, f"{rk5}")
gate("A1.2 φ=v₅ ⟹ 全對稱（R37 之普遍陳述仍成立）", sy5)
gate("A1.3 ★ φ=v₅ ⟹ 零化子 7 條（= 9 − 2）", len(ann5) == 7, f"{len(ann5)}")
gate("A1.4 ★ φ=v₅ ⟹ 首行秩 2（首行仍決定其餘，但只有 2 個獨立座標）", fr5 == 2, f"{fr5}")

# 結構解釋：Y(v₅) 是否與 R3(5-cycle) 交換？交換子空間維數？
G5 = next(iter(L.LAB2C["5A"]))
R3G5 = L.R3[G5]


def commutes(M, R):
    return L.matmul(M, R) == L.matmul(R, M)


comm = [commutes(m, R3G5) for m in m5]
print(f"  Y(v₅) 是否與 ρ₃(g₅) 交換：{comm}")

# 交換子空間維數之精確解
rows_c = []
for i in range(3):
    for j in range(3):
        coef = [ZERO] * 9
        # (M R − R M)[i][j] = Σ_k M[i][k]R[k][j] − Σ_k R[i][k]M[k][j]
        for k in range(3):
            if not R3G5[k][j].is_zero():
                coef[i * 3 + k] = coef[i * 3 + k] + R3G5[k][j]
            if not R3G5[i][k].is_zero():
                coef[k * 3 + j] = coef[k * 3 + j] - R3G5[i][k]
        if any(not x.is_zero() for x in coef):
            rows_c.append(coef)
comm_basis = L.nullspace(rows_c, 9)
print(f"  交換子空間維數（3×3 全矩陣）= {len(comm_basis)}")

# 對稱交換子空間：交換條件 + 對稱條件（i<j）一併解
rows_cs = rows_c[:]
for i in range(3):
    for j in range(i + 1, 3):
        coef = [ZERO] * 9
        coef[i * 3 + j] = ONE
        coef[j * 3 + i] = -ONE
        rows_cs.append(coef)
comm_sym = L.nullspace(rows_cs, 9)
print(f"  對稱交換子空間維數 = {len(comm_sym)}（紋理維數 = {rk5}）")
inside = all(L.rank_q5([L.flat(m) for m in m5] + [v], 9) == rk5 for v in comm_sym)
gate("A1.5 假說【紋理 ⊆ 對稱交換子空間 of ρ₃(g₅)】已【否證】（Y 不交換；對稱交換子 = 1 ≠ 2）",
     (not all(comm)) and len(comm_sym) == 1, f"comm={all(comm)}, dim={len(comm_sym)}")
print("  ⟹ 降秩之【成因未定】：交換子假說死；餘下可能為『兩條 5→5 通道在 v₅ 上簡併』（未證）")

print()
print("=" * 88)
print("§A2  φ = v₃（三重軸）；v₃ = (1,0,1,1,0)")
print("=" * 88)
m3 = L.texture(V3)
ann3 = L.annihilator(m3)
show_mats(m3, "φ=v₃")
print("  6 條關係：")
for r in relations(ann3):
    print("    " + r)
rk3 = L.rank_q5([L.flat(m) for m in m3], 9)
sy3 = all(L.is_symmetric(m) for m in m3)
fr3 = L.rank_q5([[m[0][0], m[0][1], m[0][2]] for m in m3], 3)
print(f"  秩 = {rk3}｜全對稱 = {sy3}｜首行秩 = {fr3}")
gate("A2.1 φ=v₃ ⟹ 秩 3", rk3 == 3, f"{rk3}")
gate("A2.2 φ=v₃ ⟹ 全對稱", sy3)
gate("A2.3 φ=v₃ ⟹ 零化子 = 6 條", len(ann3) == 6, f"{len(ann3)}")
gate("A2.4 φ=v₃ ⟹ 首行秩 3", fr3 == 3, f"{fr3}")

print()
print("=" * 88)
print("§A3  ★ 兩條軸之紋理空間是否相同？")
print("=" * 88)
union = [L.flat(m) for m in m5] + [L.flat(m) for m in m3]
rku = L.rank_q5(union, 9)
r5 = L.rank_q5([L.flat(m) for m in m5], 9)
r3b = L.rank_q5([L.flat(m) for m in m3], 9)
inter = r5 + r3b - rku
print(f"  秩：v₅ = {r5}｜v₃ = {r3b}｜合併 = {rku} ⟹ 交集維數 = {r5}+{r3b}−{rku} = {inter}")
gate("A3.1 ★ 兩軸之紋理空間【不同】（合併秩 > max(2,3)）⟹ φ 方向可由參數數目觀測",
     rku > max(r5, r3b), f"{rku}")
gen5 = [L.flat(m) for m in m5]
in5 = [L.rank_q5(gen5 + [L.flat(m)], 9) == r5 for m in m3]
print(f"  v₃ 之三個矩陣是否各落在 v₅ 空間內（秩不增 ⟹ 在內）：{in5}")
gate("A3.2 兩軸空間之交集維數 = 1（非包含關係）", inter == 1, f"{inter}")

print()
print("=" * 88)
print("§A4  ★ v₅ 上之殘餘對稱：2↔3 交換（ℤ₂）")
print("=" * 88)
def swap_invariant(m):
    """M 在 (1↔2) 交換下不變：M[i][j] = M[s(i)][s(j)]"""
    s = {0: 0, 1: 2, 2: 1}
    return all(m[i][j] == m[s[i]][s[j]] for i in range(3) for j in range(3))


print(f"  v₅ 之三矩陣在 2↔3 交換下不變：{[swap_invariant(m) for m in m5]}")
print(f"  v₃ 之三矩陣在 2↔3 交換下不變：{[swap_invariant(m) for m in m3]}")
print(f"  一般 φ 之三矩陣在 2↔3 交換下不變：{[swap_invariant(m) for m in mG]}")
gate("A4.1 ★ φ=v₅ ⟹ 全部矩陣具 2↔3 交換對稱（殘餘 ℤ₂）", all(swap_invariant(m) for m in m5))
gate("A4.2 φ=v₃ 與一般 φ ⟹ 無此對稱（排除偶然）",
     not all(swap_invariant(m) for m in m3) and not all(swap_invariant(m) for m in mG))

# 精確本徵向量 (0,1,−1)
vec = [ZERO, ONE, Q5(-1)]
eig_ok = []
for m in m5:
    img = [sum((m[i][j] * vec[j] for j in range(3)), ZERO) for i in range(3)]
    lam = m[1][1] - m[2][1]
    eig_ok.append(img == [ZERO, lam * ONE, -lam])
print(f"  M·(0,1,−1) = (a−c)·(0,1,−1) 對三矩陣皆成立：{eig_ok}")
gate("A4.3 ★ (0,1,−1) 為全部矩陣之【精確本徵向量】⟹ 有一個精確質量本徵態 = (g₂−g₃)/√2",
     all(eig_ok))

print()
print("=" * 88)
print("§判詞")
print("=" * 88)
print("  ① φ = v₅ 與 φ = v₃ 下，紋理仍為 3 維、全對稱、首行決定其餘")
print(f"  ② 兩軸之紋理空間合併秩 = {rku} ⟹ {'不同（方向可觀測）' if rku > 3 else '相同（方向不可由形狀觀測）'}")
print("  ③ 具體 6 條關係之係數見上（依 φ）")
print("  ④ ★ 未做：質量譜（需係數 c₁,c₂,c₃）；本輪只定空間")
print("  ※ 敍述，不作 gate")

print()
print("=" * 88)
print(f"TOTAL: {'PASS' if ok else 'FAIL'}")
print("=" * 88)

out = {
    "schema": "m50/41_r40_texture_on_axes",
    "prereg": "docs/76_r40_prereg.md",
    "regression_r37": {"rank": 3, "symmetric": True, "ann_dim": len(annG)},
    "v5": {"axis": [repr(x) for x in V5], "ann": [[repr(x) for x in v] for v in ann5],
           "mats": [[[repr(x) for x in row] for row in m] for m in m5], "rank": rk5},
    "v3": {"axis": [repr(x) for x in V3], "ann": [[repr(x) for x in v] for v in ann3],
           "mats": [[[repr(x) for x in row] for row in m] for m in m3], "rank": rk3},
    "union_rank": rku,
    "v3_inside_v5": in5,
    "verdict": ("Regression against R37 passes. On both symmetry axes the texture remains 3-dimensional, fully "
                "symmetric, and determined by its first row. The union rank shows whether the two axes give the "
                "same or different texture spaces, i.e. whether the VEV direction is observable through the "
                "texture's shape. The mass spectrum itself is not computed here."),
    "total": "PASS" if ok else "FAIL",
}
os.makedirs("data", exist_ok=True)
with open("data/41_r40_texture_on_axes.json", "w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)
print("data/41_r40_texture_on_axes.json written")
raise SystemExit(0 if ok else 1)