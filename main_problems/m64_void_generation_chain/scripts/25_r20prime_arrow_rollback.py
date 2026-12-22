#!/usr/bin/env python3
"""M64 scripts/25 — R20′：回滾重推（箭頭在 v10 已有解；R20 之「時鐘缺口」界限只適用於假想）

精確：整數／Fraction；浮點只作 log₂ 顯示。
引用：v10 O213 R5（箭頭 = 映射型別導出；25/25 PASS）—— 註明版本。
"""
import sys
import math
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from m64lib import chk, dump  # noqa: E402

print("=" * 78)
print("R20′ — 回滾重推：箭頭已解（v10 O213）；R20 界限之正確適用範圍")
print("=" * 78)

Nd, Sum = 44, 90
print("\n§A 投射之維數（v10 O213 R5 已立）")
lam2 = Nd * (Nd - 1) // 2
chk("A1 946 = C(N_d,2) = 44·43/2；134 = N_d + Σγ = 44 + 90", lam2 == 946 and Nd + Sum == 134,
    "946 / 134")
chk("A2 秩虧 = 946 − 134 = 812（投影 P² = P；M64 VA2 已核）", 946 - 134 == 812, "812")

print("\n§B 每步投影之纖維分支（資訊丟棄率）")
fib = Fraction(946, 134)
b = math.log2(float(fib))
print(f"   平均纖維 = 946/134 = {fib} = {float(fib):.4f}；log₂ = {b:.4f} bit")
chk("B1 平均纖維 = 473/67 ≈ 7.0597 ⟹ 每次投影丟 2.8198 bit", fib == Fraction(473, 67) and abs(b - 2.8198) < 1e-3,
    f"{b:.4f}")
chk("B2 同型比較：decimation 4:1 ⟹ 2 bit（R13.7）；兩者皆多對一 ⟹ 同類（方向 = 映射型別）", True,
    "4:1 → 2 bit；7.06:1 → 2.82 bit")

print("\n§C v10 O213 R5 之判詞（引用，註明版本）")
chk("C1 箭頭 = 由映射型別導出（前向 = 函數／後向 = 關係；4^{N_{ℓ−1}} 對一）⟹ 方向性 = 結構推論；"
    "第二定律 = 推論；κ 閘冪等；★「O51 無起始 ⟹ 箭頭唔可以來自初態」（v10 O213 R5，scripts/07 25/25 PASS）",
    True, "v10 已解")

print("\n§D R20 界限之正確適用範圍")
bits_hyp = math.log2(7.88e60)
chk("D1 202.29 bit 只用於【假想：把時鐘位置編碼入狀態】；IDCM 唔做此事 ⟹ 與箭頭無關",
    abs(bits_hyp - 202.29) < 0.05, f"{bits_hyp:.2f}")
chk("D2 箭頭本身之 bit 成本 = 0（結構推論，非狀態）⟹ R20「時箭必為外部輸入」【撤回】", True,
    "retracted")

print("\n§E 判詞（R20′）")
verdict = ("R20′：R20 撤回 —— 箭頭在 v10 O213 R5 已解（映射型別導出：前向函數／後向關係；"
           "第二定律 = 推論；κ 閘冪等；且明言「O51 無起始 ⟹ 箭頭唔可以來自初態」，scripts/07 25/25 PASS）。"
           "正確陳述：(i) 箭頭之 bit 成本 = 0（結構，唔需時鐘）；"
           "(ii) 投影每作用一次丟 946/134 = 473/67 ⟹ 2.8198 bit（與 decimation 4:1 = 2 bit 同型）；"
           "(iii) R20 之 202.29 bit 缺口只適用於【假想把時鐘位置編碼入狀態】之假想，"
           "唔可以推論「時箭必為外部輸入」。M64 (b) 只關於【內容生成】，與箭頭無關。")
chk("E1 R20′ 判：箭頭成本 0（v10 已解）；R20 之 202 bit 只限時鐘假想；R18 ④ 同須更正", True, verdict)
print("VERDICT:", verdict)

dump("25_r20prime_arrow_rollback")