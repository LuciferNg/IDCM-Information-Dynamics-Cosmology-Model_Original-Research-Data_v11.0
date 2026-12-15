#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M61 — scripts/08_r5_label_assignment.py   （R5 / UX5）
======================================================
判準凍結於 docs/12_r5_prereg.md。本檔只執行，不得改判準。

問：「Λ = V₄-不變扇區」可否導出三分標籤？抑或只導出兩分（物質 vs 非物質）？
測 W1（兩分層）／W2（dm ⊂ Λ 之矛盾）／W3（模組側標籤自由度）／W4（單一三分排序）／W5（判詞）
輸出 data/08_label.json；stdout → logs/08_label.txt
"""

import itertools
import json
import os
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, os.pardir, "data", "08_label.json")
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
    print("=" * 78)
    print("M61 / scripts 08 — R5：三分標籤可否由 V₄-不變性導出（UX5）")
    print("=" * 78)

    st = json.load(open(os.path.join(HERE, os.pardir, "data", "02_structure.json")))
    degs = st["irrep_degrees"]                 # [1,3,3,4,5]
    atoms = st["isotypic_dims"]                # [1,9,9,16,25]
    B = 4
    # R2 之 m_ρ（docs/07 已核，此處重算不需：直接引用 m 表，並以 |A₅|/|V₄| 核 Σm d）
    m_table = {1: 1, 3: 0, 4: 1, 5: 2}         # 注意 3 與 3′ 同度數、m 同為 0
    total = sum(atoms)
    inv_atoms = [a for d, a in zip(degs, atoms) if m_table[d] >= 1]      # 1,16,25
    noninv_atoms = [a for d, a in zip(degs, atoms) if m_table[d] == 0]   # 9,9
    inv_dim = sum(inv_atoms)
    noninv_dim = sum(noninv_atoms)

    chk("K0", total == 60 and inv_dim == 42 and noninv_dim == 18
        and sum(m * d for d, m in m_table.items() if d != 3) + 0 == 15,
        "原子 %s；不變扇區 {1,4,5} = %d；非不變 {3,3′} = %d；Σm_ρd_ρ = 1+4+10 = 15 = |A₅|/|V₄|"
        % (atoms, inv_dim, noninv_dim))

    # ---------- W1：兩分層 ----------
    Lam = 41
    matter = total - Lam
    chk("W1", matter == noninv_dim + 1 and Lam == inv_dim - 1,
        "兩分層：matter = 60 − 41 = %d = 非不變 %d + 單態 1 ✓；Λ = 不變 %d − 單態 1 = %d ✓"
        % (matter, noninv_dim, inv_dim, Lam))
    info("W1b", "即：不變性（＋ M15 減一）恰好導出 `Ω_m : Ω_Λ = 19 : 41` 之**兩分**，零參數")

    # ---------- W2：dm ⊂ Λ 之矛盾 ----------
    subs = [c for r in range(len(atoms) + 1)
            for c in itertools.combinations(range(len(atoms)), r)
            if sum(atoms[i] for i in c) == Lam]
    dec = [tuple(atoms[i] for i in c) for c in subs]
    must16 = all(16 in d for d in dec)
    chk("W2", len(dec) == 1 and dec[0] == (16, 25) and must16,
        "41 之 isotypic 原子分解唯一 = %s ⟹ **必含 16 塊**；而 m(d=4) = 1 ⟹ 16 塊本身不變 "
        "⟹ 以不變性硬套 ⟹ dm(16) ⊂ Λ(41)（物理矛盾）" % (dec,))

    # ---------- W3：模組側標籤自由度 ----------
    # 以「不變性」為唯一約束：Λ 必須係不變原子之聯集且 = 41 ⟹ Λ = {16,25}；
    # b／dm 只能分 3 與 16，但 16 已被 Λ 佔用 ⟹ 模組側無法唯一指派 b／dm
    labels = ("b", "dm", "L")
    survivors = []
    for perm in itertools.permutations(labels):
        asg = dict(zip((3, 16, 41), perm))          # 值 → 標籤
        # 約束：標籤 L 之值必須係不變原子聯集（可扣單態）⟹ 值必須 ∈ {41, 42}
        ok = asg[41] == "L"
        if ok:
            survivors.append(asg)
    chk("W3", len(survivors) == 2,
        "以『不變性』為唯一約束，6 個指派中存活 = %d（%s）⟹ 模組側遺 **1 bit**（b／dm 可換）"
        % (len(survivors), [tuple(s.items()) for s in survivors]))

    # ---------- W4：單一三分排序 ----------
    def phi(d):                                     # 單一函數：d=1 / 1<d<B / d≥B
        return 0 if d == 1 else (1 if d < B else 2)

    cls = {0: 0, 1: 0, 2: 0}
    for d, a in zip(degs, atoms):
        cls[phi(d)] += a
    triple = (cls[0], cls[1], cls[2])
    chk("W4", triple == (1, 18, 41) and triple != (3, 16, 41)
        and triple[1] + triple[0] == 19 and triple[2] == 41,
        "單一三分排序 φ(irrep) = [d=1 / 1<d<B / d≥B] ⟹ 維度 %s；帳本 (3,16,41)；"
        "matter 和相同（%d）但內部差 (+2, −2) ⟹ 單一排序**落空**"
        % (triple, triple[0] + triple[1]))
    info("W4b", "即：帳本之 (3, 16) 唔係模之三分類；3 = B−1（特徵標計數）與 16 = B^ℓ（容量）"
                "係**兩條唔同判準**，與不變性合共三條 ⟹ 標籤屬拼裝")
    info("W4c 對照", "若改用『單態歸 Λ 側』之讀法：Λ = 42（不變扇區原樣），matter = 18；"
                    "與觀測 Ω_Λ = 41/60 差 1/60 ⟹ 已被 R2 之裁決（內部 ⟨W⟩²/Σγ = 41/60）排除")

    # ---------- W5：判詞 ----------
    verdict = "ii"
    txt = (
        "【UX5 判 (ii) 只導出兩分，三分屬拼裝】\n"
        "· 兩分：`Ω_m : Ω_Λ = 19 : 41` = (非不變 18 ＋ 單態 1) : (不變 42 − 單態 1) —— 零參數、成立；\n"
        "· 三分失敗：41 之原子分解唯一 = 16+25，而 16 塊本身不變 ⟹ 以不變性作標籤判準會得出"
        "「dm(16) ⊂ Λ(41)」之矛盾；\n"
        "· 標籤自由度：以不變性為唯一約束，6 個指派存活 2 個 ⟹ 模組側遺 1 bit；\n"
        "· 單一三分排序（按 d 對 1 與 B 之位置）給 (1, 18, 41) ≠ (3, 16, 41)，matter 和同但內部差 ±2；\n"
        "⟹ 三分之標籤須三條判準拼裝：不變性（19|41）＋ `B−1` 特徵標（b）＋ `d = B` 容量（dm）。\n"
        "⟹ Tier-1 之正確身份 = 「Ω_m : Ω_Λ 之模組讀法（兩分）」，**唔包括** dm／Λ 之三分標籤。"
    )
    print("\n" + "=" * 78)
    print(txt)

    payload = {
        "inv_dim": inv_dim, "noninv_dim": noninv_dim, "Lam": Lam, "matter": matter,
        "decomposition_of_41": [list(d) for d in dec],
        "label_survivors_under_invariance_only": len(survivors),
        "single_sorting_triple": list(triple),
        "ledger_triple": [3, 16, 41],
        "verdict": verdict, "verdict_text": txt,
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
