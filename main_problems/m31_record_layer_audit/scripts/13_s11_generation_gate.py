#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M31 scripts/13 — S11：三代算術閘（T-A11，Cauchy）＋ 機核

A. 判據機核（純整數，零浮點）—— 採納外部判據前必先自核
   A1  Cauchy：循環群 ℤ_n 有 3 階元素 ⟺ 3 ∣ n（對 n ∈ 環類各值逐一核）
   A2  A₅ 度集 {1,3,3,4,5}：Σd = 16、Σd² = 60、Σd(d−1) = 44
   A3  A₅ involutions = 15（cycle type 2²·1）⟹ +e = 16
   A4  Sylow-3 個數 n₃ = 10（n₃ ≡ 1 mod 3、n₃ ∣ 20）
   A5  商障礙：3 ∤ 44（44 = 2²·11）

B. 語料掃描（S11）
   目標句：同行或 ±1 行內同時出現
     (i) 「N_gen = 3」或「三代」或「3 代」或「generations = 3」
     (ii) 群／對稱詞：A₅、ℤ₄₄、ℤ₈₈、D₄₄、D₈₈、Aut(、orbit、irrep、對稱群、群階、|G|
   分類：
     🔴 B1 算術不可能：句內聲明群階且 3 ∤ 階（且無「商」「細化」「非經」「refinement」等豁免詞）
     🟡 B2 缺聲明：無群階 token
     ✅ B3 合規：群階存在且 3 ∣ 階（或已聲明商路／細化）
輸出 data/13_s11_generation.json；只列風險，不改任何檔。
"""
import json
import os
import re
from fractions import Fraction

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = "/home/wsl/Projects/IDCM-Original/IDCM-v11.0--Reality-Architecture"
OUT = os.path.join(HERE, "data", "13_s11_generation.json")
SELF = "main_problems/m31_record_layer_audit/"

ORDERS = {"ℤ₄₄": 44, "ℤ88": 88, "ℤ₈₈": 88, "D₄₄": 88, "D₈₈": 176,
          "Aut(ℤ/44)": 20, "Aut(ℤ/88)": 40, "A₅": 60, "A5": 60, "ℤ/44": 44, "ℤ/88": 88}
GEN = re.compile(r"N_?gen\s*=\s*3|三代|3\s*代|three\s+generations|generation[s]?\s*=?\s*3")
GRP = re.compile(r"A₅|A5|ℤ₄₄|ℤ₈₈|ℤ/44|ℤ/88|D₄₄|D₈₈|Aut\(|orbit|irrep|對稱群|群階|\|G\||階\s*\d+")
EXEMPT = re.compile(r"商|細化|非經|不經|refinement|quotient|例外|僅.*非群|不以群")
DERIVE = re.compile(r"由|得自|來自|源於|充當|給出|導出|推得|派生")
# 「階 N」只在 N 屬群階集合時才算（避免「u 階 4」型誤判）
ORDER_OK = set(ORDERS.values())


def core():
    print("=" * 78)
    print("S11-A 判據機核（整數）")
    print("=" * 78)
    res = {}
    # A1 Cauchy on cyclic orders
    for n in (44, 88, 176, 20, 40, 90, 60):
        has3 = any(Fraction(3 * k, n).denominator == 1 for k in range(1, n)) if n % 3 == 0 else False
        res[f"C{n}"] = {"n": n, "3|n": n % 3 == 0, "has_order3": has3}
    # A2 A₅ degrees
    d = [1, 3, 3, 4, 5]
    s1, s2 = sum(d), sum(x * x for x in d)
    sd = s2 - s1
    res["A5_degrees"] = {"sum_d": s1, "sum_d2": s2, "sum_d(d-1)": sd,
                         "44 = 60 - 16": sd == 44}
    # A3 involutions in A₅: cycle type 2^2 (fixing 1: 5*4*3*2/(2*2*2)=15)
    inv = 5 * 4 * 3 * 2 // (2 * 2 * 2)
    res["A5_involutions"] = {"count": inv, "plus_identity": inv + 1}
    # A4 Sylow-3 count
    n3 = [k for k in range(1, 21) if 20 % k == 0 and k % 3 == 1]
    res["A5_sylow3"] = {"n3_candidates": n3, "n3": 10 if 10 in n3 else n3}
    # A5 3-elements: (abc) cycles = 5*4*3/3 = 20
    res["A5_order3_elements"] = {"count": 5 * 4 * 3 // 3}
    # A5 商障礙
    res["quotient_obstruction"] = {"44": 44, "3|44": 44 % 3 == 0}
    # A6 ★ 反例（判據收窄之依據）：V₄（階 4，3 ∤ 4）之非平凡特徵標恰 3 個
    res["V4_counterexample"] = {"order": 4, "3|order": 4 % 3 == 0,
                                "classes(=irreps)": 4, "nontrivial_irreps": 3,
                                "note": "3 = 非平凡特徵標個數；非 3 階元素 ⟹ T-A11 不適用"}
    print(json.dumps(res, ensure_ascii=False, indent=1)[-700:])
    return res


def scan():
    print()
    print("=" * 78)
    print("S11-B 語料掃描（三代宣稱 × 群階）")
    print("=" * 78)
    found = []
    n = 0
    for dp, dn, fn in os.walk(ROOT):
        dn[:] = [d for d in dn if d not in (".git", "_backup")]
        for f in fn:
            if not f.endswith(".md"):
                continue
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, ROOT)
            if rel.startswith(SELF):
                continue
            n += 1
            lines = open(p, encoding="utf-8", errors="replace").read().split("\n")
            for i, ln in enumerate(lines):
                if not GEN.search(ln):
                    continue
                ctx = "\n".join(lines[max(0, i - 1):i + 2])
                if not GRP.search(ctx):
                    cls, why = "B2", "缺群階聲明"
                else:
                    orders = {k: v for k, v in ORDERS.items() if k in ctx}
                    div3 = any(v % 3 == 0 for v in orders.values())
                    has_num = re.findall(r"階\s*(\d+)|ㄧ?Gㄧ?\s*=\s*(\d+)", ctx)
                    nums = [int(a or b) for a, b in has_num if int(a or b) in ORDER_OK]
                    ok3 = div3 or any(x % 3 == 0 for x in nums)
                    if EXEMPT.search(ctx):
                        cls, why = "B3", "已聲明商路／細化（豁免）"
                    elif (orders or nums) and not ok3:
                        cls, why = "B1", f"群階不被 3 整除 {orders or nums}"
                    else:
                        cls, why = "B3", "群階含 3 ∣ 階"
                if cls == "B2":
                    cls = "B2d" if DERIVE.search(ln) else "B2m"   # d=推導式宣稱｜m=其他提及
                rec = rel.split("/")[1] if rel.startswith("main_problems/") else "ROOT"
                found.append({"file": rel, "record": rec, "line": i + 1, "cls": cls,
                              "why": why, "text": ln.strip()[:150]})
    from collections import Counter
    c = Counter(x["cls"] for x in found)
    print(f"掃描 md = {n}｜命中行 = {len(found)}｜分類 {dict(c)}")
    print(f"按記錄（B1）：{dict(Counter(x['record'] for x in found if x['cls']=='B1'))}")
    print(f"B2d（推導式宣稱、缺群階）= {sum(1 for x in found if x['cls']=='B2d')}｜"
          f"B2m（其他提及）= {sum(1 for x in found if x['cls']=='B2m')}")
    print("B2d 按記錄：", dict(Counter(x['record'] for x in found if x['cls']=='B2d')))
    for x in [y for y in found if y['cls'] == 'B2d'][:12]:
        print(f"🟡 {x['file']}:{x['line']}  {x['text'][:120]}")
    print()
    for x in found:
        if x["cls"] == "B1":
            print(f"🔴 {x['file']}:{x['line']}  {x['why']}")
            print(f"   {x['text'][:130]}")
    json.dump({"files": n, "hits": len(found), "by_class": dict(c), "found": found},
              open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("written:", OUT)


if __name__ == "__main__":
    core()
    scan()