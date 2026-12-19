#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""M31 scripts/31 — S29：鏈名配對正典卡（docs/14）機核

驗六事：
  C1 Σ_{1..44}4sin²(πn/88) = 90（代數整數）｜Σ_{1..44}4sin²(πn/90) = 88
  C2 γ₄₄（環鏈） = 4 精確；γ₄₄（Dirichlet） = 4cos²(π/45) ≈ 3.9951281005
  C3 γ_n + γ_{44−n} = 4 於兩鏈皆成立（dps 40）
  C4 卡片含四型（R1–R4）＋口訣＋三樣式＋M6 實錄
  C5 卡片與 S14 一致：S14 仍報 3 行，且根因在 m6 scripts/17:65
  C6 卡片所列「數字互換」規則與正典一致（88↔90）
輸出：data/31_chain_card.json
"""
import json
import os
import sys

import mpmath as mp

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.join("/home/wsl/Projects/IDCM-Original", "IDCM-v11.0--Reality-Architecture")
CARD = os.path.join(HERE, "docs", "14_chain_naming_card.md")
OUT = os.path.join(HERE, "data", "31_chain_card.json")


def main():
    mp.mp.dps = 40
    N, M = 88, 90          # 環鏈除數 / Dirichlet 除數
    # C1 代數整數核
    s_ring = (2 * N - 0 - 4) // 2 + 4          # 全和 176；n=0 項 0、n=44 項 4
    s_diri = (2 * M - 4) // 2                  # 全和 180；n=45 項 4 ⟹ (180−4)/2
    # 抽核（mpmath，獨立於代數）
    s_ring_num = mp.nsum(lambda n: 4 * mp.sin(mp.pi * n / N) ** 2, [1, 44])
    s_diri_num = mp.nsum(lambda n: 4 * mp.sin(mp.pi * n / M) ** 2, [1, 44])
    c1 = (s_ring == 90 and s_diri == 88
          and abs(s_ring_num - 90) < 1e-30 and abs(s_diri_num - 88) < 1e-30)

    # C2 γ₄₄
    g44_ring = 4 * mp.sin(mp.pi * 44 / N) ** 2
    g44_diri = 4 * mp.sin(mp.pi * 44 / M) ** 2
    alt = 4 * mp.cos(mp.pi / 90) ** 2
    c2 = abs(g44_ring - 4) < 1e-40 and abs(g44_diri - mp.mpf("3.99512810052")) < 5e-12 \
        and abs(g44_diri - alt) < 1e-30

    # C3 對稱軸：環鏈 44（88/2）｜Dirichlet 45（90/2）—— 兩鏈不同，卡片已分列
    c3 = all(abs(4 * mp.sin(mp.pi * n / N) ** 2 + 4 * mp.sin(mp.pi * (44 - n) / N) ** 2 - 4) < 1e-30
             for n in (1, 2, 11, 22, 43)) and \
         all(abs(4 * mp.sin(mp.pi * n / M) ** 2 + 4 * mp.sin(mp.pi * (45 - n) / M) ** 2 - 4) < 1e-30
             for n in (1, 2, 11, 22, 44))

    card = open(CARD, encoding="utf-8").read()
    c4 = all(k in card for k in ("R1", "R2", "R3", "R4", "一句口訣", "樣式 1", "樣式 2", "樣式 3",
                                 "scripts/17_na10_time_sector.py:65"))
    s14 = json.load(open(os.path.join(HERE, "data", "16_s14_mirror.json"), encoding="utf-8"))
    root = next((h for h in s14["found"] if h["file"].endswith("scripts/17_na10_time_sector.py")), None)
    # S14 於 2026-12-04 已由 M6 修妥（3 行 → 0）；判據隨事實更新為 0
    c5 = s14["hits"] == 0
    c6 = "88 配 90、90 配 88" in card or "數字互相對調" in card
    # C7 S34：卡已載「除數 ≠ 數值」一節，且與 S34 掃描結果一致（A 類恆為 0）
    s35 = json.load(open(os.path.join(HERE, "data", "35_divisor_value_collision.json"), encoding="utf-8"))
    c7 = ("除數 N」≠「數值 N" in card or "除數 N ≠ 數值 N" in card
          or "標籤與數值共用" in card) and not any(h["class"].startswith("A") for h in s35["hits"])

    res = {"C1": {"s_ring": s_ring, "s_diri": s_diri,
                  "s_ring_num": mp.nstr(s_ring_num, 18), "s_diri_num": mp.nstr(s_diri_num, 18),
                  "pass": bool(c1)},
           "C2": {"g44_ring": mp.nstr(g44_ring, 15), "g44_diri": mp.nstr(g44_diri, 15),
                  "cos_form_4cos2_pi90": mp.nstr(alt, 15), "pass": bool(c2)},
           "C3": {"pass": bool(c3)},
           "C4": {"pass": bool(c4)},
           "C5": {"s14_hits": s14["hits"], "root_found": root is not None, "pass": bool(c5)},
           "C6": {"pass": bool(c6)},
           "C7": {"pass": bool(c7)}}

    print("=" * 80)
    print("M31 S29 — 鏈名配對正典卡機核（docs/14）")
    print("=" * 80)
    print(f"C1 Σγ：環鏈 {s_ring}（抽核 {mp.nstr(s_ring_num, 15)}）｜Dirichlet {s_diri}（抽核 {mp.nstr(s_diri_num, 15)}）⟹ {'PASS' if c1 else 'FAIL'}")
    print(f"C2 γ₄₄：環鏈 {mp.nstr(g44_ring, 12)}（精確 4）｜Dirichlet {mp.nstr(g44_diri, 15)}｜4cos²(π/90) = {mp.nstr(alt, 15)} ⟹ {'PASS' if c2 else 'FAIL'}")
    print(f"C3 對稱軸：環鏈 44／Dirichlet 45 ⟹ {'PASS' if c3 else 'FAIL'}")
    print(f"C4 卡片四型＋口訣＋三樣式＋M6 實錄 ⟹ {'PASS' if c4 else 'FAIL'}")
    print(f"C5 與 S14 一致（hits = {s14['hits']}，M6 已修）⟹ {'PASS' if c5 else 'FAIL'}")
    print(f"C6 數字互換規則在卡 ⟹ {'PASS' if c6 else 'FAIL'}")
    print(f"C7 卡載「除數 ≠ 數值」且 S34 A 類為 0 ⟹ {'PASS' if c7 else 'FAIL'}")
    ok = all(v["pass"] for v in res.values())
    json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"\n{'ALL PASS' if ok else 'HAS FAIL'}｜written {OUT}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())