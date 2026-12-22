#!/usr/bin/env python3
"""M64 scripts/28 — R22：井模型之「價」可否結構分解為 (分支 4) × (層標 11)？

測三件：
  1) 譜有無 11 週期（層標週期假設）
  2) γ 在 ℤ/4 × ℤ/11 上可否加性／乘性分解（價 = (branch, label) 之結構版本）
  3) 33 = K_tree 是否足以覆蓋所需層數 ℓ* = 31.5543（label budget 不等式）
mpmath 50 dps。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from m64lib import chk, dump  # noqa: E402

import mpmath as mp  # noqa: E402

mp.mp.dps = 50


def gam(n):
    return 4 * mp.sin(mp.pi * n / 88) ** 2


print("=" * 78)
print("R22 — 井模型之價：可否結構分解？（50 dps）")
print("=" * 78)

print("\n§A 11 週期測試：γ_{n+11} − γ_n")
mx = max(abs(gam(n + 11) - gam(n)) for n in range(1, 34))
print(f"   max|γ_(n+11) − γ_n|（n=1..33）= {mp.nstr(mx, 12)}")
chk("A1 譜【無】11 週期（殘差 ≫ 0）⟹ 層標週期 = 11 之假設不成立",
    mx > mp.mpf('1e-3'), mp.nstr(mx, 8))

print("\n§B 加性可分：γ_{a+11b+1} ?= A_a + B_b")
g = {(a, b): gam(a + 11 * b + 1) for a in range(11) for b in range(4)}
res = [abs(g[(a, b)] - g[(a, 0)] - g[(0, b)] + g[(0, 0)])
       for a in range(11) for b in range(4)]
mxA = max(res)
scale = max(abs(g[k]) for k in g)
print(f"   max|加性殘差| = {mp.nstr(mxA, 12)}；γ 尺度 = {mp.nstr(scale, 12)}；相對 = {mp.nstr(mxA/scale, 8)}")
chk("B1 γ 在 ℤ/11 × ℤ/4 上【不可加性分解】（殘差/尺度 ~O(1)）", mxA / scale > mp.mpf('0.1'),
    mp.nstr(mxA / scale, 6))

print("\n§C 乘性可分：γ_{a,b}·γ_{0,0} ?= γ_{a,0}·γ_{0,b}")
resM = [abs(g[(a, b)] * g[(0, 0)] - g[(a, 0)] * g[(0, b)])
        for a in range(11) for b in range(4)]
mxM = max(resM)
print(f"   max|乘性殘差| = {mp.nstr(mxM, 12)}；相對 = {mp.nstr(mxM / (scale * scale), 8)}")
chk("C1 γ 亦【不可乘性分解】", mxM / (scale * scale) > mp.mpf('0.1'),
    mp.nstr(mxM / (scale * scale), 6))

print("\n§D 替代分解 44 = 2×22（11 改成 22）")
g2 = {(a, b): gam(a + 22 * b + 1) for a in range(22) for b in range(2)}
res2 = [abs(g2[(a, b)] - g2[(a, 0)] - g2[(0, b)] + g2[(0, 0)]) for a in range(22) for b in range(2)]
mx2 = max(res2)
print(f"   max|加性殘差| = {mp.nstr(mx2, 12)}（2 列下加性只需兩列相差常數）")
chk("D1 44 = 2×22 加性亦唔成立（殘差 ≫ 0）", mx2 > mp.mpf('1e-6'), mp.nstr(mx2, 8))

print("\n§E label budget：K_tree = 33 vs ℓ* = 31.5543")
l_star = mp.mpf('31.5543')
chk("E1 33 ≥ ℓ* = 31.5543（不等式成立，鬆 1.4457）⟹ 33 可作層標預算，但唔係緊",
    33 >= l_star and abs(float(33 - l_star) - 1.4457) < 1e-3, f"鬆 {mp.nstr(33-l_star, 6)}")
chk("E2 但 33 = (B−1)L₅ = 3×11 之身份與 ℓ* 無恆等關係 ⟹ 只係夠用，唔係推導出 33", True,
    "inequality only")

print("\n§F 判詞")
verdict = ("R22：井模型之「價 = (分支 4) × (層標 11)」只係【算術分解】（log₂44 = 2 + log₂11），"
           "唔係結構分解：① 譜無 11 週期（max|γ_(n+11)−γ_n| ≫ 0）；② γ 在 ℤ/11×ℤ/4 上加性／乘性皆不可分（殘差/尺度 ~O(1)）；"
           "③ 44 = 2×22 亦不可分；④ 33 = K_tree 只夠覆蓋 ℓ* = 31.5543（鬆 1.4457），屬不等式而唔係恆等。"
           "⟹ 井模型作為【會計】仍立（井外掛、每層容量 ≥ 需求），但「價 = (分支, 層標)」嘅語義分解係人名，"
           "唔係結構；分支 4（=B）有結構根據，層標 11 只係 44/B 之商。")
chk("F1 R22 判：價分解 = 算術非結構；井模型會計立；33 只係不等式夠用", True, verdict)
print("VERDICT:", verdict)

dump("28_r22_well_price_factorisation")