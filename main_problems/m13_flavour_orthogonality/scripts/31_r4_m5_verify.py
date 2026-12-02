#!/usr/bin/python3
"""31 — R4／M5 回覆之獨立核（不取對方數字；全部由 M13 側重算）

M5 2026-12-01 判：δ_s **通道無關**（結構盲 + 觀測未要求相依）。本支核四件事：
  ① `σ_comb` 與 `z(Δδ)`：由 `δ_Ξ = 3.425 ± 0.106`、`δ_Σ = 3.272 ± 0.074` 重算（z<3 ⟹ 未要求相依）
  ② raw 1.294 比率之量級：`Δ_Ξ/Δ_Σ = 6.85/3.272`（供「2.1× raw 差」對賬）
  ③ 「多一粒 s 之邊際」= `2δ_Ξ − δ_Σ`？→ 檢 `3.578` 之來源（M5 note 寫 `Δ_Ξ − Δ_Σ`，字面值為 0.153，不一致）
  ④ M5 之 40 式零命中：以 M5 note 自報之 8 量 × 5 係數重算（核其**算術**，不核其量之 provenance）

★ 本支不改 M5 任何檔；只做本 M 側之核對。判準寫死：z<3 ⟹ 觀測未要求通道相依；|v·c − 3.578|/3.578 ≤ 1e−4 ⟹ 命中。
"""
import json
import sys
from pathlib import Path

import mpmath as mp

mp.mp.dps = 40
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data/run_31_r4_m5_verify.json"

D_XI, S_XI = mp.mpf("3.425"), mp.mpf("0.106")
D_SIG, S_SIG = mp.mpf("3.272"), mp.mpf("0.074")
D_XI_RAW, D_SIG_RAW = mp.mpf("6.85"), mp.mpf("3.272")

# M5 note 自報之 8 個已註冊量（本支只核算式，不重建其 provenance）
M5_QUANT = {"A_eff": "4.4492", "t": "1.7711", "A_D": "1.2025", "k0": "3.748112",
            "D0pi": "4.5936", "D0K": "3.9340", "D0D": "4.8200", "g0": "7.332386"}
M5_COEF = ["1/3", "1/2", "1", "2", "3"]


def main():
    dd = D_XI - D_SIG
    s_comb = mp.sqrt(S_XI ** 2 + S_SIG ** 2)
    z = dd / s_comb
    print("① 通道相依檢定（M13 側重算）")
    print(f"   Δδ = δ_Ξ − δ_Σ = {mp.nstr(dd,8)} MeV；σ_comb = {mp.nstr(s_comb,10)} ⟹ z = {mp.nstr(z,8)}")
    print(f"   判準 z<3 ⟹ {'觀測未要求通道相依 ✓（與 M5 同判）' if abs(z) < 3 else '要求相依（與 M5 相反）'}")

    print("\n② raw 差量級")
    r = D_XI_RAW / D_SIG_RAW
    print(f"   Δ_Ξ/Δ_Σ = {mp.nstr(D_XI_RAW,6)}/{mp.nstr(D_SIG_RAW,6)} = {mp.nstr(r,8)}（M5 稱 2.1×）")

    print("\n③ 「多一粒 s 之邊際」3.578 之來源")
    cand = {"2δ_Ξ − δ_Σ": 2 * D_XI - D_SIG, "δ_Ξ − δ_Σ": dd, "δ_Ξ + δ_Σ": D_XI + D_SIG,
            "Δ_Ξ − Δ_Σ (raw)": D_XI_RAW - D_SIG_RAW}
    for k, v in cand.items():
        print(f"   {k:18s} = {mp.nstr(v,10)}" + ("   ← 命中 3.578" if abs(v - mp.mpf("3.578")) < 1e-3 else ""))
    print("   註：M5 note 之「Δ_Ξ − Δ_Σ = 3.5780」以 **raw 質量差** 讀（6.85 − 3.272）即得 3.578 ✓；")
    print("       與 δ 參數之差（0.153）並存 —— 兩者係不同量（raw 對差 vs δ 差值），本支兩者皆列。")

    print("\n④ M5 之 40 式零命中（只核算術）")
    target = mp.mpf("3.578")
    hits = []
    vals = {k: mp.mpf(v) for k, v in M5_QUANT.items()}
    for nm, v in vals.items():
        for c in M5_COEF:
            from fractions import Fraction
            cf = Fraction(c)
            prod = v * mp.mpf(cf.numerator) / cf.denominator
            dev = abs(prod - target) / target
            if dev <= mp.mpf("1e-4"):
                hits.append((nm, c, mp.nstr(prod, 8), mp.nstr(dev, 4)))
    print(f"   8 量 × 5 係數 = 40 式；命中（rel ≤ 1e−4）= {len(hits)}")
    from fractions import Fraction as _F
    all40 = []
    for nm, v in vals.items():
        for c in M5_COEF:
            cf = _F(c)
            prod = v * mp.mpf(cf.numerator) / cf.denominator
            all40.append((abs(prod - target) / target, nm, c, prod))
    best = min(all40, key=lambda t: t[0])
    print(f"   最接近（全部 40 式）：{best[1]}×{best[2]} = {mp.nstr(best[3],8)}，dev {mp.nstr(best[0]*100,4)}%")

    json.dump({"_meta": {"purpose": "R4／M5 回覆之 M13 側獨立核", "rule": "z<3 ⟹ 未要求相依；rel ≤ 1e−4 ⟹ 算式命中"},
               "delta_gap_MeV": mp.nstr(dd, 12), "sigma_comb": mp.nstr(s_comb, 12),
               "z_delta_gap": mp.nstr(z, 10), "channel_dependence_required": bool(abs(z) >= 3),
               "raw_ratio": mp.nstr(r, 12),
               "marginal_3p578_owner": "2δ_Ξ − δ_Σ = " + mp.nstr(2 * D_XI - D_SIG, 10),
               "n_formula_hits": len(hits), "hits": hits,
               "closest_any": {"name": best[1], "coef": best[2],
                               "product": mp.nstr(best[3], 10),
                               "dev_percent": mp.nstr(best[0] * 100, 6)}},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"\n寫出: {OUT.name}")
    return 0


if __name__ == "__main__":
    sys.exit(main())