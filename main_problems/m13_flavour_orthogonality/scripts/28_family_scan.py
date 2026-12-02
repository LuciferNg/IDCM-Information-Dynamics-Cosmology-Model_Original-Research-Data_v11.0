#!/usr/bin/python3
"""28 — 迹律形式族掃描（R1／R2 robustness）：Δ_N/Δ_Ξ 對「單參數有理形式族」之裁決

背景：迹律 `Δ_N/Δ_Ξ = 3/16 = (B−1)/B²`（`B=4`）一直被當作**單一**候選。本支把它放回
        **預先凍結**之形式族（12 個 `q(B)`，全部只用 `B`）中，重判「3/16 有無鑑別力」：
        · 若族內多個形式同時落 1σ ⟹ 迹律無鑑別力（屬巧合級）
        · 若唯一 ⟹ 計入 look-elsewhere（`log2 N_family` bit）後仍成立

凍結（跑前寫死）：量測 `D = Δ_N/Δ_Ξ = 0.188807640876 ± 0.0058405287`；
形式族 = 下列 12 條，`B = 4`；門檻 `|z| ≤ 1` 為「落窗」。
"""
import sys
from fractions import Fraction
from pathlib import Path

import mpmath as mp

mp.mp.dps = 40
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data/run_28_family_scan.json"
D = mp.mpf("0.188807640876")
SD = mp.mpf("0.0058405287")
B = 4

FORMS = [                       # (標籤, q(B) 之精確分數)
    ("(B−1)/B²", Fraction(B - 1, B ** 2)),
    ("1/B²", Fraction(1, B ** 2)),
    ("1/(B(B−1))", Fraction(1, B * (B - 1))),
    ("(B−1)/(B(B+1))", Fraction(B - 1, B * (B + 1))),
    ("(B−1)/B³", Fraction(B - 1, B ** 3)),
    ("(B−1)²/B³", Fraction((B - 1) ** 2, B ** 3)),
    ("(B−2)/B²", Fraction(B - 2, B ** 2)),
    ("1/(2B)", Fraction(1, 2 * B)),
    ("2/(B(B+1))", Fraction(2, B * (B + 1))),
    ("1/(2B−1)", Fraction(1, 2 * B - 1)),
    ("(B²−1)/(2B³)", Fraction(B ** 2 - 1, 2 * B ** 3)),
    ("(B−1)/(B²+B−1)", Fraction(B - 1, B ** 2 + B - 1)),
]


def main():
    rows = []
    for lab, fr in FORMS:
        q = mp.mpf(fr.numerator) / fr.denominator
        z = (D - q) / SD
        rows.append({"form": lab, "q_exact": f"{fr.numerator}/{fr.denominator}",
                     "q": mp.nstr(q, 12), "z": mp.nstr(z, 6), "in_window": abs(z) <= 1})
    hits = [r for r in rows if r["in_window"]]
    n = len(FORMS)
    print(f"形式族 N = {n}（凍結）｜D = {mp.nstr(D,12)} ± {mp.nstr(SD,10)}")
    print(f"{'形式':22s} {'q(B)':>10s} {'z':>10s}  落窗")
    for r in rows:
        print(f"  {r['form']:20s} {r['q']:>12s} {r['z']:>10s}   {'✓' if r['in_window'] else ''}")
    print(f"\n落 1σ 窗者：{len(hits)} 個 → {[r['form'] for r in hits]}")
    if len(hits) == 1:
        print(f"★ 唯一 ⟹ look-elsewhere 代價 = log2({n}) = {mp.nstr(mp.log(n, 2), 5)} bit；")
        print("   族內無第二形式可替代 ⟹ 迹律在**預先凍結族**內有鑑別力（非族外巧合證明）。")
    else:
        print("⚠ 多於一個 ⟹ 迹律在該族內無鑑別力，須降級。")
    import json
    OUT.write_text(json.dumps({"N_family": n, "D": mp.nstr(D, 15), "sigma_D": mp.nstr(SD, 12),
                               "rows": rows, "n_in_window": len(hits),
                               "look_elsewhere_bits": mp.nstr(mp.log(n, 2), 6)},
                              ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())