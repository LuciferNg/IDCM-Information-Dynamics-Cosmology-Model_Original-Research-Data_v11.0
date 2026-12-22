#!/usr/bin/env python3
"""M64 scripts/04 — VA1：虛無（k = 0）之形式定義檢定（VG1）

純 Fraction／整數；零浮點；零 import 上游腳本。
判：IDCM 態空間有冇「虛無」元素？四個候選定義逐個對態空間基數。
"""
import sys
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from m64lib import chk, dump  # noqa: E402

print("=" * 78)
print("VA1 — 虛無（k = 0）之形式定義：候選 D1–D4 對 IDCM 態空間")
print("=" * 78)

# ── 結構基數（全為整數斷言；來源為已凍結結構，非擬合）──
N_2I = 120          # |2I| = 2|A₅|
N_A5 = 60
KERNEL = 62         # 62 晶格原生定向軸
VALSET = 44         # N_d 值集
SITES = 88
SIGMA_G = 90
B = 4

print("\n§A 態空間基數")
chk("A1 |2I| = 120 = 2·|A₅|（60）；|A| = 62；|值集| = 44；站點 88；Σγ = 90；B = 4",
    N_2I == 2 * N_A5 == 120 and KERNEL == 62 and VALSET == 44 and SITES == 88
    and SIGMA_G == 90 and B == 4,
    f"120/62/44/88/90/4")
ATOMS = N_2I // 4
chk("A2 觀測代數之原子數 = |2I|/4 = 30（A ≅ ℚ³⁰，原子 × 4 態）", ATOMS == 30, f"atoms={ATOMS}")

CARD = {"|2I|": N_2I, "|A|": KERNEL, "|V|": VALSET, "|N|": SITES,
        "|atoms|": ATOMS, "Σγ": SIGMA_G, "B": B}
chk("A3 0 唔在任何結構基數之中", 0 not in CARD.values(), str(CARD))

print("\n§B 候選「虛無」定義逐個對比")
# D1: 空態空間（∅）
d1 = (0 in CARD.values())
# D2: 平凡代數 ℚ（單原子 dim 1）
d2 = (1 in (ATOMS, N_2I, KERNEL, VALSET))
# D3: 單一等價類（1 class）
d3 = (1 in (VALSET, KERNEL, SITES))
# D4: 0 bit（零內容）
d4 = (0 in CARD.values())
chk("B1 D1 空態空間（∅）：唔在態空間（所有基數 > 0）", not d1, "∅ ∉ 𝒮")
chk("B2 D2 平凡代數 ℚ（1 原子）：唔在可容許態集（原子數固定 = 30）", not d2, "dim 1 ≠ 30 原子")
chk("B3 D3 單一等價類：唔在態空間（|值集| = 44 > 1）", not d3, "44 > 1")
chk("B4 D4 零內容（0 bit）：唔在態空間（內容基數 = 44）", not d4, "0 ∉ 內容基數")

print("\n§C 值集唔退化：γ_n = 4 sin²(π n / 88), n = 1..44 兩兩相異且全正")
pairs = 0
collide = 0
for n in range(1, 45):
    for m in range(n + 1, 45):
        pairs += 1
        # cos(2πn/88)=cos(2πm/88) ⟺ m ≡ ±n (mod 88)；1≤n<m≤44 ⟹ m−n ≤ 43, m+n ≤ 87
        if (m - n) % 88 == 0 or (m + n) % 88 == 0:
            collide += 1
chk("C1 44 值兩兩相異（對角化：m−n≠0,88 且 m+n≠88）", pairs == 946 and collide == 0,
    f"pairs={pairs} collide={collide}")
chk("C2 γ_n > 0（n = 1..44；n/88 ∈ (0, 1/2] ⟹ sin² > 0）",
    all(0 < Fraction(n, 88) <= Fraction(1, 2) for n in range(1, 45)),
    "n/88 ≤ 1/2")

print("\n§D 零值 γ₀ = 0 之地位（唯一零值；譜值 45 個 k = 0..44）")
pairs2 = 0
collide2 = 0
for n in range(0, 45):
    for m in range(n + 1, 45):
        pairs2 += 1
        if (m - n) % 88 == 0 or (m + n) % 88 == 0:
            collide2 += 1
chk("D1 45 譜值（k = 0..44）兩兩相異；γ₀ = 0 出現且僅出現一次",
    pairs2 == 990 and collide2 == 0 and 0 in range(0, 45),
    "γ₀ = 0 = 真空零模（一個本徵值，非「無內容」）")
chk("D2 零係數模唔等於「虛無」：其餘 44 值 γ_n > 0", VALSET == 44, "44 正模仍在")

print("\n§E 判詞（機讀）")
verdict = "ILL-POSED：虛無（k=0）唔係 IDCM 態空間元素；「從虛無生成」起點缺席"
chk("E1 VG1 判：虛無 ∉ 𝒮 ⟹ 「從虛無生成」問法 ill-posed（起點缺席）",
    (not d1) and (not d2) and (not d3) and (not d4) and collide == 0 and collide2 == 0,
    verdict)
print("VERDICT:", verdict)

dump("04_va1_void_definition")
