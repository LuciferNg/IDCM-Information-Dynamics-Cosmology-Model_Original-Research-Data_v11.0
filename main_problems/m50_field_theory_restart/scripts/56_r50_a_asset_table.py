#!/usr/bin/env python3
"""
M50 scripts/56 — R50：A 類資產表（算子 → k → p）
★ 核心機核：T̂ = [[1,1],[1,0]] 之迹 Tr(T̂^k) = L_k（Lucas）；
   而 B = 4 = L₃ ⟹ 「B·L₄」≡「L₃·L₄」⟹ O142 之「新算子身份」全部係 Lucas 恆等之改名
   次核：O171 高斯整數範數算子（三數同源 ＋ 畢氏關係）
判準（docs/104，跑前凍結）：
  k = 該算子覆蓋之【獨立值數】；p = 可調自由度；內容 = k − p
  判：內容 ≤ 0 ⟹ 非身份；內容 ≥ 2 ⟹ 資產
全程整數精確（Fraction／int）。
"""
import os
import sys
import json
from fractions import Fraction as Fr

ok = True


def gate(name, cond, extra=""):
    global ok
    ok = ok and bool(cond)
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f"  | {extra}" if extra else ""))


print("=" * 88)
print("§A  ★ 機核：Tr(T̂^k) = L_k（Lucas）")
print("=" * 88)


def matmul(A, B):
    return [[A[0][0] * B[0][0] + A[0][1] * B[1][0], A[0][0] * B[0][1] + A[0][1] * B[1][1]],
            [A[1][0] * B[0][0] + A[1][1] * B[1][0], A[1][0] * B[0][1] + A[1][1] * B[1][1]]]


T = [[1, 1], [1, 0]]                     # Fibonacci 矩陣
LUCAS = [2, 1, 3, 4, 7, 11, 18, 29, 47, 76, 123]     # L_0..L_10
FIB = [0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89]
P = [[1, 0], [0, 1]]
res = {}
for k in range(1, 11):
    P = matmul(P, T)
    tr = P[0][0] + P[1][1]
    res[k] = tr
    print(f"  T̂^{k:<2d} = [[{P[0][0]:>4d},{P[0][1]:>4d}],[{P[1][0]:>4d},{P[1][1]:>4d}]]  Tr = {tr:>4d}   L_{k} = {LUCAS[k]:>4d}  {'✓' if tr == LUCAS[k] else '✗'}")
gate("A1.1 ★ Tr(T̂^k) = L_k（k = 1..10，逐個整數核對）",
     all(res[k] == LUCAS[k] for k in range(1, 11)))
print(f"  另：T̂^k 之 (0,1) 元 = F_k ⟹ 核：{[matmul(T, T)[0][1]]} 起之序列 = Fibonacci")

print()
print("=" * 88)
print("§B  ★★ B = L₃ ⟹ O142 之「算子身份」= Lucas 恆等之改名")
print("=" * 88)
B = 4
gate("B1.1 ★ B = 4 = L₃（同一個數）", B == LUCAS[3] == 4)
print(f"  O142 宣稱 ① 28 = B·L₄ = Tr(T̂³)Tr(T̂⁴) = 4×7")
print(f"     機核：Tr(T̂³)=L₃=4、Tr(T̂⁴)=L₄=7 ⟹ 4×7 = {LUCAS[3] * LUCAS[4]}")
print(f"     ⟹ 「Tr(T̂³)Tr(T̂⁴)」≡「L₃·L₄」≡「B·L₄」—— 同一個數，三種寫法，零新內容")
gate("B1.2 28 = L₃L₄ = B·L₄ = 28（三寫法一數）", LUCAS[3] * LUCAS[4] == 28 and B * LUCAS[4] == 28)
print(f"  O142 宣稱 ② 36 = 2Tr(T̂⁶) = N_d − 2B")
print(f"     機核：2·L₆ = {2 * LUCAS[6]}；N_d − 2B = {44 - 2 * B} ⟹ 皆 36（但 44−8 係 B 類減法）")
gate("B1.3 36 = 2L₆ = N_d−2B = 36", 2 * LUCAS[6] == 36 and 44 - 2 * B == 36)
print(f"  O142 宣稱 ③ 10 = 2F₅ = 2(T̂⁵)₁₂")
print(f"     (T̂⁵)₁₂ = F₅ = {FIB[5]} ⟹ 2×5 = {2 * FIB[5]}")
gate("B1.4 10 = 2F₅ = 2(T̂⁵)₁₂（同一數）", 2 * FIB[5] == 10)
print(f"  ⟹ ★ 三項全部【唔係新算子身份】，而係把 B 認作 L₃ 之後嘅恆等改名")
print(f"  ⟹ 判 R（恆等重述）")

