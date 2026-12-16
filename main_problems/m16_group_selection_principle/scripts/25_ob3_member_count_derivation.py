#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
scripts/25_ob3_member_count_derivation.py — OB3 第二層：
「成員數 k = 3」係假設抑或推論？（docs/19、21 曾以 k = B−1 = 3 為前提）

§A 三條純算術定理
   T1 對任意 a < b（整數 ≥ 2）：ab < a² + b²  ⟹ k = 2 **永不**滿足 Burnside ∏ ≥ Σd²
   T2 k = 1：d ≥ d² ⟹ d ≤ 1 ⟹ 與 ④ 非平凡衝突 ⟹ k = 1 不可能
   T3 k ≥ 4：四相異度數之最小乘積 = 2·3·4·5 = 120 ⟹ 若 cap C < 120 則 k ≥ 4 不可能
§B 機核：C = 60 逐 k 掃描 ⟹ **只有 k = 3 有解**，且解 = {3,4,5}
§C C 掃描：k = 3 之解窗 [60, 71]；k = 4 首次出現於 C = 120（{2,3,4,5}）
§D 判詞：k = 3 係**推論**（T1+T2+T3+cap）⟹ docs/19、21 之「k = B−1」前提可撤

輸出：data/run_25.log、data/25_ob3k.json
"""
import itertools
import json
import math
import sys
from pathlib import Path

import sympy as sp

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
DATA = ROOT / "data"

B = 4
C0 = 60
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


def sols_k(k, C, B=None):
    B = B or globals()["B"]
    out = []
    for c in itertools.combinations(range(1, 2 * B + 1), k):
        d = [x for x in c if x > 1]
        if len(d) != k:
            continue
        q = sum(x * x for x in d)
        p = math.prod(d)
        if q <= C and p >= q and p <= C:
            out.append((c, q, p))
    return out


def main():
    # ── §A 三條定理
    hdr("§A 三條純算術定理（k 之禁區）")
    a, b = sp.symbols("a b", positive=True, integer=True)
    expr = a ** 2 + b ** 2 - a * b
    chk("A1 T1：a²+b²−ab = (a−b)²/2 + (a²+b²)/2 > 0 ⟹ ab < a²+b²",
        sp.simplify(expr - ((a - b) ** 2 / 2 + (a ** 2 + b ** 2) / 2)) == 0,
        "⟹ 任兩相異度數永不滿足 ∏ ≥ Σd² ⟹ k = 2 不可能（對任何 cap）")
    pairs = [(x, y) for x in range(2, 9) for y in range(x + 1, 9)]
    chk("A2 T1 機核：rung 內全部 21 對皆 ∏ < Σd²",
        all(x * y < x * x + y * y for x, y in pairs),
        f"例 (7,8)：56 < 113")
    chk("A3 T2：k = 1 需 d ≥ d² ⟹ d ≤ 1 ⟹ 違反 ④ 非平凡",
        all(not (d >= d * d) for d in range(2, 9)), "d ≥ 2 時 d < d²")
    minprod4 = math.prod([2, 3, 4, 5])
    chk("A4 T3：四相異度數之最小乘積 = 2·3·4·5 = 120",
        minprod4 == 120 and min(minprod4 for _ in [0]) == 120, "120")
    chk("A5 ⟹ 若 cap C < 120，k ≥ 4 全部被 ∏ ≤ C 排除",
        C0 < 120, f"cap = {C0} < 120")

    # ── §B 機核：逐 k 掃描
    hdr("§B C = 60 逐 k 掃描（B = 4）")
    table = {}
    for k in range(1, 2 * B + 1):
        s = sols_k(k, C0)
        table[k] = s
        print(f"  k={k}: {len(s)} 解  {s}")
    chk("B1 只有 k = 3 有解", sum(1 for k in table if table[k]) == 1 and table[3], "")
    chk("B2 且 k = 3 之解恰 1 = {3,4,5}（Σd²=50、∏=60）",
        len(table[3]) == 1 and table[3][0] == ((3, 4, 5), 50, 60), str(table[3]))
    chk("B3 k = 1、2、4…8 全為 0 解（與 A1–A5 一致）",
        all(not table[k] for k in table if k != 3), "")

    # ── §C C 掃描：k 之窗口
    hdr("§C C 掃描：k = 3 之解窗、k = 4 之首現")
    k3_win = [C for C in range(1, 200) if len(sols_k(3, C)) == 1]
    k4_first = next((C for C in range(1, 400) if sols_k(4, C)), None)
    k2_any = any(sols_k(2, C) for C in range(1, 400))
    print(f"  k=3 唯一解窗 = [{min(k3_win)}, {max(k3_win)}]（{len(k3_win)} 值）")
    print(f"  k=4 首現 C = {k4_first}，其解 = {sols_k(4, k4_first) if k4_first else None}")
    print(f"  k=2 於 C ≤ 400 有解？ {k2_any}")
    chk("C1 k = 3 之唯一解窗 = [60, 71]", (min(k3_win), max(k3_win)) == (60, 71),
        f"{min(k3_win)}–{max(k3_win)}")
    chk("C2 k = 4 首現於 C = 120，解 = {2,3,4,5}（∏ = 120）",
        k4_first == 120 and sols_k(4, 120)[0][0] == (2, 3, 4, 5), str(sols_k(4, 120)))
    chk("C3 k = 2 於 C ≤ 400 **全無解**（T1 之機核延伸）", not k2_any, "")

    # ── §D 判詞
    hdr("§D 判詞（回 OB3：成員數）")
    verdict = [
        "D1 k = 2 不可能（T1：ab < a²+b² 恆真，對任何 cap）—— 純代數，無假設。",
        "D2 k = 1 不可能（T2：d ≥ d² ⟹ d ≤ 1，違反 ④）。",
        "D3 k ≥ 4 於 cap = 60 < 120（四度最小乘積）不可能（T3）。",
        "D4 ⟹ k = 3 **被逼出**，毋須 docs/19、21 之『k = B−1 = 3』前提。",
        "D5 故 OB3 之『家族識別』兩層（成員數 k、成員值）皆為推論：k = 3（本輪）、值 = {3,4,5}（docs/22）。",
        "D6 誠實：本輪只撤 k 之假設；『cap = 60 = D/L₄』仍為觀測輸入（docs/24 之窗口預測）。",
    ]
    for v in verdict:
        print("  " + v)
        OUT.append("  " + v)
    chk("D1 k=2 不可能（A1 ∧ C3）",
        RES["A1 T1：a²+b²−ab = (a−b)²/2 + (a²+b²)/2 > 0 ⟹ ab < a²+b²"]["pass"] and
        RES["C3 k = 2 於 C ≤ 400 **全無解**（T1 之機核延伸）"]["pass"], "")
    chk("D2 k=1 不可能（A3）", RES["A3 T2：k = 1 需 d ≥ d² ⟹ d ≤ 1 ⟹ 違反 ④ 非平凡"]["pass"], "")
    chk("D3 k≥4 不可能（A4 ∧ A5）",
        RES["A4 T3：四相異度數之最小乘積 = 2·3·4·5 = 120"]["pass"] and
        RES["A5 ⟹ 若 cap C < 120，k ≥ 4 全部被 ∏ ≤ C 排除"]["pass"], "")
    chk("D4 k=3 由推論得（B1 ∧ B3）",
        RES["B1 只有 k = 3 有解"]["pass"] and RES["B3 k = 1、2、4…8 全為 0 解（與 A1–A5 一致）"]["pass"], "")

    hdr("§E 匯總")
    print(f"PASS={NP} FAIL={NF}")
    RES["_summary"] = {"pass": NP, "fail": NF}
    RES["_verdict"] = {
        "k_derivation": "k=3 forced by T1(k!=2), T2(k!=1), T3(cap<120 => k<4)",
        "unique_solution": "(k=3, {3,4,5})",
        "assumption_removed": "k = B-1 (docs/19, docs/21)",
        "remaining_input": "cap = D/L4 = 60 (observed)",
    }
    OUT.append(f"PASS={NP} FAIL={NF}")
    (DATA / "run_25.log").write_text("\n".join(OUT) + "\n", encoding="utf-8")
    (DATA / "25_ob3k.json").write_text(json.dumps(RES, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0 if NF == 0 else 1


if __name__ == "__main__":
    sys.exit(main())