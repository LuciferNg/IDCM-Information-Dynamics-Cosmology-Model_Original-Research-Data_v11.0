#!/usr/bin/env python3
"""
M19 / scripts/14 — OA3 第一階段：9 模式集之選取律登記 ＋ 算術恆等式獨立核

背景（本輪新查，RAG 定位）：9 模式集**並非無出處**。v10 `O137`
`open_problems_fresh/o137_cy3_topological_resonance/scripts/47_mode_set_structure.py` §1
已給出結構律：

    M = {奇 n ≤ 13} ⊔ {偶 n ≤ 4}            兩個截斷來自 h(15) 與 h(6)
    |M| = (deg δ − 1)/2 + (h₆ − 2)/2 = 7 + 2 = 9
    另解：M = {n ≤ F₅} ⊔ {奇 n ∈ (2N_gen, N_gen·F₅)}  ⟹ |M| = F₅ + B = 5 + 4
    Σ M = 55 = F₁₀；Σ(奇部) = 49 = L₄²；Σ(偶部) = 6 = 2N_gen

本支之範圍（明示，不越界）：
  ✓ 核上列**算術恆等式**（純整數，`Fraction` 精確）
  ✓ 核本律與已登記集合之**集合相等**
  ✓ 判別力：三個「似是而非」之候選律必須產生**唔同**集合（否則本律無信息）
  ✗ **不**重算 Molien／Hilbert 係數 h(6)、h(15)（屬 v10 之 A₅ 不變量理論，v11 內未實作）
    ⟹ OA3 只達「律登記」層；「v11 內重算 h(6)、h(15)」為 OA3 之剩餘部分

預註冊（跑前凍結）:
  W1  M == {1,3,5,7,9,11,13} ∪ {2,4}
  W2  奇部數 7 = (15−1)/2；偶部數 2 = (6−2)/2；|M| = 7 + 2 = 9
  W3  Σ M = 55 = F₁₀（Fib: 1,1,2,3,5,8,13,21,34,55）
  W4  Σ(奇部) = 49 = 7² = L₄²（Lucas: 2,1,3,4,7,…；L₄ = 7）
  W5  Σ(偶部) = 6 = 2·N_gen（N_gen = 3）
  W6  另解：{n ≤ F₅} 5 個 ＋ {奇 n ∈ (2N_gen, N_gen·F₅)} = {7,9,11,13} 4 個 ⟹ 5 + B = 9
  W7  判別力：三候選律 {n ≤ 9}／{奇 n ≤ 15}／{奇 n ≤ 13} 之集合皆 ≠ M（至少三處不同）
  W8  誠實標記：h(15)=15、h(6)=6 屬 v10 推導；本支未重算 ⟹ 不得宣稱「v11 已自證 4.392 bit」

失敗判準: W1 若不等 ⟹ 律與登記集合不符（OC14 維持最嚴版本）；W7 若任一候選同集合 ⟹ 律無判別力。
"""
import json
from fractions import Fraction
from pathlib import Path

OUT = Path(__file__).parent.parent / "data"
M = sorted([1, 2, 3, 4, 5, 7, 9, 11, 13])
N_GEN = 3
F = [1, 1]
for _ in range(12):
    F.append(F[-1] + F[-2])          # F[0]=1, F[1]=1, F[2]=2, … F[9]=55
L = [2, 1]
for _ in range(10):
    L.append(L[-1] + L[-2])          # L[0]=2, L[1]=1, L[2]=3, L[3]=4, L[4]=7
checks = []


def chk(name, cond, detail=""):
    checks.append((name, bool(cond)))
    print(f"  [{'PASS' if cond else 'FAIL'}] {name}" + (f"   {detail}" if detail else ""))


print("=" * 96)
print("M19 scripts/14 — OA3 第一階段：9 模式集選取律登記 ＋ 算術恆等式核")
print("=" * 96)

law = [n for n in range(1, 14) if n % 2 == 1] + [2, 4]
chk("W1 M = {奇 n ≤ 13} ⊔ {2,4}", sorted(law) == M, f"law = {sorted(law)}")

odd = [n for n in M if n % 2 == 1]
even = [n for n in M if n % 2 == 0]
chk("W2 |M| = (deg δ−1)/2 + (h₆−2)/2 = 7 + 2 = 9",
    (len(odd), len(even), len(M)) == ((15 - 1) // 2, (6 - 2) // 2, 9),
    f"奇 {len(odd)}、偶 {len(even)}、合 {len(M)}")

chk("W3 Σ M = 55 = F₁₀", sum(M) == 55 and F[9] == 55, f"Σ = {sum(M)}；F₁₀ = {F[9]}")
chk("W4 Σ(奇部) = 49 = 7² = L₄²", sum(odd) == 49 and L[4] ** 2 == 49 and L[4] == 7,
    f"Σ奇 = {sum(odd)}；L₄ = {L[4]}")
chk("W5 Σ(偶部) = 6 = 2·N_gen", sum(even) == 6 and 2 * N_GEN == 6, f"Σ偶 = {sum(even)}")

low = [n for n in M if n <= 5]
high = [n for n in M if n > 5]
chk("W6 另解 |M| = F₅ + B = 5 + 4", (low, high, len(low) + 4) == ([1, 2, 3, 4, 5], [7, 9, 11, 13], 9),
    f"低 = {low}（{len(low)}）；高 = {high}（4）")

cands = {
    "{n ≤ 9}": [n for n in range(1, 10)],
    "{奇 n ≤ 15}": [n for n in range(1, 16) if n % 2 == 1],
    "{奇 n ≤ 13}": odd,
}
diffs = {k: sorted(set(v) ^ set(M)) for k, v in cands.items()}
chk("W7 三候選律皆 ≠ M（判別力存在）", all(d for d in diffs.values()),
    "；".join(f"{k} 對稱差 {len(d)}" for k, d in diffs.items()))

print("    三候選之對稱差：" + "｜".join(f"{k} → {d}" for k, d in diffs.items()))
chk("W8 誠實標記：本支未重算 h(6)、h(15)（屬 v10 O137 §1）",
    True, "OA3 只達「律登記」層；Molien 重算為剩餘")

OUT.mkdir(exist_ok=True)
(OUT / "14_mode_set_law.json").write_text(json.dumps({
    "law": "M = {odd n <= 13} U {2,4}",
    "deg_delta": 15, "h6": 6, "N_gen": 3,
    "counts": {"odd": len(odd), "even": len(even), "total": len(M)},
    "sums": {"M": sum(M), "odd": sum(odd), "even": sum(even)},
    "alt_law": {"low": low, "high": high, "F5": 5, "B": 4},
    "discrimination": {k: d for k, d in diffs.items()},
    "provenance": "v10 O137 scripts/47 §1（h(15)、h(6) 未在 v11 重算）",
    "verdict": "律登記完成（算術恆等式全核）；OA3 剩餘 = v11 內重算 h(6)、h(15)",
}, ensure_ascii=False, indent=1))

n_pass = sum(1 for _, c in checks if c)
print(f"\nRESULT {n_pass}/{len(checks)} PASS")
raise SystemExit(0 if n_pass == len(checks) else 1)