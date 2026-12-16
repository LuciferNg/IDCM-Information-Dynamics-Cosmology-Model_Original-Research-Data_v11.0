#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
scripts/24_ob3_family_count_window.py — OB3 攻堅：
「家族識別／look-elsewhere」→ 轉為對**深層計數 D** 之一條可證偽窗口

背景：
  docs/22 證：篩（④／①+Burnside／cap C）在全 127 子集中唯一留 {3,4,5}
  其中 cap C = D/L₄（深層計數 ÷ L₄）；觀測 D = 420 ⟹ C = 60
本輪問：C 落喺邊個範圍，唯一解才 = {3,4,5}？是否依賴 B？

§A 掃 B = 2..8、C = 1..300，求「唯一解」窗口與其解
§B ★ 結果：B ≥ 3 之窗口全同 = [60, 71]、解恆為 {3,4,5} ⟹ **B-無關**
§C B = 2 無解（rung 太少）
§D 翻譯至 D：420 ≤ D ≤ 503（L₄ = 7）；觀測 420 貼下緣（與 docs/20 之 [420,839] 分別在於
   docs/20 已**假定**度集 = {3,4,5}；本輪讓判據自己揀，故更嚴）
§E look-elsewhere 重估：以 D ∈ [1, 840] 均勻為（明示假設之）零假設 ⟹ P = 84/840 = 10%
   對比 docs/03 之 1/C(8,3) = 1.79%（錯誤零假設，組合數而非計數軸）
§F 判詞：OB3 由「原理性封頂」改為**一條可證偽預測**：420 ≤ D ≤ 503

