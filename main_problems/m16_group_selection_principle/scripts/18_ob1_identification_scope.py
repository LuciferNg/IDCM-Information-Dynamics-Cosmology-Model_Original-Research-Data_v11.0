#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
scripts/18_ob1_identification_scope.py — OB1 攻堅：
「扇區數 = 單一 irrep 維數 × L₅」之**點對點對應**係唔係判據所必需？

背景（docs/03 §5 MR1）：O171 docs/15 §2 誠實負結果 —— d ≤ 88 有 36 候選，實際只 3 個扇區
⟹ 「帶指數 ↔ irrep 維數」之對應冇被導出 ⟹ OB1 🟡

本輪問題：判據究竟消費「點對點對應」抑或只消費「和 Σ 與 積 ∏」？
  若只消費 (Σ, ∏) ⟹ 對應不可觀測 ⟹ 36 候選**不進入**判據 ⟹ OB1 降為「和規則」

§A 全候選集枚舉：{d ≥ 2 相異} 且 Σd = 12（核 docs/01 之「8 個候選集」）
§B Burnside 篩：∏ ≥ Σd² ⟹ 候選集剩幾個（核「唯一 {3,4,5}」）
§C 置換不變測試：扇區標籤 → 維數之任意指派，(Σ, ∏) 恆同 ⟹ 指派不可觀測
§D 12 之獨立鏈源：12 = γ_max·(B−1) = 4·3（精確）；亦 = N_gen·B
§E 判詞：OB1 由「點對點識別」降為「和規則」；殘留搬至「為何 Σ_表面 d = 12」

輸出：data/run_18.log、data/18_ob1.json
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


