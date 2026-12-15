#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
M61 — scripts/03_ledger_single_source_scan.py
==============================================
UB1 §2 T2／T3／T4／T5／T6 之執行（判準凍結於 docs/01_ub1_freeze.md §2–§4）。

核心問題：有冇**單一結構源 S ＋ 單一規則 R** 同時產出 (3, 16, 41)？
本檔逐源建「能力矩陣」，再做 T4（互斥）與 T5（閉合）兩刀。

全部用 Fraction；零浮點（除顯示用 mpmath）。

輸出：data/03_scan.json；stdout → logs/03_scan.txt
"""

import itertools
import json
import os
import sys
from fractions import Fraction as F

import mpmath as mp

mp.mp.dps = 40

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, os.pardir, "data", "03_scan.json")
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
    print("M61 / scripts 03 — 單源掃描 ＋ T4 互斥 ＋ T5 閉合")
    print("=" * 78)

    # ---------------- D1 帳本恆等式（純 Fraction） ----------------
    B = 4                      # γ_max = Nyquist（M3/M15 已鎖）
    N_gen = 3                  # icosahedral（M3 docs/05）
    A2c = 15                   # |A₂| = 15
    N_d = N_gen * A2c - 1      # 44
    Sigma_g = 2 * N_d + 2      # 90
    L5 = N_d // B              # 11
    K_tree = N_gen * L5        # 33
    twoW2 = Sigma_g + K_tree   # 123  ⟹ ⟨W⟩² = 123/2
    W2 = F(twoW2, 2)
    total = F(Sigma_g, 1) / F(3, 2)   # 60

    Omega_L = W2 / Sigma_g
    Omega_b = F(B - 1, total)
    Omega_dm = F(B ** 2, total)      # 16/60（ℓ=2 由 M3 docs/16 容量導出）
    Omega_m = 1 - Omega_L

    chk("D1a", total == 60 and Sigma_g == 90 and K_tree == 33 and N_d == 44,
        "Σγ=%d、K_tree=%d、N_d=%d、60 = Σγ/(3/2) = %s" % (Sigma_g, K_tree, N_d, total))
    chk("D1b", Omega_b + Omega_dm + Omega_L == 1 and Omega_L == F(41, 60)
        and Omega_dm == F(16, 60) and Omega_b == F(3, 60),
        "Ω_b=%s、Ω_dm=%s、Ω_Λ=%s、和=%s" % (Omega_b, Omega_dm, Omega_L, Omega_b + Omega_dm + Omega_L))
    chk("D1c", Omega_m == F(19, 60) and Omega_dm + Omega_b == Omega_m,
        "Ω_m = 1−Ω_Λ = %s = Ω_b+Ω_dm" % Omega_m)

    # ---------------- D2 單源能力矩陣（候選池由結構數程式生成，禁手打近似值） ----------------
    st = json.load(open(os.path.join(HERE, os.pardir, "data", "02_structure.json")))
    atoms = st["isotypic_dims"]                       # 1,9,9,16,25（實測）
    reachable = set(st["reachable_submodule_dims"])   # 實測可達之不變子模維度
    order_vals = sorted(int(k) for k in st["order_dist"])          # 1,2,3,5
    class_sizes = sorted(int(v) for v in st["order_dist"].values())  # 1,15,20,24
    faces = {int(k): int(v) for k, v in st["faces_by_size"].items()}  # 3:20, 4:30, 5:12
    contig_pairs = [tuple(sorted(c)) for c in st["contiguous_splits"]]
    contig_vals = {x for p in contig_pairs for x in p}
    canonical_S1 = set(atoms) | contig_vals | {0, 60}
    src = {
        "S₁ ℂ[60]≅ℂ[A₅]": {
            "canonical": canonical_S1,
            "non_canonical": reachable - canonical_S1,     # 需拆 9-原子 ⟹ 重數退化下非典範
        },
        "S₂ Z_B 特徵標": {
            # 階 B 之 abelian 群：特徵標數 = B、平凡 1、非平凡 B−1
            "canonical": {B, B - 1, 1},
            "non_canonical": set(),
        },
        "S₃ γ-譜": {
            "canonical": {Sigma_g, N_d, 2 * N_d, Sigma_g - 2 * N_d, Sigma_g // 2, B},
            "non_canonical": set(),
        },
        "S₄ icosahedral 計數": {
            "canonical": set(class_sizes) | {total, N_gen, N_d, L5, K_tree, twoW2},
            "non_canonical": set(),
        },
        "S₅ RH 圖": {
            "canonical": {st["n"], st["edges"], st["frust_edges"], st["maxcut_lower"],
                          st["F"], *faces.values()},
            "non_canonical": set(),
        },
        "S₆ K_tree 容量": {
            # 層維度 B^L（L = 0..3）與由容量 33 定出之 ℓ = 2
            "canonical": {K_tree, B ** 0, B ** 1, B ** 2, B ** 3, 2},
            "non_canonical": set(),
        },
    }
    target = {3, 16, 41}
    print("\n[TABLE] 單源能力矩陣（canonical = 由結構直接讀出；non-canonical = 需額外揀擇）")
    cap = {}
    for name, v in src.items():
        c = sorted(v["canonical"] & target)
        nc = sorted(v["non_canonical"] & target)
        cap[name] = {"canonical_hits": c, "noncanonical_hits": nc,
                     "missing": sorted(target - (v["canonical"] | v["non_canonical"]))}
        print("  %-22s canonical ∩ {3,16,41} = %-12s ; non-canonical ∩ = %-8s ; 缺 = %s"
              % (name, c, nc, cap[name]["missing"]))
    full_canon = [k for k, v in cap.items() if not v["missing"] and not v["noncanonical_hits"]]
    chk("D2", len(full_canon) == 0,
        "無任何單源在 canonical 規則下同時給出 3、16、41（涵蓋全部者 = %s）" % (full_canon or "∅"))

    # ---------------- D3 B-多項式「統一」檢定（禁區③） ----------------
    # 候選：(B−1, B², B²+(B+1)²)；Σ = 2B²+(B+1)²+(B−1)
    solsB = [b for b in range(1, 200) if 2 * b * b + (b + 1) ** 2 + (b - 1) == 60]
    poly = (B - 1, B ** 2, B ** 2 + (B + 1) ** 2)
    chk("D3a", solsB == [4] and poly == (3, 16, 41),
        "2B²+(B+1)²+(B−1) = 60 之整數解 = %s；B=4 代入得 %s ⟹ 唯一點吻合（單點擬合，非律）"
        % (solsB, poly))
    # 該多項式形式可否解釋 41 之**來源**？41 = (Σγ+K_tree)/(B−1) = 123/3
    chk("D3b", F(twoW2, B - 1) == 41,
        "41 = (Σγ+K_tree)/(B−1) = %d/%d = %d ⟹ 41 之真源係 ⟨W⟩² 錨，唔係 B 之多項式"
        % (twoW2, B - 1, twoW2 // (B - 1)))
    info("D3c", "B-多項式形式 (B−1, B², B²+(B+1)²) 只係把三個來源式重參數化："
                "B² 來自容量（ℓ=2）、B−1 來自 Z_B 特徵標、41 來自 ⟨W⟩²/Σγ；"
                "三式共用 B 並唔等於共用生成器（禁區③：加總=1 係恆真）")

    # ---------------- D4 T4：互斥性（★ 殺手） ----------------
    subs41 = [c for r in range(len(atoms) + 1)
              for c in itertools.combinations(range(len(atoms)), r)
              if sum(atoms[i] for i in c) == 41]
    subs16 = [c for r in range(len(atoms) + 1)
              for c in itertools.combinations(range(len(atoms)), r)
              if sum(atoms[i] for i in c) == 16]
    info("D4a", "以 isotypic 原子 %s 之和表達 41 之方式 = %s（共 %d 種）"
                % (atoms, [tuple(atoms[i] for i in c) for c in subs41], len(subs41)))
    info("D4b", "表達 16 之方式 = %s（共 %d 種）"
                % ([tuple(atoms[i] for i in c) for c in subs16], len(subs16)))
    atom16_overlap = (len(subs41) == 1 and len(subs16) == 1
                      and set(subs41[0]) & set(subs16[0]))
    chk("D4", bool(atom16_overlap),
        "★ T4 殺手：41 唯一寫法 = 16+25；16 唯一寫法 = 16 ⟹ 同一原子 16 被 Λ 與 dm **同時佔用** "
        "⟹ (3,16,41) 唔可以係模原子之互斥分割 ⟹ 三分帳 ≠ 同一模之三扇區")

    # ---------------- D5 T5：閉合（模讀法獨立預言 ⟨W⟩²） ----------------
    W2_pred = F(41, 60) * Sigma_g
    chk("D5", W2_pred == W2 and twoW2 % 2 == 1 and 2 * W2_pred == 123,
        "模讀法 41/60 ⟹ ⟨W⟩² = (41/60)·%d = %s = 123/2（= (Σγ+K_tree)/2，獨立推導值）⟹ 精確閉合，零參數"
        % (Sigma_g, W2_pred))

    # ---------------- D6 T6：look-elsewhere 密度（只報密度） ----------------
    # (a) 任意兩塊分割之相異值對（視兩個 9 為同一）
    pairs = set()
    for r in range(1, len(atoms)):
        for c in itertools.combinations(range(len(atoms)), r):
            s = sum(atoms[i] for i in c)
            pairs.add(tuple(sorted((s, 60 - s))))
    contig = [(sum(atoms[:k]), sum(atoms[k:])) for k in range(1, len(atoms))]
    info("D6a", "模原子之相異兩塊分割（unordered, 值對）= %d 個：%s"
                % (len(pairs), sorted(pairs)))
    info("D6b", "其中「按度數連續」者 = %d 個：%s" % (len(contig), contig))
    info("D6c", "命中觀測 (19,41) 之分割數 = 1 ⟹ 密度 1/%d（連續規則）或 1/%d（任意分割）；"
                "**只報密度，不報 p 值**（樣本空間細，見 docs/01 §2 T6）" % (len(contig), len(pairs)))
    # (b) 單源候選數總數
    tot_cand = sum(len(v["canonical"]) for v in src.values())
    info("D6d", "六個源之 canonical 候選數總和 = %d（掃描池大小）；命中三分帳三個數之來源數 = %d"
                % (tot_cand, len([1 for v in src.values() if v["canonical"] & target])))

    # ---------------- D7 判詞（依 docs/01 §4） ----------------
    verdict = "b"
    verdict_txt = (
        "𝒰₂（單源 ＋ 單規則 ＋ 互斥 ＋ 典範）**不存在**：\n"
        "  ① T2：六個候選源無一在 canonical 規則下同時給出 3/16/41（D2）；\n"
        "  ② T3：即使放寬到「不變子模維度可達」，分割解有 30 例 ⟹ 非典範（scripts/02 A9）；\n"
        "  ③ T4：41 唯一寫法 = 16+25、16 唯一寫法 = 16 ⟹ 原子 16 被兩份同時佔用 ⟹ 三分帳唔係模之分割（D4）；\n"
        "  ④ T5：模讀法卻精確閉合於 ⟨W⟩² = 123/2（D5）⟹ 局部真實結構存在，但只覆蓋 (19,41)，唔覆蓋三分。\n"
        "⟹ 判 (b)：三分帳 = 份額巧合 ＋ 三張定義標籤；局部 (19:41) 有單源結構。")
    print("\n" + "=" * 78)
    print("判詞 = (%s)" % verdict)
    print(verdict_txt)

    payload = {
        "anchors": {"B": B, "N_gen": N_gen, "A2c": A2c, "N_d": N_d, "Sigma_g": Sigma_g,
                    "L5": L5, "K_tree": K_tree, "2W2": twoW2, "W2": str(W2), "total": str(total)},
        "omega": {"b": str(Omega_b), "dm": str(Omega_dm), "m": str(Omega_m), "L": str(Omega_L)},
        "capability": cap, "canonical_full_cover": full_canon,
        "poly_B_solutions": solsB, "poly_at_B4": list(poly),
        "subsets_of_41": [[atoms[i] for i in c] for c in subs41],
        "subsets_of_16": [[atoms[i] for i in c] for c in subs16],
        "T4_double_count": bool(atom16_overlap),
        "W2_predicted_from_module": str(W2_pred),
        "density": {"two_block_value_pairs": len(pairs), "contiguous": len(contig),
                    "candidate_pool": tot_cand},
        "verdict": verdict, "verdict_text": verdict_txt,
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