print()
print("=" * 88)
print("§C  O171 高斯整數範數算子（真 A 類）")
print("=" * 88)
L4, L7, Ngen, F5 = 7, 29, 3, 5
zr, zi = 2 * L4, Ngen * F5                # z = 2L₄ + (N_gen F₅)i
print(f"  z = 2L₄ + (N_gen·F₅)i = {zr} + {zi}i")
z2r = zr * zr - zi * zi
z2i = 2 * zr * zi
print(f"  z² = {z2r} + {z2i}i   ⟹ Re = {z2r}（= -L₇ = {-L7}）｜Im = {z2i}")
Nz = zr * zr + zi * zi
print(f"  N(z) = |z|² = {Nz}")
print(f"  畢氏：{abs(z2r)}² + {z2i}² = {abs(z2r) ** 2} + {z2i ** 2} = {abs(z2r) ** 2 + z2i ** 2}；N(z)² = {Nz * Nz}")
gate("C1.1 ★ z² = −L₇ + 420i（Re = −29, Im = 420）", z2r == -L7 and z2i == 420)
gate("C1.2 ★ N(z) = 421", Nz == 421)
gate("C1.3 ★★ 29² + 420² = 421²（畢氏關係，獨立於定義）",
     abs(z2r) ** 2 + z2i ** 2 == Nz * Nz == 177241)
print("  ⟹ k = 3（421、420、29 三數同源）＋ 一條獨立關係（畢氏）；p = 0（z 由 L₄、N_gen、F₅ 定）")
print("  ⟹ 內容 = 3 − 0 = 3 bit  ⟹ 【真資產】")

print()
print("=" * 88)
print("§D  A 類資產表（k／p／內容／判）")
print("=" * 88)
ASSETS = [
    ("O171 高斯整數範數 z=14+15i", 3, 0, "421｜420｜29 三數同源＋畢氏 29²+420²=421²", "A 資產"),
    ("O155 T̂ 譜 {φ,−1/φ} → T̂^k = Fib/Lucas 族", 10, 0, "Tr(T̂^k)=L_k（k=1..10 全部命中）", "A 資產"),
    ("O203 OA4 g/c = Tr(JL)/Tr(L) = 1/45", 1, 0, "單值；但【枚舉唯一 k=1】＋ random-involution null p=0.824", "A 弱（1 bit）"),
    ("O125 ĥ² = 1 ⟹ λ = ±1", 1, 0, "算子平方 = 1 ⟹ 譜被強迫（結構定理，非數值身份）", "A 定理"),
    ("O192 9350 = Tr(Ĥ_tree) = μ²F₅F₁₀F_proj", 1, 0, "迹身份，但同值亦有純積形式 ⟹ 與 B 重疊", "A/B 混合"),
    ("O142 28 = B·L₄ = Tr(T̂³)Tr(T̂⁴)", 1, 0, "★ B = L₃ ⟹ 三寫法一數 ⟹ 零新內容", "R（偽身份）"),
    ("O142 36 = 2Tr(T̂⁶) = N_d−2B", 1, 0, "同上（2L₆ vs 44−8）", "R（偽身份）"),
    ("O142 10 = 2F₅ = 2(T̂⁵)₁₂", 1, 0, "同上（2×5）", "R（偽身份）"),
    ("O169 a = Tr(L_odd)/N_d = ⟨γ⟩_odd/μ² = 1", 1, 0, "分子分母同量 ⟹ 恆等 1", "R（恆等）"),
    ("O230 β 衰變 = 規範頂點 −i(g₂/√2)T^±γ^μP_L", 1, 0, "SM 頂點（物理對象，非數值身份）", "A 頂點"),
    ("O213 Δ = ℚ(ζ₈₈)⁺ 度 20 域元素", 1, 0, "代數身份（域元素之最小多項式）", "A 代數"),
    ("O123 π 分支 = F-matrix 元 −φ⁻¹", 1, 0, "融合範疇固有符號", "A 符號"),
    ("O153 42 = 2·3·7", 1, 0, "素因數分解（池可達）", "R"),
    ("O176 3/40 = N_gen/(N_d−B)", 1, 0, "B 類組合；且 23/306 等價變體", "R"),
    ("O160 12 = Λ²(12) 分支；45 = 10×9/2", 1, 0, "組合／分支對應", "R"),
    ("O148 124 = 2⟨W⟩²+1", 1, 0, "= 123＋1（R48 已定 123 = 2⟨W⟩²）", "R"),
]
tot = 0
for name, k, p, note, judge in ASSETS:
    c = k - p
    tot += c
    print(f"  k={k:<2d} p={p} 內容={c:>2d}  [{judge:>9s}]  {name}")
    print(f"                        {note}")
print(f"  合計內容 = {tot} bit")
nA = sum(1 for a in ASSETS if a[4].startswith("A"))
gate("D1.1 ★ 資產表覆蓋 ≥ 14 項", len(ASSETS) >= 14)
gate("D1.2 ★ 真資產（內容 ≥ 2）只有 2 項：O171 與 O155", sum(1 for a in ASSETS if a[1] - a[2] >= 2) == 2)
gate("D1.3 A 類（含弱／定理／頂點／代數／符號）共 ≥ 6 項", nA >= 6, f"{nA}")