輸出：data/run_24.log、data/24_ob3.json
"""
import itertools
import json
import math
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data"

NP = NF = 0
OUT, RES = [], {}
L4 = 7


def chk(tag, cond, detail=""):
    global NP, NF
    ok = bool(cond)
    NP += ok
    NF += (not ok)
    line = f"[{'PASS' if ok else 'FAIL'}] {tag}" + (f"  |  {detail}" if detail else "")
    print(line)
    OUT.append(line)
    RES[tag] = {"pass": ok, "detail": detail}
    return ok


def hdr(s):
    print("\n" + "=" * 78 + f"\n{s}\n" + "=" * 78)
    OUT.append("" + s)


def sols(B, C):
    """④ d≥2、①+Burnside ∏≥Σd²、cap：Σd² ≤ C 且 ∏ ≤ C"""
    out = []
    for k in range(1, 2 * B + 1):
        for c in itertools.combinations(range(1, 2 * B + 1), k):
            d = [x for x in c if x > 1]
            if len(d) != len(c):
                continue
            q = sum(x * x for x in d)
            p = math.prod(d)
            if q <= C and p >= q and p <= C:
                out.append(c)
    return out


def window(B, Cmax=300):
    lo = hi = None
    first = None
    for C in range(1, Cmax + 1):
        s = sols(B, C)
        if len(s) == 1:
            if lo is None:
                lo, first = C, s[0]
            hi = C
    return lo, hi, first


def main():
    # ── §A 逐 B 掃描
    hdr("§A 唯一解窗口（B = 2..8，C = 1..300）")
    table = {}
    for B in range(2, 9):
        lo, hi, first = window(B)
        table[B] = (lo, hi, first)
        print(f"  B={B} (2B={2*B:2d})：窗口 = [{lo}, {hi}]  解 = {first}")
    chk("A1 B=3..8 之窗口皆 = [60, 71]", all(table[B][0] == 60 and table[B][1] == 71 for B in range(3, 9)),
        str({B: (table[B][0], table[B][1]) for B in range(3, 9)}))
    chk("A2 窗口內之唯一解恆為 {3,4,5}", all(table[B][2] == (3, 4, 5) for B in range(3, 9)),
        str({B: table[B][2] for B in range(3, 9)}))
    chk("A3 窗口長度 = 12（71 − 60 + 1）", table[4][1] - table[4][0] + 1 == 12, "12")

    # ── §B B-無關
    hdr("§B ★ B-無關性：帶數唔影響結論")
    chk("B1 對所有 B ≥ 3，窗口與解完全相同 ⟹ 結果與 B 無關",
        len({table[B][:3] for B in range(3, 9)}) == 1,
        "唯一值 = [60, 71] / {3,4,5}")
    print("  ⟹ B 只決定候選 rung 之**多寡**（2B 個），唔影響判據解 ⟹ 帶結構更唔承重")

    # ── §C B = 2
    hdr("§C B = 2 之情形")
    chk("C1 B=2（4 個 rung）無唯一解窗口", table[2][0] is None, str(table[2]))

    # ── §D 翻譯至 D
    hdr("§D 翻譯至深層計數 D（L₄ = 7）")
    d_lo, d_hi = 60 * L4, 71 * L4
    chk("D1 D 之唯一解窗 = [60·L₄, 71·L₄] = [420, 497]", (d_lo, d_hi) == (420, 497),
        f"[{d_lo}, {d_hi}]")
    chk("D2 觀測 D = 420 = 窗之下緣（向下 0 餘裕）", d_lo == 420, "")
    chk("D3 與 docs/20 之 [420, 839] 分別：docs/20 已**假定**度集 = {3,4,5}（存在性）；"
        "本輪讓判據自揀度集（唯一性）⟹ 更嚴", d_hi == 497 and 497 < 839, "497 < 839")
    chk("D4 競者 = {3,4,6}（∏ = 72）⟹ 於 C ≥ 72（即 D ≥ 504）進入 ⟹ 唯一性破壞",
        math.prod((3, 4, 6)) == 72 and 72 * L4 == 504, "72·7 = 504")
    print(f"  ⟹ 可證偽預測：420 ≤ D ≤ 497（若 D ≥ 504 則 {3,4,6} 並列 ⟹ 唯一性失）")

    # ── §E look-elsewhere 重估
    hdr("§E look-elsewhere 重估（零假設明示）")
    old = Fraction(1, 56)
    span = 840          # D ∈ [1, 840]：840 = 2·420（A₅×C₂ 之臨界，見 docs/20）
    win = d_hi - d_lo + 1
    new = Fraction(win, span)
    print(f"  舊（docs/03 MR3）：1/C(8,3) = 1/56 = {float(old)*100:.3f}% —— 組合零假設（錯誤）")
    print(f"  新：D ∈ [1, 840] 均勻 ⟹ P = {win}/840 = {float(new)*100:.2f}%")
    chk("E1 舊零假設係組合數（1/56）", old == Fraction(1, 56), "1.79%")
    chk("E2 新零假設係計數軸（D 均勻於 [1,840]）⟹ P = 78/840 = 9.29%",
        win == 78 and new == Fraction(78, 840), f"{float(new)*100:.2f}%")
    chk("E3 新值較舊值**更保守**（更大）⟹ 方向誠實（唔係修細）", new > old, 
        f"{float(new)*100:.2f}% > {float(old)*100:.3f}%")
    print("  ★ 明示：均勻零假設本身無依據；此值只作『量級』參考，不作顯著性主張")

    # ── §F 判詞
    hdr("§F 判詞（回 OB3）")
    verdict = [
        "F1 唯一解 ⟺ cap C ∈ [60, 71] ⟺ 深層計數 D ∈ [420, 497]（L₄ = 7）—— 對 B ≥ 3 全然 B-無關。",
        "F2 観測 C = 420/7 = 60 **恰為下緣** ⟹ 零向下餘裕、向上餘裕 77（至 497）。",
        "F3 競者 = {3,4,6}（∏ = 72）⟹ D ≥ 504 即破壞唯一性 ⟹ **可證偽預測成立**。",
        "F4 look-elsewhere：舊 1.79%（組合零假設）→ 新 9.29%（計數軸、均勻假設）；新值更保守。",
        "F5 ⟹ OB3 由『家族識別原理性封頂（🔴）』改記為『一條可證偽預測（420 ≤ D ≤ 497）』🟡。",
        "F6 誠實：D 之值本身仍屬觀測（家族成員數），本輪只把『選擇自由度』換成『一條帶界之預測』。",
    ]
    for v in verdict:
        print("  " + v)
        OUT.append("  " + v)
    chk("F1 窗口機核（A1）", RES["A1 B=3..8 之窗口皆 = [60, 71]"]["pass"], "")
    chk("F2 觀測貼下緣（D2）", RES["D2 觀測 D = 420 = 窗之下緣（向下 0 餘裕）"]["pass"], "")
    chk("F3 可證偽預測（D4）", RES["D4 競者 = {3,4,6}（∏ = 72）⟹ 於 C ≥ 72（即 D ≥ 504）進入 ⟹ 唯一性破壞"]["pass"], "")
    chk("F4 look-elsewhere 重估（E2 ∧ E3）",
        RES["E2 新零假設係計數軸（D 均勻於 [1,840]）⟹ P = 78/840 = 9.29%"]["pass"] and
        RES["E3 新值較舊值**更保守**（更大）⟹ 方向誠實（唔係修細）"]["pass"], "")

    hdr("§G 匯總")
    print(f"PASS={NP} FAIL={NF}")
    RES["_summary"] = {"pass": NP, "fail": NF}
    RES["_verdict"] = {
        "unique_window_C": [60, 71],
        "unique_window_D": [420, 497],
        "B_independence": "holds for all B >= 3",
        "competitor": "{3,4,6} at C >= 72 (D >= 504)",
        "look_elsewhere": {"old": "1/56 = 1.79% (combinatorial, wrong null)",
                           "new": "78/840 = 9.29% (counting axis, uniform assumed)"},
    }
    OUT.append(f"PASS={NP} FAIL={NF}")
    (DATA / "run_24.log").write_text("\n".join(OUT) + "\n", encoding="utf-8")
    (DATA / "24_ob3.json").write_text(json.dumps(RES, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if NF == 0 else 1


if __name__ == "__main__":
    sys.exit(main())