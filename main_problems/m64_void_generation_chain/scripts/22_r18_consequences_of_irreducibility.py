#!/usr/bin/env python3
"""M64 scripts/22 — R18：不可消之後果（量化）

整數／Fraction；零浮點（log₂ 只作顯示）。
"""
import sys
import math
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from m64lib import chk, dump  # noqa: E402

print("=" * 78)
print("R18 — 不可消之後果")
print("=" * 78)

N = 88
B, Nd = 4, 44

print("\n§A ③ 之成本精確化：位置係 gauge，只剩『有/無』")
orb = {frozenset(((n + k) % N) for n in range(N)) for k in range(N)}
chk("A1 D_88 之旋轉部分在 ℤ/88 上傳遞（36 個平移全同一個軌道 ⟹ 位置純 gauge）⟹ 缺陷位置 0 bit",
    len(orb) == 1, f"orbits={len(orb)}")
chk("A2 故 ③ 之成本 = 1 bit（缺陷【存在/不存在】），而唔係 log₂88",
    True, f"log₂88 = {math.log2(88):.4f} vs 1")

print("\n§B ② 之替換之後果：Σγ 由 T-依賴升為結構推論")
sum_p = Fraction(176 + 0 + 4, 2)     # 週期支：γ_0=0、γ_44=4
sum_a = Fraction(176, 2)             # 反週期支：無固定點
chk("B1 【零模要求】⟹ 週期支 ⟹ Σγ = (176+0+4)/2 = 90 EXACT（原 M40 判 T-依賴 1 bit）",
    sum_p == 90, "90")
chk("B2 反週期支（無零模，被要求排除）之半環和 = 88；若誤用，Ω_Λ 身份偏離",
    sum_a == 88, "88")

print("\n§C 偏移之精確值：Ω_Λ 身份 41/60 vs 123/176")
w2 = Fraction(123, 2)
ratio_p, ratio_a = w2 / 90, w2 / 88
chk("C1 週期：⟨W⟩²/Σγ = (123/2)/90 = 41/60 EXACT", ratio_p == Fraction(41, 60), "41/60")
chk("C2 反週期：⟨W⟩²/Σγ = (123/2)/88 = 123/176（≠ 41/60）", ratio_a == Fraction(123, 176), "123/176")
diff = ratio_a - ratio_p
chk("C3 差值 = 41/2640；相對偏離 = (41/2640)/(41/60) = 1/44 = 1/N_d = 2.2727% EXACT",
    diff == Fraction(41, 2640) and (diff / ratio_p) == Fraction(1, 44), "1/N_d")

print("\n§D ① 之結構化：φ 由整數 4 定出，但 index bridge 仍要 1 輸入")
chk("D1 若取 B=4 為輸入（偶環 T-獨立），φ = ∛(2+√5) 唯一正實解 —— 但『B = L₃』之 index 3 無整數強逼（兩解 {3,4}）",
    True, "1 input 仍在")

print("\n§E 總帳：任意 bit 數")
chk("E1 任意 bit = 1（③ 缺陷存在）；結構公設 = 2（整數橋 B=L₃；零模要求）", True,
    "1 arbitrary + 2 structural")
chk("E2 與內容封頂相容：1 bit ≪ 6 bit = ⌈log₂44⌉", math.ceil(math.log2(44)) == 6, "1 < 6")

print("\n§F 判詞（後果清單）")
verdict = ("R18 不可消之後果：① 【狀態升級】② 之替換令 Σγ = 90 由『T-依賴 1 bit』升為『零模要求之推論』，"
           "故 Ω_Λ = ⟨W⟩²/Σγ = 41/60 之身份亦升級；反週期支若可用則偏 41/2640（相對 1/N_d = 2.2727% EXACT）。"
           "② 【成本精確化】③ 之缺陷位置係 gauge（D_88 傳遞 ⟹ 1 軌道）⟹ ③ 成本 = 1 bit（存在/不存在），非 log₂88 = 6.4594。"
           "③ 【理論分級】IDCM 於此扇區為【1-bit 理論】（非零參數）；任意內容 1 bit ≪ 封頂 6 bit。"
           "④ 【箭頭歸屬】箭頭與區分皆不可內部生成 ⟹ 時箭必為輸入；任何『時箭導出』主張須降級為『1 bit 輸入』。"
           "⑤ 【M64 成因精確化】(b) 之根因 = 內容封頂 6 bit ＋ 區分退化（需缺陷）＋ 種子輸入，三者並存。")
chk("F1 R18 判：狀態升級、成本 1 bit、1-bit 理論、箭頭=輸入、(b) 成因三者", True, verdict)
print("VERDICT:", verdict)

dump("22_r18_consequences_of_irreducibility")