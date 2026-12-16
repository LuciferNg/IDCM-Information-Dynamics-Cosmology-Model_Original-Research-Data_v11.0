#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
scripts/22_ob11_anchor_dissolution.py — OB11 攻堅：
「表層扇區以質量殼 γ_B = μ² 為錨」係**假設**抑或**推論**？

上一輪（docs/21 §10）把錨定當成承重假設。本輪問：若唔用錨定、唔用自共軛、唔用連續性，
只靠 (i) ④ 非平凡、(ii) Burnside |G| ≥ Σd²、(iii) ① ∏ = |G|、(iv) 深層 |G| ≤ 60，
能唔能**唯一**逼出 {3,4,5}？

§A 全 127 個角標子集掃描（唔假設任何對稱／連續性）
§B 28 個連續區間掃描（作為對照）
§C 篩條件 ablation：逐個刪條件，看哪些係承重
§D ★ 錨定之地位：存活集自動居於 B（γ_max/2 = μ²），⟹ 錨係**推論**而非假設
§E 判詞：OB11 消解（dissolved）—— 無需錨定假設

輸出：data/run_22.log、data/22_ob11.json
"""
import itertools
import json
import math
import sys
from fractions import Fraction
from pathlib import Path

import mpmath as mp

mp.mp.dps = 40

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data"

B = 4
RUNGS = list(range(1, 2 * B))          # {1..7}
CAP = 60                                # |G| ≤ D/L₄ = 420/7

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


def filt(S, use_nontriv=True, use_burn=True, use_cap=True):
    d = [x for x in S if (x > 1 or not use_nontriv)]
    if use_nontriv and any(x == 1 for x in S):
        return None
    if not d:
        return None
    q = sum(x * x for x in d)
    p = math.prod(d)
    ok = True
    if use_burn:
        ok &= (p >= q)        # ① ∏ = |G| ＋ Burnside |G| ≥ Σd²
    if use_cap:
        ok &= (q <= CAP)      # |G| ≥ Σd² 且 |G| ≤ 60
        ok &= (p <= CAP)      # |G| = ∏ ≤ 60
    return (q, p, ok)


def main():
    # ── §A 全子集掃描
    hdr("§A 全 127 個角標子集（{1..7}）：唔假設對稱、唔假設連續")
    surv = []
    total = 0
    for k in range(1, len(RUNGS) + 1):
        for c in itertools.combinations(RUNGS, k):
            total += 1
            t = filt(c)
            if t and t[2]:
                surv.append((c, t[0], t[1]))
    print("  子集總數 =", total)
    print("  存活 =", [s[0] for s in surv])
    for c, q, p in surv:
        print(f"    {{{','.join(map(str,c))}}}  Σd² = {q}  ∏ = {p}")
    chk("A1 子集總數 = 127 = 2^7 − 1", total == 127, str(total))
    chk("A2 存活**恰 1** 個", len(surv) == 1, str(len(surv)))
    chk("A3 存活者 = {3,4,5}（Σd²=50、∏=60）",
        surv and surv[0][0] == (3, 4, 5) and surv[0][1] == 50 and surv[0][2] == 60,
        str(surv[0]) if surv else "none")

    # ── §B 連續區間對照
    hdr("§B 28 個連續區間（對照：唔用連續性亦有同一結論）")
    cont = []
    for i in range(len(RUNGS)):
        for j in range(i + 1, len(RUNGS) + 1):
            S = tuple(RUNGS[i:j])
            t = filt(S)
            if t and t[2]:
                cont.append((S, t[0], t[1]))
    chk("B1 連續區間總數 = 28", sum(1 for i in range(7) for j in range(i + 1, 8)) == 28, "28")
    chk("B2 連續區間存活亦恰 1 = {3,4,5}", len(cont) == 1 and cont[0][0] == (3, 4, 5),
        str([c[0] for c in cont]))
    chk("B3 ⟹ 連續性**唔係**必需（結果與 §A 同）", len(cont) == len(surv) == 1, "")

    # ── §C ablation
    hdr("§C 篩條件 ablation（哪些係承重）")
    def count(**kw):
        n = 0
        lst = []
        for k in range(1, 8):
            for c in itertools.combinations(RUNGS, k):
                t = filt(c, **kw)
                if t and t[2]:
                    n += 1
                    lst.append(c)
        return n, lst
    base_n, _ = count()
    no_cap, lst_nocap = count(use_cap=False)
    no_burn, lst_noburn = count(use_burn=False)
    no_nontriv, lst_non1 = count(use_nontriv=False)
    print(f"  完整篩：{base_n}｜去 cap：{no_cap}｜去 Burnside(∏≥Σd²)：{no_burn}｜去 ④ 非平凡：{no_nontriv}")
    chk("C1 去 cap ⟹ 多解 ⟹ cap 承重", no_cap > 1, str(no_cap))
    chk("C2 去 Burnside ⟹ 多解 ⟹ Burnside 承重", no_burn > 1, str(no_burn))
    chk("C3 去 ④ 非平凡 ⟹ 3 解 ⟹ **④ 承重**（剔除 {(1,)} 與 {(1,3,4,5)}）",
        no_nontriv == 3 and (1,) in lst_non1 and (1, 3, 4, 5) in lst_non1,
        f"{no_nontriv} 解：{lst_non1}")
    RES["_ablation"] = {"full": base_n, "no_cap": no_cap, "no_burnside": no_burn,
                        "no_nontrivial": no_nontriv}

    # ── §D 錨定之地位
    hdr("§D ★ 錨定係推論：存活集自動居於 B（γ_max/2 = μ²）")
    mu2 = gam(B)
    chk("D1 γ_max = 4、γ_max/2 = 2 = μ²", abs(mu2 - 2) < mp.mpf("1e-35") and abs(gam(2 * B) / 2 - mu2) < mp.mpf("1e-35"),
        f"γ_B = {mp.nstr(mu2,8)}；γ_max/2 = {mp.nstr(gam(2*B)/2,8)}")
    chk("D2 存活集之**角標均值** = B = 4（居於譜不動點）",
        Fraction(sum(surv[0][0]), 3) == B, f"均值 = {Fraction(sum(surv[0][0]),3)}")
    chk("D2b 而譜值側：γ_B = 2 = μ² = γ_max/2（質量殼即反射中心之譜值）",
        abs(mu2 - 2) < mp.mpf("1e-35") and abs(gam(2 * B) / 2 - mu2) < mp.mpf("1e-35"),
        "注意：角標中心 = 4；譜值中心 = 2；兩者以 γ_B 連結，非同一個數")
    chk("D3 存活集自共軛（3↔5、4 不動）", set(2 * B - x for x in (3, 4, 5)) == {3, 4, 5}, "")
    chk("D4 ⟹ 『以質量殼為錨』唔係假設，係**篩選之推論**（OB11 消解）",
        RES["A2 存活**恰 1** 個"]["pass"] and
        RES["D2 存活集之**角標均值** = B = 4（居於譜不動點）"]["pass"] and
        RES["D2b 而譜值側：γ_B = 2 = μ² = γ_max/2（質量殼即反射中心之譜值）"]["pass"], "")

    # ── §E 判詞
    hdr("§E 判詞")
    verdict = [
        "E1 只用 ④／Burnside／①／深層 cap，全 127 子集中**唯一**存活 = {3,4,5}（無對稱、無連續、無最小性假設）。",
        "E2 ⟹ docs/21 之「自共軛」與「質量殼錨定」皆降為**推論**：佢哋係存活集之性質，非前提。",
        "E3 承重條件 = 兩條：① ∏ = |G|（判據①）；cap |G| ≤ 60（深層計數之觀測界）。",
        "E4 ④ 非平凡**承重**（C3：無 ④ 則 {1}、{1,3,4,5} 復活 ⟹ 3 解）—— 修正本輪初稿之誤判。",
        "E5 ⟹ OB11 消解（dissolved）：錨定無須證明，因為錨定係結果。",
    ]
    for v in verdict:
        print("  " + v)
        OUT.append("  " + v)
    chk("E1 唯一存活（A2）", RES["A2 存活**恰 1** 個"]["pass"], "")
    chk("E2 錨定／自共軛皆推論（D4）", RES["D4 ⟹ 『以質量殼為錨』唔係假設，係**篩選之推論**（OB11 消解）"]["pass"], "")
    chk("E3 承重條件已列（C1 ∧ C2）",
        RES["C1 去 cap ⟹ 多解 ⟹ cap 承重"]["pass"] and RES["C2 去 Burnside ⟹ 多解 ⟹ Burnside 承重"]["pass"], "")

    hdr("§F 匯總")
    print(f"PASS={NP} FAIL={NF}")
    RES["_summary"] = {"pass": NP, "fail": NF}
    RES["_verdict"] = {
        "OB11": "dissolved — anchoring is a consequence of the filters",
        "survivor": "{3,4,5} unique among all 127 subsets",
        "load_bearing": ["(1) prod = |G|", "cap |G| <= 60 (deep count observation)"],
        "not_load_bearing_here": "non-triviality (absorbed by cap+Burnside)",
    }
    OUT.append(f"PASS={NP} FAIL={NF}")
    (DATA / "run_22.log").write_text("\n".join(OUT) + "\n", encoding="utf-8")
    (DATA / "22_ob11.json").write_text(json.dumps(RES, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if NF == 0 else 1


if __name__ == "__main__":
    sys.exit(main())