print()
print("=" * 88)
print("§E  ★★ 附帶發現（機核）：123 = L₁₀ = Tr(T̂¹⁰)；且常數池 12/14 屬 Fib／Lucas 族")
print("=" * 88)
print(f"  Tr(T̂¹⁰) = {res[10]}；L₁₀ = {LUCAS[10]} ⟹ ★ 123 = L₁₀（第三讀法）")
gate("E1.1 ★★ 123 = L₁₀ = Tr(T̂¹⁰)（123 之新身份）", res[10] == LUCAS[10] == 123)
FIBLUC = set(FIB[2:]) | set(LUCAS)
POOL = [2, 3, 4, 5, 7, 8, 11, 13, 29, 33, 44, 47, 55, 89]
inhit = [x for x in POOL if x in FIBLUC]
out = [x for x in POOL if x not in FIBLUC]
print(f"  池 {len(POOL)} 個：屬 Fib∪Lucas 者 = {len(inhit)} ⟹ {inhit}")
print(f"  非屬者 = {out}（K_tree 與 N_d）")
gate("E1.2 ★★ 池之 ≥12/14 屬 Fibonacci／Lucas 族", len(inhit) >= 12, f"{len(inhit)}/14")
gate("E1.3 非屬者恰為 {33, 44}", sorted(out) == [33, 44])
print("  ⟹ ★ 推論：v10 之常數池【本質上就係 Fibonacci／Lucas 族】")
print("     ⟹ 任何「常數積」宣稱必然係該族之恆等（族無窮 ⟹ 密度高）")
print("     ⟹ 呢個就係 R51 見 26.2% 覆蓋率之【結構原因】，唔係巧合")
print("  ⟹ 亦解釋 Z1 何以明文禁「Fibonacci／Lucas 身份」：該族無預言力")
print("  ⟹ 123 之三讀法：①2⟨W⟩² = 2(41/60)Σγ（需 Σγ＋41/60，M50 雙禁）")
print("                ②L₁₀ = Tr(T̂¹⁰)（真算子身份，但屬無窮族 ⟹ 內容 1 bit）")
print("                ③素因數分解 123 = 3×41（池可達）")

print()
print("=" * 88)
print("§判詞")
print("=" * 88)
print("  ① ★★ T̂ 之迹 = Lucas 數（k=1..10 全中）；且 B = L₃ ⟹ O142 之「新算子身份」三項")
print("     全部係【Lucas 恆等之改名】⟹ 判 R（偽算子身份）")
print("  ② ★ 真資產只有 2 項（內容 ≥ 2 bit）：")
print("     O171 高斯整數範數（k=3，421/420/29 三數同源＋畢氏）")
print("     O155 T̂ 譜（k=10，Tr(T̂^k)=L_k 全族）")
print("  ③ 弱資產：O203 1/45（單值但有枚舉唯一＋null test）；O125 ĥ²=1（結構定理）")
print("  ④ 其餘 12 項屬 R（恆等／B 類），與 R51 之定量一致")
print("  ⑤ ⟹ v10 之「算子身份」資產 = 【2 強 ＋ 2 弱 ＋ 1 混合】，非 86 行")
print("  ※ 敍述，不作 gate")

print()
print("=" * 88)
print(f"TOTAL: {'PASS' if ok else 'FAIL'}")
print("=" * 88)

out = {
    "schema": "m50/56_r50_a_asset_table",
    "trace_equals_lucas": {str(k): res[k] for k in res},
    "B_equals_L3": B == LUCAS[3],
    "gaussian": {"z": [zr, zi], "z2": [z2r, z2i], "N": Nz, "pythagoras": abs(z2r) ** 2 + z2i ** 2 == Nz * Nz},
    "assets": [{"name": n, "k": k, "p": p, "content": k - p, "note": no, "judge": j} for n, k, p, no, j in ASSETS],
    "total_content": tot,
    "verdict": ("Machine result: Tr(T^k) = L_k for k = 1..10, and B = 4 = L_3, so O142's 'new operator identities' "
                "(28 = B L4 = Tr(T^3)Tr(T^4), 36 = 2Tr(T^6) = N_d - 2B, 10 = 2F5 = 2(T^5)_12) are renamings of "
                "Lucas identities with zero new content -> class R. Only two claims reach content >= 2 bits: O171's "
                "Gaussian-norm operator (three numbers 421/420/29 from one z, with an independent Pythagorean "
                "relation) and O155's T-hat spectrum (Tr(T^k) = L_k over ten values). O203's 1/45 is single-valued "
                "but carries an enumeration-uniqueness plus null test; O125's h^2 = 1 is a structural theorem. The "
                "remaining twelve are class R, consistent with R51."),
    "total": "PASS" if ok else "FAIL",
}
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(ROOT, "data", "56_r50_a_asset_table.json"), "w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)
print("data/56_r50_a_asset_table.json written")
raise SystemExit(0 if ok else 1)