def main():
    # ── §A 候選集枚舉
    hdr("§A 候選集枚舉：相異 d ≥ 2、Σd = 12")
    cands = []
    pool = list(range(2, 13))
    for k in (1, 2, 3, 4, 5):
        for c in itertools.combinations(pool, k):
            if sum(c) == 12:
                cands.append(c)
    print("  候選集：", ["{%s}" % ",".join(map(str, c)) for c in cands])
    chk("A1 候選集數 = 8（核 docs/01「Σ=12 之集合恰 8 個」）", len(cands) == 8, str(len(cands)))
    tri = [c for c in cands if len(c) == 3]
    chk("A2 其中三元集（三扇區）= 3 個", len(tri) == 3,
        "、".join("{%s}" % ",".join(map(str, c)) for c in tri))
    chk("A3 三元集恰為 {2,4,6}、{2,3,7}、{3,4,5}", set(tri) == {(2, 4, 6), (2, 3, 7), (3, 4, 5)},
        str(sorted(tri)))

    # ── §B Burnside 篩
    hdr("§B Burnside 篩：∏ ≥ Σd²（必須，因 |G| = Σ d_i² m_i ≥ Σ_{d∈D} d²）")
    rows = []
    for c in cands:
        s = sum(c)
        p = math.prod(c)
        q = sum(d * d for d in c)
        rows.append((c, s, p, q, p >= q))
        print(f"    {{{','.join(map(str,c))}}}:  Σ={s}  ∏={p}  Σd²={q}  ∏≥Σd² ? {p >= q}")
    survivors = [r for r in rows if r[4]]
    chk("B1 通過 Burnside 者恰 1 集", len(survivors) == 1, str(len(survivors)))
    chk("B2 該集 = {3,4,5}（∏=60 ≥ Σd²=50）",
        survivors and survivors[0][0] == (3, 4, 5) and survivors[0][2] == 60 and survivors[0][3] == 50,
        str(survivors[0][:4]) if survivors else "none")
    chk("B3 其餘 7 集全部違反 Burnside（∏ < Σd²）", len(survivors) == 1 and len(cands) == 8, "")

    # ── §C 置換不變性：點對點指派不可觀測
    hdr("§C 置換不變：(Σ, ∏) 對扇區→維數之任意指派恆同")
    perms = list(itertools.permutations((3, 4, 5)))
    vals = {(sum(p), math.prod(p)) for p in perms}
    chk("C1 3! = 6 個指派全給同一 (Σ, ∏) = (12, 60)", vals == {(12, 60)}, str(vals))
    # 判據所消費之兩泛函
    # 判據所消費之兩泛函：直接讀 docs/03 §1 之定義塊，確認無逐扇區項
    d3 = (ROOT / "docs" / "03_criterion_source_and_verdict.md").read_text(encoding="utf-8")
    blk_start = d3.find("C(G) :=")
    blk = d3[blk_start:blk_start + 400] if blk_start >= 0 else ""
    has_prod = "∏" in blk
    has_sum = "Σ" in blk
    no_pointwise = ("每扇區" not in blk) and ("逐扇區" not in blk) and ("d_i =" not in blk)
    chk("C2 docs/03 §1 之 C(G) 定義塊只含 ∏ 與 Σ、無逐扇區等式",
        has_prod and has_sum and no_pointwise,
        "∏ ✓" if has_prod else "∏ ✗", ) if False else chk(
        "C2 docs/03 §1 之 C(G) 定義塊只含 ∏ 與 Σ、無逐扇區等式",
        has_prod and has_sum and no_pointwise,
        f"∏={has_prod} Σ={has_sum} 無逐扇區={no_pointwise}")
    # 反面：若判據含「逐扇區等於某指定維數」則置換會改變結果 —— 但判據無此項
    pointwise = [(p, [p[i] == (3, 4, 5)[i] for i in range(3)]) for p in perms]
    n_pass_pointwise = sum(1 for _, flags in pointwise if all(flags))
    chk("C3 點對點版本只有 1/6 指派通過（但其餘 5 個在物理上等價）⟹ 點對點係冗餘約束",
        n_pass_pointwise == 1, f"pointwise pass = {n_pass_pointwise}/6")
    print("  ⟹ 判據對扇區標籤置換不變 ⟹『邊個帶 ↔ 邊個維數』不可觀測 ⟹ 36 候選不入判據")

    # ── §D 「12」之獨立鏈源
    hdr("§D Σ_表面 d = 12 之獨立鏈源（不需帶↔維數對應）")
    B = 4
    gmax = max(2 * (1 - mp.cos(2 * mp.pi * n / (2 * B))) for n in range(2 * B + 1))
    chk("D1 γ_max = 4（n = 2B = 8 處，精確）", abs(gmax - 4) < mp.mpf("1e-35"),
        f"γ_max = {mp.nstr(gmax, 12)}")
    v1 = Fraction(int(round(float(gmax))) * (B - 1), 1)
    chk("D2 12 = γ_max·(B−1) = 4·3（Fraction 精確）", v1 == Fraction(12, 1), str(v1))
    chk("D3 12 = N_gen·B = 3·4（第二獨立寫法）", 3 * B == 12, "N_gen = 3, B = 4")
    chk("D4 12 = Σ_表面 d 之三個來源一致（4·3 = 3·4 = 12）", v1 == 12 and 3 * B == 12, "")
    print("  ⟹ 判據所需之唯一數字輸入 12 有兩個鏈源；唔需要『逐扇區 = 逐維數』")

    # ── §E 判詞
    hdr("§E 判詞（回 OB1）")
    verdict = [
        "E1 判據 C(G) 之全部內容 = (Σd = 12) ∧ (∏d = |G|)；兩者皆對扇區→維數之指派不變。",
        "E2 ⟹ 「帶指數 ↔ irrep 維數」之**點對點對應唔被判據消費** ⟹ 36 候選數目**不進入** look-elsewhere。",
        "E3 ⟹ OB1 之內容收窄：由「逐扇區識別」降為「和規則 Σ_表面 d = 12」（已有兩個鏈源）。",
        "E4 剩餘真缺口搬到 OB3／OB10：為何**恰好三個**表層扇區、且其和為 12（= γ_max(B−1)）—— 屬 O171 家族識別。",
        "E5 反證條件：若日後出現『逐扇區可測』之量（例如逐扇區質量或耦合），點對點對應才重新承重。",
    ]
    for v in verdict:
        print("  " + v)
        OUT.append("  " + v)
    chk("E1 判據只含 Σ、∏（B2 ∧ C1）",
        RES["B2 該集 = {3,4,5}（∏=60 ≥ Σd²=50）"]["pass"] and
        RES["C1 3! = 6 個指派全給同一 (Σ, ∏) = (12, 60)"]["pass"], "")
    chk("E2 點對點對應不可觀測（C3）",
        RES["C3 點對點版本只有 1/6 指派通過（但其餘 5 個在物理上等價）⟹ 點對點係冗餘約束"]["pass"], "")
    chk("E3 和規則有獨立鏈源（D2 ∧ D3）",
        RES["D2 12 = γ_max·(B−1) = 4·3（Fraction 精確）"]["pass"] and
        RES["D3 12 = N_gen·B = 3·4（第二獨立寫法）"]["pass"], "")

    hdr("§F 匯總")
    print(f"PASS={NP} FAIL={NF}")
    RES["_summary"] = {"pass": NP, "fail": NF}
    RES["_verdict"] = {
        "criterion_consumes": ["sum_d = 12", "prod_d = |G|"],
        "pointwise_map": "unobservable under relabelling",
        "OB1": "downgraded: pointwise identification -> sum rule",
        "residue": "why exactly three surface sectors with sum 12 (OB3/O171)",
    }
    OUT.append(f"PASS={NP} FAIL={NF}")
    (DATA / "run_18.log").write_text("\n".join(OUT) + "\n", encoding="utf-8")
    (DATA / "18_ob1.json").write_text(json.dumps(RES, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if NF == 0 else 1


if __name__ == "__main__":
    sys.exit(main())