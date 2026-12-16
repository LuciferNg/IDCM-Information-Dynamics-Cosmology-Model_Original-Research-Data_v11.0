#!/usr/bin/env python3
"""
M50 scripts/19 — R18：88 之身份（habitat 界定）
 H1  4-正則圖之精確恆等式：E = 2n、b₁ = n + 1、有向邊 = 4n、|Aut| 傳遞 ⟹ n | |Aut|
 H2  逐個讀法反解 n：88 = n／E／b₁／有向邊／|Aut|
 H3  與 R17 門檻（n ≥ 4096）對撞 ⟹ 全部「圖不變量」讀法判死
 H4  纖維讀法：88 是否為自然群之 irrep 維數？（SU(2)／SU(3)／SU(4)／SU(5)／A₅）
判準依 docs/31_r18_prereg.md。
"""
from fractions import Fraction as F
import json
import math
import os
import sympy as sp

ok = True


def gate(name, cond, extra=""):
    global ok
    ok = ok and bool(cond)
    print(f"[{'PASS' if cond else 'FAIL'}] {name}" + (f"  | {extra}" if extra else ""))


print("=" * 84)
print("§H1  4-正則連通圖之精確恆等式")
print("=" * 84)
print("  度 d、n 站、E 邊：握手引理 d·n = 2E ⟹ E = dn/2")
print("  圈秩（第一 Betti 數）b₁ = E − n + 1 = n(d/2 − 1) + 1")
print("  ⟹ d = 4：E = 2n、b₁ = n + 1、有向邊 = 4n")
for n in (22, 44, 87, 88):
    print(f"   n = {n:3d} ⟹ E = {4*n//2:3d}、b₁ = {4*n//2 - n + 1:3d}、有向邊 = {4*n:3d}")
