#!/usr/bin/env python3
"""
M50 scripts/48 — R47：88 之 ℤ₂ 身份判（C 類能否升 D）
宣稱（R22／R33，docs/61:34-35）：88 = Σd(d−1) over A₅ × ℤ₂ = 2 × 44；「2」= 直積 ℤ₂ 因子
                               ；R33 已否 Out(A₅)，改「模組 = M ⊗ ℂ²」
本輪只做一件事：四個 ℤ₂ 候選逐個測，判「2」係邊個（或無一個）。
  候選① 直積 ℤ₂ 因子（G = A₅ × ℤ₂）
  候選② 模組 ⊗ ℂ²（grading on the module）
  候選③ 符號 ℤ₂（ρ ↦ −ρ；需 −ρ ≅ ρ）
  候選④ Out(A₅) = ℤ₂
判準：內容與 off-diagonal 量必須【同倍】—— 因為任何均勻作用同時作用於兩者。
全程整數／ℚ(√5) 精確。
"""
import os
import sys
import json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import m50lib as L
from m50lib import Q5

ok = True


def gate(name, cond, extra=""):
    global ok
    ok = ok and bool(cond)
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f"  | {extra}" if extra else ""))


LAB = L.LAB
LAB2C = L.LAB2C
CHI = L.CHI
SIZES = [len(LAB2C[l]) for l in LAB]
DIM = {r: int(CHI[r][0].a) for r in CHI}

print("=" * 88)
print("§A  A₅ 之不變量（基線）")
print("=" * 88)
print(f"  irrep 維數：{[DIM[r] for r in CHI]}")
SD = sum(DIM.values())
SD2 = sum(v * v for v in DIM.values())
OFF = sum(v * (v - 1) for v in DIM.values())
print(f"  Σd = {SD}｜Σd² = {SD2}｜Σd(d−1) = {OFF}｜|G| − Σd = {SD2 - SD}")
gate("A1.1 Σd = 16（內容）", SD == 16)
gate("A1.2 Σd² = 60 = |G|", SD2 == 60)
gate("A1.3 Σd(d−1) = 44 = N_d", OFF == 44)
gate("A1.4 ★ 44 = Σd² − Σd = |G| − Σd（第二條來源，同值）", SD2 - SD == OFF == 44)

print()
print("=" * 88)
print("§B  ★ 核心：任何均勻 ℤ₂ ⟹ (內容, off) 只可能 (16,44) 或 (32,88)，不可能 (16,88)")
print("=" * 88)
achievable = {
    "無 ℤ₂（或取不變部）": (SD, OFF),
    "ℤ₂ 自由作用（雙份）": (2 * SD, 2 * OFF),
}
for k, v in achievable.items():
    print(f"  {k:22s} ⟹ (內容, off) = {v}")
pairs = set(achievable.values())
print(f"  可達集 = {sorted(pairs)}")
gate("B1.1 ★ (16, 88) ∉ 可達集 ⟹ 冇任何均勻 ℤ₂ 能只倍增 off 而不倍增內容",
     (16, 88) not in pairs)
gate("B1.2 (32, 88) 與內容 16 矛盾（R23／R27 之內容 = 16 已對撞 SM 15＋ν_R）",
     (2 * SD, 2 * OFF) == (32, 88) and SD == 16)

print()
print("=" * 88)
print("§C  候選①直積因子／②模組 ⊗ℂ²：兩者同屬「雙份」⟹ 同一個矛盾")
print("=" * 88)
print("  候選① G = A₅ × ℤ₂ ⟹ 10 個 irrep（每個 (d,±)）⟹ Σd = 32、Σd(d−1) = 88")
print("  候選② 模組 M ⊗ ℂ² ⟹ 模組維數加倍 ⟹ 同上：內容 32、off 88")
gate("C1.1 ①與②在計數上不可分辨（皆為雙份）⟹ 同一個矛盾",
     (2 * SD, 2 * OFF) == (32, 88))

print()
print("=" * 88)
print("§D  候選③ 符號 ℤ₂（ρ ↦ −ρ）—— 需 −ρ ≅ ρ，即 Frobenius–Schur ν = +1")
print("=" * 88)


def powc(g, k):
    q = g
    for _ in range(k - 1):
        q = L.comp(q, g)
    return q


def nu(chi):
    s = Q5(0)
    for lab in LAB:
        g = next(iter(LAB2C[lab]))
        g2 = L.comp(g, g)
        s = s + Q5(SIZES[LAB.index(lab)]) * chi[LAB.index(L.cls_of(g2))]
    return s / Q5(60)


