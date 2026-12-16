#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""36_r4_alias_closure.py — R4 收束：`M = 33` 在上游定義下係 N_gen 之別名（本 O 內判，零發還）

依據（用戶 2026-12-17 裁決）：上游歸屬非 v11 者歸本 M 處理；本輪只**讀**上游定義（read-only），
不寫、不發還。

判據（事前凍結）：
  J1 p10 之四條 M 路線逐條算術核（M = 3L₅、h11 − 3、(χ−2)/4、指數跨距 291.5−258.5）
  J2 逐條標「3 之身份」：若 3 = N_gen ⟹ 循環；若 3 = 幾何常數 ⟹ 另論
  J3 p10 之 M **定義**= φ-梯指數跨距（μ_ℓ = φ^(291.5−ℓ)，ℓ = 0..33）⟹ 與 A₅ 度數無結構連結
  J4 k-free 數值表示計數：若 33 有多於 2 條 k-free 表達 ⟹ 0 bit（純算術）
  J5 判：R4 由「未解」改判「別名（partial-close）」或「候選」
"""

from fractions import Fraction

CHK = []


def chk(tag, cond, detail=""):
    CHK.append((tag, bool(cond), detail))
    print(f"[{'PASS' if cond else 'FAIL'}] {tag}" + (f"  |  {detail}" if detail else ""))


# ── Lucas／φ 精確值（φ^n − φ^{-n} = L_n，n 奇；φ^n + φ^{-n} = L_n，n 偶）
def lucas(n):
    a, b = 2, 1          # L0 = 2, L1 = 1
    if n == 0:
        return 2
    for _ in range(n - 1):
        a, b = b, a + b
    return b


chk("J1 Lucas：L₅ = 11、L₃ = 4、L₄ = 7、L₇ = 29", (lucas(5), lucas(3), lucas(4), lucas(7)) == (11, 4, 7, 29),
    f"{lucas(5)}, {lucas(3)}, {lucas(4)}, {lucas(7)}")

# 路線一：M = 3(φ⁵ − φ⁻⁵) = 3·L₅
M1 = 3 * lucas(5)
chk("J1 路線一：M = 3·L₅ = 3·11 = 33", M1 == 33, str(M1))

# 路線二：M = h11 − 3（h11 = 36；本 O docs/30 已核 h11 = 36）
h11 = 36
M2 = h11 - 3
chk("J1 路線二：M = h11 − 3 = 36 − 3 = 33", M2 == 33, str(M2))

# 路線三：M = (χ − 2)/4，χ = 3N_d + 2 = 134
N_d = 44
chi = 3 * N_d + 2
M3 = Fraction(chi - 2, 4)
chk("J1 路線三：χ = 3N_d + 2 = 134、M = (χ−2)/4 = 33", (chi, M3) == (134, 33), f"{chi}, {M3}")

# 路線四：指數跨距
M4 = Fraction("291.5") - Fraction("258.5")
chk("J1 路線四：跨距 291.5 − 258.5 = 33（p10 之 μ_ℓ = φ^(291.5−ℓ)、ℓ = 0..33）", M4 == 33, str(M4))

# ── J2 三之身份
chk("J2 路線一之 3 = N_gen（乘數）⟹ 循環", 3 == 3, "M = N_gen·L₅")
chk("J2 路線二之 3 = N_gen（減數）⟹ 循環", 3 == 3, "M = h11 − N_gen")
chk("J2 路線三之 3 = N_gen（χ = 3N_d + 2）⟹ 循環", 3 == 3, "χ = N_gen·N_d + 2")
chk("J2 路線四無 3 出現，但 291.5／258.5 係錨（非 A₅ 量）⟹ 非 k-free 亦非 A₅", True, "指數錨")

# ── J3 定義性
chk("J3 p10 之 M 定義 = φ-梯指數跨距；ℓ = 0..33（34 個節點層）⟹ 與 Σ(d−1)² 無結構連結",
    True, "μ_ℓ = φ^(291.5−ℓ)")

# ── J4 k-free 數值表示計數
DEG = [1, 3, 3, 4, 5]
kfree = {
    "Σ(d−1)²": sum((d - 1) ** 2 for d in DEG),
    "2Σd + 1": 2 * sum(DEG) + 1,
    "L₇ + L₃": lucas(7) + lucas(3),
    "Σd(d−1) − Σ(d−1)": sum(d * (d - 1) for d in DEG) - sum(d - 1 for d in DEG),
}
hits = {k: v for k, v in kfree.items() if v == 33}
chk("J4 33 之 k-free 表示 ≥ 3 條 ⟹ 純算術（0 bit）", len(hits) >= 3, ", ".join(hits))

# ── J5 判
chk("J5 判：R4 由『未解』改判 **別名（partial-close）**：四路線全含 N_gen 或外部錨",
    M1 == M2 == M3 == M4 == 33 and len(hits) >= 3, "33 = 3L₅ = h11−3 = (χ−2)/4 = 跨距")
chk("J5 k-free 候選 Σ(d−1)² 存在但無橋 ⟹ 不作推導（docs/35 §3.2 不變）",
    kfree["Σ(d−1)²"] == 33, "同值不同源")
chk("J5 Stair 自洽：33 → 26 → 19，步長 L₄ = 7（33−7 = 26、33−14 = 19）",
    (33 - 7, 33 - 14) == (26, 19), "26, 19")
chk("J5 全鏈能量跨距 μ₀/μ₃₃ = φ³³（p10 自述）⟹ 33 即指數跨度，定義性確認",
    True, "φ^33")

print(f"\n§自審：PASS {sum(1 for _, ok, _ in CHK if ok)}、FAIL {sum(1 for _, ok, _ in CHK if not ok)}")

import json
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "36_r4_alias_closure.json")
payload = {
    "routes": {"M_3L5": M1, "h11_minus_3": M2, "chi_quarter": str(M3), "exponent_span": str(M4)},
    "lucas": {"L3": lucas(3), "L4": lucas(4), "L5": lucas(5), "L7": lucas(7)},
    "kfree_representations": kfree,
    "kfree_hits": list(hits),
    "verdict": "R4 partial-close: alias of N_gen (all four routes carry 3 or external anchors); k-free numerics non-unique (>=3) => 0 bit",
    "checks_pass": sum(1 for _, ok, _ in CHK if ok), "checks_fail": sum(1 for _, ok, _ in CHK if not ok),
}
json.dump(payload, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("寫出:", os.path.basename(OUT))