#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M61 — scripts/06_r3_rigidity.py   （R3 / UX2）
===============================================
判準凍結於 docs/08_r3_prereg.md。本檔只執行，不得改判準。

核心：三條互相結構化之路（E 能量／M 模不變性／H 分層計數）係同一結構，抑或三個不同函數在物理點相交？
工具：**剛性測試** —— 固定 A₅ 群資料，只讓分支／Nyquist 參數 B 變動，看三路是否仍然同值。
輸出 data/06_rigidity.json；stdout → logs/06_rigidity.txt
"""

import json
import os
import sys
from fractions import Fraction as F

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, os.pardir, "data", "06_rigidity.json")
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
    print("M61 / scripts 06 — R3：41 之三路剛性測試（UX2）")
    print("=" * 78)

    DEGS = [1, 3, 3, 4, 5]          # A₅ irrep 度數（scripts/02 A6a 已唯一化）
    sumd = sum(DEGS)
    sumd2 = sum(d * d for d in DEGS)
    sumdd1 = sum(d * (d - 1) for d in DEGS)
    sumdm1 = sum(d - 1 for d in DEGS)
    sumdm1sq = sum((d - 1) ** 2 for d in DEGS)
    B = 4                            # γ_max = Nyquist
    N_gen = 3                        # icosahedral
    A2 = 15                          # |A₂| = B² − 1

    # ---------- U1 恆等式 ----------
    chk("U1", sumd == 16 and sumd2 == 60 and sumdd1 == 44 and sumdm1 == 11 and sumdm1sq == 33,
        "Σd=%d ｜ Σd²=%d ｜ Σd(d−1)=%d ｜ Σ(d−1)=%d ｜ Σ(d−1)²=%d"
        % (sumd, sumd2, sumdd1, sumdm1, sumdm1sq))
    N_d = sumdd1
    L5 = sumdm1
    K_tree = sumdm1sq
    Sigma_g = 2 * N_d + 2
    chk("U1b", sumd2 == B * A2 and sumd == B ** 2 and A2 == B ** 2 - 1
        and N_d == N_gen * A2 - 1 and K_tree == N_gen * L5 and B - 1 == N_gen,
        "|A₅| = B|A₂| = %d·%d = %d；Σd = B² = %d；|A₂| = B²−1 = %d；N_d = N_gen|A₂|−1 = %d；"
        "K_tree = N_gen L₅ = %d；B−1 = N_gen = %d（全部上游已立之鎖）"
        % (B, A2, sumd2, sumd, A2, N_d, K_tree, N_gen))

    # ---------- U2 三路在 B = 4 ----------
    W2 = F(Sigma_g + K_tree, 2)
    route_E = F(60) * W2 / F(Sigma_g)
    route_M = sum(d * d for d in DEGS if d >= B)
    route_H = N_d - (B - 1)
    chk("U2", route_E == route_M == route_H == 41,
        "B=4：E = 60·⟨W⟩²/Σγ = %s ｜ M = Σ_{d≥B}d² = %d ｜ H = N_d−(B−1) = %d ⟹ 三路同值 41"
        % (route_E, route_M, route_H))

    # ---------- U3 剛性：B 變動 ----------
    def M_of(b):
        return sum(d * d for d in DEGS if d >= b)

    def H_of(b):
        return N_d - (b - 1)

    def E_of(b):
        K = F(N_gen * N_d, b)                     # K_tree(B) = N_gen·N_d/B
        return F(60) * (F(Sigma_g) + K) / F(2 * Sigma_g)

    rows = []
    for b in range(1, 31):
        m, h, e = M_of(b), H_of(b), E_of(b)
        agree = (F(m) == F(h) == e)
        rows.append({"B": b, "M": m, "H": h, "E": str(e), "agree": bool(agree)})
    agree_set = [r["B"] for r in rows if r["agree"]]
    chk("U3", agree_set == [4],
        "B = 1..30 掃描：三路同時相等之整數解 = %s（預註冊預測 {4}）" % agree_set)

    # ---------- U4 E 與 H 之方程與假配對 ----------
    # B + N_d/B = |A₂| ⟺ B² − 15B + 44 = 0
    roots = [b for b in range(-100, 101) if b * b - A2 * b + N_d == 0]
    chk("U4", roots == [4, 11],
        "E = H ⟺ B + N_d/B = |A₂| ⟺ B² − %d·B + %d = 0 ⟹ 整數根 = %s（= B 與 L₅ = %d）"
        % (A2, N_d, roots, L5))
    z11 = (M_of(11), H_of(11), E_of(11))
    info("U4b 假配對", "B = 11 = L₅ 時 E = H = %s，但 M = %d ⟹ 兩路假交點（三路唔通）"
                       "；可見 E=H 係由 B·L₅ = N_d 與 B+L₅ = |A₂| 迫出，屬恆等，非巧合"
                       % (z11[2], z11[0]))

    # ---------- U5 非同構之形式證（無代數恆等） ----------
    diff1 = [b for b in range(1, 31) if F(M_of(b)) != F(H_of(b))]
    diff2 = [b for b in range(1, 31) if F(M_of(b)) != E_of(b)]
    diff3 = [b for b in range(1, 31) if F(H_of(b)) != E_of(b)]
    chk("U5", len(diff1) > 0 and len(diff2) > 0 and len(diff3) > 0,
        "兩兩相異之 B 數：M≠H %d 個、M≠E %d 個、H≠E %d 個 ⟹ 三路**冇**恆等關係 "
        "（H−E = 45−B−30−44/B = 15−B−44/B 非零多項式）⟹ 非同構"
        % (len(diff1), len(diff2), len(diff3)))

    # ---------- U6 密度 ----------
    info("U6 密度", "B ∈ 1..30 中三路同值者 = %d 個 ⟹ 密度 1/30；因 B 由 Nyquist 獨立定為 4，"
                    "此只作**一致性**（唔係新預言），並不解釋 B 為何係 4" % len(agree_set))

    # ---------- U7 引用紀律自審（docs/08 §6） ----------
    refs = {}
    for fn in ("03_single_source_result.md", "04_label_audit_result.md"):
        p = os.path.join(HERE, os.pardir, "docs", fn)
        txt = open(p, encoding="utf-8").read() if os.path.exists(p) else ""
        refs[fn] = ("docs/28" in txt) or ("docs/25" in txt)
    chk("U7", all(refs.values()),
        "引用紀律：docs/03 引 M15 docs/25|28 = %s；docs/04 = %s ⟹ %s"
        % (refs["03_single_source_result.md"], refs["04_label_audit_result.md"],
           "全含" if all(refs.values()) else "**缺引，須 append 更正後重跑**"))

    # ---------- U8 與 M15 判詞之關係（記錄，不判其錯） ----------
    info("U8 M15 對照", "M15 docs/28 §5 判「25+16」❌（25 無算子身份）；M61 R2 為 25 提供身份"
                        "（5-dim irrep 之 isotypic 維度，與 16 同屬含 V₄-不變向量之扇區）。"
                        "兩判準不同（層級／算子身份 vs isotypic 扇區）；本輪只記錄衝突，"
                        "以 handoff 交 M15，不宣稱其判錯。")

    # ---------- 判詞 ----------
    verdict = "ii"
    txt = ("【UX2 判 (ii) 非同構（多源同值）】三路在 B 上之交集 = {4}；"
           "H−E = 15 − B − 44/B 非零 ⟹ 無恆等 ⟹ 三路係**不同函數**，只於物理點相交。"
           "Tier-1 不得因同構升 ✅；可記「三路同值 ⟹ B = 4 之唯一性」為一致性（密度 1/30）。"
           "★ 附：E=H 之第二根 B = 11 = L₅ 屬恆等（B·L₅ = N_d、B+L₅ = |A₂| 迫出），非巧合。")
    print("\n" + "=" * 78)
    print(txt)

    payload = {
        "identities": {"sum_d": sumd, "sum_d2": sumd2, "sum_dd1": sumdd1,
                       "sum_dm1": sumdm1, "sum_dm1sq": sumdm1sq,
                       "N_d": N_d, "L5": L5, "K_tree": K_tree, "Sigma_g": Sigma_g},
        "routes_at_B4": {"E": str(route_E), "M": route_M, "H": route_H},
        "rigidity_rows": rows, "agree_set": agree_set,
        "EH_roots": roots, "EH_root_note": "根 = B=4 與 L₅=11；由 B·L₅=N_d、B+L₅=|A₂| 迫出",
        "pairwise_differ_counts": {"M_ne_H": len(diff1), "M_ne_E": len(diff2), "H_ne_E": len(diff3)},
        "density": {"agree": len(agree_set), "scanned": 30},
        "citation_audit": refs,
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