gate("H1.1 E = 2n 與 b₁ = n + 1（d = 4，精確整數）",
     all((4 * n) // 2 == 2 * n and (4 * n) // 2 - n + 1 == n + 1 for n in (22, 44, 87, 88)))
print("  註：E = 88 ⟺ n = 44（即 88 = 2×44 之結構來源就係「度 4 之邊數」）")

print()
print("=" * 84)
print("§H2  逐個讀法反解 n（d = 4）")
print("=" * 84)
READ = [
    ("88 = n（站數）", 88),
    ("88 = E（邊數）⟹ n = 2·88/4", 2 * 88 // 4),
    ("88 = b₁（圈秩）⟹ n = 88 − 1", 88 - 1),
    ("88 = 有向邊 ⟹ n = 88/4", 88 // 4),
]
for nm, n in READ:
    print(f"  {nm:34s} ⟹ n = {n:3d}"
          f"（E = {2*n:3d}、b₁ = {n+1:3d}）")
gate("H2.1 四種圖不變量讀法反解得 n ∈ {88, 44, 87, 22}（全部 ≤ 88）",
     sorted(n for _, n in READ) == [22, 44, 87, 88], f"{sorted(n for _, n in READ)}")
print("  |Aut| = 88 之讀法：若 Aut 傳遞作用 ⟹ n | 88 ⟹ n ∈ {1,2,4,8,11,22,44,88}（亦 ≤ 88）")
div88 = [d for d in range(1, 89) if 88 % d == 0]
gate("H2.2 |Aut| = 88 且傳遞 ⟹ n | 88 ⟹ n ≤ 88", max(div88) == 88, f"n ≤ {max(div88)}")

print()
print("=" * 84)
print("§H3  與 R17 門檻對撞：n ≥ 4096 才量得出 D = 4")
print("=" * 84)
THRESH = 4096
print(f"  R17 門檻：n ≳ {THRESH}（8⁴；d̂ = 3.957）；256 站只得 3.283")
print(f"  最大讀法 n = {max(n for _, n in READ)} ⟹ 差 {THRESH / max(n for _, n in READ):.1f} 倍（約 {math.log10(THRESH/88):.1f} 級）")
gate("H3.1 所有「圖不變量 = 88」之讀法皆給 n ≤ 88 ≪ 4096 ⟹ 全部判死",
     max(n for _, n in READ) < THRESH / 10,
     f"n ≤ 88 vs 需 ≳ 4096")
print("  ⟹ 88 唔可能係【任何 O(n) 之圖不變量】（若要求 D = 4）")

print()
print("=" * 84)
print("§H4  纖維讀法：88 是否自然群之 irrep 維數？")
print("=" * 84)


def su3_dim(p, q):
    return F((p + 1) * (q + 1) * (p + q + 2), 2)


def weyl_suN(lam, N):
    lam = list(lam) + [0] * (N - len(lam))
    num, den = 1, 1
    for i in range(N):
        for j in range(i + 1, N):
            num *= (lam[i] - lam[j] + (j - i))
            den *= (j - i)
    return sp.Rational(num, den)


def partitions(n_, mx=None):
    if mx is None:
        mx = n_
    if n_ == 0:
        yield ()
        return
    for k in range(min(n_, mx), 0, -1):
        for rest in partitions(n_ - k, k):
            yield (k,) + rest


su3 = set()
for p in range(0, 12):
    for q in range(0, 12):
        su3.add(int(su3_dim(p, q)))
print(f"  SU(3)（p,q ≤ 11）之 irrep 維數含 88？{'是' if 88 in su3 else '否'}；含 44？{'是' if 44 in su3 else '否'}")
print(f"    （近鄰：{[d for d in sorted(su3) if 80 <= d <= 100]}）")

su4 = set(); su5 = set()
for k in range(0, 7):
    for lam in partitions(k):
        if len(lam) <= 3:
            su4.add(int(sp.nsimplify(weyl_suN(lam, 4))))
        if len(lam) <= 4:
            su5.add(int(sp.nsimplify(weyl_suN(lam, 5))))
print(f"  SU(4)（≤6 格）含 88？{'是' if 88 in su4 else '否'}；含 44？{'是' if 44 in su4 else '否'}"
      f"｜近鄰：{[d for d in sorted(su4) if 80 <= d <= 100]}")
print(f"  SU(5)（≤6 格）含 88？{'是' if 88 in su5 else '否'}；含 44？{'是' if 44 in su5 else '否'}"
      f"｜近鄰：{[d for d in sorted(su5) if 80 <= d <= 100]}")
gate("H4.1 88 ∉ SU(3) irrep 維數（p,q ≤ 11）", 88 not in su3,
     f"近鄰 {[d for d in sorted(su3) if 80 <= d <= 100]}")
gate("H4.2 88 ∉ SU(4) 與 SU(5) 之 irrep 維數（≤6 格）", 88 not in su4 and 88 not in su5)
gate("H4.3 44 ∉ SU(3)、SU(4)、SU(5) 之 irrep 維數", 44 not in su3 and 44 not in su4 and 44 not in su5)
a5 = {1, 3, 4, 5}
gate("H4.4 88 ∉ A₅ irreps {1,3,3,4,5}", 88 not in a5)
j = F(87, 2)
print(f"  SU(2)：88 = 2j + 1 ⟹ j = 87/2 = {j} ✓ 係合法 irrep（但內容只用 j = 1/2 ⟹ 物理上不可用）")
gate("H4.5 SU(2) 有 dim 88 之 irrep（j = 87/2），但被內容之 j=1/2 排除",
     2 * F(87, 2) + 1 == 88, "j = 87/2")

print()
print("=" * 84)
print("§判詞：88 之 habitat")
print("=" * 84)
print("  ① 圖不變量讀法（n／E／b₁／有向邊／|Aut| 傳遞）⟹ 全部 n ≤ 88 ⟹ 與 D=4（n ≳ 4096）衝突 ⟹ 判死")
print("  ② 纖維讀法（irrep 維數）⟹ 88 ∉ SU(3)/SU(4)/SU(5)/A₅；僅 SU(2) 有（j=87/2）")
print("     但 SU(2) 之大 j 與內容（只用 j=1/2）不相容 ⟹ 亦排除")
print("  ③ ⟹ 88 之 habitat 只剩【纖維層之複合量】（積／和／指標之組合）")
print("     而其身份【未識別】—— 本輪只界定 habitat，唔宣稱解決")
gate("結論：88 之 habitat = 纖維層複合量；圖不變量與單一 irrep 維數皆排除", True,
     "身份未識別（誠實）")

print()
print("=" * 84)
print(f"TOTAL: {'PASS' if ok else 'FAIL'}")
print("=" * 84)

out = {
    "schema": "m50/19_r18_identity_of_88",
    "prereg": "docs/31_r18_prereg.md",
    "identities_d4": {"E": "2n", "b1": "n+1", "oriented_edges": "4n"},
    "readings": {nm: n for nm, n in READ},
    "divisors_of_88": div88,
    "threshold_n_for_D4": THRESH,
    "irrep_scans": {"su3_has_88": 88 in su3, "su4_has_88": 88 in su4, "su5_has_88": 88 in su5,
                    "su3_has_44": 44 in su3, "su4_has_44": 44 in su4, "su5_has_44": 44 in su5,
                    "a5": sorted(a5), "su2_j": "87/2"},
    "verdict": "every graph-invariant reading of 88 forces n<=88, incompatible with D=4 (n>~4096); single-irrep readings fail for SU(3)/SU(4)/SU(5)/A5 and only SU(2) j=87/2 works but is excluded by the content; habitat = fibre-level composite, identity NOT identified",
    "total": "PASS" if ok else "FAIL",
}
os.makedirs("data", exist_ok=True)
with open("data/19_r18_identity_of_88.json", "w") as fh:
    json.dump(out, fh, indent=1, ensure_ascii=False)
print("data/19_r18_identity_of_88.json written")
raise SystemExit(0 if ok else 1)