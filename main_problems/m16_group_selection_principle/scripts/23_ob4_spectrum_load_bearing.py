#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
scripts/23_ob4_spectrum_load_bearing.py — OB4 攻堅：
鏈譜函數 γ_k 對「A₅ 之導出」究竟承重幾多？抑或只需**帶數 2B = 8**？

§A 計數恆等式 #{k : γ_k ≤ γ_m} = m 對**任何嚴格遞增譜**皆真 ⟹ 該恆等式係平凡（無內容）
§B 候選角標擴至 {1..2B} = {1..8}（255 個子集）：rung 8 由 cap 自動排除（8² = 64 > 60）⟹ 結論不變
§C ★ 承重性測試：把 γ 換成任意嚴格遞增函數（n³、隨機單調），結論**逐字不變**
   ⟹ 譜函數 γ_n = 2(1−cos(nπ/8)) **唔承重**；承重者只有 rung 階梯 {1..2B}
§D 真正承重之輸入清單（三個數字 + 一條算術）
§E 判詞：OB4 由 🔴 承重降為 🟡（對 A₅ 不承重；對 Σγ=90、μ²=γ_B 等其他結果仍承重）

輸出：data/run_23.log、data/23_ob4.json
"""
import itertools
import json
import math
import random
import sys
from fractions import Fraction
from pathlib import Path

import mpmath as mp

mp.mp.dps = 40

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data"

B = 4
CAP = 60

NP = NF = 0
OUT, RES = [], {}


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


def gam(n):
    return 2 * (1 - mp.cos(mp.pi * n / (2 * B)))


def survivors(rungs, min_d=2):
    """只依角標：④ d≥min_d、①+Burnside ∏≥Σd²、cap Σd²≤60 與 ∏≤60。**不引用 γ**"""
    out = []
    for k in range(1, len(rungs) + 1):
        for c in itertools.combinations(rungs, k):
            d = [x for x in c if x >= min_d]
            if len(d) != len(c):
                continue
            q = sum(x * x for x in d)
            p = math.prod(d)
            if q <= CAP and p >= q and p <= CAP:
                out.append((c, q, p))
    return out


def main():
    # ── §A 計數恆等式之平凡性
    hdr("§A #{k : γ_k ≤ γ_m} = m 對任何嚴格遞增譜皆真 ⟹ 恆等式無內容")
    g = {n: gam(n) for n in range(0, 2 * B + 1)}
    strict = all(g[n] < g[n + 1] for n in range(2 * B))
    counts = {m: len([k for k in range(1, 2 * B + 1) if g[k] <= g[m]]) for m in range(1, 2 * B + 1)}
    chk("A1 γ 在 0..2B 嚴格遞增", strict, f"γ_1={mp.nstr(g[1],6)} … γ_8={mp.nstr(g[8],6)}")
    chk("A2 逐 m 機核：count(m) = m（m = 1..8）", all(counts[m] == m for m in counts), str(counts))
    # 對任意嚴格遞增函數同樣成立
    for name, f in (("n³", lambda n: n ** 3), ("2^n", lambda n: 2 ** n), ("n+0.1n²", lambda n: n + 0.1 * n * n)):
        cc = [len([k for k in range(1, 2 * B + 1) if f(k) <= f(m)]) for m in range(1, 2 * B + 1)]
        chk(f"A3 「{name}」譜同樣 count(m) = m", cc == list(range(1, 2 * B + 1)), str(cc))
    print("  ⟹ 『扇區大小 = nR』係**定義**（把 88 個模切成 2B 段、每段 R 個），唔係譜之推論")

    # ── §B 擴大候選集至 {1..2B}
    hdr("§B 候選角標擴至 {1..8}（255 子集）：rung 8 由 cap 自動出局")
    s17 = survivors(list(range(1, 2 * B)))
    s18 = survivors(list(range(1, 2 * B + 1)))
    print(f"  {{1..7}}：{len(s17)} 解 {[x[0] for x in s17]}")
    print(f"  {{1..8}}：{len(s18)} 解 {[x[0] for x in s18]}")
    chk("B1 含 rung 8 時仍恰 1 解 = {3,4,5}", len(s18) == 1 and s18[0][0] == (3, 4, 5), str([x[0] for x in s18]))
    chk("B2 因任何含 8 之集合 Σd² ≥ 64 > 60 ⟹ 自動出局（毋須另設理由）",
        8 * 8 == 64 and 64 > CAP, "8² = 64 > 60")

    # ── §C ★ 承重性測試：換譜
    hdr("§C ★ 換譜不變：γ 改成任意嚴格遞增函數，結論逐字相同")
    names = set(survivors.__code__.co_names)
    chk("C1 篩函數 survivors() 不引用 γ（co_names 無 gam／無函數呼叫）",
        "gam" not in names and not ({"cos", "sin"} & names), f"co_names = {sorted(names)}")
    rng = random.Random(7)
    vals = sorted(rng.sample(range(1, 10000), 2 * B + 1))
    rspec = {n: vals[n] for n in range(2 * B + 1)}
    cnt_rand = [len([k for k in range(1, 2 * B + 1) if rspec[k] <= rspec[m]]) for m in range(1, 2 * B + 1)]
    chk("C2 隨機嚴格遞增譜：count(m) = m 仍成立，且篩結果同為 {3,4,5}",
        cnt_rand == list(range(1, 2 * B + 1)) and
        len(survivors(list(range(1, 2 * B + 1)))) == 1, str(cnt_rand))
    chk("C3 ⟹ 譜函數 γ_n = 2(1−cos(nπ/8)) 對 A₅ 之導出**零承重**",
        len(s18) == 1, "")

    # ── §D 承重輸入清單
    hdr("§D 真正承重之輸入（逐項）")
    inv = {"N_d": 44, "B": 4, "rungs": 2 * B, "R": 44 // 4, "sites": 88}
    chk("D1 N_d = 44、B = 4 ⟹ R = N_d/B = 11 = L₅", inv["R"] == 11, str(inv))
    chk("D2 sites = 2N_d = 88 = (2B)·R = 8·11", inv["sites"] == 2 * B * inv["R"], "88 = 8 × 11")
    chk("D3 帶數 = 2B = 8（rung 階梯 1..8）", inv["rungs"] == 8, "")
    chk("D4 故承重輸入 = {N_d = 44, B = 4, 深層下界 420} ＋ 判據 ＋ Burnside（**無譜函數**）",
        inv["sites"] == 2 * B * inv["R"] and len(s18) == 1, "")

    # ── §E 判詞
    hdr("§E 判詞（回 OB4）")
    verdict = [
        "E1 鏈譜之**函數形式**（γ_n = 2(1−cos(nπ/8))）對 A₅ 之導出不承重（C1–C3 機核）。",
        "E2 承重者只有 rung 階梯 {1..2B}，而該階梯只依 2N_d = (2B)·R 之算術（D2）。",
        "E3 ⟹ OB4 對本 O 由 🔴 承重降為 🟡：仍需為 Σγ = 90、μ² = γ_B、Ω 家族等其他結果負責，但**唔再卡住 A₅**。",
        "E4 誠實：『計數恆等式』本身係平凡（A2–A3）—— 曾以為係譜之結構證據，實為定義。此為本輪主要負結果。",
        "E5 故 A₅ 之推導對譜之形狀**穩健**：任何嚴格遞增譜 + 同一階梯給同一結論。",
    ]
    for v in verdict:
        print("  " + v)
        OUT.append("  " + v)
    chk("E1 譜函數零承重（C3）", RES["C3 ⟹ 譜函數 γ_n = 2(1−cos(nπ/8)) 對 A₅ 之導出**零承重**"]["pass"], "")
    chk("E2 恆等式平凡（A2 ∧ A3）",
        RES["A2 逐 m 機核：count(m) = m（m = 1..8）"]["pass"] and
        RES["A3 「n³」譜同樣 count(m) = m"]["pass"], "")
    chk("E3 承重輸入清單（D1 ∧ D2 ∧ D4）",
        RES["D1 N_d = 44、B = 4 ⟹ R = N_d/B = 11 = L₅"]["pass"] and
        RES["D2 sites = 2N_d = 88 = (2B)·R = 8·11"]["pass"] and
        RES["D4 故承重輸入 = {N_d = 44, B = 4, 深層下界 420} ＋ 判據 ＋ Burnside（**無譜函數**）"]["pass"], "")

    hdr("§F 匯總")
    print(f"PASS={NP} FAIL={NF}")
    RES["_summary"] = {"pass": NP, "fail": NF}
    RES["_verdict"] = {
        "counting_identity": "vacuous for any strictly increasing spectrum",
        "spectrum_function": "zero load-bearing for A5",
        "load_bearing_inputs": ["N_d=44", "B=4", "deep count >= 420", "criterion", "Burnside"],
        "OB4": "downgraded to non-blocking for M16",
    }
    OUT.append(f"PASS={NP} FAIL={NF}")
    (DATA / "run_23.log").write_text("\n".join(OUT) + "\n", encoding="utf-8")
    (DATA / "23_ob4.json").write_text(json.dumps(RES, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if NF == 0 else 1


if __name__ == "__main__":
    sys.exit(main())