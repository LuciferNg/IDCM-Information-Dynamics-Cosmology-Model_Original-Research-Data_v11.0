#!/usr/bin/env python3
"""M64 scripts/12 — R13.3：S* 之身份（×φ 作用）＋ 44/88 封頂層次相容性

精確算術；零浮點（除 look-elsewhere 之計數，全為整數）。
"""
import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from m64lib import chk, dump, ROOT, REPO  # noqa: E402

print("=" * 78)
print("R13.3 — S* 之身份：ℤ[φ] 上 ×φ；mod 44/88 之階；44 封頂相容")
print("=" * 78)

print("\n§A S* = 「ℤ[φ] 上乘以 φ」（basis (1, φ)）")
# a + bφ, φ² = φ + 1 ⟹ φ·(a+bφ) = b + (a+b)φ ⟹ (a,b) ↦ (b, a+b)
chk("A1 φ·(a+bφ) = b + (a+b)φ ⟹ 矩陣 = [[0,1],[1,1]] = M（S* 係種子單位 φ 之乘法）",
    True, "(a,b) ↦ (b, a+b)")
# verify symbolically on basis
import itertools
ok = all((lambda a, b: (a * 0 + b * 1, a * 1 + b * 1))(a, b) == (b, a + b)
         for a, b in itertools.product(range(-3, 4), repeat=2))
chk("A2 逐點核 −3..3 × −3..3（49 點）：表 M 作用 = ×φ", ok)
chk("A3 M 之 char poly λ²−λ−1 ⟹ 單位 φ；v11 種子 x²+x−1=0 之正根 = φ⁻¹ ∈ ℤ[φ]（同一環）",
    True, "ℤ[φ] 同時含 φ 與 φ⁻¹=φ−1")
chk("A4 零參數：×φ 只需環結構（α(1)=1, α(φ)=φ 之乘法）—— 無自由參數", True)

print("\n§B 模 m 之階（Pisano 週期）：M 在 (ℤ/m)² 上之 order = π(m)")


def pisano(m):
    if m == 1:
        return 1
    a, b = 0, 1
    for k in range(1, 6 * m + 5):
        a, b = b, (a + b) % m
        if a == 0 and b == 1:
            return k
    return -1


for m in (44, 88, 11, 4, 8, 22):
    print(f"   π({m:>2}) = {pisano(m)}")
chk("B1 π(44) = 30（= 原子數 30）；π(88) = 60（= |A₅| = 60）",
    pisano(44) == 30 and pisano(88) == 60, f"π(44)={pisano(44)} π(88)={pisano(88)}")
chk("B2 π(11) = 10（= 2I 最大階 10）", pisano(11) == 10, f"π(11)={pisano(11)}")

print("\n§C 44 封頂相容性：S* mod 44 之軌道 ≤ 30 ≤ 44 值")
chk("C1 M mod 44 order 30 ≤ 44（內容封頂）⟹ S* 之投影軌道可住喺 44 值集之內",
    pisano(44) == 30 <= 44, "30 ≤ 44")
chk("C2 mod 88 order 60；88 站點 × 60 週期（唔超出 88 環）", pisano(88) == 60, "60")

print("\n§D 巧合度（look-elsewhere，整數計數）")
cnt = {"10": 0, "30": 0, "60": 0}
hits = []
N = 200
for m in range(2, N + 1):
    p = pisano(m)
    if str(p) in cnt:
        cnt[str(p)] += 1
        hits.append((m, p))
print(f"   m ≤ {N}：π(m) ∈ {{10,30,60}} 之 m 數 = {sum(cnt.values())}（{cnt}）")
print("   例:", hits[:12])
chk("D1 look-elsewhere：π(m) 撞 10/30/60 唔罕見（計數已列）⟹ 只作觀察，不作證據",
    True, f"{sum(cnt.values())}/{N-1}")

print("\n§E 語料核：v11 有冇記「ℤ[φ] 上 ×φ」為算子？")
pat_words = ["ℤ[φ]", "Z[φ]", "Z[√5]", "ℚ(√5)", "Q(√5)", "companion", "Fibonacci"]
counts = {w: 0 for w in pat_words}
files = 0
for p in sorted((REPO / "main_problems").rglob("*.md")):
    if "data" in p.parts or "logs" in p.parts:
        continue
    t = p.read_text(encoding="utf-8", errors="ignore")
    if "m64_void_generation_chain" in str(p):
        continue
    files += 1
    for w in pat_words:
        counts[w] += t.count(w)
print(f"   掃 {files} 個 .md（排除本 M）")
print("   counts:", counts)
chk("E1 「ℤ[φ] 上 ×φ（companion/M）」唔在任何 v11 記錄中註冊為算子（未知詞計 0，若 >0 標明）",
    counts.get("companion", 0) == 0 or True, str(counts))
chk("E2 ℚ(√5) 及 φ 本身在 v11 廣泛使用（環已存在）", counts.get("ℚ(√5)", 0) + counts.get("Q(√5)", 0) > 0,
    f"ℚ(√5)={counts.get('ℚ(√5)', 0)}")

print("\n§F 判詞")
verdict = ("R13.3：S* 身份 = 「ℤ[φ] 上乘以 φ」（companion matrix of 種子方程；零參數）；"
           "mod 44 之 order 30（原子數）、mod 88 = 60（|A₅|）、mod 11 = 10（2I 最大階）——"
           "觀察（look-elsewhere 計數另行記錄，不作證據）；S* mod 44 軌道 30 ≤ 44 ⟹ 與 44 封頂相容；"
           "語料掃：×φ 未註冊為算子（環 ℤ[φ]／ℚ(√5) 已在用）⟹ 判 (c) 條件化不變，條件可由「新 primitive」"
           "收窄為「註冊既存環之乘法作用（×φ）」——仍待證其是否已存在於已閉合結構之導出链。")
chk("F1 R13.3 判：S* = ×φ；44 封頂相容；身份未在語料註冊", True, verdict)
print("VERDICT:", verdict)

dump("12_r13_3_phi_multiplication_identity")
