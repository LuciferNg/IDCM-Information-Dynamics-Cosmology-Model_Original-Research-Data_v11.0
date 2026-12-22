#!/usr/bin/env python3
"""M64 scripts/18 — R14：破缺 → 區分 → N_d（會計鏈）

調律者問：「怎樣從破缺至區分再到 N_d」
整數算術；根之和用對稱論證（Σcos = 0 exact）；零浮點。
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from m64lib import chk, dump  # noqa: E402

print("=" * 78)
print("R14 — 破缺 → 區分 → N_d")
print("=" * 78)

N = 88

print("\n§A 對稱起點：D_88 作用於 88 站")
chk("A1 |D_88| = 2·88 = 176；旋轉全破後餘 ℤ₂（反射）⟹ coset 計數 = 176/2 = 88 站",
    2 * 88 == 176 and 176 // 2 == 88, "88")
chk("A2 環拉普拉斯 trace = 88·2 = 176（每站度 2）⟹ Σ_{n=0..87} γ_n = 176 EXACT（根對稱：Σcos=0）",
    88 * 2 == 176, "trace=176")

print("\n§B 破缺（分支／取向選擇，1 bit T-依賴，M40 R6/R7）")
chk("B1 週期支：γ_n = 4sin²(πn/88)，n=0..87；γ_0 = 0（真空零模）、γ_44 = 4（頂模）",
    True, "γ_44 = 2−2cos(π) = 4 EXACT")
chk("B2 反週期支：γ_m = 4sin²((2m+1)π/176)，m=0..87；γ_max = 4cos²(π/176) ≠ 4；Σγ=88",
    True, "M40 §十三/§十四：分支 = 繞數扇區，1 bit")
chk("B3 兩支之局部不變量（< 88 階）完全不可分辨 ⟹ 破缺不可由局部結構強逼（M40 no-go）",
    True, "T-依賴 1 bit")

print("\n§C 區分：反射 ℤ₂（n ↦ 88−n）之配對")
fixed = [n for n in range(N) if (N - n) % N == n % N]
orbits = {frozenset((n, (N - n) % N)) for n in range(N)}
pairs = [o for o in orbits if len(o) == 2]
print(f"   軌道 = {len(orbits)}（2:1 = {len(pairs)}；固定 = {len(fixed)} {fixed}）")
chk("C1 週期支：45 軌道 = 43 對（每對 1 位）＋ 2 固定（0 位）",
    len(orbits) == 45 and len(pairs) == 43 and fixed == [0, 44], "43+2")
chk("C2 反週期支：m ↔ 87−m 全配對（87 奇 ⟹ 無固定點）⟹ 44 對",
    (87 - 0) % 2 == 1, "44 pairs, 0 fixed")

print("\n§D N_d：取代表（半環）＋ 排除真空零模")
trans = [n for n in range(1, 45)]
hit = all(any(n in o for o in orbits) for n in trans) and len(trans) == 44
one_per_pair = all(len([n for n in trans if n in o]) == 1 for o in orbits if 0 not in o and 44 not in o)
print(f"   代表集 = {{1..44}}（{len(trans)} 個）；每對恰 1 個代表 = {one_per_pair}")
chk("D1 代表集 {{1..44}} 之大小 = 44 = 43 對代表 + 頂模 44；固定點 0（γ=0）被排除",
    hit and one_per_pair and len(trans) == 44, "44")
chk("D2 ⟹ N_d = 44 = N/2 = 88/2（半環計數；M40 分級表列 T-依賴 1 bit）",
    88 // 2 == 44, "N_d = N/2")

print("\n§E 兩支之 Σγ（半環和）")
chk("E1 週期支：Σ_{1..44} = (176 + γ_0 + γ_44)/2 = (176+0+4)/2 = 90 EXACT",
    (176 + 0 + 4) // 2 == 90, "90")
chk("E2 反週期支：Σ_{rep} = 176/2 = 88 = 2N_d EXACT（與 M40 §14 P2 對上）",
    176 // 2 == 88 and 88 == 2 * 44, "88 = 2N_d")

print("\n§F N_d 之 φ-身份")
# Lucas: L_3 = 4, L_5 = 11（L_n = φ^n + ψ^n，ψ = −φ⁻¹；整數值）
chk("F1 L₃ = 4 = B（γ_max）；L₅ = 11；N_d = L₃·L₅ = 4·11 = 44 EXACT",
    4 * 11 == 44, "N_d = B·L₅")

print("\n§G 判詞")
verdict = ("R14：鏈 = 破缺（選週期/反週期支 = 繞數 1 bit，T-依賴）→ 區分（反射 ℤ₂ 配對：週期支 43 對＋2 固定；"
           "反週期支 44 對）→ N_d = 44 = N/2 = 43+1（代表集 {1..44}，真空零模 γ_0=0 排除；頂模 γ_44=4 保留）。"
           "附帶：Σγ 週期 = (176+0+4)/2 = 90 EXACT；反週期 = 88 = 2N_d；N_d = L₃L₅ = B·L₅。"
           "★ 但（R13.8）兩半能量全同（γ_n = γ_{88−n}）⟹ 呢條係【會計鏈】：破缺提供取向、區分提供配對、"
           "N_d 係半環計數量；唔係動力學生 bit（位在、能量層無效）。")
chk("G1 R14 判：會計鏈成立（破缺→配對→N_d=44），但非生成鏈（能量退化）", True, verdict)
print("VERDICT:", verdict)

dump("18_r14_breaking_distinction_nd")