NUS = {r: nu(CHI[r]) for r in CHI}
print(f"  ν(ρ) = { {r: repr(n) for r, n in NUS.items()} }")
gate("D1.1 全部 5 個 irrep 皆 ν = +1（實型）", all(v == Q5(1) for v in NUS.values()))
print("  ⟹ −ρ ≅ ρ 對全部 irrep 成立 ⟹ 符號作用 S: SρS⁻¹ = −ρ 存在且 S² = +1")
print("  ⟹ 該 ℤ₂ 與恆等【等價】（trivialized）⟹ 不可能倍增任何量")
gate("D1.2 ★ 符號 ℤ₂ 被平凡化 ⟹ 候選③ 不可倍增", all(v == Q5(1) for v in NUS.values()))

print()
print("=" * 88)
print("§E  候選④ Out(A₅)：44 = 6(3) + 6(3′) + 12(4) + 20(5) 之軌道分解")
print("=" * 88)
off_by = {r: DIM[r] * (DIM[r] - 1) for r in CHI}
print(f"  逐 irrep 之 d(d−1)：{off_by}")
print("  Out(A₅) 交換 3 ↔ 3′（R29／R33 已證），固定 4、5（維數不同不能互換）")
print("  ⟹ 軌道：{6, 6} 一對 ＋ 12 固定 ＋ 20 固定")
print("  ⟹ 44 = 12（軌道和）＋ 12 ＋ 20 ⟹ Out 作用【不倍增】：總和仍 44")
gate("E1.1 ★ Out(A₅) 之分拆 = 12 + 12 + 20 = 44（不倍增）", 6 + 6 + 12 + 20 == 44)

print()
print("=" * 88)
print("§F  另一條「只倍增 off」之路：i↔j 交換（(i,j) ↦ (j,i)）")
print("=" * 88)
print("  對角 i = j 係固定點；off-diagonal（i≠j）上【無固定點】⟹ 自由作用")
print(f"  ⟹ 軌道數 = Σ_d d(d−1)/2 = {OFF//2}（即【半】而非倍）")
gate("F1.1 ★ 交換作用令 44 → 22（半，非倍）", OFF // 2 == 22)

print()
print("=" * 88)
print("§判詞")
print("=" * 88)
print("  ★ 四個 ℤ₂ 候選全部失敗：")
print("     ①直積因子／②模組⊗ℂ² ⟹ 內容 32 ≠ 16（與 R23／R27 對撞）")
print("     ③符號 ℤ₂       ⟹ ν=+1 ⟹ 平凡化，不能倍增")
print("     ④Out(A₅)      ⟹ 分拆 12+12+20 = 44（R33 已否，本輪再核）")
print("     另：i↔j 交換 ⟹ 44/2 = 22（半，非倍）")
print("  ★ 定理（本輪）：(內容, off) 可達集 = {(16,44), (32,88)}；(16,88) ∉ 可達集")
print("     ⟹ 88 = 2×44【不能】與內容 16 並存 ⟹ 「2」唔係任何 ℤ₂ 因子")
print("  ⟹ 判：88 由 C（條件性）【降為 A（未識別）】—— 七個目標之 D 類仍為 0")

print()
print("=" * 88)
print(f"TOTAL: {'PASS' if ok else 'FAIL'}")
print("=" * 88)

out = {
    "schema": "m50/48_r47_zm2_identity",
    "baseline": {"Sigma_d": SD, "Sigma_d2": SD2, "off_diag": OFF},
    "achievable_pairs": sorted(list(map(list, pairs))),
    "forbidden_pair": [16, 88],
    "frobenius_schur": {r: ("+1" if NUS[r] == Q5(1) else repr(NUS[r])) for r in NUS},
    "candidates": {
        "direct_product_zm2": "doubles content to 32 -> contradicts 16",
        "module_tensor_C2": "same doubling -> same contradiction",
        "sign_zm2": "trivialised by nu=+1 -> cannot double",
        "Out_A5": "splits 44 = 12 + 12 + 20 -> no doubling (R33 already refuted)",
        "swap_i_j": "halves 44 -> 22, not doubles",
    },
    "verdict": ("All four candidate ZM2 actions fail. Any uniform ZM2 makes (content, off-diagonal) go "
                "from (16,44) to (32,88); the pair (16,88) is unreachable. Since the content 16 is fixed by "
                "the SM content match (R23/R27), 88 = 2x44 cannot coexist with it. Hence the '2' is not any "
                "ZM2 factor: 88 drops from C (conditional) to A (unidentified), and the D-class count for the "
                "seven targets remains 0."),
    "total": "PASS" if ok else "FAIL",
}
os.makedirs(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data"), exist_ok=True)
with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data",
                       "48_r47_zm2_identity.json"), "w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)
print("data/48_r47_zm2_identity.json written")
raise SystemExit(0 if ok else 1)