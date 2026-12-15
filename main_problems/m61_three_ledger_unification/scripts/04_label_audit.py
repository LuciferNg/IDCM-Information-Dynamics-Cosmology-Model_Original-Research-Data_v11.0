#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M61 — scripts/04_label_audit.py
================================
UB1 §2 T7（標籤判別力）＋ UB5（標籤穩定性審計）。判準凍結於 docs/01_ub1_freeze.md。

★ 本檔之核心量 = 「身份多重數」（identity multiplicity）：
   同一份額之分子，可以喺幾多個**互相獨立**之結構源下各有身份？
   多重數 = 1 ⟹ 標籤唯一（𝒰 之 (iii) 可過）；> 1 ⟹ 標籤唔由結構決定，係人手揀其中一個讀法。

所有等式皆即場以 Fraction/整數核（零手打近似）；上游數字只作引用並標明出處。
輸出 data/04_label_audit.json；stdout → logs/04_label.txt
"""

import itertools
import json
import os
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, os.pardir, "data", "04_label_audit.json")
RESULTS, INFO = [], []


def chk(tag, cond, detail):
    ok = bool(cond)
    RESULTS.append((tag, ok, detail))
    print(("[PASS] " if ok else "[FAIL] ") + tag + " :: " + detail)
    return ok


def info(tag, detail):
    INFO.append((tag, detail))
    print("[INFO] " + tag + " :: " + detail)


def main():
    st = json.load(open(os.path.join(HERE, os.pardir, "data", "02_structure.json")))
    sc = json.load(open(os.path.join(HERE, os.pardir, "data", "03_scan.json")))

    B = 4
    N_gen, A2c = 3, 15
    N_d = N_gen * A2c - 1                    # 44
    Sigma_g = 2 * N_d + 2                    # 90
    K_tree = N_gen * (N_d // B)              # 33
    twoW2 = Sigma_g + K_tree                 # 123
    total = Sigma_g * 2 // 3                 # 60
    degs = st["irrep_degrees"]               # [1,3,3,4,5]
    atoms = st["isotypic_dims"]              # [1,9,9,16,25]
    class_sizes = sorted(int(v) for v in st["order_dist"].values())   # [1,15,20,24]
    ncls = st["classes"]

    print("=" * 78)
    print("M61 / scripts 04 — 標籤審計（身份多重數）")
    print("=" * 78)

    # ---------------- E1 每個份額分子之結構身份清單 ----------------
    ident = {
        3: [
            ("B−1 = 階 B abelian 群之非平凡特徵標數", B - 1 == 3, "M15 docs/17（上游已閉）"),
            ("N_gen = (e+o−3)/(F₅+1) 之 icosahedral 世代數", N_gen == 3, "M3 docs/05（上游已閉）"),
            ("A₅ 之 irrep 中維度 = 3 者有兩個（3 與 3′）⟹ 度數值 3", degs.count(3) == 2, "scripts/02 A6a"),
        ],
        16: [
            ("B^ℓ，ℓ = max{L : Σ_{n≤L}B^n ≤ dim K_tree} = 2", B ** 2 == 16 and 1 + 4 + 16 <= K_tree < 1 + 4 + 16 + 64, "M3 docs/16（上游已閉）"),
            ("Σ_ρ d_ρ = 1+3+3+4+5 = #2-torsion(A₅)", sum(degs) == 16 and st["two_torsion"] == 16, "scripts/02 A5/A6b"),
            ("isotypic 原子 4²（d = B 之分量）", 16 in atoms and 16 == B ** 2, "scripts/02 A6b"),
            ("|A₅| − N_d = 60 − 44", total - N_d == 16, "scripts/02 B5 算術"),
            ("#frust / 2 = 32 / 2", st["frust_edges"] // 2 == 16, "scripts/02 B3"),
        ],
        41: [
            ("60·⟨W⟩²/Σγ = (123/2)/90·60", F(total) * F(twoW2, 2) / F(Sigma_g) == 41, "M3 final_result（上游已閉）"),
            ("(Σγ + K_tree)/(B−1) = 123/3", F(twoW2, B - 1) == 41, "scripts/03 D3b"),
            ("isotypic 原子 16 + 25（d ≥ B 之分量和）", sum(atoms[3:]) == 41, "scripts/02 A7"),
        ],
    }
    mult = {}
    for k, lst in ident.items():
        okall = all(v for _, v, _ in lst)
        mult[k] = {"n_identities": len(lst), "all_verified": okall,
                   "list": [[d, v, src] for d, v, src in lst]}
        print("\n[份額分子 %2d] 身份多重數 = %d（全部等式核實：%s）" % (k, len(lst), okall))
        for d, v, src in lst:
            print("   %s %-58s  ← %s" % ("✓" if v else "✗", d, src))

    chk("E1", all(v["all_verified"] for v in mult.values()),
        "三個分子之全部身份等式逐一核實（無一手打近似）：%s"
        % {k: v["all_verified"] for k, v in mult.items()})
    chk("E2", all(v["n_identities"] > 1 for v in mult.values()),
        "★ T7：身份多重數 = {3: %d, 16: %d, 41: %d} —— 三個分子皆有 >1 個**互相獨立**之結構身份 "
        "⟹ 無一個標籤係被結構**唯一**指定"
        % (len(ident[3]), len(ident[16]), len(ident[41])))

    # ---------------- E3 19 之內可分性（T7 之核心） ----------------
    subs19 = [c for r in range(len(atoms) + 1)
              for c in itertools.combinations(range(len(atoms)), r)
              if sum(atoms[i] for i in c) == 19]
    info("E3a", "以 isotypic 原子表達 19 之方式 = %s ⟹ 19 = 1+9+9（d<B）；其中**冇任何 16**"
                % [tuple(atoms[i] for i in c) for c in subs19])
    sources = json.load(open(os.path.join(HERE, os.pardir, "data", "03_scan.json")))["capability"]
    gives3 = [k for k, v in sources.items() if 3 in v["canonical_hits"]]
    gives16 = [k for k, v in sources.items() if 16 in v["canonical_hits"]]
    chk("E3", len(set(gives3) & set(gives16)) == 0,
        "★ T7 殺手：canonical 給 3 之來源 = %s；給 16 之來源 = %s ⟹ 兩集合**無交集** ⟹ "
        "19 之內部分解需要兩個唔同源 ⟹ 「三份各有身份」只對 (19,41) 成立，對 3:16 唔成立"
        % (gives3, gives16))

    # ---------------- E4 UB5：標籤穩定性（M3 docs/13 兩次改身份之算術重演） ----------------
    rank_triple = (2, 16, 42)
    budget_triple = (3, 16, 41)
    chk("E4a", sum(rank_triple) == 60 and sum(budget_triple) == 60
        and rank_triple[0] + rank_triple[2] == budget_triple[0] + budget_triple[2] == 44,
        "M3 docs/13 引數重演：秩三分 %s vs 預算三分 %s；兩者之和皆 60、鏈側 3+41 = 2+42 = 44 "
        "⟹ off-by-one 互相抵銷（該輪已判「⊕ 同構死亡」，本 M 不重推）" % (rank_triple, budget_triple))
    chk("E4b", rank_triple != budget_triple,
        "兩組三分**逐項不等**（[否, 是, 否]）⟹ 「預算三分」唔係任何算子譜分解之直接讀數 —— 此為 M3 docs/13 之原判，本 M 只引用")
    info("E4c", "M3 docs/13 兩次改身份之性質：① 3 = rank(P_κ) → 撤回（索引含零模 γ₀ ⟹ 物理 rank=2，屬"
                "索引 artifact）② 「3 = B−1 係巧合」→ 反轉（docs/17 給特徵標導出）。"
                "兩次改動皆**由結構強迫**驅動（非為遷就觀測調參）⟹ 標籤「計數」本身穩定；"
                "但穩定 ≠ 唯一（見 E2）")

    # ---------------- E5 遮蓋性：三分帳 vs 模原子覆蓋 ----------------
    cover = sum(budget_triple) == total
    disjoint_atoms = sc["T4_double_count"]
    chk("E5", cover and disjoint_atoms,
        "三分帳加總 = %d = |A₅|（恆真，禁區③）；但 T4 已證原子 16 被佔用兩次 ⟹ "
        "「加總 = 1」唔可以提供任何統一性證據" % sum(budget_triple))

    # ---------------- E6 判詞 ----------------
    verdict = "b"
    text = (
        "【判詞 (b)】三分本體論（單一生成器 𝒰）**不成立**。逐項：\n"
        "· T2  六個候選結構源，無一在 canonical 規則下同時產出 3、16、41（scripts/03 D2）；\n"
        "· T3  放寬到不變子模維度，互斥分割有 30 例 ⟹ 非典範（scripts/02 A9）；\n"
        "· T4  41 唯一寫法 = 16+25、16 唯一寫法 = 16 ⟹ 同一原子被兩份佔用 ⟹ 三分帳唔係模分割（D4）；\n"
        "· T5  但模讀法精確閉合 ⟨W⟩² = 123/2（零參數）⟹ (19:41) 有單源結構（局部真）；\n"
        "· T7  身份多重數 {3:3, 16:5, 41:3}；且 canonical 給 3 與給 16 之來源集合無交集 ⟹ 標籤唔唯一（E2/E3）。\n"
        "⟹ 三分帳 = 份額巧合（over-determined 數網）＋ 三張定義標籤（每張只係多個身份之一）。"
    )
    print("\n" + "=" * 78)
    print(text)

    payload = {
        "identities": {str(k): v for k, v in mult.items()},
        "identity_multiplicity": {str(k): len(v) for k, v in ident.items()},
        "sources_giving_3": gives3, "sources_giving_16": gives16,
        "source_intersection_empty": len(set(gives3) & set(gives16)) == 0,
        "subsets_of_19": [[atoms[i] for i in c] for c in subs19],
        "rank_triple": rank_triple, "budget_triple": budget_triple,
        "verdict": verdict, "verdict_text": text,
        "checks": [{"tag": t, "pass": p, "detail": d} for t, p, d in RESULTS],
        "info": [{"tag": t, "detail": d} for t, d in INFO],
        "n_pass": sum(1 for _, p, _ in RESULTS if p), "n_total": len(RESULTS),
    }
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(payload, open(OUT, "w"), indent=2, ensure_ascii=False)
    print("\nRESULT %d/%d %s" % (payload["n_pass"], payload["n_total"],
                                 "ALL PASS" if payload["n_pass"] == payload["n_total"] else "HAS FAIL"))
    return 0 if payload["n_pass"] == payload["n_total"] else 1


if __name__ == "__main__":
    sys.exit(main())
